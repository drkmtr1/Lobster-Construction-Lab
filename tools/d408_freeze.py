"""Prepare the exact D408 retained physical roster and replay exclusions."""
from collections import Counter
import hashlib
import json
from math import comb, factorial, perm
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_run import Controller
from d403_signed import ROOT, digest, require, wire
from d405_batch import transports
from d406_slots import labels
from d407_sources import in_sweeps
from d406_slots import sweep
from d408_select import compile_mode

SCI = ROOT / 'runs/d407-rigidity-9d30'
DOC = ROOT / 'evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY'
EXPECTED = '302268d80d493d4e292203d33b8df18df9b815bf3eeef220fbb6f12aa46d4f9e'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def prepare():
    prior = read(DOC / 'CUSTODY_I.json')

    def verified(path):
        raw = path.read_bytes()
        q = prior['local_files'][path.relative_to(ROOT).as_posix()]
        require(q == {'bytes':len(raw),'sha256':sha(raw)}, 'D407 retained identity changed')
        return raw

    raw = verified(SCI / 'FROZEN.json')
    require(len(raw) == 102004 and sha(raw) == EXPECTED, 'Wrong issued D407 freeze')
    recorded = read(DOC / 'FROZEN_PUBLIC.json')
    require(verified(SCI / 'PUBLIC.json') == (DOC / 'FROZEN_PUBLIC.json').read_bytes(),
            'D407 public projection changed')
    require(recorded['frozen_sha256'] == EXPECTED, 'Public predecessor does not bind local freeze')
    banks = read(DOC / 'BANK_FREEZE_INDEX.json')
    prior_results = read(DOC / 'RESULTS.json')
    sc = {(r['id'],r['lane']):r for r in prior_results['roles']}
    roster = json.loads(raw)['roles'][:11]
    pub = []
    bound = Counter()
    for i, role in enumerate(roster):
        require(role['id'] == f'L{i:02d}' and role['corpus'] in ('D401','CPS'), 'Wrong retained physical scope')
        require(json.loads(wire(list(transports(role['source'],role['target'],role['ops'])))) == role['modes'],
                'Actual physical mode drift')
        require(all(s['historical'] == 'historical-block' and s['classification'] == 'scoped nonfinding'
                    and s['prior']['joint']['status'] == 'complete' and not s['prior']['joint']['unvisited']
                    for s in role['associations']), 'D406 scope is not completed and matched')
        k = role['k']
        n = len(role['target']['vertices'])
        m = len(role['model']['pairs'])
        require(n <= 40 and k in (2,3) and (k != 3 or n <= 23), 'Wrong original order or arity')
        cells = comb(n,k) * factorial(k)
        physical = [compile_mode(role, mode) for mode in role['modes']]
        nominal = sum(cells * perm(m,len(p['marks'])) for p in physical)
        indexed = {}
        fixed = [sweep(role['model'], path) for path in role['paths']]
        exclusions = []
        for lane in 'AB':
            key = f'{i:02d}-{lane}'
            folder = SCI / 'I' / key
            bank_raw = verified(folder / 'BANK.json')
            bank = json.loads(bank_raw)
            receipt = json.loads(verified(folder / 'RECEIPT.json'))
            tape_raw = verified(folder / 'reconstruction.jsonl')
            results = sc[(role['id'],lane)]
            require(sha(bank_raw) == banks['banks'][key] == results['bank_sha256']
                    and sha(tape_raw) == receipt['tape_sha256'] == results['tape_sha256']
                    and receipt['witness'] is None and receipt['unvisited'] == results['unvisited'] == 0
                    and bank['source_id'] == role['source_id'] and bank['id'] == receipt['id'] == role['id'],
                    'D407 no-good candidate lineage or dispositon drift')
            streams = Counter()
            for line in tape_raw.splitlines():
                row = json.loads(line)
                if row['kind'] == 'block':
                    stream = (row['source'],row['mode'])
                    code = bytes.fromhex(row['codes'])
                    require(row['start'] == streams[stream] and set(code) <= {0,1}, 'D407 overlap tape gap or positive')
                    streams[stream] += len(code)
            require(streams == {(j,v):cells for j in range(len(bank['maps'])) for v in range(len(physical))}
                    and sum(streams.values()) == receipt['entered'] == results['entered'], 'D407 overlap coverage mismatch')
            indexed[lane] = dict(bank_sha256=sha(bank_raw),tape_sha256=sha(tape_raw),
                                 maps=len(bank['maps']),assignments=receipt['entered'])
            if lane == 'A':
                for result in bank['maps']:
                    ranks = result['quotient_ranks']
                    require(labels(role['model'],dict(enumerate(ranks))) == result['labels']
                            and not in_sweeps(ranks,fixed), 'D407 strong source exclusion changed')
                    exclusions.append(ranks)
        role.update(sweeps_complete=True, historical_G=exclusions, nominal_frames=nominal,
                    geometry_cells=cells*len(physical),history=indexed)
        public = {k:role[k] for k in ('id','corpus','source_id','target_id','signature','associations',
                                     'k','sweeps_complete','nominal_frames','geometry_cells','history')}
        public.update(mode_marks=[len(p['marks']) for p in physical], order=n, source_order=2*m,
                      role_sha256=digest(role), path_count=len(role['paths']))
        if role['corpus'] == 'D401':
            public.update({k:role[k] for k in ('source','target','model','modes','ops','paths')})
        pub.append(public)
        bound.update(frames=nominal, geometries=role['geometry_cells'], modes=len(physical),
                     exclusions=len(exclusions))
    require(bound == dict(frames=3_292_846_560,geometries=77_622,modes=17,exclusions=160),
            'Independent frozen cardinalities do not reconcile')
    base = dict(previous=EXPECTED, bounds=dict(bound), phase='canonical root even endpoint',
                roles=roster, purpose='D408 retained named physical roles')
    return base, pub


def main():
    out = Path(sys.argv[1]).resolve()
    require(out.is_relative_to(ROOT / 'runs') and not out.exists(), 'Fresh local freeze path required')
    ctl = Controller()
    start = ctl.read()
    tick = time.monotonic()
    roster, public = prepare()
    data = wire(roster)
    out.mkdir()
    (out / 'FROZEN.json').write_bytes(data)
    (out / 'PUBLIC.json').write_bytes(wire(roster | dict(roles=public,frozen_sha256=sha(data))))
    (out / 'FREEZE_SUPPORT.json').write_bytes(wire(dict(start=start,end=ctl.read(),wall=time.monotonic()-tick)))
    print(json.dumps(dict(bytes=len(data),sha256=sha(data),bounds=roster['bounds'])))


if __name__ == '__main__':
    main()
