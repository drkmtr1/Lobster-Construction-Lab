"""Disposable mathematical and native D410 admission controls."""
from copy import deepcopy
from itertools import permutations, product
import json
from math import comb
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_signed import digest, graceful, require, wire
from d409_aux import model
from d409_controls import fixtures, lifted_seed
from d410_bank import Bank, rotations, structured
from d410_freeze import seed_orders
from d410_run import GIB, INDIVIDUAL, Lease, launch
from v5_native import Job
from d410_worker import run


class Count:
    def __init__(self):
        self.checks = 0

    def charge(self,**units):
        self.checks += units.get('checks',0)


def prepare(row):
    return row|dict(order=len(row['original']['vertices']),eligibility='ACTIVE',
                    matching_sha=digest(row['matching']),seed_attempts=seed_orders(row['model']))


def rejected(action):
    try:
        action()
    except ValueError:
        return
    raise ValueError('Adverse control was unexpectedly accepted')


def full_maps(bank):
    q = bank.q
    graph = bank.row['original']
    n = bank.n
    vertex_order = graph['vertices']
    results,smaps,seen = set(),set(),set()
    for perm in permutations(range(bank.r)):
        raw = {}
        for g,pair in enumerate(q['pairs']):
            for v in pair:
                phase = int(q['even'][g]!=v)
                rank = bank.ranks[g] if phase==bank.fixed else perm[bank.ranks[g]]
                raw[v] = 2*rank if phase==0 else 2*bank.r-1-2*rank
        order = sorted(vertex_order,key=raw.get)
        fmap = {v:i for i,v in enumerate(order)}
        difference = sorted(abs(fmap[u]-fmap[v]) for u,v in graph['edges'])
        if difference==list(range(1,n)):
            identity = tuple(fmap[v] for v in vertex_order)
            results.add(identity)
            live = {bank.ranks[g]:perm[bank.ranks[g]] for g in bank.free_names}
            acceptable = any(all(p[k]==v for k,v in live.items()) for _,p in rotations(bank.r))
            require(structured(bank.r,live)==acceptable,'Structured membership oracle disagreement')
            if acceptable:
                smaps.add(identity)
            else:
                seen.add(identity)
    return results,smaps,seen


def mathematical():
    bound = [prepare(row) for row in fixtures()]
    _,p6 = lifted_seed(bound[2])
    bank = Bank(bound[2],p6,0,Count(),{})
    x = bank.literal(tuple(range(bank.r)))
    require(sorted(x[-1])==list(range(1,6)),'D409 defective source failed original control')

    frames = 0
    for row in bound:
        r = len(row['model']['pairs'])
        require(len({p for _,p in rotations(r)})==1+comb(r+1,3),'Rotation inventory')
        for ranks in (tuple(range(r)),tuple(reversed(range(r)))):
            for direction in (0,1):
                bank = Bank(row,ranks,direction,Count(),{})
                streams = [bank.f_stream(False),bank.s_stream(),bank.f_stream(True)]
                obtained = []
                for stream in streams:
                    certs = [cert for kind,cert in stream if kind=='positive']
                    if row['model']['h']==0:
                        require(all(not cert['nonidentity'] for cert in certs),'h=0 rigidity')
                    obtained.append({tuple(c['labels'][v] for v in row['original']['vertices']) for c in certs})
                require(tuple(obtained)==full_maps(bank),'Tiny direct permutation comparison failed')
                frames += 1

    # D343 common-host template, checked at n0=720 by formula, no search.
    for m,h in ((1,3),(720,2)):
        r = m+h
        even = list(range(0,2*r,2))
        odd = [2*r-1-2*((i+h)%r) for i in range(r)]
        temp = odd[m:]
        compressed = [x-sum(t<x for t in temp) for x in even+odd[:m]]
        weight = [abs(compressed[i]-compressed[r+i]) for i in range(m)] + compressed[1:r]
        require(sorted(compressed)==list(range(2*m+h))
                and sorted(weight)==list(range(1,2*m+h)),'Independent cyclic template')

    words = 0
    for n in range(1,7):
        for word in product((0,1),repeat=n):
            minimum = word[0]+sum(a==b for a,b in zip(word,word[1:]))+1-word[-1]
            comp = 1-word[0]+sum(a==b for a,b in zip(word,word[1:]))+word[-1]
            require(min(minimum,comp)==sum(word[i-1]==word[i] for i in range(n)),'Phase word boundary')
            words += 1
    bad = deepcopy(bound[1])
    bad['matching'][0] = ('missing','q1')
    rejected(lambda:model(bad['original'],bad['matching']))
    rejected(lambda:Bank(bound[1],[0]*len(bound[1]['model']['pairs']),0,Count(),{}))
    rejected(lambda:Bank(bound[1],list(range(len(bound[1]['model']['pairs']))),2,Count(),{}))
    bad = deepcopy(bound[1])
    bad['original']['edges'][0][1] = 'absent'
    rejected(lambda:graceful(bad['original'],{},bound[1]['id']))
    return dict(fixed_bank_oracle_contexts=frames,phase_words=words,
                d343_fixed_formula_order=1442,cyclic_cases=2,p6=True,
                invalid_matching_phase_rank_edge=True)


