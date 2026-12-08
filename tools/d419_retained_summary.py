"""Summarize sealed D419 receipts without reentering any scientific candidate menu."""
from collections import Counter, defaultdict
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys
from urllib.parse import quote


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lane_option(row,lane):
    tags=set(row["origin"])
    if lane=="L1":
        return "one_two" in tags
    if lane=="L2":
        return "clean_cycle" in tags
    return bool(tags&{"clean_cycle","nonclean"})


def simple_obstruction(hosts,ranks,menus):
    """One fixed pair explaining every choice in its two retained local lists."""
    for i,j in combinations(sorted(range(len(ranks)),key=ranks.__getitem__),2):
        low,high=ranks[i],ranks[j]
        left,right=menus[i],menus[j]
        if all(max(p)<=low for p in left) and all(max(p)<=high and max(p)>low for p in right):
            kind="both_below_boundary"
        elif all(min(p)>low and min(p)<=high for p in left) and all(min(p)>high for p in right):
            kind="both_above_boundary"
        elif all(max(p)<=low for p in left) and all(min(p)>high for p in right):
            kind="opposite_away"
        elif all(len(p)%2 and all(low<gap<=high for gap in p) for p in left+right):
            kind="odd_opposite_facing"
        else:
            continue
        return dict(kind=kind,hosts=[hosts[i],hosts[j]],ranks=[low,high],local_words=[left,right])
    return None


def compact_labels(labels,core_names):
    retained=sorted(core_names,key=labels.__getitem__)
    return tuple(sorted((v,i) for i,v in enumerate(retained)))


