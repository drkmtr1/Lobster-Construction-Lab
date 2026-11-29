"""Verify the specified D237 hand certificates. No label discovery or project imports."""
from collections import Counter
from hashlib import sha256
import json


def branches(profile):
    for s, section in enumerate(profile):
        for b, q in enumerate(section):
            yield s, b, q


def center(s, b):
    return f"b:{s}:{b}"


def terminal(s, b, t):
    return f"l:{s}:{b}:{t}"


def extra(s, b, t):
    return f"e:{s}:{b}:{t}"


def original_edges(profile):
    edges = [(f"s:{s}", f"s:{s+1}") for s in range(3)]
    for s, b, q in branches(profile):
        name = center(s, b)
        edges.append((f"s:{s}", name))
        edges.extend((name, terminal(s, b, t)) for t in range(q))
    return edges


def auxiliary_edges(profile):
    edges = [("A", "B")]
    for s, b, q in branches(profile):
        name = center(s, b)
        edges.append(("A" if s < 2 else "B", name))
        edges.extend((name, extra(s, b, t)) for t in range((q-1)//2))
    return edges


def graph_record(edges, labels, graceful):
    palette = list(range(1, len(edges)+1))
    vertices = {v for edge in edges for v in edge}
    assert len(vertices) == len(edges)+1 and set(labels) == vertices
    assert len({tuple(sorted(e)) for e in edges}) == len(edges)
    assert sorted(labels.values()) == [0]+palette
    endpoint_rows = [(a, b, abs(labels[a]-labels[b])) for a, b in edges]
    differences = sorted(w for _, _, w in endpoint_rows)
    assert (differences == palette) == graceful
    data = dict(labels=sorted(labels.items()), edges=sorted(sorted(e) for e in edges))
    digest = sha256(json.dumps(data, separators=(",", ":")).encode("ascii")).hexdigest()
    return dict(**data, digest=digest, endpoint_rows=endpoint_rows,
                missing=sorted(set(palette)-set(differences)),
                repeated=sorted((w, c) for w, c in Counter(differences).items() if c > 1),
                graceful=graceful)


def reverse(name):
    kind, side, *index = name.split(":")
    return ":".join((kind, str(3-int(side)), *index))


def named_original(profile, labels, graceful):
    original = original_edges(profile)
    reversed_original = original_edges(profile[::-1])
    labels_reversed = {reverse(v): a for v, a in labels.items()}
    assert {frozenset(map(reverse, e)) for e in original} == set(map(frozenset, reversed_original))
    return dict(original=graph_record(original, labels, graceful),
                reversal=graph_record(reversed_original, labels_reversed, graceful))


def lifted(profile, g, closed):
    aux = auxiliary_edges(profile)
    n = len(aux)
    m = 2*n+1
    assert len(original_edges(profile)) == m
    auxiliary = graph_record(aux, g, True)
    extras = [(e, parent) for parent, e in aux if e.startswith("e:")]
    sums = [g[e]+g[parent] for e, parent in extras]
    target = sorted(g[e] for e, _ in extras)
    weights = sorted((m-s if s % 2 else s)//2 for s in sums)
    assert (target == weights) == closed

    def pair(a, parity):
        return (m-2*a, 2*a) if parity else (2*a, m-2*a)

    labels = dict(zip(("s:0", "s:1"), pair(g["A"], 0)))
    labels.update(zip(("s:2", "s:3"), pair(g["B"], 1)))
    for s, b, q in branches(profile):
        parity = int(s in (1, 2))
        name = center(s, b)
        labels[name], labels[terminal(s, b, 0)] = pair(g[name], parity)
        for t in range((q-1)//2):
            labels[terminal(s, b, 2*t+1)], labels[terminal(s, b, 2*t+2)] = pair(g[extra(s,b,t)], parity)
    diffs = [abs(labels[a]-labels[b]) for a,b in original_edges(profile)]
    assert sorted(w for w in diffs if w % 2 == 0) == list(range(2,m,2))
    return dict(profile=profile, auxiliary=auxiliary, extra_labels=target, tau_images=weights,
                closed=closed, **named_original(profile, labels, closed))


# Profiles and actual incidence names are fixed before evaluating any labels.
UNIT = [[1],[1,1],[1]*15,[1]]
DILATED = [[83],[1,1],[1]*15,[1]]
BALANCED = [[1],[1]*8,[1]*9,[5]]
ONE_FLANK = [[9],[1,1],[1]*15,[1]]
BOTH_FLANKS = [[5],[1,1],[1]*15,[5]]
TWO_THREES = [[3],[1,1],[1]*35,[3]]
TWO_DILATED = [[3],[1,1],[1]*15,[87]]


def fixed_records():
    unit = {"A":20, "B":3, "b:0:0":0, "b:1:0":1, "b:1:1":2, "b:3:0":19}
    unit.update((center(2,b),4+b) for b in range(15))
    records = dict(unit=lifted(UNIT, unit, True))

    def dilation(g, side, old_extras, new_n):
        result = {name:3*a for name,a in g.items()}
        result.update((extra(side,0,t+old_extras),a)
                      for t,a in enumerate(a for a in range(1,new_n+1) if a % 3))
        return result

    records["one_host_dilation"] = lifted(DILATED, dilation(unit,0,0,61), True)
    alpha = {"A":0, "B":13, "b:3:0":10, "e:3:0:0":11, "e:3:0:1":12, "b:0:0":14}
    alpha.update((center(1,b),15+b) for b in range(8))
    alpha.update((center(2,b),1+b) for b in range(9))
    records["one_host_balanced_alpha"] = lifted(BALANCED, alpha, True)

    labels = dict(records["unit"]["original"]["labels"])
    assert labels["b:0:0"] == 0
    labels.update((terminal(0,0,t),41+t) for t in range(1,9))
    records["one_host_ordinary_comparison"] = dict(profile=ONE_FLANK, **named_original(ONE_FLANK, labels, True))

    adverse = {"A":22,"B":3,"b:0:0":0,"b:3:0":6,"b:1:0":1,"b:1:1":2,
               "e:0:0:0":24,"e:0:0:1":23,"e:3:0:0":4,"e:3:0:1":5}
    adverse.update((center(2,b),7+b) for b in range(15))
    records["two_flank_49_unclosed"] = lifted(BOTH_FLANKS, adverse, False)

    two = {"A":20,"B":0,"b:0:0":10,"b:3:0":40,"e:0:0:0":25,"e:3:0:0":15,
           "b:1:0":1,"b:1:1":19}
    spare = sorted(set(range(43)) - set(two.values()))
    two.update((center(2,b),a) for b,a in enumerate(spare))
    records["two_flank_three"] = lifted(TWO_THREES, two, True)

    small = {"A":2,"B":21,"b:0:0":16,"e:0:0:0":9,"b:1:0":7,"b:1:1":14,"b:3:0":0}
    spare = sorted(set(range(22)) - set(small.values()))
    small.update((center(2,b),a) for b,a in enumerate(spare))
    records["two_flank_dilation"] = lifted(TWO_DILATED, dilation(small,3,0,64), True)
    return records


if __name__ == "__main__":
    print(json.dumps(fixed_records(), sort_keys=True, separators=(",", ":")))
