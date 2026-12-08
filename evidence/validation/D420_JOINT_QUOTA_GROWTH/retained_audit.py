import base64,gzip,hashlib,itertools,json,math,sys,time
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import quote

sys.path[0:0]=[str(Path.cwd()/'tools'),str(Path.cwd())]
from d420_row_verifier import classify, materialize
from lcl.verify import verify_certificate, verify_graph, _digest

CATEGORY=('NONE','F-only','R-not-P','P')
def same(a,b):
    return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))

def sha(path):
    return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()

def bind_graph(source,additions):
    return dict(source, vertices=source['vertices']+[n for _,n in additions],
                edges=source['edges']+[[h,n] for h,n in additions])

def unrank_gaps(rank,n,k):
    cuts=[]
    floor=0
    for i in range(k):
        for p in range(floor,n+1):
            count=math.comb(n-p+k-i-1,k-i-1)
            if rank<count:
                cuts.append(p)
                floor=p
                break
            rank-=count
        else: raise AssertionError('gap ordinal outside declared envelope')
    return cuts

def scale_name(name,t,i):
    return name if i==0 else f'{name}:d420-scale:{t}:{i}'

def checked_graph(graph,labels,expected=None):
    actual=verify_certificate(graph,labels,expected)
    if expected is not None:
        assert actual['graph_digest']==expected
    return actual

def check_certificate(w, frozen, actual_unit, receipt, target, host_order_by_ordinal, summaries, limits):
    source,labels=frozen['graph'],frozen['labels']
    q=len(labels)
    cuts=w['gap_tuple']
    hosts=w['host_order']
    additions=target['additions']
    host_order=host_order_by_ordinal
    qi,hi=divmod(w['ordinal'],len(host_order))
    assert cuts==unrank_gaps(qi,q,len(additions))
    assert same(hosts,host_order[hi])
    by_host=defaultdict(list)
    for h,v in additions: by_host[h].append(v)
    names=[by_host[h].pop(0) for h in hosts]
    assert names==w['slot_names'] and not any(by_host.values())
    independently=classify(source,labels,cuts,hosts,target_graph=actual_unit,added_names=names)
    assert w['category']==independently['category']
    compare={'aggregate':'aggregate','required_thresholds':'required_thresholds','span_indices':'span_indices',
             'thresholds':'thresholds','literal_block_order':'block_order','independent_failures':'independent_failures',
             'ray_failures':'ray_failures','strict_old_inversions':'old_weight_inversions'}
    for left,right in compare.items():
        assert same(w[left],independently[right]),(frozen['key'],target['id'],w['ordinal'],left)
    earliest_order=independently['labels']
    scale_values=([1] if w['category']=='F-only' else sorted({1,2,q}))
    assert [m['t'] for m in w['materializations']]==scale_values
    for rec in w['materializations']:
        t=rec['t']
        if t==1:
            actual=actual_unit
            constructed=earliest_order
        else:
            exp_log=[(h,scale_name(v,t,s)) for h,v in zip(hosts,names) for s in range(t)]
            assert same(exp_log,rec['additions'])
            actual=bind_graph(source,exp_log)
            _, divided=materialize(source,labels,cuts,hosts,t,added_names=names)
            assert len(actual['vertices'])==q+t*len(names)<=80
            relabel={name+f':scale:{s}':scale_name(name,t,s) for name in names for s in range(1,t)}
            constructed={relabel.get(n,n):i for n,i in divided.items()}
        assert constructed==rec['labels']
        checked=checked_graph(actual,constructed,rec['digest'])
        assert checked['valid'] and checked['edge_differences']==rec['edge_differences']
        if t==1:
            assert rec['digest']==target['digest']
        summaries['materializations']+=1
        limits['checks']+=1
    full=(1<<len(names))-1
    good=set()
    assert set(x['mask'] for x in w['proper_subsets'])==set(range(1,full))
    for rec in w['proper_subsets']:
        mask=rec['mask']
        keep=[(h,v) for i,(h,v) in enumerate(zip(hosts,names)) if mask&(1<<i)]
        assert rec['names']==[v for _,v in keep]
        G=bind_graph(source,keep)
        f={v:i for i,v in enumerate(sorted(G['vertices'],key=earliest_order.__getitem__))}
        checked=checked_graph(G,f,rec['digest'])
        assert checked['valid']==rec['valid'] and checked['edge_differences']==rec['edge_differences']
        assert checked['errors']==rec['errors']
        if checked['valid']:
            good.add(mask)
        summaries['proper_subsets']+=1
        limits['checks']+=1
    factor=any(all(sum(1<<i for i in perm[:j]) in good for j in range(1,len(names)))
               for perm in itertools.permutations(range(len(names))))
    expected=('factorable' if factor else 'proper-intermediate-no-full-factorization' if good
              else 'simultaneous-only-pair' if len(names)==2 else 'no-graceful-proper-intermediate')
    assert expected==w['factorization']
    summaries['fact:'+w['category']+':'+expected]+=1
    if w['category']=='R-not-P':
        assert len(set(cuts))>1,'one-gap R-not-P contradicts exact theorem'
        if len(names)==2:
            assert all(f['owner'][0]=='old' for f in independently['independent_failures'])
    if w['category']=='P':
        assert frozen['selection']!='first_L3_local_empty','P contradicts L3 missing-host provenance'
        assert frozen['selection_record'].get('kind')=='odd_opposite_facing'
        assert len({h for h in hosts})<len(hosts),'P contradicted by the frozen obstruction pair'
    summaries['witness:'+w['category']]+=1