def summarize(root,freeze):
    n=json.loads((root/"NATIVE.json").read_bytes())
    grant=root.parent/"RELEASE_R1.json"
    assert n["within_allocation"] and not n["lost"] and sha(freeze)==n["freeze"]
    scopes={r["key"]:r for r in json.loads(freeze.read_bytes())["roles"]}
    assert set(n["source"])==set(scopes)
    output={}
    local_counts=Counter()
    lane_counts=Counter()
    selected_omissions=Counter()
    masks=Counter()
    examples={}
    longest=0
    obstruction_counts=Counter()
    cohort=defaultdict(Counter)
    projected=defaultdict(dict)
    pending=[]
    contrast=Counter()
    matching_example={}
    source_menustatus=Counter()
    records=[]
    for key,row in sorted(scopes.items()):
        safe=quote(key,safe="")
        source_path=root/(safe+"-source")/"BANK.json"
        source=json.loads(source_path.read_bytes())
        assert n["source"][key]["bank"]==sha(source_path)
        source_menustatus[source["source_status"]]+=1
        growth=n["growth"].get(key)
        local_roles=Counter()
        role_obs=Counter()
        if growth:
            assert growth["bank"]==sha(source_path)
            path=root/(safe+"-growth")/"GROWTH.jsonl.gz"
            assert growth["raw"]==sha(path)
            events=defaultdict(dict)
            with gzip.open(path,"rt",encoding="utf-8") as f:
                for line in f:
                    item=json.loads(line)
                    event=item["event"]
                    tag=event.get("lane","local")
                    assert tag not in events[item["map_index"]]
                    events[item["map_index"]][tag]=event
            for i,item in sorted(events.items()):
                local=item["local"]
                masks_here=""
                full=[]
                for lane in ("L1","L2","L3"):
                    receipt=item[lane]
                    menus=[[q["gaps"] for q in opts if lane_option(q,lane)] for opts in local["options"]]
                    state=receipt["status"]
                    lane_counts[lane+" "+state]+=1
                    selected_omissions[lane]+=sum(receipt["unselected_counts"])
                    assert "certificate" not in receipt and receipt["inherited"] is None
                    assert (state=="LOCAL_EMPTY")==any(not menu for menu in menus)
                    local_roles[lane]+=bool(all(menus))
                    masks_here+="T" if all(menus) else "F"
                    if all(menus):
                        proof=simple_obstruction(local["hosts"],local["host_ranks"],menus)
                        kind=proof["kind"] if proof else "unclassified"
                        role_obs[lane+" "+kind]+=1
                        obstruction_counts[lane+" "+kind]+=1
                        full.append((lane,proof))
                masks[masks_here]+=1
                exact_labels=source["maps"][i]
                base_key=key.split("-at-")[0] if "-at-" in key else key.removesuffix("-ones")
                if row["retained"]:
                    pending.append((key,i,base_key+"-zero",
                                    compact_labels(exact_labels["labels"],row["core"]["vertices"]),masks_here))
                else:
                    projected[key][tuple(sorted(exact_labels["labels"].items()))]=(i,masks_here)
                ex=dict(role=key,map_index=i,source=exact_labels,source_graph_digest=row["digest"],
                        source_edges=row["graph"]["edges"],physical_hosts=local["hosts"],mask=masks_here)
                if masks_here in ("FTT","FFT") and masks_here not in examples:
                    examples[masks_here]=ex|dict(options=local["options"],obstructions=full)
                for lane,proof in full:
                    if proof and proof["kind"]=="odd_opposite_facing" and "odd_opposite_facing" not in examples:
                        examples["odd_opposite_facing"]=ex|dict(lane=lane,obstruction=proof)
                for host,options in zip(local["hosts"], local["options"],strict=True):
                    local_counts["all"]+=len(options)
                    local_counts["host gained from nonclean L3"]+=not any(lane_option(x,"L2") for x in options) and bool(
                        any(lane_option(x,"L3") for x in options))
                    for option in options:
                        size=len(option["gaps"])
                        if "clean_cycle" in option["origin"] and size>longest:
                            longest=size
                            examples["longest_clean"]=ex|dict(host=host,option=option)
                        if size>2:
                            for name in ("clean_cycle","nonclean"):
                                if name in option["origin"]:
                                    local_counts["long "+name]+=1
            assert len(events)==len(source["maps"])==growth["map_count"]
            records.append(dict(role=key,raw=growth["raw"],maps=len(events),
                                receipts={"growth":n["receipt_hashes"][safe+"-growth"],
                                          "source":n["receipt_hashes"][safe+"-source"]}))
        group=key.split("-")[:2]+["zero" if not row["retained"] else "ones" if key.endswith("-ones") else "single"]
        cohort[" ".join(group)].update(local_roles|{"maps":len(source["maps"])})
        output[key]=dict(source_status=source["source_status"],maps=len(source["maps"]),source_sha256=sha(source_path),
                         local_all_hosts=dict(local_roles),structural_obstructions=dict(role_obs),
                         raw_sha256=growth["raw"] if growth else None)
    for key,i,base,f,after in pending:
        seen=projected[base].get(f)
        if seen is None:
            continue
        j,before=seen
        for lane,a,b in zip(("L1","L2","L3"),before,after,strict=True):
            label=f"{lane} {a}->{b}"
            contrast[label]+=1
            matching_example.setdefault(label,dict(role=key,ordinal=i,base=base,base_ordinal=j))
    assert not any(k.endswith("unclassified") for k in obstruction_counts)
    assert sum(obstruction_counts.values())==sum(v for k,v in lane_counts.items() if k.endswith("COMPLETE_SELECTED_MENU"))
    return dict(mode="PROVISIONAL retained-only synthesis",release_sha256=sha(grant),
                native_sha256=sha(root/"NATIVE.json"),roster_sha256=sha(freeze),
                sources=dict(source_menustatus),source_maps=sum(r["maps"] for r in output.values()),
                roles=output,raw_receipts=records,all_host_masks=dict(masks),lane_dispositions=dict(lane_counts),
                unselected_local_options=dict(selected_omissions),local_options=dict(local_counts),
                residue_domains=[],exact_obstructions_on_retained_menus=dict(obstruction_counts),
                retained_examples=examples,residual_summary={k:dict(v) for k,v in cohort.items()},
                rank_compression_matched_support=dict(contrast),rank_compression_examples=matching_example,
                counters=n["counters"],active_peaks=n["peaks"],aggregate_native=n["physical"],elapsed=n["elapsed"])


if __name__=="__main__":
    run,roster,out=map(Path,sys.argv[1:])
    result=summarize(run,roster)
    with out.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(result,f,indent=2,sort_keys=True)
        f.write("\n")
