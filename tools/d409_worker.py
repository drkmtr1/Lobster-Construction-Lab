"""One exact D409 role/lane inside its individual and aggregate Windows Jobs."""
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import sys
import time

if __name__=='__main__' and sys.stdin.buffer.readline()!=b'contained\n':
    raise RuntimeError('Both native Job assignments required')

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_signed import graph_id, require, wire
from d409_aux import Limit, SlotFrame, certificate, menu, model

LIMITS = dict(frames=2_000_000,states=20_000_000,transitions=400_000_000,
              differences=400_000_000,checks=256)
JOURNAL_LIMIT = 30*2**20
WINDOW = 16
BLOCK = 32


def verified(path,expected):
    raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==expected,'Bound roster bytes changed')
    return json.loads(raw)


class Meter:
    def __init__(self,out,limits):
        self.out=out
        self.limits=limits
        self.total=Counter()
        self.started=time.monotonic()
        self.cpu=time.process_time()
        self.pending=0

    def elapsed(self):
        return dict(cpu=time.process_time()-self.cpu,wall=time.monotonic()-self.started)

    def guard(self):
        if (self.out/'pause').exists() or (self.out.parent/'pause').exists():
            raise Limit('native-orderly-pause')
        span=self.elapsed()
        if span['cpu']>=2390:
            raise Limit('job-CPU-guard')
        if span['wall']>=3490:
            raise Limit('job-wall-guard')

    def charge(self,**counts):
        self.pending-=1
        if self.pending<=0 or 'checks' in counts:
            self.guard()
            self.pending=128
        for key,value in counts.items():
            if self.total[key]+value>self.limits[key]:
                raise Limit('precharge-'+key)
        self.total.update(counts)


def run_one(row,lane,out,digest,test):
    q=row['model']
    require(lane in ('G','D') and (lane=='G' or q['h']>=2),'Structurally inapplicable lane')
    meter=Meter(out,LIMITS|({'states':0} if test=='cap' else {}))
    notes=Counter(); adverse={}; stopped=[]; positives=[]
    current=None; active=deque(); done=0; entered=0; reason=None; position=0
    sha=hashlib.sha256(); written=0
    require(out.is_dir(),'Supervisor did not reserve output identity')

    def sample(kind,scope,detail=None):
        notes[kind]+=1
        entries=adverse.setdefault(kind,[])
        if len(entries)<3:
            entries.append(dict(cursor=json.loads(wire(scope)),detail=detail))

    with (out/'JOURNAL.jsonl').open('xb',buffering=0) as stream:
        def emit(kind,**fields):
            nonlocal written
            content=wire(dict(kind=kind,**fields))
            if kind not in ('seal','positive') and written+len(content)>JOURNAL_LIMIT-131072:
                raise Limit('job-journal-guard')
            require(written+len(content)<=JOURNAL_LIMIT,'Reserved journal closeout overflow')
            stream.write(content)
            sha.update(content)
            written+=len(content)

        def frontier():
            rows=[f.scope for f,_ in active]
            if current is not None:
                rows.insert(0,current.scope)
            return rows

        try:
            emit('header',role=row['role'],lane=lane,freeze=digest,registered_frames=row['frames'])
            meter.guard()
            if test=='read-guard':
                emit('checkpoint',active=[],charged={},next_frame=0)
                while True:
                    time.sleep(.02)
                    meter.guard()
            meter.charge(transitions=10*len(row['original']['vertices'])**2)
            require(graph_id(row['original'])==row['id'] and model(row['original'],row['matching'])==q,
                    'Actual original, group or physical phase changed')
            geometries=menu(q,meter.charge)
            more=True
            while (more or active) and len(positives)<2:
                while more and len(active)<WINDOW:
                    frame=next(geometries,None)
                    if frame is None:
                        more=False
                    else:
                        meter.charge(frames=1,transitions=10*len(q['pairs']))
                        cell=SlotFrame(q,frame,lane,meter.charge,sample)
                        emit('entered',frame=frame)
                        entered+=1
                        active.append((cell,cell.solve()))
                if not active:
                    break
                current,search=active.popleft()
                if test=='force':
                    emit('checkpoint',active=frontier(),charged=dict(meter.total))
                    (out/'force_ready').write_bytes(b'fixed D409 cursor staged\n')
                    while True:
                        time.sleep(.02)
                for _ in range(BLOCK):
                    ranks=next(search,False)
                    if ranks is False:
                        emit('frame-seal',cursor=current.scope)
                        current=None
                        done+=1
                        break
                    if ranks is None:
                        continue
                    checked=certificate(row,q,current.frame,ranks,lane,meter.charge)
                    emit('positive',certificate=checked)
                    positives.append(checked)
                    # For h>0 a distinct slot frame supplies the second contrast.
                    if q['h']:
                        stopped.append(json.loads(wire(current.scope)))
                        current=None
                        break
                    if len(positives)==2:
                        break
                if current is not None:
                    active.append((current,search))
                    current=None
                if meter.total['states']>=position:
                    emit('checkpoint',active=frontier(),charged=dict(meter.total),next_frame=entered)
                    position=meter.total['states']+8192
            if len(positives)<2:
                require(done+len(stopped)==entered==row['frames'],'Unexpected early complete scope')
        except Limit as exc:
            reason=str(exc)
        require(done+len(stopped)+len(frontier())==entered,'Registered frame partition does not close')
        state='INCOMPLETE' if reason else ('positive-stop' if len(positives)==2 else 'complete-restricted')
        tail=dict(status=state,reason=reason,entered=entered,completed=done,
                  unvisited=row['frames']-entered,frontier=frontier(),positive_stops=stopped,
                  charged=dict(meter.total),positive_count=len(positives),
                  precharged_unentered=meter.total['frames']-entered)
        emit('seal',**tail)
    receipt=dict(role=row['role'],lane=lane,freeze=digest,**tail,positives=positives,notes=dict(notes),
                 adverse=adverse,elapsed=meter.elapsed(),journal_sha256=sha.hexdigest(),journal_bytes=written)
    with (out/'RECEIPT.json').open('xb') as f:
        f.write(wire(receipt))


def main():
    filename,expected,folder,role,lane,test=sys.argv[1:]
    path,out=Path(filename).resolve(),Path(folder).resolve()
    roster=verified(path,expected)
    purpose='D409 authorized original and matching freeze' if test=='science' else 'D409 disposable control'
    require(roster['purpose']==purpose,'Disposable and scientific input cannot be substituted')
    run_one(roster['roles'][int(role)],lane,out,expected,test)


if __name__=='__main__':
    main()
