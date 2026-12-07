"""One D412 source fiber behind the qualified nested detached lease."""
from collections import Counter
from hashlib import sha256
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
from d412_freeze import PURPOSE, source
from d412_gap import Fiber

LIMITS=dict(frames=100_000,states=5_000_000,transitions=500_000_000,
            differences=500_000_000,checks=16)


class JobMeter(Meter):
    def guard(self):
        if (self.out/'pause').exists():
            raise Limit('native-orderly-pause')
        e=self.elapsed()
        if e['cpu']>=1130 or e['wall']>=1720:
            raise Limit('order-time-guard')


def run(row,index,out,identity,fixture):
    seed=row['attempts'][index]
    require(seed['index']==index and seed['duplicate_of'] is None,'Duplicate or stale source order')
    require(row['id']==graph_id(row['original']) and model(row['original'],row['matching'])==row['model']
            and digest(row['matching'])==row['matching_sha']
            and row['order']==len(row['original']['vertices'])<=40
            and len(row['hosts'])==row['model']['h']<=5,'Changed original scope or match owners')
    base,hosts=source(row)
    require((row['base'],row['hosts'])==(base,hosts) and row['base_id']==graph_id(base),
            'Changed retained scope or restored host')
    cursor={}
    meter=JobMeter(out,LIMITS|({'states':0} if fixture=='cap' else {}))
    fiber=Fiber(row,seed,meter,cursor)
    evaluated,positive_frames,even_positive=Counter(),Counter(),Counter()
    terms,adverse,positives=Counter(),{},[]
    mechanisms=set()
    status,reason='COMPLETE',None
    hashed=sha256()
    size=0
    with (out/'JOURNAL.jsonl').open('xb',buffering=0) as stream:
        def emit(obj,bounded=True):
            nonlocal size
            raw=wire(obj)
            if bounded and size+len(raw)>29*2**20:
                raise Limit('journal-stop')
            require(size+len(raw)<30*2**20 and stream.write(raw)==len(raw),'Journal closeout overflow')
            hashed.update(raw)
            size+=len(raw)
        emit(dict(kind='header',role=row['role'],source=index,freeze=identity,
                  registered=fiber.registered,full_menu=fiber.full_count,stems=fiber.stems))
        try:
            if fixture in ('force','read-guard'):
                if fixture=='force':
                    (out/'force_ready').touch(exist_ok=False)
                while True:
                    meter.guard()
                    time.sleep(.02)
            for stage,ordinal,outcome,count,payload,detail in fiber.events():
                if stage is None:
                    reason=outcome
                    break
                emit([stage,ordinal,outcome,count,cursor['holes']])
                evaluated[outcome]+=1
                cursor['closed']=True
                if count:
                    category=payload['kind']+':'+payload['ordering']
                    terms[category]+=count
                    positive_frames[category]+=1
                    even_positive[category]+=int(count%2==0)
                    witness_class=(category,count%2)
                    if witness_class not in mechanisms:
                        result=dict(stem=stage,ordinal=ordinal,per_gap_coefficient=count,
                                    mechanism=category,certificate=fiber.witness(payload))
                        emit(dict(kind='positive',**result))
                        positives.append(result)
                        mechanisms.add(witness_class)
                elif len(adverse.setdefault(outcome,[]))<3:
                    item=dict(stem=stage,ordinal=ordinal,holes=cursor['holes'],detail=detail)
                    emit(dict(kind='adverse',reason=outcome,**item))
                    adverse[outcome].append(item)
                cursor={}
                fiber.cursor=cursor
        except Limit as e:
            status,reason='INCOMPLETE',str(e)
        charge={k:meter.total[k] for k in LIMITS}
        total=sum(terms.values()) if status=='COMPLETE' else None
        if status=='COMPLETE' and not reason:
            require(sum(evaluated.values())==fiber.registered==charge['frames'],'Completed geometry menu drift')
        if status=='COMPLETE':
            require(sum(positive_frames.values())==evaluated['positive'],'Positive geometry count drift')
        record=dict(role=row['role'],source=index,freeze=identity,status=status,reason=reason,counts=charge,
                    frame_outcomes=dict(evaluated),registered=fiber.registered,full_menu=fiber.full_count,
                    completed_frames=sum(evaluated.values()),coefficient=total,
                    parity=None if total is None else total%2,
                    mechanisms=dict(terms) if total is not None else None,
                    positive_frames=dict(positive_frames),even_positive_frames=dict(even_positive),
                    cursor=cursor,elapsed=meter.elapsed(),positives=positives,adverse=adverse)
        emit(dict(kind='seal',counts=charge,status=status,reason=reason,coefficient=total,
                  completed_frames=record['completed_frames'],cursor=cursor),False)
    record['journal']=hashed.hexdigest()
    with (out/'RECEIPT.json').open('xb') as f:
        f.write(wire(record))


if __name__=='__main__':
    raw,identity,output,role,index,fixture=sys.argv[1:]
    f,out=Path(raw),Path(output)
    require(f.is_absolute() and out.is_absolute() and out==Path.cwd(),'Absolute immutable paths required')
    data=verified(f,identity)
    require(data['purpose']==(PURPOSE if fixture=='science' else 'D412 disposable fixture'),'Release scope differs')
    run(data['roles'][int(role)],int(index),out,identity,fixture)
