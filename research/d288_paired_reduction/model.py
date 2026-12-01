"""Named leaf pairing and exact free-mate allocation."""
from collections import Counter, defaultdict, deque

from research.d281_sibling_inflation import model as named
from research.d284_dormant_banks.audit import require


def quotient(profile, singleton=None):
    original = named.original(profile)
    spine = original["spine"]
    groups = dict(named.groups(profile))
    leaf_parent = {leaf: parent for parent, leaves in groups.items() for leaf in leaves}
    structural = set(original["vertices"]) - leaf_parent.keys()
    require(singleton is None or singleton in original["vertices"], "actual singleton")
    require(len(original["vertices"]) % 2 == int(singleton is not None), "singleton order parity")
    members, representative, extras = {}, {}, {}
    genuine = []

    def bind(*pair):
        require(not (set(pair) & representative.keys()), "distinct actual pair members")
        members[pair[0]] = list(pair)
        representative.update((v, pair[0]) for v in pair)
        return pair[0]

    if singleton is not None:
        bind(singleton)
    available = structural - {singleton}
    for parent, old in groups.items():
        leaves = [x for x in old if x != singleton]
        if len(leaves) % 2:
            require(parent in available, "unavailable forced leaf parent")
            genuine.append((parent, leaves[0]))
            bind(parent, leaves.pop(0))
            available.remove(parent)
        for first, second in zip(leaves[::2], leaves[1::2], strict=True):
            extras[bind(first, second)] = parent
    for center in sorted(available - set(spine)):
        parent = f"s:{center.split(':')[1]}"
        require(parent in available, "unavailable forced spine parent")
        genuine.append((parent, center))
        bind(parent, center)
        available.difference_update((parent, center))
    pending = None
    for vertex in (*spine, None):
        if vertex not in available:
            require(pending is None, "odd eligible spine run")
        elif pending is None:
            pending = vertex
        else:
            genuine.append((pending, vertex))
            bind(pending, vertex)
            pending = None
    require(representative.keys() == set(original["vertices"]), "complete physical pairing")

    edges, backbone = [], defaultdict(list)
    contracted = {frozenset(edge) for edge in genuine}
    for left, right in original["edges"]:
        if left in leaf_parent and representative[left] in extras:
            if left == representative[left]:
                edges.append((representative[right], left))
            continue
        if right in leaf_parent and representative[right] in extras:
            if right == representative[right]:
                edges.append((representative[left], right))
            continue
        bit = int(frozenset((left, right)) in contracted)
        backbone[left].append((right, bit))
        backbone[right].append((left, bit))
        if not bit:
            edges.append((representative[left], representative[right]))
    root = singleton if singleton is not None else spine[0]
    parity = {root: 0}
    stack = [root]
    while stack:
        x = stack.pop()
        for y, bit in backbone[x]:
            if y in parity:
                require(parity[y] == parity[x] ^ bit, "consistent physical parity")
            else:
                parity[y] = parity[x] ^ bit
                stack.append(y)
    require(len(parity) + 2 * len(extras) == len(representative), "connected genuine backbone")
    require(len(edges) == len(members)-1 and
            len({frozenset(edge) for edge in edges}) == len(edges) and
            all(x != y for x, y in edges), "exact simple quotient incidence")
    return dict(members=members, representative=representative, extras=extras,
                genuine=genuine, singleton=singleton, parity=parity, edges=edges,
                spine=list(dict.fromkeys(representative[x] for x in spine)))


def sweep(core, basis):
    require(not core["extras"], "sweep requires genuine quotient")
    adj = named.adjacency({"vertices":core["members"], "edges":core["edges"]})
    path = core["spine"]
    if basis == path[-1]:
        path = path[::-1]
    require(basis == path[0], "extreme spine sweep entrance")
    pending = set(adj) - set(path)
    require(all(len(adj[x]) == 1 and adj[x][0] in path for x in pending),
            "pendant-only sweep")
    low, high, lower = 1, len(adj)-1, True
    labels = {path[0]: 0}
    for j, vertex in enumerate(path):
        targets = [x for x in adj[vertex] if x in pending]
        if j+1 < len(path):
            targets.append(path[j+1])
        for x in targets:
            labels[x] = high if lower else low
            if lower:
                high -= 1
            else:
                low += 1
        lower = not lower
    if core["singleton"] is not None:
        require(basis == core["singleton"], "sweep pin at actual singleton")
        labels = {x: len(adj)-1-y for x, y in labels.items()}
    return labels


def tau(x, b, m):
    total = x+b
    return (m-total)//2 if total % 2 else total//2


