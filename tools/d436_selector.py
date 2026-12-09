"""D436 fixed-frame corrected spectrum and literal colored allocation."""

from collections import Counter
from dataclasses import dataclass

from lcl.verify import verify_certificate, verify_graph
from research_execution import require


def edge(u, v):
    return tuple(sorted((u, v)))


def corrected(x, y, gap, inner_order):
    return abs(x - y) - inner_order * ((x < gap) == (y < gap))


def donor_ranks(m, n, gap, port_rank):
    return tuple(x for x in (gap+port_rank-n, gap+port_rank) if 0 <= x <= m)


def fixed_payment_set(raw_rows, m, n, gap):
    """Check complete fixed-payment rows before using their complement."""
    weights = [corrected(x, y, gap, n) for x, y in raw_rows]
    used = set(weights)
    return used if len(used) == len(weights) and used <= set(range(1, m+1)) else None


def noncrossing_counts(m, n, raw):
    """Unique noncrossing counts, or None for an impossible histogram."""
    counts = Counter(raw)
    require(type(m) is int and m >= 0 and type(n) is int and n >= 1
            and sum(counts.values()) == m
            and all(type(w) is int and 1 <= w <= m for w in counts), 'Invalid raw spectrum')
    noncrossing = {}
    for w in range(m, 0, -1):
        x = counts[w] + noncrossing.get(w+n, 0) - 1
        if not 0 <= x <= counts[w] or (w <= n and x):
            return None
        noncrossing[w] = x
    return noncrossing


@dataclass(frozen=True)
class Geometry:
    m: int
    n: int
    initial: dict
    fixed_edges: tuple
    fixed_names: tuple
    terminals: tuple
    ranks: dict


