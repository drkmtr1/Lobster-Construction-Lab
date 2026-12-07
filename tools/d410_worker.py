"""One D410 lane, gated by the qualified detached native process lease."""
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import sys
import time

if __name__=='__main__' and sys.stdin.buffer.readline()!=b'contained\n':
    raise RuntimeError('Both native Job assignments required')

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import digest, graph_id, require, wire
from d409_aux import Limit, model
from d409_worker import LIMITS, Meter, verified
from d410_bank import Bank


def run(row,lane,out,identity,fixture,predecessor='-'):
    meter = Meter(out,LIMITS|({'states':0} if fixture=='cap' else {}))
    require(row['eligibility']=='ACTIVE' and graph_id(row['original'])==row['id']
            and model(row['original'],row['matching'])==row['model']
            and digest(row['matching'])==row['matching_sha'],'Altered graph, matching or applicability')
    require(row['order']==len(row['original']['vertices'])<=40
            and 2*len(row['model']['pairs'])<=40,'Issued order limit')
    parents = None
    if lane=='F' and fixture in ('science','pair'):
        prev = out.with_name(out.name[:-1]+'S')
        receipt = verified(prev/'RECEIPT.json',predecessor)
        journal = (prev/'JOURNAL.jsonl').read_bytes()
        entries = [json.loads(line) for line in journal.splitlines()]
        require(receipt['freeze']==identity and receipt['role']==row['role'] and receipt['lane']=='S'
                and receipt['status'] in ('FIRST_NONIDENTITY','COMPLETE')
                and hashlib.sha256(journal).hexdigest()==receipt['journal']
                and entries[0]==dict(kind='header',role=row['role'],lane='S',freeze=identity,comparison=None)
                and entries[-1]['kind']=='seal' and entries[-1]['status']==receipt['status']
                and entries[-1]['counts']==receipt['counts'] and entries[-1]['scope']==receipt['scopes']
                and [{k:v for k,v in entry.items() if k!='kind'} for entry in entries
                     if entry['kind']=='positive']==receipt['positives'],
                'Unsealed or unmatched structured comparison')
        parents = receipt
    notes,adverse,positives,scopes = Counter(),{},[],[]
    reason = None
    status = 'COMPLETE'
    active = deque()
    sha = hashlib.sha256()
    written,events = 0,0
    with (out/'JOURNAL.jsonl').open('xb',buffering=0) as stream:
        def emit(kind,**fields):
            nonlocal written
            data = wire(dict(kind=kind,**fields))
            if kind!='seal' and written+len(data)>29*2**20:
                raise Limit('journal-guard')
            require(written+len(data)<30*2**20,'Journal closeout exceeded reserve')
            require(stream.write(data)==len(data),'Incomplete journal write')
            sha.update(data)
            written += len(data)

        emit('header',role=row['role'],lane=lane,freeze=identity,
             comparison=parents['journal'] if parents else None)
        try:
            if fixture in ('force','read-guard'):
                emit('checkpoint',scope=[],counts={})
                if fixture=='force':
                    (out/'force_ready').touch(exist_ok=False)
                while True:
                    meter.guard()
                    time.sleep(.02)
            if parents and parents['status']=='FIRST_NONIDENTITY':
                status = 'MATCHED_REUSED_S_POSITIVE'
                emit('inherited',journal=parents['journal'])
            else:
                for seed in row['seed_attempts']:
                    if seed['duplicate_of'] is not None:
                        continue
                    for direction in (0,1):
                        scope = dict(seed=seed['seed'],fixed_phase=direction,next_ordinal=0,
                                     status='UNVISITED',processed=0,first_unvisited_S=0 if lane=='S' else None)
                        bank = Bank(row,seed['ranks'],direction,meter,scope)
                        callback = bank.s_stream() if lane=='S' else bank.f_stream(parents is not None)
                        scopes.append(scope)
                        active.append((scope,callback))
                while active and status=='COMPLETE':
                    scope,iterator = active.popleft()
                    scope['status'] = 'ENTERED'
                    # Use one raw permutation/frame/state event per context turn.
                    kind,details = next(iterator,('completed',None))
                    events += 1
                    notes[kind] += 1
                    scope['processed'] += 1
                    if lane=='S' and kind!='completed':
                        scope['first_unvisited_S'] = scope['next_ordinal']+1
                    if kind=='completed':
                        scope['status'] = 'COMPLETE'
                    elif kind=='positive':
                        item = dict(seed=scope['seed'],fixed_phase=scope['fixed_phase'],receipt=details)
                        emit('positive',**item)
                        positives.append(item)
                        if details['nonidentity']:
                            scope['status'] = 'FIRST_NONIDENTITY'
                            status = 'FIRST_NONIDENTITY'
                    elif details is not None:
                        sample = adverse.setdefault(kind,[])
                        if len(sample)<3:
                            item = dict(scope=json.loads(wire(scope)),details=details)
                            emit('adverse',reason=kind,**item)
                            sample.append(item)
                    if scope['status']=='ENTERED':
                        active.append((scope,iterator))
                    if events%4096==0:
                        emit('checkpoint',scope=scopes,counts=dict(meter.total),events=events)
        except Limit as exc:
            status,reason = 'INCOMPLETE',str(exc)
        record = dict(role=row['role'],lane=lane,freeze=identity,status=status,reason=reason,
                      counts={name:meter.total[name] for name in LIMITS},elapsed=meter.elapsed(),
                      events=events,notes=dict(notes),scopes=scopes,positives=positives,
                      inherited=parents['journal'] if parents else None,adverse=adverse)
        emit('seal',status=status,reason=reason,counts=record['counts'],scope=scopes,events=events)
    record['journal'] = sha.hexdigest()
    with (out/'RECEIPT.json').open('xb') as result:
        result.write(wire(record))


def main():
    source,identity,output,num,lane,fixture,predecessor = sys.argv[1:]
    freeze,out = Path(source),Path(output)
    require(freeze.is_absolute() and out.is_absolute() and out==Path.cwd()
            and lane in ('S','F'),'Bound absolute native paths and lane required')
    release = verified(freeze,identity)
    require(release['purpose']==('D410 authorized original, matching and topology-only bank seed freeze'
                                if fixture=='science' else 'D410 disposable fixture'),
            'Science and fixture scopes cannot substitute for each other')
    run(release['roles'][int(num)],lane,out,identity,fixture,predecessor)


if __name__=='__main__':
    main()
