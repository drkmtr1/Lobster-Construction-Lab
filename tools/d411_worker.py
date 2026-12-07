"""D411 exact lane inside both native Job leases."""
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
from d409_worker import Meter, verified
from d411_freeze import PURPOSE
from d411_gap import Geometry, families

LIMITS = dict(frames=2_000_000,states=20_000_000,transitions=2_000_000_000,
              differences=2_000_000_000,checks=256)


def parent_receipt(out,identity,row,binding):
    prev = out.with_name(out.name[:-1]+'C')
    receipt = verified(prev/'RECEIPT.json',binding)
    journal = (prev/'JOURNAL.jsonl').read_bytes()
    entries = [json.loads(line) for line in journal.splitlines()]
    require(receipt['freeze']==identity and receipt['role']==row['role'] and receipt['lane']=='C'
            and receipt['status'] in ('FIRST_POSITIVE','COMPLETE','INCOMPLETE')
            and hashlib.sha256(journal).hexdigest()==receipt['journal']
            and entries[0]==dict(kind='header',role=row['role'],lane='C',freeze=identity,parent=None)
            and entries[-1]['kind']=='seal' and entries[-1]['status']==receipt['status']
            and entries[-1]['counts']==receipt['counts'] and entries[-1]['scopes']==receipt['scopes']
            and [{k:v for k,v in x.items() if k!='kind'} for x in entries if x['kind']=='positive']
                == receipt['positives'],'Stale or unmatched canonical predecessor')
    return receipt


def run(row,lane,out,identity,fixture,binding='-'):
    capped = fixture=='cap' or (fixture=='partial-pair' and lane=='C')
    meter = Meter(out,LIMITS|({'states':0} if capped else {}))
    require(graph_id(row['original'])==row['id'] and model(row['original'],row['matching'])==row['model']
            and digest(row['matching'])==row['matching_sha']
            and row['order']==len(row['original']['vertices'])<=40
            and row['auxiliary_order']==2*len(row['model']['pairs'])<=80,
            'Altered named roster, matching or original order')
    parent = (parent_receipt(out,identity,row,binding)
              if lane=='G' and fixture in ('science','pair','partial-pair') else None)
    catalog = {(s['phase'],s['schedules'][0]):s for s in parent['scopes']} if parent else None
    sha = hashlib.sha256()
    active,scopes = deque(),[]
    counts,adverse,positives = Counter(),{},[]
    status,reason = 'COMPLETE',None
    size,events = 0,0
    with (out/'JOURNAL.jsonl').open('xb',buffering=0) as stream:
        def emit(kind,**fields):
            nonlocal size
            frame = wire(dict(kind=kind,**fields))
            if kind not in ('seal','positive') and size+len(frame)>29*2**20:
                raise Limit('journal-stop')
            require(size+len(frame)<30*2**20 and stream.write(frame)==len(frame),'Journal seal capacity')
            sha.update(frame)
            size += len(frame)

        emit('header',role=row['role'],lane=lane,freeze=identity,parent=parent['journal'] if parent else None)
        try:
            if fixture in ('force','read-guard'):
                if fixture=='force':
                    (out/'force_ready').touch(exist_ok=False)
                while True:
                    meter.guard()
                    time.sleep(.02)
            if parent and parent['status']=='FIRST_POSITIVE':
                status = 'MATCHED_REUSED_C_POSITIVE'
                emit('inherited',journal=parent['journal'])
            else:
                for bank,group in families(row,lane):
                    scope = dict(phase=bank['phase'],schedules=[s['index'] for s in group],
                                 processed=0,status='UNVISITED')
                    scopes.append(scope)
                    geometry = Geometry(row,bank,group,lane,meter,scope,catalog)
                    active.append((scope,geometry.events()))
                while active:
                    scope,gen = active.popleft()
                    scope['status'] = 'ENTERED'
                    kind,data = next(gen,('scope-complete',None))
                    scope['processed'] += 1
                    counts[kind] += 1
                    events += 1
                    if kind=='scope-complete':
                        scope['status'] = 'COMPLETE'
                    elif kind=='positive':
                        item = dict(scope=json.loads(wire(scope)),certificate=data)
                        emit('positive',**item)
                        positives.append(item)
                        status,scope['status'] = 'FIRST_POSITIVE','FIRST_POSITIVE'
                        break
                    else:
                        if data is not None and len(adverse.setdefault(kind,[]))<3:
                            item = dict(scope=json.loads(wire(scope)),details=data)
                            emit('adverse',reason=kind,**item)
                            adverse[kind].append(item)
                        active.append((scope,gen))
                    if events%4096==0:
                        emit('checkpoint',scopes=scopes,counts=dict(meter.total),events=events)
                if status=='COMPLETE' and counts['unresolved-C-geometry']:
                    status,reason = 'INCOMPLETE','unresolved-matched-C-geometry'
        except Limit as exc:
            status,reason = 'INCOMPLETE',str(exc)
        entry = dict(role=row['role'],lane=lane,freeze=identity,status=status,reason=reason,
                     counts={k:meter.total[k] for k in LIMITS},scopes=scopes,positives=positives,
                     disposition_counts=dict(counts),events=events,
                     parent=parent['journal'] if parent else None,
                     parent_status=parent['status'] if parent else None,
                     elapsed=meter.elapsed(),adverse=adverse)
        emit('seal',status=status,reason=reason,scopes=scopes,counts=entry['counts'],events=events)
    entry['journal'] = sha.hexdigest()
    with (out/'RECEIPT.json').open('xb') as f:
        f.write(wire(entry))


def main():
    path,identity,output,index,lane,fixture,binding = sys.argv[1:]
    freeze,out = Path(path),Path(output)
    require(freeze.is_absolute() and out.is_absolute() and out==Path.cwd()
            and lane in ('C','G'),'Absolute frozen and native output identities required')
    input_data = verified(freeze,identity)
    require(input_data['purpose']==(PURPOSE if fixture=='science' else 'D411 disposable fixture'),
            'Fixture and science inputs must not be exchanged')
    run(input_data['roles'][int(index)],lane,out,identity,fixture,binding)


if __name__=='__main__':
    main()