def native(folder):
    rows = [prepare(row) for row in fixtures()[1:]]
    frozen = folder/'fixture.json'
    frozen.write_bytes(wire(dict(purpose='D410 disposable fixture',roles=rows)))
    runs = {}
    for grade in ('normal','cap','read-guard','force','pair'):
        out = folder/grade
        override = dict(read=1) if grade=='read-guard' else None
        result = launch(frozen,out,grade,fixture_guards=override)
        require(result['within_allocation'],'Native fixture exceeded its outer limits')
        if grade=='force':
            require(all(r['killed'] for r in result['roles'].values()),'Hard drain control')
        else:
            actual = [json.loads(p.read_bytes()) for p in out.glob('*/RECEIPT.json')]
            require(len(actual)==len(rows)*(2 if grade=='pair' else 1),
                    'Native fixture did not seal all lanes')
            if grade=='cap':
                require(all(r['reason']=='precharge-states' and r['counts']['states']==0
                            for r in actual),'Counter did not precharge')
            elif grade=='read-guard':
                require(all(r['status']=='INCOMPLETE' for r in actual)
                        and result['reason']=='shared-I/O-guard','Read stop failed to drain')
            elif grade=='pair':
                require(all(r['lane']=='S' or r['inherited'] for r in actual),
                        'Matched native comparison never bound its predecessor')
            else:
                require(all(r['status'] in ('FIRST_NONIDENTITY','COMPLETE') for r in actual),
                        'Normal nested cwd run did not complete')
        runs[grade] = result
        rejected(lambda:launch(frozen,out,'cap'))
    pair = folder/'pair'
    fresh_f = folder/'adverse'/'00-F'
    fake_s = fresh_f.with_name('00-S')
    fake_s.mkdir(parents=True)
    fresh_f.mkdir()
    for name in ('RECEIPT.json','JOURNAL.jsonl'):
        (fake_s/name).write_bytes((pair/'00-S'/name).read_bytes())
    old = (fake_s/'RECEIPT.json').read_bytes()
    receipt = json.loads(old)
    receipt['status'] = ('COMPLETE' if receipt['status']=='FIRST_NONIDENTITY' else 'FIRST_NONIDENTITY')
    (fake_s/'RECEIPT.json').write_bytes(wire(receipt))
    rejected(lambda:run(rows[0],'F',fresh_f,runs['pair']['freeze'],'pair',runs['pair']['freeze']))
    import hashlib
    rejected(lambda:run(rows[0],'F',fresh_f,runs['pair']['freeze'],'pair',
                        hashlib.sha256(wire(receipt)).hexdigest()))
    # Exercise the unchanged Lease and nested Jobs with an allocation denied
    # by the child's hard commit limit before any evidence-writing operation.
    limit = INDIVIDUAL|dict(memory=64*2**20,user_cpu_ms=30_000)
    code = ("import sys; assert sys.stdin.buffer.readline()==b'contained\\n'; "
            "a=bytearray(4*1024**3)")
    with Job(memory=GIB,processes=1,user_cpu_ms=40_000) as outer:
        lease = Lease(outer,folder/'memory',[sys.executable,'-I','-B','-c',code],limit)
        runs['memory'] = lease.seal(0)
    require(runs['memory']['exit_code']==1 and 'MemoryError' in
            (folder/'memory/stderr.txt').read_text(),'Native hard commit did not reject allocation')
    return runs


def main():
    folder = Path(sys.argv[1]).resolve()
    folder.mkdir(exist_ok=False)
    start, cpu = time.monotonic(),time.process_time()
    evidence = dict(mathematical=mathematical(),native=native(folder))
    evidence['controller_wall'] = time.monotonic()-start
    evidence['controller_cpu'] = time.process_time()-cpu
    (folder/'CONTROLS.json').write_bytes(wire(evidence))


if __name__=='__main__':
    main()
