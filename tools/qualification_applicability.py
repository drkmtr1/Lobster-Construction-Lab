"""Exact applicability comparison for already executed component qualifications."""

from hashlib import file_digest
import os
from pathlib import Path
import platform
import re
import sys

try:
    from .research_execution import integer, json_bytes, regular_path, require
except ImportError:
    from research_execution import integer, json_bytes, regular_path, require


LOADABLE = {'.py','.pyw','.pyc','.pyd','.dll','.so','.dylib','.zip','.exe','.pth','._pth'}
CAPTURE_KEYS = {'identity','environment'}
ID_FIELDS = {'bytes','sha256'}
RUNTIME_ENVIRONMENT = {'ordered_runtime_sys_path','working_directory','process_path','os','release',
    'architecture','python_implementation','python_version','executable','isolated','no_user_site',
    'no_site','ignore_environment','safe_path','dont_write_bytecode','pycache_prefix'}


def binding_file(path):
    path=Path(path).absolute()
    regular_path(path)
    with path.open('rb') as stream:
        digest=file_digest(stream,'sha256').hexdigest()
        size=os.fstat(stream.fileno()).st_size
    return dict(bytes=size,sha256=digest)


def capture_execution_identity(*, files, import_roots, environment):
    """Hash declared exact dependencies and scan complete declared import roots for shadowing."""
    require(isinstance(files,dict) and isinstance(import_roots,dict) and isinstance(environment,dict),
            'Application files, import roots and environment must be declared')
    interpreter=Path(sys.executable).resolve()
    runtime={'runtime/python-executable':interpreter}
    if os.name=='nt':
        dll=interpreter.with_name(f'python{sys.version_info.major}{sys.version_info.minor}.dll')
        runtime['runtime/python-dll']=dll
    identities={}

    def register(name,path):
        require(isinstance(name,str) and name and name.casefold() not in identities,
                f'Duplicate or ambiguous dependency identity {name}')
        identities[name.casefold()]=(name,binding_file(path))

    for group in (runtime,files):
        for name,path in group.items():
            register(name,path)
    root_locations=[]
    for name,root in import_roots.items():
        require(isinstance(name,str) and name, 'Missing import-root identity')
        root=Path(root).absolute()
        regular_path(root)
        require(root.is_dir(),f'Missing declared import root {root}')
        root_locations.append([name,str(root.resolve())])
        # Bind a sentinel for each root, including an intentionally empty one.
        register('import-root/'+name+'/.interpreter',interpreter)
        for dirname,dirs,paths in os.walk(root,followlinks=False):
            base=Path(dirname)
            for child in dirs+paths:
                regular_path(base/child)
            for child in paths:
                path=base/child
                if path.suffix.lower() in LOADABLE:
                    register('import-root/'+name+'/'+path.relative_to(root).as_posix(),path)
    host=dict(os=platform.system(),release=platform.release(),architecture=platform.machine(),
              python_implementation=platform.python_implementation(),python_version=platform.python_version(),
              executable=str(interpreter), isolated=sys.flags.isolated,no_user_site=sys.flags.no_user_site,
              no_site=sys.flags.no_site,ignore_environment=sys.flags.ignore_environment,safe_path=sys.flags.safe_path,
              dont_write_bytecode=sys.dont_write_bytecode,pycache_prefix=sys.pycache_prefix,
              working_directory=os.getcwd(),process_path=os.environ.get('PATH'),
              ordered_runtime_sys_path=list(sys.path),ordered_declared_import_roots=root_locations)
    require(not host.keys()&environment.keys(),'Supplied environment cannot replace actual runtime facts')
    return dict(identity=dict(identities.values()),environment=host|environment)


def validate_current(current):
    require(isinstance(current,dict) and current.keys()==CAPTURE_KEYS and
            isinstance(current['environment'],dict) and isinstance(current['identity'],dict),
            'Malformed execution identity capture')
    seen=set()
    for name,value in current['identity'].items():
        require(isinstance(name,str) and name and name.casefold() not in seen and
                isinstance(value,dict) and value.keys()==ID_FIELDS and integer(value['bytes']) and
                isinstance(value['sha256'],str) and re.fullmatch('[0-9a-f]{64}',value['sha256']),
                f'Malformed exact file identity {name}')
        seen.add(name.casefold())


def compare_applicability(record, current, requested):
    """Compare exact executed scopes. The output is evidence navigation, never admission."""
    require(isinstance(record,dict) and record.keys()=={'schema','record_id','capture','scopes'} and
            type(record['schema']) is int and record['schema']==1 and
            isinstance(record['record_id'],str) and record['record_id'] and isinstance(record['scopes'],dict),
            'Malformed applicability record')
    old=record['capture']
    validate_current(old)
    validate_current(current)
    require(not isinstance(requested,str),'Scopes must be an explicit list of names')
    requested=tuple(requested)
    require(requested and all(isinstance(x,str) and x for x in requested) and len(set(requested))==len(requested),
            'Missing or duplicate requested applicability scope')
    result={}
    for name in requested:
        scope=record['scopes'].get(name)
        if scope is None:
            result[name]=dict(status='UNQUALIFIED',reason='No separately executed scope with this identity')
            continue
        require(isinstance(scope,dict) and scope.keys()=={'dependencies','import_roots','environment','controls',
            'reviews','evidence','invalidation_conditions'},f'Malformed executed scope {name}')
        for k,minimum in (('dependencies',1),('import_roots',0),('environment',1),('controls',1),
                          ('reviews',1),('evidence',1),('invalidation_conditions',1)):
            values=scope[k]
            require(isinstance(values,list) and len(values)>=minimum and all(isinstance(v,str) and v for v in values) and
                    len(set(values))==len(values),f'Missing or repeated scope values {name}.{k}')
        roots=tuple('import-root/'+r+'/' for r in scope['import_roots'])
        deps=set(scope['dependencies']) | set(scope['reviews']) | set(scope['evidence'])
        for root in roots:
            require(root+'.interpreter' in old['identity'],f'Missing prior import-root binding {root}')
        require(deps<=old['identity'].keys() and set(scope['environment'])<=old['environment'].keys(),
                f'Missing prior exact qualification dependencies for {name}')
        for candidate in (old,current):
            deps.update(k for k in candidate['identity'] if k.startswith(('runtime/',*roots)))
        changed=sorted(k for k in deps if old['identity'].get(k)!=current['identity'].get(k))
        environment=set(scope['environment']) | RUNTIME_ENVIRONMENT
        if roots:
            environment.add('ordered_declared_import_roots')
        require(environment<=old['environment'].keys(),f'Missing observed import environment for {name}')
        changed_env=sorted(k for k in environment if k not in current['environment'] or
                           json_bytes(old['environment'][k])!=json_bytes(current['environment'][k]))
        result[name]=dict(status='AFFECTED' if changed or changed_env else 'IDENTITY_MATCH',
                          dependencies_changed=changed,environment_changed=changed_env,
                          controls=scope['controls'],evidence=scope['evidence'],reviews=scope['reviews'],
                          invalidation_conditions=scope['invalidation_conditions'])
    return dict(record_id=record['record_id'],scopes=result,
                disposition='Review affected behavior and actual evidence. Identity alone never qualifies or admits.')