def inventory(core, labels, flip=0):
    require(labels.keys() == core["members"].keys() and
            all(type(x) is int for x in labels.values()) and
            set(labels.values()) == set(range(len(labels))), "exact quotient bijection")
    require(sorted(abs(labels[a]-labels[b]) for a,b in core["edges"]) ==
            list(range(1,len(labels))), "supplied graceful quotient")
    singleton = core["singleton"]
    require(type(flip) is int and flip in (0,1) and
            (singleton is None or (not flip and labels[singleton] == len(labels)-1)),
            "actual singleton pin and orientation")
    m = 2*len(labels)-1-2*int(singleton is not None)
    parity = {x: b ^ flip for x,b in core["parity"].items()}
    quotas = Counter(core["extras"].values())
    xset = {labels[e] for e in core["extras"]}
    pools = [sorted(labels[e] for e,v in core["extras"].items() if parity[v] == bit)
             for bit in (0,1)]
    options = {}
    for bit, pool in enumerate(pools):
        for x in pool:
            options[x] = [(tau(x, labels[core["representative"][v]], m),v)
                          for v in quotas if parity[v] == bit and
                          tau(x, labels[core["representative"][v]], m) in xset]
    return m, parity, quotas, pools, options


def lift(core, labels, mates, flip=0):
    m, parity, quotas, _, options = inventory(core, labels, flip)
    require(mates.keys() == options.keys() and Counter(mates.values()) == quotas,
            "exact mate indices and actual host quotas")
    require(all(any(host == v for _,host in options[x]) for x,v in mates.items()),
            "admissible physical mate host")
    outputs = [out for x,v in mates.items() for out,host in options[x] if host == v]
    require(len(outputs) == len(set(outputs)) and set(outputs) == options.keys(),
            "complete missing odd index palette")
    out = {}
    remaining = defaultdict(deque)
    for x, v in sorted(mates.items()):
        remaining[v].append(x)

    def coord(x, bit):
        return m-2*x if bit else 2*x

    for name, objects in core["members"].items():
        if name in core["extras"]:
            parent = core["extras"][name]
            first, second = objects
            out[first] = coord(labels[name], parity[parent])
            out[second] = coord(remaining[parent].popleft(), parity[parent] ^ 1)
        elif name == core["singleton"]:
            out[name] = m+1
        else:
            out.update((v, coord(labels[name], parity[v])) for v in objects)
    return out


def components(outputs, options, quotas, charge):
    """Orient balanced token components, then convolve physical host quotas."""
    menus = defaultdict(lambda: defaultdict(list))
    incident = {out: [] for out in outputs}
    require(all(out in incident and host in quotas for rows in options.values()
                for out,host in rows), "valid output and host resources")
    if any(not rows for rows in options.values()):
        return None
    for token, rows in options.items():
        for out, host in rows:
            menus[token][out].append(host)
        require(len(menus[token]) <= 2, "two output choices per token")
        for out in menus[token]:
            incident[out].append(token)

    def oriented(tokens, first):
        choices = {}
        occupied = set()
        queue = deque(first)
        while queue:
            token, out = queue.popleft()
            charge(1)
            if token in choices:
                if choices[token] != out:
                    return None
                continue
            if out in occupied:
                return None
            choices[token] = out
            occupied.add(out)
            for other in incident[out]:
                if other == token or other in choices:
                    continue
                alternative = menus[other].keys() - occupied
                if len(alternative) != 1:
                    return None
                queue.append((other, next(iter(alternative))))
        return choices if choices.keys() == tokens else None

    hosts = tuple(quotas)
    zero = (0,) * len(hosts)
    goal = tuple(quotas.values())

    def add(a, b):
        return tuple(x+y for x,y in zip(a,b,strict=True))

    def merge(a, b):
        result = {}
        for va, sa in a.items():
            for vb, sb in b.items():
                charge(1)
                total = add(va, vb)
                if all(t <= q for t,q in zip(total,goal,strict=True)):
                    result.setdefault(total, sa | sb)
        return result

    unseen = set(incident)
    state = {zero:{}}
    while unseen:
        start = min(unseen)
        nodes = {start}
        tokens = set()
        stack = [start]
        while stack:
            current = stack.pop()
            for token in incident[current]:
                charge(1)
                if token not in tokens:
                    tokens.add(token)
                    fresh = menus[token].keys() - nodes
                    nodes.update(fresh)
                    stack.extend(fresh)
        unseen.difference_update(nodes)
        if len(tokens) != len(nodes):
            return None
        halves = [t for t in tokens if len(menus[t]) == 1]
        if halves:
            token = halves[0]
        else:
            # Remove branches to select a token on the unique cycle.
            degree = {node: len(incident[node]) for node in nodes}
            queue = deque(node for node,d in degree.items() if d == 1)
            removed = set()
            while queue:
                node = queue.popleft()
                for t in incident[node]:
                    charge(1)
                    if t in removed:
                        continue
                    removed.add(t)
                    other = next(iter(menus[t].keys() - {node}))
                    degree[other] -= 1
                    if degree[other] == 1:
                        queue.append(other)
            token = min(tokens - removed)
        local = {}
        for out in menus[token]:
            route = oriented(tokens, [(token,out)])
            require(route is not None, "balanced tree or unicyclic orientation")
            branch = {zero:{}}
            for t, destination in route.items():
                choices = {tuple(int(h == host) for h in hosts):{t:host}
                           for host in menus[t][destination]}
                branch = merge(branch, choices)
            local.update(branch)
        state = merge(state, local)
    return state.get(goal)
