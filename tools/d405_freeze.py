"""D405 registration from the exact accepted D404 roster and journal only."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import ROOT, digest, graph_id, require, wire
from d403_run import Controller
from d405_batch import bind_context, bound, check_bound, legal_orders, transports

OLD = ROOT/'runs/d404-retained-4f8c'
REC = ROOT/'evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT'
PREDECESSORS = {'FROZEN.json':'c4a7967281de387d2465822aac829f3741117d78b2276b94a5db256899de041f',
                'I/progress.jsonl':'3dd22a6de42e3fa2c69cc194de5d8f6340812c0bb52854933bbeee148783fa35'}


def inputs():
    custody = json.loads((REC/'CUSTODY_I.json').read_bytes())['local_files']
    bodies = {}
    for loc, digest_ in PREDECESSORS.items():
        b = (OLD/loc).read_bytes()
        info = {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
        require(info == custody[(OLD/loc).relative_to(ROOT).as_posix()] and info['sha256']==digest_,
                'D404 physical custody identity mismatch')
        bodies[loc] = b
    return json.loads(bodies['FROZEN.json']), bodies['I/progress.jsonl']


def context(ch, history, width, start):
    chain = ch['id']
    steps = list(reversed(ch['steps']))
    window = steps[start:start+width]
    by_event = {(r['event'],r.get('step')):(line,r) for line,r in history
                if r['event'] in {'base','step_begin','step_end','chain_end'}}
    _, end = by_event['chain_end',None]
    j = end['completed_steps']
    base_line, base = by_event['base',None]
    require(base['original_id']==graph_id(ch['base']), 'D404 base is not this actual named tree')
    selected_prefix = []
    for i, r in enumerate(steps[:start]):
        line, row = by_event['step_end',i]
        _, begin = by_event['step_begin',i]
        require(row['selected'] and begin['target_id']==graph_id(r['target']) and begin['log']==r['log'],
                'D404 recorded selected prefix failed physical binding')
        selected_prefix.append(dict(line=line,target_id=begin['target_id'],map_sha256=digest(row['selected']['labels'])))
    if start:
        _, prev = by_event['step_end',start-1]
        f = prev['selected']['labels']
        source = steps[start-1]['target']
    else:
        f, source = base['labels'], ch['base']
    _, begin = by_event['step_begin',start]
    require(by_event['step_end',start][1]['source_labels']==f and begin['source_id']==graph_id(source),
            'Actual entering operand differs from D404 journal')
    target = window[-1]['target']
    logs = [r['log'] for r in window]
    modes = json.loads(wire(list(transports(source,target,logs))))
    ctx = dict(id=f'{chain}-k{width}',chain=chain,start=start,k=width,total=len(steps),source=source,
               source_id=graph_id(source),target=target,target_id=graph_id(target),labels=f,logs=logs,
               modes=modes,modes_sha256=digest(modes),
               legal_orders=[list(order) for order,_ in legal_orders(source,target,logs)],
               lineage=dict(kind='retained-selected-prefix' if start else 'retained-perfect-base',
                            base_line=base_line,base_map_sha256=digest(base['labels']),prefix=selected_prefix),
               historical=dict(blocker=None if end['success'] else j,kind=None if end['success'] else steps[j]['log']['kind'],
                               context=('sequential-positive' if end['success'] else 'historical-block'),
                               entered=[dict(step=i,line=by_event['step_end',i][0],positive=i<j)
                                        for i in range(start,min(start+width,j+1 if not end['success'] else j))]))
    require(bind_context(ctx), 'No legal retained window')
    ctx['candidate_bound'] = bound(ctx)
    return ctx


def freeze():
    old, raw = inputs()
    historical = json.loads((REC/'RESULTS.json').read_bytes())['chains']
    by_chain = defaultdict(list)
    for i, entry in enumerate(raw.splitlines(),1):
        row = json.loads(entry)
        if row.get('chain') is not None:
            by_chain[row['chain']].append((i,row))
    windows, extras = [], []
    for original in old['originals']:
        for ch in original['chains']:
            chain = ch['id']
            rows = by_chain[chain]
            end, = [r for _,r in rows if r['event']=='chain_end']
            require(all(end[key]==historical[chain]['summary'][key] for key in ('success','completed_steps','unvisited_steps')),
                    'D404 public disposition mismatch')
            L, j = len(ch['steps']), end['completed_steps']
            require(L>=2 and (j==L if end['success'] else j<L), 'Retained chain is missing its declared two-step window')
            c = context(ch,rows,2,min(j,L-2))
            c['corpus'] = original['corpus']
            windows.append(c)
            if not end['success'] and L>=3:
                s = min(j,L-3)
                # Selection depends on existing blocker type and target order only.
                n = len(ch['steps'][L-s-3]['target']['vertices'])
                extras.append((n,chain,c['historical']['kind'],s,ch,rows,original['corpus']))
    chosen, kinds = [], set()
    for item in sorted(extras):
        if item[2] not in kinds:
            chosen.append(item)
            kinds.add(item[2])
    chosen += [item for item in sorted(extras) if item not in chosen][:4-len(chosen)]
    for _,_,_,s,ch,rows,corpus in chosen:
        windows.append(context(ch,rows,3,s) | {'corpus':corpus})
    require(len(windows)<=24 and Counter(w['historical']['context'] for w in windows if w['k']==2)
            == {'sequential-positive':6,'historical-block':14}, 'Registered D404 coverage drift')
    return dict(contexts=windows, predecessors=PREDECESSORS, purpose='D405 discovery')


def public(roster, exact_digest):
    rows = []
    for r in roster['contexts']:
        public = {k:r[k] for k in ('id','chain','corpus','k','start','total','source_id','target_id','historical',
                                    'candidate_bound','legal_orders','modes_sha256')}
        public.update(order=len(r['target']['vertices']), modes=len(r['modes']), lineage_sha256=digest(r['lineage']))
        if r['corpus']!='CPS':
            public.update(source=r['source'],target=r['target'],labels=r['labels'],logs=r['logs'],lineage=r['lineage'])
        rows.append(public)
    return dict(contexts=rows, frozen_sha256=exact_digest, predecessors=PREDECESSORS,
                bound=dict(candidates=sum(r['candidate_bound'] for r in rows),
                           differences=sum(r['candidate_bound']*(r['order']-1) for r in rows),
                           checks=sum(check_bound(r) for r in roster['contexts'])))


def main():
    out = Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT/'runs') and not out.exists(), 'Freeze output must be fresh and local')
    clock, ctr = time.monotonic(), Controller()
    start = ctr.read()
    roster = freeze()
    payload = wire(roster)
    out.mkdir()
    (out/'FROZEN.json').write_bytes(payload)
    record = public(roster,hashlib.sha256(payload).hexdigest())
    require(record['bound']['checks']<=2000 and record['bound']['differences']<640_000_000,
            'Registration does not fit verified reserves')
    (out/'PUBLIC.json').write_bytes(wire(record))
    end = ctr.read()
    (out/'freeze-support.json').write_bytes(wire(dict(start=start,end=end,wall=time.monotonic()-clock)))
    print(record['bound'])


if __name__=='__main__':
    main()
