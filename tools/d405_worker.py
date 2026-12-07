"""Bounded, journaled D405 context workers under a single native Job."""
from collections import Counter
import hashlib
from itertools import permutations
from math import factorial
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import graceful, require, wire
from d405_batch import (COLLISION, PAYMENTS, POSITIVE, bind_context, bound, check_bound, compile_mode,
                        factors, gap_menu, matching_modes, named_map, old_palette, shifted)

BLOCK = 256


class Incomplete(Exception):
    """A valid resource or orderly interruption boundary."""


class Lane:
    def __init__(self, ctx, out, cap=None):
        self.ctx, self.out = ctx, out
        self.n = len(ctx['target']['vertices'])
        self.k = len(ctx['logs'])
        self.limit = bound(ctx)
        self.check_limit = check_bound(ctx)
        self.candidate_cap = self.limit if cap is None else min(cap,self.limit)
        self.totals = Counter()
        self.counts = Counter()
        self.adverse, self.samples, self.saved = {}, {}, []
        self.start_cpu, self.start_wall = time.process_time(),time.monotonic()
        self.cursor = None

    def guard(self):
        if (self.out/'pause').exists() or (self.out.parent/'pause').exists():
            raise Incomplete('Orderly pause')
        if time.process_time()-self.start_cpu >= 580 or time.monotonic()-self.start_wall >= 870:
            raise Incomplete('Context guard')

    def charge(self, **charges):
        self.guard()
        if (self.totals['candidates']+charges.get('candidates',0)>self.candidate_cap or
                self.totals['checks']+charges.get('checks',0)>self.check_limit or
                self.totals['differences']+charges.get('differences',0)>
                (self.limit+self.check_limit+len(self.ctx['modes']))*(self.n-1)):
            raise Incomplete('Context precharge cap')
        self.totals.update(charges)

    def event(self, stream, **row):
        stream.write(wire(row))

    def gap(self, mode_no, mode, cuts, holes, old, new, tape):
        ranks = shifted(self.n-self.k, holes)
        weights, collision = old_palette(ranks, old)
        self.totals['actual_candidate_differences'] += len(old)
        if collision:
            self.adverse.setdefault((mode_no,COLLISION),dict(mode=mode_no,cuts=cuts,holes=holes,old=weights))
            row = bytes([COLLISION])*factorial(self.k)
            tape.extend(row)
            self.counts[COLLISION] += len(row)
            return
        old_set = set(weights)
        missing = set(range(1,self.n))-old_set
        inversion = any(a>b for a,b in zip(weights,weights[1:]))
        for assigned in permutations(holes):
            expanded = ranks+list(assigned)
            payments = tuple(abs(expanded[u]-expanded[v]) for u,v in new)
            self.totals['actual_candidate_differences'] += len(new)
            good = len(set(payments))==len(payments) and set(payments)==missing
            kind = POSITIVE if good else PAYMENTS
            row = dict(ordinal=self.counts.total(),mode=mode_no,cuts=cuts,holes=holes,assigned=assigned,
                       old=weights,new=payments,missing=sorted(missing),inversion=inversion)
            if good:
                self.samples.setdefault((mode_no,inversion,len(set(cuts))<self.k),row)
            else:
                self.adverse.setdefault((mode_no,PAYMENTS),row)
            self.counts[kind] += 1
            tape.append(kind)

    def traverse(self, journal, output):
        # Payments consume at most n-1 difference evaluations per candidate, with no double charging.
        slots = factorial(self.k)
        for mode_no, mode in enumerate(self.ctx['modes']):
            self.charge(differences=len(mode['old']))
            old,new = compile_mode(self.ctx, mode)
            block = bytearray()
            def seal():
                if block:
                    output.write(block)
                    self.event(journal,event='checkpoint',cursor=self.cursor,dispositions=self.counts.total(),
                               charges=dict(self.totals))
                    block.clear()
            try:
                for cuts, holes in gap_menu(self.n,self.k):
                    self.cursor = dict(mode=mode_no,cuts=cuts,holes=holes,next_ordinal=self.counts.total())
                    self.charge(candidates=slots,differences=slots*(self.n-1))
                    self.gap(mode_no,mode,cuts,holes,old,new,block)
                    if len(block)>=BLOCK-slots:
                        seal()
            finally:
                seal()
        require(self.counts.total()==self.limit,'Declared ordinals not exhausted')

    def run(self):
        ctx = self.ctx
        journal_path = self.out/'journal.jsonl'
        tape_path = self.out/'outcomes.bin'
        failure = None
        with journal_path.open('xb',buffering=0) as journal,tape_path.open('xb',buffering=0) as output:
            self.event(journal,event='lane',context=ctx['id'],bound=self.limit,block=BLOCK)
            try:
                self.charge(checks=1,differences=len(ctx['source']['edges']))
                orders = bind_context(ctx)
                self.traverse(journal,output)
                # Distinct old-edge reorder and gap classes, then distinct literal modes, with ordinal ties.
                samples = sorted(self.samples.values(),key=lambda r:(not r['inversion'],r['ordinal']))
                preferred = list({r['mode']:r for r in reversed(samples)}.values())
                preferred.sort(key=lambda r:(not r['inversion'],r['ordinal']))
                final_maps = set()
                for row in preferred+[r for r in samples if r not in preferred]:
                    if len(self.saved)==4:
                        break
                    mode = ctx['modes'][row['mode']]
                    f = named_map(ctx,mode,shifted(self.n-self.k,row['holes']),row['assigned'])
                    key = tuple(sorted(f.items()))
                    if key in final_maps:
                        continue
                    final_maps.add(key)
                    self.charge(checks=1,differences=self.n-1)
                    final = graceful(ctx['target'],f,ctx['target_id'])
                    witness = row | dict(labels=f,weights=final)
                    # Keep a valid checked positive even if the subsequent factoring exhausts its allowance.
                    self.event(journal,event='checked',receipt=witness)
                    witness['factors'] = {str(i):factors(ctx,other,f,orders,self.charge)
                                          for i,other in matching_modes(ctx,f)}
                    self.saved.append(witness)
                    self.event(journal,event='factored',receipt=witness)
            except Incomplete as exc:
                failure = str(exc)
        tape = tape_path.read_bytes()
        row = dict(context=ctx['id'],status='INCOMPLETE' if failure else 'complete',failure=failure,
                   bound=self.limit,evaluated_prefix=len(tape),tape_sha256=hashlib.sha256(tape).hexdigest(),
                   counts=dict(Counter(tape)),charged=dict(self.totals),cursor=self.cursor,
                   adverse=list(self.adverse.values()),selected=self.saved,
                   elapsed=time.monotonic()-self.start_wall,cpu=time.process_time()-self.start_cpu)
        (self.out/'receipt.json').write_bytes(wire(row))