def decode_tape(receipt):
    tape=receipt['tape']
    assert tape['format']=='base64-le-2bit'
    payload=base64.b64decode(tape['data'],validate=True)
    n=tape['ordinals']
    assert len(payload)==(n+3)//4
    if n%4:
        assert payload[-1]>>(2*(n%4))==0
    hist=Counter()
    first=defaultdict(list)
    next_need=set(CATEGORY[1:])
    for i in range(n):
        c=CATEGORY[(payload[i>>2]>>(2*(i&3)))&3]
        hist[c]+=1
        if c in next_need:
            first[c].append(i)
            if len(first[c])==4:
                next_need.remove(c)
    assert {c:hist[c] for c in CATEGORY}==receipt['counts']
    return hist,first

def audit_map(frozen, receipts, result, summaries, limits):
    names=frozen['hosts']
    q=len(frozen['labels'])
    source=frozen['graph']
    assert checked_graph(source,frozen['labels'],frozen['graph_digest'])['valid']
    limits['checks']+=1
    targets={r['id']:r for r in frozen['targets']}
    ordered=list(targets)
    seen=[]
    for receipt in receipts:
        target=targets[receipt['target_id']]
        assert receipt['target_digest']==target['digest']
        additions=target['additions']
        actual=bind_graph(source,additions)
        assert verify_graph(actual)['graph_digest']==target['digest']
        host_order=sorted(set(itertools.permutations(h for h,_ in additions)))
        assert same(host_order,receipt['host_order_menu'])
        assert len(additions) in (2,3)
        gaps=math.comb(q+len(additions),len(additions))
        assert receipt['expected_gaps']==gaps and receipt['expected_assignments']==gaps*len(host_order)
        if receipt['status']=='COMPLETE':
            assert not receipt['reason']
            assert receipt['entered_gaps']==gaps
            assert receipt['entered_assignments']==receipt['tape']['ordinals']==gaps*len(host_order)
        else:
            assert receipt['status']=='INCOMPLETE' and receipt['reason']
            assert receipt['tape']['ordinals']<=receipt['entered_assignments']<=gaps*len(host_order)
            assert (receipt['tape']['ordinals']+len(host_order)-1)//len(host_order)<=receipt['entered_gaps']<=gaps
        counts,first=decode_tape(receipt)
        summaries.update(counts)
        summaries[receipt['status']+' target']+=1
        for category in CATEGORY[1:]:
            witnesses=receipt['witnesses'][category]
            assert [w['ordinal'] for w in witnesses]==first[category]
            for w in witnesses:
                assert w['category']==category
                check_certificate(w,frozen,actual,receipt,target,host_order,summaries,limits)
        seen.append(target['id'])
    assert seen==ordered[:len(seen)]
    summaries[result['status']+' role']+=1


