"""Named D405 transports and exact compiled rank-gap comparison."""
from collections import Counter
from itertools import combinations, permutations, product
from math import comb, factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d403_signed import digest, graceful, graph_id, require
from d404_core import data, graph

COLLISION, PAYMENTS, POSITIVE = 0, 1, 2


def edge(u, v):
    return tuple(sorted((u, v)))


def edges(g):
    return {tuple(e) for e in g['edges']}


def reverse_operation(before, log):
    names, undirected = set(before['vertices']), edges(before)
    v, neighbors, kind = log['removed'], log['neighbors'], log['kind']
    require(v not in names and set(neighbors) <= names, 'Out-of-order physical dependency')
    require(len(neighbors) == (1 if kind == 'pendant' else 2), 'Wrong number of actual neighbors')
    require(kind in ('pendant', 'terminal', 'internal'), 'Unknown inverse logging role')
    if kind == 'terminal':
        a, y = neighbors
        require(sum(y in e for e in undirected) == 1 and edge(a, y) in undirected,
                'Terminal distal is not an actual source leaf')
    if kind != 'pendant':
        bypass = edge(*neighbors)
        require(bypass in undirected, 'Missing actual bypass')
        undirected.remove(bypass)
    undirected.update(edge(v, u) for u in neighbors)
    return graph(names | {v}, undirected)


def legal_orders(source, target, logs):
    """Enumerate only permutations of the frozen operations, before labeling trials."""
    start = data(source)[5]['mu']
    for order in permutations(range(len(logs))):
        states = [source]
        for number, i in enumerate(order, 1):
            try:
                after = reverse_operation(states[-1], logs[i])
                graph_id(after)
                require(data(after)[5]['mu'] == start + number, 'Wrong deficiency direction')
            except ValueError:
                break
            states.append(after)
        if len(states) == len(logs) + 1 and states[-1] == target:
            yield order, states


def moved_name(v, log, rename):
    if rename and v == log['neighbors'][1]:
        return log['removed']
    return v


def transports(source, target, logs):
    """Trace baseline edge tokens, dropping only literal subdivision owners."""
    for choices in product(*[(False, True) if log['kind'] == 'terminal' else (False,) for log in logs]):
        vertex_images = dict(zip(source['vertices'], source['vertices'], strict=True))
        owners = {e: e for e in edges(source)}
        before = source
        for log, rename in zip(logs, choices, strict=True):
            after = reverse_operation(before, log)
            if rename:
                vertex_images = {u: moved_name(v, log, True) for u, v in vertex_images.items()}
                owners = {e: edge(*(moved_name(v, log, True) for v in img)) for e, img in owners.items()}
            elif log['kind'] != 'pendant':
                bypass = edge(*log['neighbors'])
                owners = {e: img for e, img in owners.items() if img != bypass}
            require(set(owners.values()) <= edges(after), 'Surviving old edge ownership drift')
            before = after
        require(before == target and len(set(vertex_images.values())) == len(vertex_images), 'Invalid final name transport')
        missing = sorted(set(target['vertices']) - set(vertex_images.values()))
        restored = sorted(edges(target) - set(owners.values()))
        require(len(missing) == len(logs) and len(restored) == len(logs) + len(source['edges']) - len(owners),
                'Wrong batch size or actual edge inventory')
        yield dict(rename=list(choices), image=vertex_images, old=sorted(owners.items()),
                   inserted=missing, new=restored)


def bound(ctx):
    k, n = len(ctx['logs']), len(ctx['target']['vertices'])
    return len(ctx['modes']) * comb(n, k) * factorial(k)


def check_bound(ctx):
    return 1+4*(1+2*(len(ctx['logs'])-1)*len(ctx['legal_orders'])*len(ctx['modes']))


