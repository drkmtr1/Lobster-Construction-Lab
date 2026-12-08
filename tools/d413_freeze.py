"""Freeze D413 topology-only donor and rank choices, then bind exact D412 reuse."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT, digest, graph_id, named, require, wire
from d409_aux import model
from d413_donor import geometry, matchings

PRIOR=ROOT/'runs/d412-interior-13bc'
PRIOR_SHA='c6de827004b0fe7579bfc72474d5a3d1729fecd0807aeb0f080e68e164510fdb'
PRIOR_DOC=ROOT/'evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS'
ROLES=('F00','F02','F04','F12','F18','CPS462','CPS2507')
PURPOSE='D413 frozen maximum donor matchings and independent quota-ranked strong orders'


def literal_controls():
    for role,quotas,side in [('C1',(1,0,1,0,1,0,1),{}),('C2',(1,0,0,0,1,0,1),{1:1,3:2,5:1})]:
        spine=[f'p{i}' for i in range(7)]
        edges=list(zip(spine,spine[1:]))
        demand=dict(zip(spine,quotas,strict=True))
        for i,n in side.items():
            u=f'a{i}'
            edges.append((u,spine[i]))
            demand[u]=n
        edges.extend((u,f'l:{u}:{i}') for u,n in demand.items() for i in range(n))
        original=named(dict(vertices={v for e in edges for v in e},edges=edges))
        yield dict(role=role,id=graph_id(original),order=len(original['vertices']),
                   original=original,private=False)


def attach_reuse(rows,prior):
    recorded=json.loads((PRIOR_DOC/'RESULTS.json').read_bytes())
    entries={(r['role'],r['source']):r for r in recorded['orders']}
    previous={}
    for i,o in enumerate(prior['roles']):
        for seed in o['attempts']:
            if seed['duplicate_of'] is None:
                key=(o['id'],o['matching_sha'],tuple(seed['order']))
                previous[key]=(i,o,seed)
    for row in rows:
        for seed in row['attempts']:
            seed['reuse']=None
            if seed['duplicate_of'] is not None:
                continue
            key=(row['id'],row['matching_sha'],tuple(seed['order']))
            hit=previous.get(key)
            if hit is None:
                continue
            i,old,old_seed=hit
            require(old['base']==row['base'] and old['hosts']==row['hosts']
                    and old_seed['weights']==seed['weights'],'D412 comparison identity mismatch')
            r=entries[old['role'],old_seed['index']]
            require(r['status']=='COMPLETE','Historical stored count is incomplete')
            p=PRIOR/'I'/f'{i:02d}-{old_seed["index"]:02d}'
            raw=(p/'RECEIPT.json').read_bytes()
            tape=(p/'JOURNAL.jsonl').read_bytes()
            require(sha256(raw).hexdigest()==r['receipt_sha256'] and sha256(tape).hexdigest()==r['journal'],
                    'D412 reused receipts changed')
            receipt=json.loads(raw)
            events=[json.loads(line) for line in tape.splitlines()]
            values=[a for a in events if isinstance(a,list)]
            require(events[0]['freeze']==PRIOR_SHA and events[-1]['status']=='COMPLETE'
                    and len(values)==receipt['registered']==r['registered']
                    and sum(v[3] for v in values)==receipt['coefficient']==r['coefficient'],
                    'D412 retained coefficient seal disagreement')
            seed['reuse']={x:r[x] for x in ('coefficient','parity','registered','mechanisms','positive_frames',
                            'even_positive_frames','receipt_sha256','journal')}|dict(
                    role=old['role'],source=old_seed['index'],path=p.relative_to(ROOT).as_posix(),
                    transport='same canonical named order, matching, retained edges and physical quotas')


def build():
    raw=PRIOR.joinpath('FROZEN.json').read_bytes()
    require(sha256(raw).hexdigest()==PRIOR_SHA,'Changed D412 frozen source identity')
    prior=json.loads(raw)
    previous={r['role']:r for r in prior['roles']}
    rows,notes=[],[]
    for t in [*[previous[v] for v in ROLES],*literal_controls()]:
        require(graph_id(t['original'])==t['id'] and len(t['original']['vertices'])==t['order']<=40,
                'Original name or order changed')
        donor=matchings(t['original'])
        prior_q=t.get('model')
        notes.append(dict(original_role=t['role'],id=t['id'],private=t['private'],nu=donor['nu'],
            h=t['order']-2*donor['nu'],active=[r['active'] for r in donor['choices']],
            prior_h=None if prior_q is None else prior_q['h'],
            prior_active=None if not prior_q else len(set(t['hosts'].values())),
            spine=donor['spine'],runs=donor['runs'],quotas=donor['quotas']))
        seen={}
        for r in donor['choices']:
            require(r['model']['h']<=5,'Residual outside the issued comparison')
            role=t['role']+'-'+r['policy']
            row={k:t[k] for k in ('id','original','private','order')}|r|dict(
                 role=role,original_role=t['role'],duplicate_of=seen.get(r['matching_sha']))
            if row['duplicate_of'] is None:
                seen[r['matching_sha']]=role
                row.update(geometry(row))
            rows.append(row)
    control=prior['control']
    CHECK=matchings(control['original'])['choices']
    require(all(x['model']['h']==0 and x['matching']==control['matching'] for x in CHECK),
            'F15/F14 no-hole bypass identity changed')
    require(len({x['id'] for x in rows})==9 and len(rows)<=18,'Roster envelope drift')
    attach_reuse([x for x in rows if x['duplicate_of'] is None],prior)
    return dict(purpose=PURPOSE,prior_sha=PRIOR_SHA,roles=rows,topology=notes,
                control=control,outside=['CPS880'])


def public(f):
    rows=[]
    for row in f['roles']:
        if not row['private']:
            rows.append(row)
            continue
        keep={k:row[k] for k in ('id','role','original_role','private','order','policy',
                               'duplicate_of','matching_sha','active')}
        if row['duplicate_of'] is None:
            keep['base_id']=row['base_id']
            keep['h']=row['model']['h']
            keep['attempts']=[{k:s[k] for k in ('index','policy','direction','duplicate_of','center_cross',
                              'central_bound','charge_offset','upper_quota','reuse')} for s in row['attempts']]
            keep['order_ancestry_sha']=digest(row['attempts'])
        rows.append(keep)
    notes=[{k:v for k,v in r.items() if not r['private'] or k not in ('spine','runs','quotas')}
           for r in f['topology']]
    return f|dict(roles=rows,topology=notes,local_freeze_sha256=sha256(wire(f)).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('local',type=Path)
    p.add_argument('public',type=Path)
    a=p.parse_args()
    require(a.local.resolve().is_relative_to(ROOT/'runs'),'Literal freeze must stay local')
    f=build()
    for path,data in [(a.local,f),(a.public,public(f))]:
        with path.open('xb') as out:
            out.write(wire(data))
