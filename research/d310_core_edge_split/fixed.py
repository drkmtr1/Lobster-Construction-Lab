"""Disjoint symbolic-control operands and the executed fixed admission path."""
from lcl.verify import verify_certificate
from research.d310_core_edge_split import audit, split


def exercise(rows, meter):
    def limits(**overrides):
        return dict(events=200_000, cpu_seconds=60, wall_seconds=120) | overrides

    guard = split.Guard(meter, limits())
    cases = []
    def assert_case(name, test):
        if not test:
            raise ValueError(f"failed fixed control: {name}")
        cases.append(name)

    assert_case("separate topology audit", audit.audit_roster(rows, meter.charge) == 9)
    first, path, collision, zero = rows
    e = first["streams"][0]
    f = {"merge:1": 0, "leaf:u:1": 1, "leaf:v:1": 2}
    split.checked(e["quotient"], f, e["digest"], guard)
    mask, n = split.gap_menu(e, f, guard)
    assert_case("restricted failure at fixed gap zero",
                split.split(first, e, f, guard, "restricted", mask, 0) is None and
                audit.direct(first, e, f, True, meter.charge, 0)[0] is False)
    witness = split.split(first, e, f, guard, "full", mask, 0)
    assert_case("full release succeeds at same gap",
                witness is not None and audit.direct(first, e, f, False, meter.charge, 0)[0])
    split.checked(first["original"], witness["labels"], first["original_digest"], guard)
    reverse = {first["reverse_map"][v]: n-x for v,x in witness["labels"].items()}
    split.checked(first["reverse"], reverse, first["reverse_digest"], guard)
    assert_case("wrong original rejected",
                not verify_certificate(first["original"], witness["labels"], first["reverse_digest"])["valid"])
    meter.named += 1
    assert_case("zero quota allocation", split.allocate((2,), {2}, 1, 0, 0, guard) == ())
    assert_case("empty allocation", split.allocate((), set(), 1, 0, 0, guard) == ())
    assert_case("R226 parity obstruction", split.allocate((2,4), {1,3}, 1, 5, 1, guard) is None)

    e = path["streams"][1]
    f = {"leaf:x1:1": 0, "x1": 4, "merge:2": 1, "x2": 3, "leaf:x2:1": 2}
    split.checked(e["quotient"], f, e["digest"], guard)
    mask, _ = split.gap_menu(e, f, guard)
    assert_case("literal full negative with both quotas zero",
                split.split(path, e, f, guard, "restricted", mask) is None and
                split.split(path, e, f, guard, "full", mask) is None and
                audit.direct(path, e, f, False, meter.charge)[0] is False)

    e = collision["streams"][2]
    f = {"leaf:b:1": 1, "b": 2, "c": 4, "merge:3": 0, "leaf:v:1": 3}
    split.checked(e["quotient"], f, e["digest"], guard)
    mask, _ = split.gap_menu(e, f, guard)
    assert_case("forbidden gap from two unaffected consecutive weights", mask & (1 << 2))
    try:
        limited = split.Guard(meter, limits(pairs=0))
        split.split(collision, e, f, limited, "restricted", mask)
    except split.Cap as exc:
        assert_case("inner interruption binds exact quotient/gap/pair without negative",
                    str(exc) == "pairs" and limited.counters["pairs"] == 0 and
                    limited.at["quotient"] == f and len(limited.at["pair"]) == 2)
    else:
        raise ValueError("cap failed to refuse first rank pair")

    result = split.search(zero, zero["streams"][0], meter, limits(nodes=1000))
    def named(n):
        meter.named += n
    independent = audit.audit_result(zero, zero["streams"][0], result, meter.charge, named)
    assert_case("end-to-end zero quota fixed traversal and independent audit", bool(independent["checks"]))
    return {"fixtures": cases, "fixed_contrast": witness, "fixed_result": result,
            "fixed_audit": independent}