def dispatch(roster,out,identity,mode,concurrency):
    require(sys.stdin.buffer.readline()==b'contained\n','Missing native containment handshake')
    raw = roster.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==identity,'Frozen roster identity drift')
    r = json.loads(raw)
    contexts = r['contexts']
    require(0<len(contexts)<=24 and 1<=concurrency<=len(contexts),'Unregistered context or worker count')
    if mode=='science':
        require(r['purpose']=='D405 discovery' and all(c['lineage']['kind']!='fixture' for c in contexts),
                'A fixture cannot enter research')
    else:
        require(r['purpose']=='D405 disposable controls','Scientific roster cannot enter qualification')
    require(sum(bound(c) for c in contexts)<=10_000_000 and sum(check_bound(c) for c in contexts)<=2000,
            'Allocation would exceed assigned menus')
    require(sum((bound(c)+check_bound(c)+len(c['modes']))*(len(c['target']['vertices'])-1) for c in contexts)<=650_000_000,
            'Allocation would exceed assigned difference menus')
    # Each child has an exclusive lane directory and a disjoint numerical budget.
    active = {}
    pending = list(enumerate(contexts))
    done = []
    limits_hit = []
    while pending or active:
        while pending and len(active)<concurrency and not (out/'pause').exists():
            i,c = pending.pop(0)
            dest = out/f'{i:02d}'
            dest.mkdir()
            p = subprocess.Popen([sys.executable,'-I','-B',str(Path(__file__).resolve()),'lane',
                                  str(roster),str(dest),identity,str(i),mode],cwd=dest)
            active[i] = (p,time.monotonic())
        if mode=='parallel-fixture' and len(list(out.glob('*/started')))==len(contexts):
            (out/'barrier').touch()
        for i,(p,started) in list(active.items()):
            if p.poll() is None and time.monotonic()-started>=895:
                p.kill()
                p.wait(timeout=2)
                limits_hit.append(i)
            if p.poll() is not None:
                done.append([i,p.returncode])
                del active[i]
        if (out/'pause').exists() and not active:
            break
        if active:
            time.sleep(.015)
    (out/'dispatch.json').write_bytes(wire(dict(done=sorted(done),unlaunched=[i for i,_ in pending],
                                              context_wall_stops=limits_hit,concurrency=concurrency)))
    require(all(code==0 or i in limits_hit for i,code in done),'A contained context child failed')


def main():
    kind,path,destination,identity,*args = sys.argv[1:]
    roster,out = Path(path),Path(destination)
    require(roster.is_absolute() and out.is_absolute(),'Output and input must bind absolute nested-cwd paths')
    if kind=='dispatch':
        dispatch(roster,out,identity,args[0],int(args[1]))
    else:
        require(kind=='lane','Invalid invocation role')
        raw = roster.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==identity,'Context source drift')
        c = json.loads(raw)['contexts'][int(args[0])]
        if args[1]=='forced-fixture':
            Lane(c,out,cap=2).run()
            (out/'started').write_bytes(b'Contained child after sealing numerical prefix\n')
            time.sleep(30)
        elif args[1]=='parallel-fixture':
            (out/'started').write_bytes(b'Contained child heartbeat\n')
            start = time.monotonic()
            while not (out.parent/'barrier').is_file():
                require(time.monotonic()-start<20,'Fixture barrier did not open')
                time.sleep(.015)
        Lane(c,out,cap=2 if args[1]=='cap-fixture' else None).run()


if __name__=='__main__':
    main()