def prepare(original, frame, tick):
    """Authenticate the named split, independent sweep and star port."""
    tick(10000, 1)  # bounded equality and graph checks on at most 17 names
    require(len(original['vertices']) <= 17, 'D436 original order exceeded')
    outer, inner = frame['outer_graph'], frame['inner_graph']
    vertices, inner_names = set(outer['vertices']), set(inner['vertices'])
    outer_edges = {edge(*e) for e in outer['edges']}
    inner_edges = {edge(*e) for e in inner['edges']}
    m, n = len(vertices)-1, len(inner_names)
    donor, port = frame['donor'], frame['port']
    bridge = frame['bridge']
    require(0 <= m <= 15 and n >= 1 and donor in vertices and port in inner_names
            and isinstance(bridge, list) and len(bridge) == 2
            and edge(*bridge) == edge(donor, port)
            and len(outer['vertices']) == len(vertices) and len(inner['vertices']) == n
            and vertices.isdisjoint(inner_names) and vertices | inner_names == set(original['vertices'])
            and len(outer['edges']) == len(outer_edges) == m
            and len(inner['edges']) == len(inner_edges) == n-1
            and outer_edges | inner_edges | {edge(donor, port)} == {edge(*e) for e in original['edges']},
            'Wrong actual bridge, port or component graph')
    gap, port_rank = frame['gap'], frame['port_rank']
    inner_labels = frame['inner_labels']
    require(type(gap) is int and 0 <= gap <= m+1 and type(port_rank) is int and 0 <= port_rank < n
            and inner_labels.get(port) == port_rank, 'Wrong frozen gap or inner port rank')
    degrees = Counter(v for e in inner_edges for v in e)
    require((n == 1 or max(degrees.values(), default=0) == n-1)
            and verify_certificate(inner, inner_labels)['valid'], 'Inner operand is not the declared graceful star')

    spine, banks, stock = frame['spine'], frame['banks'], frame['stock']
    require(1 <= len(spine) == len(banks) == len(stock) <= len(vertices)
            and len(set(spine)) == len(spine) and set(spine) <= vertices
            and all(type(r) is int and r >= 0 for r in stock), 'Invalid named spine or source stock')
    fixed_edges = [edge(u, v) for u, v in zip(spine, spine[1:])]
    all_names, terminal_edges = list(spine), []
    all_sources, raw_names = [], []
    assigned_sources = frame['source_names']
    require(set(assigned_sources) == set(spine), 'Incorrect actual auxiliary hosts')
    terminals, fixed_names, words = [], [], []
    for host, bank, r in zip(spine, banks, stock, strict=True):
        tick(1200, 1)
        sources = bank['source_names']
        branches, directs = bank['branches'], list(bank['directs'])
        require(bank['host'] == host and sources == assigned_sources[host]
                and len(sources) == r == bank['source_count']
                and bank['stock'] == len(branches)+len(directs)+r,
                'Source stock does not match actual bank counts')
        all_sources.extend(sources)
        word = sorted([*branches, *directs, *sources])
        words.append(word)
        all_names.extend([*branches, *directs])
        fixed_edges.extend(edge(host, u) for u in [*branches, *directs])
        fixed_names.extend((u, host, False) for u in sorted(branches))
        fixed_names.extend((u, host, u != donor) for u in sorted(directs, key=lambda u: (u != donor, u)))
        for center, leaves in sorted(branches.items()):
            require(leaves, 'A positive physical center has an empty pool')
            terminal_edges.extend(edge(center, leaf) for leaf in leaves)
            raw_names.extend(leaves)
            all_names.extend(leaves)
            if donor in leaves:
                # Reserve the marked name as its own color at this actual host.
                terminals.append((center, (donor,), True))
            ordinary = tuple(sorted(leaf for leaf in leaves if leaf != donor))
            if ordinary:
                terminals.append((center, ordinary, False))
    require(len(all_names) == len(vertices) and set(all_names) == vertices
            and len(all_sources) == len(raw_names) and set(all_sources) == set(raw_names)
            and len(fixed_edges) + len(terminal_edges) == m
            and set(fixed_edges) | set(terminal_edges) == outer_edges,
            'An auxiliary edge or unnamed terminal changed the actual shell')

    # Reproduce D330's independently frozen sweep from the actual auxiliary words.
    sweep = {spine[0]: 0}
    lo, hi = 1, m
    for i, word in enumerate(words):
        following = spine[i+1:i+2]
        for name in [*word, *following]:
            if i % 2:
                sweep[name] = lo
                lo += 1
            else:
                sweep[name] = hi
                hi -= 1
    aux = frame['aux_labels']
    require(all(type(v) is int for v in aux.values()) and
            (aux == sweep or aux == {u: m-v for u, v in sweep.items()}),
            'Frozen auxiliary labels are not the independent alternating-extreme sweep')
    aux_graph = frame['auxiliary_graph']
    aux_edges = {edge(u, v) for u, v in zip(spine, spine[1:])}
    aux_edges.update(edge(host, name) for host, word in zip(spine, words, strict=True) for name in word)
    require(set(aux_graph['vertices']) == vertices and {edge(*e) for e in aux_graph['edges']} == aux_edges
            and verify_certificate(aux_graph, aux)['valid'], 'Frozen auxiliary graph changed its actual temporary incidences')
    ranks = {}
    for i, (host, bank, word) in enumerate(zip(spine, banks, words, strict=True)):
        coords = list(range(1, len(word)+1))
        offset = len(spine)-i-1+sum(len(w) for w in words[i+1:])
        h, tau = bank['h'], bank['tau']
        expected_tau = 1 if aux[spine[0]] == 0 else -1
        expected_tau *= -1 if i % 2 else 1
        # At m=0 the only bank is empty. Its polarity has no incidence.
        require(type(h) is int and type(tau) is int and type(bank['M']) is int
                and h == aux[host] and bank['M'] == offset and bank['coords'] == coords
                and tau in (-1, 1) and (m == 0 or tau == expected_tau), 'Wrong auxiliary bank offset or polarity')
        values = {str(x): h+tau*(offset+x) for x in coords}
        require(values == bank['ranks'] and set(values.values()) == {aux[u] for u in word},
                'Frozen bank rank stock differs from independent geometry')
        ranks[host] = tuple(values.values())
    return Geometry(m, n, {u: aux[u] for u in spine}, tuple(fixed_edges),
                    tuple(fixed_names), tuple(terminals), ranks)


def validate_original(row):
    check = verify_graph(row['original_graph'])
    require(check['valid'] and check['n'] <= 17 and check['graph_digest'] == row['original_digest'],
            'Changed frozen named original')


def choose_terminal(labels, remaining_weights, groups, gap, n, port_slots, tick):
    """Use every source rank, residual weight and literal center color once."""
    options = {}
    for x in labels:
        tick(20 + 20*len(groups))
        options[x] = tuple((i, w) for i, (rank, _, marked) in enumerate(groups)
                           if (not marked or x in port_slots)
                           and (w := corrected(x, rank, gap, n)) in remaining_weights)
    quotas = [len(names) for _, names, _ in groups]
    chosen = [[] for _ in groups]

    def walk(pending, weights):
        tick(24, 1)
        if not pending:
            return tuple(tuple(xs) for xs in chosen)
        best = ()
        rank = None
        supported = set()
        color_support = [0] * len(groups)
        for x in pending:
            tick(18 + 10*len(options[x]))
            viable = tuple((i, w) for i, w in options[x] if quotas[i] and w in weights)
            if not viable:
                return None
            supported.update(w for _, w in viable)
            for i in {i for i, _ in viable}:
                color_support[i] += 1
            if rank is None or len(viable) < len(best):
                rank, best = x, viable
        tick(24 + 6*(len(groups)+len(pending)))
        if supported != weights or any(q > count for q, count in zip(quotas, color_support, strict=True)):
            return None
        rest = tuple(x for x in pending if x != rank)
        for i, w in best:
            tick(20)
            quotas[i] -= 1
            chosen[i].append(rank)
            result = walk(rest, weights-{w})
            chosen[i].pop()
            quotas[i] += 1
            if result is not None:
                return result
        return None

    require(len(labels) == len(remaining_weights) == sum(quotas), 'Residual resource dimensions differ')
    return walk(tuple(labels), set(remaining_weights))