def audit_run(doc, run, release):
    current=time.process_time()
    wall=time.perf_counter()
    doc=Path(doc)
    run=Path(run)
    release=Path(release)
    freeze_raw=(doc/'FROZEN.json').read_bytes()
    freeze_hash=hashlib.sha256(freeze_raw).hexdigest()
    scope=json.loads(freeze_raw)
    identity=json.loads(release.read_bytes())
    n=json.loads((run/'NATIVE.json').read_bytes())
    assert n['within_allocation'] and n['native_job']['active_processes']==0
    assert n['freeze']==identity['freeze']==freeze_hash
    assert n['mode']=='science' and n['alloc']==identity['allocation']
    assert identity['live_acceptance']=='cc78bbfedc29ebf145f075632b9e89a3d72f01e8'
    processed={}
    summaries=Counter()
    charge=Counter()
    runtime=Path(sys.executable).resolve().parent
    source_bindings=0
    for fname,want in identity['sources'].items():
        if fname.startswith('runtime/'):
            path=runtime/fname.removeprefix('runtime/')
            assert sha(path)==want,(fname,'runtime source drift')
        else:
            path=Path(fname)
            if sha(path)!=want:
                import subprocess
                old=subprocess.check_output(['git','show',f"{identity['local_main']}:{fname}"])
                assert hashlib.sha256(old).hexdigest()==want,(fname,'committed scientific source drift')
        source_bindings+=1

    bykey={r['key']:r for r in scope['roles']}
    assert len(bykey)==430 and set(n['bound_rows'])==set(bykey)
    actual_key_set=set(n['completed'])|set(n['lost'])|set(n['unentered'])
    assert actual_key_set==set(bykey)
    assert sum(len(n[k]) for k in ('completed','lost','unentered'))==len(bykey)
    assert set(n['native'])==set(n['completed'])|set(n['lost'])
    assert set(n['receipts'])==set(n['completed'])
    counters={k:0 for k in ('gaps','assignments','checks','operations')}
    assert (run/'ROWS').is_dir()
    for key,frozen in bykey.items():
        slug=quote(key,safe='')
        row_path=run/'ROWS'/f'{slug}.json'
        row_digest=sha(row_path)
        assert row_digest==n['bound_rows'][key]
        packet=json.loads(row_path.read_bytes())
        assert packet['row']==frozen and packet['freeze']==freeze_hash
        assert packet['purpose']==scope['purpose']
        for metric in counters:
            counters[metric]+=packet['limits'][metric]
        if key in n['unentered']:
            assert not (run/slug).exists()
            summaries['unentered role']+=1
            continue
        job=run/slug
        sealed_native=json.loads((job/'NATIVE.json').read_bytes())
        assert dict(sealed_native,within_D420=True)==n['native'][key]
        if key in n['lost']:
            summaries['lost role']+=1
            charge.update(packet['limits'])
            continue
        receipt_path=job/'RECEIPT.json'
        assert sha(receipt_path)==n['receipts'][key]
        receipt=json.loads(receipt_path.read_bytes())
        assert receipt==n['completed'][key]
        assert receipt['key']==key and receipt['bound_row']==row_digest
        counts=receipt['counts']
        assert all(0<=val<=packet['limits'][metric] for metric,val in counts.items())
        charge.update(counts)
        tape=job/'TARGETS.jsonl.gz'
        assert sha(tape)==receipt['raw_sha256']
        raw=gzip.decompress(tape.read_bytes())
        assert len(raw)==receipt['uncompressed_bytes']
        records=[json.loads(x) for x in raw.splitlines()]
        assert len(records)==receipt['targets'] and len(frozen['targets'])==receipt['expected_targets']
        assert sum(r['status']=='COMPLETE' for r in records)==receipt['completed_targets']
        assert sum(r['entered_gaps'] for r in records)<=counts.get('gaps',0)
        assert sum(r['entered_assignments'] for r in records)<=counts.get('assignments',0)
        reported=Counter()
        for r in records:
            reported.update(r['counts'])
        assert receipt['classes']=={code:reported[code] for code in CATEGORY}
        check_counts=Counter()
        audit_map(frozen,records,receipt,summaries,check_counts)
        if receipt['status']=='COMPLETE':
            assert len(records)==len(frozen['targets']) and not receipt['stop_reason']
            assert sum(r['entered_gaps'] for r in records)==counts['gaps']
            assert sum(r['entered_assignments'] for r in records)==counts['assignments']
            assert check_counts['checks']==counts['checks']
        else:
            assert check_counts['checks']<=counts.get('checks',0)
        processed[key]={'tape':receipt['raw_sha256'],'counts':counts,'status':receipt['status']}
    assert counters==n['reservations'] and charge==n['counters']
    return {'status':'PASS','retained_only':True,'bound_source_identities':source_bindings,
            'native_sha256':sha(run/'NATIVE.json'),'release_sha256':sha(release),'freeze_sha256':freeze_hash,
            'counts':dict(summaries),'science_charges':dict(charge),'audit_cpu_s':time.process_time()-current,
            'audit_wall_s':time.perf_counter()-wall}

if __name__=='__main__':
    print(json.dumps(audit_run(*sys.argv[1:]),sort_keys=True))
