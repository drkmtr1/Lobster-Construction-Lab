"""Topology-only D409 original, matching and phase-slot menu freeze."""
import hashlib
import json
from math import comb
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_run import Controller
from d403_signed import ROOT, digest, graph_id, require, wire
from d404_core import graph
from d409_aux import model, saturating
from lcl.model import build_graph

SELECT = ('L00','L02','L04','L06','L07','L09')
PROFILES = ([[1,2],[0,1],[],[2,0],[1]],[[1,1],[1,1],[],[1,1]],
            [[2,2,1],[],[0,0],[1,2]],[[0,2],[1],[],[],[1,0],[2,1]])
PREVIOUS = 'ba68efdd3ed42e9bdc0b751ad368ad5100ed015412f1a0d45f42f7067db12aea'
DIR = ROOT/'evidence/validation/D408_JOINT_SPECTRAL_SELECTION'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def prepare():
    path=ROOT/'runs/d408-joint-65ac/FROZEN.json'
    value=path.read_bytes()
    prior=json.loads((DIR/'CUSTODY_I.json').read_bytes())['local_files'][path.relative_to(ROOT).as_posix()]
    public=json.loads((DIR/'FROZEN_PUBLIC.json').read_bytes())
    require(len(value)==prior['bytes']==81512 and sha(value)==prior['sha256']==PREVIOUS==public['frozen_sha256'],
            'D408 retained topology identity changed')
    retained={r['id']:r for r in json.loads(value)['roles']}
    public_ids={r['id']:r['target_id'] for r in public['roles']}
    rows=[]
    for k in SELECT:
        row=retained[k]
        require(graph_id(row['target'])==row['target_id']==public_ids[k],'Named original identity drift')
        rows.append(dict(origin=k,corpus=row['corpus'],id=row['target_id'],original=row['target']))
    for j,profile in enumerate(PROFILES,1):
        old=build_graph(profile)
        names={v:f'D409-P{j}:{v}' for v in old['vertices']}
        original=graph(names.values(),[(names[u],names[v]) for u,v in old['edges']])
        rows.append(dict(origin=f'P{j}',corpus='profile',id=graph_id(original),original=original,profile=profile))
    require(len(rows)==len({r['id'] for r in rows})==10,'Distinct original roster failed')
    frames=[]; narrow=[]
    for i,row in enumerate(rows):
        require(len(row['original']['vertices'])<=40,'Unsafe original order')
        selected=set()
        for largest in (True,False):
            matching=saturating(row['original'],largest)
            if matching in selected:
                continue
            selected.add(matching)
            q=model(row['original'],matching)
            n=q['m']+q['h']
            e=sum(q['even'][g]==q['pairs'][g][0] for g in range(q['m'],n))
            count=comb(n,q['h'])*comb(q['h'],e)
            frame=row|dict(role=f'F{len(frames):02d}',original_index=i,matching=list(matching),
                            extremum='maximum' if largest else 'minimum',model=q,frames=count,
                            auxiliary_even=e,auxiliary_odd=q['h']-e)
            frames.append(frame)
            hashes=dict(role_sha256=digest(frame),matching_sha256=digest(matching),model_sha256=digest(q))
            if row['corpus']=='CPS':
                summary={k:frame[k] for k in ('role','origin','corpus','id','extremum','frames',
                                             'auxiliary_even','auxiliary_odd','original_index')}
            else:
                summary=frame
            narrow.append(summary|hashes|dict(order=len(row['original']['vertices']),m=q['m'],h=q['h'],r=n))
    require(len(frames)==20 and sum(row['model']['h']>=2 for row in frames)==19,
            'Official topology cardinalities disagree with independent checks')
    return dict(purpose='D409 authorized original and matching freeze',previous=PREVIOUS,
                roles=frames,slots=40,executed_jobs=39),narrow


def main():
    out=Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs') and not out.exists(),'Exclusive fresh freeze output required')
    ctl=Controller(); start=ctl.read(); tick=time.monotonic()
    roster,public=prepare()
    raw=wire(roster)
    out.mkdir()
    (out/'FROZEN.json').write_bytes(raw)
    (out/'PUBLIC.json').write_bytes(wire(roster|dict(roles=public,frozen_sha256=sha(raw))))
    (out/'FREEZE_SUPPORT.json').write_bytes(wire(dict(start=start,end=ctl.read(),wall=time.monotonic()-tick)))
    print(json.dumps(dict(bytes=len(raw),freeze=sha(raw),roles=len(public),jobs=roster['executed_jobs'],
                          frame_count=sum(r['frames']*(1+(r['h']>=2)) for r in public),
                          largest=max(r['frames'] for r in public))))


if __name__=='__main__':
    main()
