"""Known D242 row-model fixtures; compare row generators without solving targets."""
import json
import os
from time import perf_counter, process_time

from research.d242_binary_interior_kernel import independent, model, retained


def main():
    wall, cpu = perf_counter(), process_time()
    count = 0

    def charge(amount=1):
        nonlocal count
        count += amount
        if count > 12_000 or perf_counter()-wall > 2:
            raise RuntimeError("known fixture allowance")

    cases = []
    for g in range(6,10):
        cases.append(("core",(g,0,0,0,0,0),(),(g-1,3),retained.unit_core(g),True))
    cases.append(("core",(6,0,0,0,0,0),(),(4,2),retained.unit_core(6),False))
    cases.append(("cap",(1,0,0,0),(),(),retained.parse(retained.TRIPLE_H3),True))
    result = []
    for kind,key,place,cut,cert,valid in cases:
        primary = (model.core_problem(key,place,cut,charge) if kind=="core"
                   else model.cap_problem(key,charge))
        demand, inputs, weights, other, fixed = independent.negative_spec(kind,key,place,cut,charge)
        rows = set(primary.rows)
        check = {row for host in other for row in other[host]}
        if (len(rows)!=len(primary.rows) or rows!=check or primary.demands!=demand
                or set(primary.inputs)!=set(inputs) or set(primary.weights)!=set(weights)
                or set(primary.fixed)!=set(fixed)):
            raise ArithmeticError("primary/endpoint fixture mismatch")
        if set(cert).issubset(rows|set(fixed)) != valid:
            raise ArithmeticError("known certificate eligibility mismatch")
        result.append({"kind":kind,"key":key,"cut":cut,"model_rows":len(rows),
                       "known_certificate_eligible":valid})
    print(json.dumps({"status":"KNOWN_MODEL_FIXTURES_PASS","pid":os.getpid(),"charges":count,
                      "process_cpu_seconds":process_time()-cpu,"wall_seconds":perf_counter()-wall,
                      "cases":result,"scientific_search":False,"protected_calls":0}))


if __name__=="__main__":
    main()
