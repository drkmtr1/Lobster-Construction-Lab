"""Exact joint contree and target palette selection for one D405 physical mode."""
from collections import Counter
from itertools import combinations, permutations
from math import gcd

from d403_signed import graceful, require
from d406_slots import labels, sweep


class Limit(Exception):
    """An orderly scientific guard."""


def numbers(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bitset(items):
    return sum(1 << i for i in set(items))


def initial_support(old, final, width):
    """Exact extendible row/column pairs in the ordered interval relaxation."""
    if len(old) != len(final):
        return None
    if any(not a <= w <= a + width for a, w in zip(old, final, strict=True)):
        return None
    support = {}
    for i, (a, w) in enumerate(zip(old, final, strict=True)):
        mask = 1 << w
        for j in range(i + 1, len(old)):
            if final[j] > a + width or final[j - 1] < old[j]:
                break
            mask |= 1 << final[j]
        for j in range(i - 1, -1, -1):
            if final[j] < a or final[j + 1] > old[j] + width:
                break
            mask |= 1 << final[j]
        support[a // 2] = mask
    return support


def slot_matching(rows):
    """Hall screen for group-to-rank projection only."""
    owner = {}

    def augment(group, seen):
        for rank in numbers(rows[group] & ~seen[0]):
            bit = 1 << rank
            if seen[0] & bit:
                continue
            seen[0] |= bit
            if rank not in owner or augment(owner[rank], seen):
                owner[rank] = group
                return True
        return False

    return all(augment(g, [0]) for g in sorted(rows, key=lambda g: (rows[g].bit_count(), g)))


def compile_mode(role, mode):
    model = role['model']
    m = len(model['pairs'])
    slots = {v: (g, int(v != model['even'][g]))
             for g, pair in enumerate(model['pairs']) for v in pair}
    old = {tuple(e): tuple(image) for e, image in mode['old']}
    old_names = {mode['image'][v]: slot for v, slot in slots.items()}
    holes = {v: j for j, v in enumerate(mode['inserted'])}
    new = tuple(tuple(e) for e in mode['new'])
    full_source = {tuple(e) for e in role['source']['edges']}
    full_target = {tuple(e) for e in role['target']['edges']}
    require(set(mode['image']) == set(slots) and len(old_names) == 2*m
            and not old_names.keys() & holes.keys()
            and old_names.keys() | holes.keys() == set(role['target']['vertices']),
            'Malformed physical vertex partition')
    require(set(old) <= full_source and not set(old.values()) & set(new)
            and len(set(old.values())) == len(old)
            and set(old.values()) | set(new) == full_target
            and all(image == tuple(sorted(mode['image'][v] for v in e)) for e, image in old.items()),
            'Malformed actual edge-owner partition')
    erased_matched = {g for g, pair in enumerate(model['pairs']) if tuple(sorted(pair)) not in old}
    neighbors = [[] for _ in range(m)]
    legs = [[] for _ in range(m)]
    hole_legs = []
    marks = set(erased_matched)
    erased_connector_count = 0
    for g, h, u, v in model['connectors']:
        parity = slots[u][1]
        require(parity == slots[v][1], 'Incorrect incidence phase')
        survive = tuple(sorted((u, v))) in old
        if not survive:
            marks.update((g, h))
            erased_connector_count += 1
        neighbors[g].append((h, parity, survive))
        neighbors[h].append((g, parity, survive))
    for u, v in new:
        if u in old_names:
            u, v = v, u
        require(u in holes, 'New owner lacks an inserted endpoint')
        if v in holes:
            hole_legs.append((holes[u], holes[v]))
        else:
            g, p = old_names[v]
            marks.add(g)
            legs[g].append((p, holes[u]))
    require(len(marks) <= len(holes) + erased_connector_count
            and len(new) == len(holes) + len(erased_matched) + erased_connector_count,
            'Unregistered marked scope')
    return dict(m=m, marks=marks, erased_matched=erased_matched, neighbors=neighbors,
                legs=legs, hole_legs=hole_legs, erased_connectors=erased_connector_count)


def geometry_stream(role, charge):
    """Disperse cuts deterministically, interleaving modes on every hole assignment."""
    k, n = role['k'], len(role['target']['vertices'])
    basis = []
    for holes in combinations(range(n), k):
        charge(transitions=1)
        basis.append(holes)
    step = max(1, len(basis) * 618 // 1000)
    while gcd(step, len(basis)) != 1:
        step += 1
    ordinal = 0
    for j in range(len(basis)):
        holes = basis[j * step % len(basis)]
        cuts = tuple(h - i for i, h in enumerate(holes))
        for assigned in permutations(holes):
            for mode_index in range(len(role['modes'])):
                charge(transitions=1)
                yield ordinal, mode_index, cuts, holes, assigned
                ordinal += 1


class Frame:
    """One cut and named assignment with a bounded, interruptible joint DFS."""

    def __init__(self, physical, geometry, lane, charge, forbidden, note):
        self.compiled = physical
        self.geometry = geometry
        self.lane = lane
        self.charge = charge
        self.forbidden = forbidden
        self.note = note
        self.m = physical['m']
        self.ranks = [-1] * self.m
        self.marked = set(physical['marks'])
        self.erased = physical['erased_matched']
        self.scope = {'geometry': list(geometry), 'stack': [], 'visited': 0, 'frames': 0}
        self.difference_rows = []
        self.support = None
        self.forced_defect = None

    def setup(self):
        _, _, cuts, holes, assigned = self.geometry
        m = self.m
        b = 2*m - 1
        self.width = sum(0 < c <= b for c in cuts)
        self.k = len(holes)
        self.charge(transitions=8*m*m + 3*m, differences=2*m*(m-1) + m + len(self.compiled['hole_legs']))
        stretch = tuple(r for r in range(b+1+self.k) if r not in holes)
        self.rank_values = (stretch[::2], tuple(stretch[b-2*i] for i in range(m)))
        self.radial = tuple(1 << abs(x-y) for x, y in zip(*self.rank_values, strict=True))
        self.radial_full = bitset(x.bit_length() - 1 for x in self.radial)
        require(self.radial_full.bit_count() == m, 'Nonnested mandatory palette')
        self.difference_rows = tuple(tuple(tuple(0 if i == j else 1 << abs(x-y)
                                             for j, y in enumerate(line))
                                       for i, x in enumerate(line))
                                     for line in self.rank_values)
        self.phase_support = []
        for matrix in self.difference_rows:
            mask = 0
            for row in matrix:
                for payment in row:
                    mask |= payment
            self.phase_support.append(mask)
        self.assigned = assigned
        self.full_weights = (1 << (b+self.k+1)) - 2
        self.full_slots = (1 << m) - 1
        initial = 0
        for x, y in self.compiled['hole_legs']:
            payment = 1 << abs(assigned[x]-assigned[y])
            if initial & payment:
                self.note('restored-collision', self.scope)
                return None
            initial |= payment
        return initial

    def mandatory(self, group=-1, rank=-1):
        values = [(rank if g == group else self.ranks[g]) for g in self.erased]
        if min(values, default=0) >= 0:
            return self.radial_full ^ sum(self.radial[i] for i in values)
        return 0

    def reject(self, reason, group, rank, owner=None, weight=None):
        self.note(reason, self.scope, None if owner is None else
                  dict(group=group, rank=rank, owner=owner, payment=weight))

    def excluded(self, group, rank, slots):
        if self.lane != 'G' or slots.bit_count() != 1:
            return False
        self.ranks[group] = rank
        reason = self.forbidden(tuple(self.ranks))
        self.ranks[group] = -1
        if reason:
            self.note(reason, self.scope, {'group':group,'rank':rank})
        return bool(reason)

    def extend(self, group, rank, target, old, repeated, marked_stage, record=False):
        self.charge(transitions=4+self.m+3*len(self.compiled['neighbors'][group])
                    +2*len(self.compiled['legs'][group]),
                    differences=sum(self.ranks[v] >= 0 for v, _, _ in self.compiled['neighbors'][group])
                    +(len(self.compiled['legs'][group]) if marked_stage else 0))
        if marked_stage:
            radial = self.mandatory(group, rank)
            if target & radial:
                return None
            for p, index in self.compiled['legs'][group]:
                pay = abs(self.rank_values[p][rank] - self.assigned[index])
                flag = 1 << pay
                if (target | radial) & flag:
                    if record:
                        self.reject('restored-or-mandatory-collision', group, rank, index, pay)
                    return None
                target |= flag
        else:
            radial = 0
        for host, p, survive in self.compiled['neighbors'][group]:
            i = self.ranks[host]
            if i < 0:
                continue
            d = abs(i-rank)
            old_flag = 1 << d
            if old & old_flag:
                if self.lane == 'G':
                    if record:
                        self.reject('old-connector-collision', group, rank, host, d)
                    return None
                repeated = True
            old |= old_flag
            if survive:
                flag = self.difference_rows[p][rank][i]
                if (target | radial) & flag or (not marked_stage and self.support is not None
                                                and not self.support.get(d, 0) & flag):
                    if record:
                        self.reject('retained-connector-relation', group, rank, host, flag.bit_length()-1)
                    return None
                target |= flag
        return target, old, repeated

    def mark_order(self, todo, slots, target, old, repeated):
        """Compare exact unary domains of unresolved marked groups."""
        options = []
        for g in sorted(todo):
            values = []
            for i in numbers(slots):
                self.scope['next'] = ['mark-domain',g,i]
                if self.excluded(g,i,slots):
                    continue
                ext = self.extend(g, i, target, old, repeated, True)
                if ext is not None:
                    values.append((i, ext))
            options.append((g, values))
        return min(options, key=lambda row: (len(row[1]), row[0] not in self.erased,
                                               -len(self.compiled['legs'][row[0]]), row[0]))

    def pin(self, todo, slots, target, old, repeated):
        self.scope['next'] = ['marked-node',sorted(todo)]
        self.charge(states=1, transitions=self.m)
        self.scope['visited'] += 1
        yield None
        if not todo:
            self.scope['next'] = ['full-mark-frame']
            self.charge(frames=1)
            self.scope['frames'] += 1
            yield from self.residual(slots, target, old, repeated)
            return
        g, values = self.mark_order(todo, slots, target, old, repeated)
        if not values:
            if slots.bit_count() > 1:
                for i in numbers(slots):
                    self.extend(g, i, target, old, repeated, True, record=True)
            self.note('marked-empty-domain', self.scope, {'group':g,'available':slots})
        for i, ext in values:
            self.ranks[g] = i
            self.scope['stack'].append(('marked', g, i))
            yield from self.pin(todo - {g}, slots ^ (1 << i), *ext)
            self.scope['stack'].pop()
            self.ranks[g] = -1

    def residual(self, slots, target, old, repeated):
        radial = self.mandatory()
        if target & radial:
            self.note('mandatory-overlap', self.scope, {'radial':radial,'paid':target})
            return
        target |= radial
        self.scope['next'] = ['numeric-transport']
        self.charge(transitions=4*self.m*self.m)
        residual_mask = self.full_weights ^ target
        final = list(numbers(residual_mask))
        phase_need = [0,0]
        for g,adj in enumerate(self.compiled['neighbors']):
            for h,p,survives in adj:
                if survives and g < h and (self.ranks[g] < 0 or self.ranks[h] < 0):
                    phase_need[p] += 1
        phase_capacity = [residual_mask & x for x in self.phase_support]
        phase_union = (phase_capacity[0] if phase_need[0] else 0) | (phase_capacity[1] if phase_need[1] else 0)
        if (residual_mask & ~phase_union or
            any(p.bit_count() < n for p,n in zip(phase_capacity,phase_need,strict=True))):
            self.note('connector-capacity',self.scope,{'need':phase_need,'available':phase_capacity,'residual':final})
            return
        if self.lane == 'G':
            base = [2*d for d in range(1, self.m) if not old & (1 << d)]
            self.support = initial_support(base, final, self.width)
            if self.support is None:
                self.note('interval-transport', self.scope, {'old':base,'residual':final})
                return
        elif self.width <= 1:
            if 1 in final:
                self.note('connector-cannot-pay-one', self.scope, {'residual':final})
                return
            survivors = [w // 2 for w in final]
            combined = list(numbers(old)) + survivors
            if not repeated and sorted(combined) == list(range(1, self.m)):
                self.note('forced-graceful', self.scope, {'old_half_weights':combined})
                return
        self.scope['residual'] = final
        # Only an exact rank projection. It leaves both connector palettes coupled.
        masks = {}
        for g in range(self.m):
            if self.ranks[g] < 0:
                domain = []
                for i in numbers(slots):
                    self.scope['next'] = ['Hall-domain',g,i]
                    if not self.excluded(g,i,slots) and self.extend(g,i,target,old,repeated,False) is not None:
                        domain.append(i)
                masks[g] = bitset(domain)
        if masks:
            self.scope['next'] = ['Hall-augment']
            self.charge(transitions=self.m**3)
            if not slot_matching(masks):
                self.note('rank-Hall', self.scope, {'domains':masks})
                self.scope.pop('residual', None)
                return
        yield from self.finish(slots, target, old, repeated)
        self.scope.pop('residual', None)

    def finish(self, slots, target, old, repeated):
        self.scope['next'] = ['residual-node']
        self.charge(states=1, transitions=8*self.m)
        self.scope['visited'] += 1
        yield None
        if not slots:
            require(target == self.full_weights, 'Wrong final literal resource cardinality')
            if self.lane == 'D' and not repeated:
                self.note('graceful-quotient-not-D', self.scope)
            else:
                yield tuple(self.ranks)
            return
        unresolved = [g for g in range(self.m) if self.ranks[g] < 0]
        def priority(g):
            neighbors = self.compiled['neighbors'][g]
            return (-sum(self.ranks[v] >= 0 for v, _, _ in neighbors), -len(neighbors), g)
        g = min(unresolved, key=priority)
        for i in numbers(slots):
            self.scope['stack'].append(('residual', g, i))
            self.scope['next'] = ['residual-candidate',g,i]
            if self.excluded(g,i,slots):
                self.scope['stack'].pop()
                continue
            ext = self.extend(g, i, target, old, repeated, False, record=True)
            if ext is not None:
                self.ranks[g] = i
                yield from self.finish(slots ^ (1 << i), *ext)
                self.ranks[g] = -1
            self.scope['stack'].pop()

    def solve(self):
        initial = self.setup()
        if initial is None:
            return
        if not self.width and self.compiled['erased_connectors'] == self.k and self.k % 4 in (2, 3):
            self.note('exterior-subdivision-parity', self.scope)
            return
        yield from self.pin(self.marked, self.full_slots, initial, 0, False)


def historical_filter(role, charge):
    m = len(role['model']['pairs'])
    charge(transitions=10*m*m*len(role['paths'])+m*len(role.get('historical_G',[])))
    families = [sweep(role['model'], path) for path in role['paths']] if role.get('sweeps_complete') else []
    known = {tuple(ranks) for ranks in role.get('historical_G', [])}

    def excluded(ranks):
        charge(transitions=1 + (m+1)*len(families))
        if ranks in known:
            return 'D407-identical-source'
        if any(all(ranks[g] in slots[g] if g in slots else ranks[g] == fixed[g]
                   for g in range(m)) for fixed, slots in families):
            return 'D406-complete-sweep'
        return None
    return excluded


def certificate(role, geometry, rank_vector, lane, charge):
    ordinal, mode_index, cuts, holes, assigned = geometry
    mode = role['modes'][mode_index]
    source = role['source']
    target = role['target']
    b = len(source['edges'])
    charge(checks=2, differences=len(source['edges'])+2*len(target['edges']),
           transitions=12 * len(target['edges']))
    f = labels(role['model'], dict(enumerate(rank_vector)))
    require(set(f) == set(source['vertices']) and sorted(f.values()) == list(range(b+1)),
            'Bad actual source alphabet')
    source_weights = [(u,v,abs(f[u]-f[v])) for u,v in source['edges']]
    mult = Counter(w for _,_,w in source_weights)
    missing = [w for w in range(1,b+1) if not mult[w]]
    repeats = {w:c for w,c in sorted(mult.items()) if c>1}
    require((lane == 'D') == bool(missing) and bool(missing) == bool(repeats),
            'Wrong exact quotient lane')
    F = [r for r in range(b+1+len(holes)) if r not in holes]
    g = {v:F[f[u]] for u,v in mode['image'].items()}
    g.update(zip(mode['inserted'], assigned, strict=True))
    graceful(target, g, role['target_id'])
    tw = [(u,v,abs(g[u]-g[v])) for u,v in target['edges']]
    by_edge = {(u,v):w for u,v,w in tw}
    prefixes=[]; count=0
    for w in range(1,b+1):
        count += mult[w]-1
        prefixes.append(count)
    matched = {tuple(sorted(pair)) for pair in role['model']['pairs']}
    radial = [by_edge[tuple(e)] for original,e in mode['old'] if tuple(original) in matched]
    restored = [by_edge[tuple(e)] for e in mode['new']]
    residual = sorted(set(range(1,len(tw)+1)) - set(radial) - set(restored))
    old_values = {(u,v):w for u,v,w in source_weights}
    connectors = [(e,old_values[tuple(old)]//2,by_edge[tuple(e)])
                  for old,e in mode['old'] if tuple(old) not in matched]
    retained = {tuple(old) for old,_ in mode['old']}
    erased = [(e,w) for e,w in old_values.items() if e not in retained]
    return dict(ordinal=ordinal,mode=mode_index,cuts=cuts,holes=holes,assignment=assigned,
                quotient_ranks=rank_vector,source_labels=f,target_labels=g,source_weights=source_weights,
                target_weights=tw,missing=missing,repeats=repeats,prefix=prefixes,
                radial=radial,restored=restored,residual=residual,connectors=connectors,erased=erased,
                relation=dict(phase=role['model']['even'],ranks_stretched=F,
                              interior_width=sum(0<c<=b for c in cuts)),
                marked={str(i):rank_vector[i] for i in sorted(compile_mode(role,mode)['marks'])},
                provenance='joint complementary rank selection')