def allocate(original, frame, tick):
    """Select independent bank placements and one complete named graft."""
    base = prepare(original, frame, tick)
    gap, donor = frame['gap'], frame['donor']
    port_slots = donor_ranks(base.m, base.n, gap, frame['port_rank'])
    if not port_slots:
        return None, 'PORT_RANGE'
    labels = base.initial.copy()
    if donor in labels and labels[donor] not in port_slots:
        return None, 'FIXED_DONOR_RANK'
    used_ranks = set(labels.values())
    all_weights = set(range(1, base.m+1))
    spine_rows = ((labels[u], labels[v]) for u, v in base.fixed_edges if u in labels and v in labels)
    used_weights = fixed_payment_set(spine_rows, base.m, base.n, gap)
    if used_weights is None:
        return None, 'FIXED_SPINE_PAYMENTS'
    direct_min = {}

    def fix(i):
        tick(28, 1)
        if i == len(base.fixed_names):
            tick(36 + 8*base.m)
            groups = tuple((labels[c], names, marked) for c, names, marked in base.terminals)
            unmatched = sorted(set(range(base.m+1))-used_ranks)
            result = choose_terminal(unmatched, all_weights-used_weights, groups, gap, base.n, port_slots, tick)
            if result is None:
                return None
            complete = labels.copy()
            for (_, names, _), ranks in zip(groups, result, strict=True):
                complete.update(zip(names, sorted(ranks), strict=True))
            return complete
        name, host, ordered_direct = base.fixed_names[i]
        lower = direct_min.get(host, -1)
        for rank in sorted(base.ranks[host]):
            tick(20)
            if rank in used_ranks or (name == donor and rank not in port_slots) or (ordered_direct and rank <= lower):
                continue
            weight = corrected(labels[host], rank, gap, base.n)
            if weight not in all_weights or weight in used_weights:
                continue
            labels[name] = rank
            used_ranks.add(rank)
            used_weights.add(weight)
            if ordered_direct:
                direct_min[host] = rank
            complete = fix(i+1)
            if complete is not None:
                return complete
            if ordered_direct:
                direct_min[host] = lower
            used_weights.remove(weight)
            used_ranks.remove(rank)
            del labels[name]
        return None

    outer_labels = fix(0)
    if outer_labels is None:
        return None, 'EXACT_COLORED_SCOPE'
    tick(9000, 1)
    labels = {u: rank + base.n*(rank >= gap) for u, rank in outer_labels.items()}
    labels.update({v: gap+j for v, j in frame['inner_labels'].items()})
    require(abs(labels[donor]-labels[frame['port']]) == base.n, 'Literal port payment changed in extraction')
    result = verify_certificate(original, labels)
    require(result['valid'], 'Unchanged original checker rejected reconstructed certificate: '+str(result['errors']))
    fixed = set(base.fixed_edges)
    payments = []
    for u, v in frame['outer_graph']['edges']:
        x, y = outer_labels[u], outer_labels[v]
        payments.append(dict(edge=[u, v], raw=abs(x-y), corrected=corrected(x, y, gap, base.n),
                             crossing=(x < gap) != (y < gap), fixed=edge(u, v) in fixed))
    require(sorted(row['corrected'] for row in payments) == list(range(1, base.m+1)),
            'Corrected outer spectrum changed in extraction')
    return dict(geometry=frame['id'], labels=labels, outer_labels=outer_labels,
                inner_labels=frame['inner_labels'], bridge=[donor, frame['port']], bridge_weight=base.n,
                stock=frame['stock'], spine=frame['spine'], cut=gap, port_rank=frame['port_rank'],
                donor_rank=outer_labels[donor], original_check=result, payments=payments,
                strict=any(not row['crossing'] for row in payments)), 'CHECKED_NAMED_GRAFT'