def bind_context(ctx):
    source, target = ctx['source'], ctx['target']
    require(ctx['source_id'] == graph_id(source) and ctx['target_id'] == graph_id(target), 'Named graph identity drift')
    require(ctx['lineage']['kind'] in ('retained-perfect-base', 'retained-selected-prefix', 'fixture'), 'Unbound actual ancestry')
    k, n = len(ctx['logs']), len(target['vertices'])
    require(1 <= k <= 3 and len(source['vertices']) == n-k and n <= 64, 'Invalid batch order')
    graceful(source, ctx['labels'], ctx['source_id'])
    # Fresh recomposition binds the physical definitions, without numerical traversal.
    orders = list(legal_orders(source, target, ctx['logs']))
    require(orders and list(orders[0][0]) == list(range(k)), 'Prescribed reverse window is not legal')
    require(ctx['modes_sha256'] == digest(list(transports(source, target, ctx['logs']))), 'Transport identity drift')
    require(ctx['modes_sha256'] == digest(ctx['modes']), 'Malformed frozen transport')
    require(ctx['legal_orders'] == [list(order) for order, _ in orders], 'Legal permutation identity drift')
    return orders


def shifted(old, holes):
    missing = set(holes)
    return [r for r in range(old+len(holes)) if r not in missing]


def compile_mode(ctx, mode):
    labels = ctx['labels']
    old = sorted(((labels[u], labels[v]) for (u, v), _ in mode['old']),
                 key=lambda ends: abs(ends[0]-ends[1]))
    indices = {name: labels[v] for v, name in mode['image'].items()}
    indices.update((name, len(labels)+i) for i, name in enumerate(mode['inserted']))
    new = [(indices[u], indices[v]) for u, v in mode['new']]
    return old, new


def old_palette(ranks, pairs):
    weights = tuple(abs(ranks[u]-ranks[v]) for u, v in pairs)
    return weights, len(set(weights)) != len(weights)


def named_map(ctx, mode, ranks, assigned):
    return ({name: ranks[ctx['labels'][v]] for v, name in mode['image'].items()} |
            dict(zip(mode['inserted'], assigned, strict=True)))


def matching_modes(ctx, labels):
    for i, mode in enumerate(ctx['modes']):
        rank_order = sorted(mode['image'],key=lambda v: labels[mode['image'][v]])
        if all(ctx['labels'][v]==r for r,v in enumerate(rank_order)):
            yield i,mode


def factors(ctx, mode, labels, orders, charge):
    results = []
    logs = ctx['logs']
    for order, states in orders:
        path = []
        for i, g in enumerate(states[:-1]):
            # Follow each current physical name through the future source renamings.
            image = {v:v for v in g['vertices']}
            for j in order[i:]:
                image = {v:moved_name(x, logs[j], mode['rename'][j]) for v,x in image.items()}
            values = {v:labels[image[v]] for v in g['vertices']}
            compressed = {v:r for r,v in enumerate(sorted(values,key=values.__getitem__))}
            require(i != 0 or compressed == ctx['labels'], 'Factor source rank changed')
            if i:
                charge(checks=1, differences=len(g['edges']))
                counts = Counter(abs(compressed[u]-compressed[v]) for u,v in g['edges'])
                wrong = [w for w in range(1,len(g['vertices'])) if counts[w] != 1]
                if not wrong:
                    charge(checks=1, differences=len(g['edges']))
                    graceful(g, compressed, graph_id(g))
                path.append(dict(order=i, graph=graph_id(g), labels=compressed,
                                 missing=[w for w in wrong if counts[w]==0],
                                 repeated=[[w,counts[w]] for w in wrong if counts[w]>1]))
        results.append(dict(permutation=list(order), intermediates=path,
                            graceful=all(not r['missing'] and not r['repeated'] for r in path)))
    return results


def gap_menu(n,k):
    for holes in combinations(range(n), k):
        yield tuple(h-i for i,h in enumerate(holes)), holes


def lost_prefix(b, t, shifts, missing):
    """Cumulative required restored payments for a supplied old-weight word."""
    return (t-min(t,b) + sum(d<=t for d in missing) +
            sum(d<=t<d+s for d,s in shifts.items()))
