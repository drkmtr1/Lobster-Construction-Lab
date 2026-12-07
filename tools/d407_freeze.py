"""D407 sealed physical roles and a numerically isolated source-only input."""
from collections import Counter
from math import comb,factorial
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import ROOT,digest,graph_id,require,wire
from d403_run import Controller
from d405_batch import transports
from d406_freeze import mode_key
from d406_slots import contree,eligible_paths,quotient_adjacency

DOC=ROOT/'evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION'
LOCAL=ROOT/'runs/d406-slot-8c20/FROZEN.json'
EXPECTED='f6cf044067132832071940257517ac4d4214140a3ee470ee9e2219334a657e6f'
SELECTED=('S1-1-0-k2','S2-0-0-k2','S2-0-1-k2','S2-3-0-k2','S1-1-0-k3','S2-3-0-k3',
          'S1-2-0-k2','D401-C00/variant-3')


def inputs():
    raw=LOCAL.read_bytes()
    index=json.loads((DOC/'CUSTODY_I.json').read_bytes())['local_files'][LOCAL.relative_to(ROOT).as_posix()]
    require(len(raw)==index['bytes']==347873 and hashlib.sha256(raw).hexdigest()==index['sha256']==EXPECTED,
            'Exact adopted D406 local source freeze drift')
    local={r['id']:r for r in json.loads(raw)['contexts']}
    public=json.loads((DOC/'FROZEN_PUBLIC.json').read_bytes())
    require(public['frozen_sha256']==EXPECTED,'Public D406 binding drift')
    statuses={r['id']:r for r in json.loads((DOC/'RESULTS.json').read_bytes())['contexts']}
    return local,statuses


def prepare():
    rows,statuses=inputs()
    roles=[]; by_identity={}; contexts=[]
    for i,key in enumerate(SELECTED):
        row=rows[key]; status=statuses[key]; t=row['target']; n=len(t['vertices'])
        require(status['status']=='sealed' and graph_id(t)==row['target_id'],'Out-of-scope, unsealed or renamed target')
        if i<6:
            require(status['classification']=='scoped nonfinding' and status['history']=='historical-block',
                    'Historical completion scope drift')
        symbols=[]
        for index,prior in enumerate(row['logs'][:2]):
            q=prior['source']; s=len(q['vertices']); k=len(prior['ops']); m=s//2
            require(graph_id(q)==prior['source_id'] and n-s==k and k in (2,3) and n<=40 and (k!=3 or n<=23),
                    'Issued small-lane envelope does not match graph')
            model=contree(q); paths=eligible_paths(model)
            require(model==prior['model'] and paths==prior['paths'],'D406 strong geometry is not the same named source')
            modes=json.loads(wire(list(transports(q,t,prior['ops']))))
            require(modes==prior['modes'],'D405 transport meaning drift')
            signature=digest([row['target_id'],prior['source_id'],sorted(mode_key(a) for a in modes)])
            assoc=dict(context=key,log=index,historical=status['history'],classification=status['classification'],
                       prior=status['log_scopes'][index])
            if signature in by_identity:
                record=roles[by_identity[signature]]
                require(record['corpus']==row['corpus'],'Mixed custody for deduplicated context')
                record['associations'].append(assoc)
            else:
                by_identity[signature]=len(roles)
                cap=32 if k==2 else 16
                reconstruction=len(modes)*comb(n,k)*factorial(k)*cap
                require(reconstruction<=1_500_000,'Reconstruction ceiling mismatch')
                gen_max=2*comb(m,3)*720
                require(gen_max<=1_500_000,'Six-label release ceiling mismatch')
                max_degree=max(map(len,quotient_adjacency(model)))
                bounds=dict(a_trials=2_000_000,b_assignments=gen_max,reconstruction=reconstruction,
                            a_differences=2_000_000*max_degree+cap*(s-1),
                            b_differences=gen_max*(s+2)+(2*comb(m,3)+8*cap+8)*(s-1),
                            reconstruction_differences=(n-1)*(reconstruction+2*cap*len(modes)+8),
                            checks=2*cap+6)
                roles.append(dict(id=f'L{len(roles):02d}',signature=signature,corpus=row['corpus'],target=t,
                                  target_id=row['target_id'],source=q,source_id=prior['source_id'],model=model,
                                  paths=paths,ops=prior['ops'],modes=modes,k=k,cap=cap,bounds=bounds,associations=[assoc]))
            symbols.append(roles[by_identity[signature]]['id'])
        contexts.append(dict(id=key,role_ids=symbols,corpus=row['corpus'],historical=status['history']))
    total=Counter()
    for r in roles: total.update(r['bounds'])
    weighted=total['a_differences']+total['b_differences']+2*total['reconstruction_differences']
    require(len(roles)<=16 and weighted<=4_000_000_000 and total['checks']<=6000,'Frozen aggregate exceeds allocation')
    return dict(purpose='D407 named reconstruction',roles=roles,contexts=contexts,previous=EXPECTED,
                bounds=dict(total)|{'all_differences':weighted,'both_reconstruction':2*total['reconstruction']})


def source_only(roster):
    keys=('id','source','source_id','model','paths','cap')
    return dict(purpose='D407 independent source only',roles=[{k:r[k] for k in keys} for r in roster['roles']])


def public(roster,frozen,gen):
    rows=[]
    for r in roster['roles']:
        if r['corpus']=='CPS':
            row={k:r[k] for k in ('id','signature','corpus','target_id','source_id','k','cap','bounds','associations')}
            row.update(order=len(r['target']['vertices']),source_order=len(r['source']['vertices']),
                       mode_count=len(r['modes']),path_count=len(r['paths']),role_sha256=digest(r))
        else:
            row=r
        rows.append(row)
    return roster|dict(roles=rows,frozen_sha256=frozen,source_only_sha256=gen)


def main():
    out=Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs') and not out.exists(),'Fresh local freeze output only')
    ctl=Controller(); a=ctl.read(); started=time.monotonic()
    r=prepare(); gen=wire(source_only(r)); frozen=wire(r)
    out.mkdir()
    (out/'FROZEN.json').write_bytes(frozen)
    (out/'GENERATORS.json').write_bytes(gen)
    p=public(r,hashlib.sha256(frozen).hexdigest(),hashlib.sha256(gen).hexdigest())
    (out/'PUBLIC.json').write_bytes(wire(p))
    (out/'FREEZE_SUPPORT.json').write_bytes(wire(dict(start=a,end=ctl.read(),wall=time.monotonic()-started)))
    print(p['frozen_sha256'],p['source_only_sha256'],len(r['roles']),r['bounds'])


if __name__=='__main__':
    main()
