"""D400 exact fixed-source cut kernel. No source search, archive I/O, or release."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from copy import deepcopy
from dataclasses import dataclass
from math import isqrt

from lcl.verify import verify_certificate, verify_graph


Edge = tuple[str, str]


@dataclass(frozen=True)
class SourceIdentity:
    """Full named equality for a previously verified, transported source map."""

    original_graph_digest: str
    vertices: tuple[str, ...]
    edges: tuple[Edge, ...]
    removed: tuple[str, ...]
    ranks: tuple[int, ...]

    def __post_init__(self):
        if type(self.ranks) is not tuple or any(type(rank) is not int for rank in self.ranks):
            raise ValueError("Source identity ranks must be exact integers in a tuple")


@dataclass(frozen=True)
class Placement:
    cuts: tuple[int, ...]
    slot_names: tuple[str, ...]

    def __post_init__(self):
        if type(self.cuts) is not tuple or any(type(cut) is not int for cut in self.cuts):
            raise ValueError("Cuts must be exact integers in a tuple")
        if type(self.slot_names) is not tuple or any(type(name) is not str for name in self.slot_names):
            raise ValueError("Slots must contain literal names in a tuple")


@dataclass(frozen=True)
class EdgeInterval:
    edge: Edge
    lower: int
    upper: int


@dataclass(frozen=True)
class HostCheck:
    slot: int
    leaf_or_middle: str
    parent: str
    weight: int
    old_rank: int
    admissible_ranks: tuple[int, ...]

    @property
    def ready(self) -> bool:
        return self.old_rank in self.admissible_ranks


@dataclass(frozen=True)
class Outcome:
    ordinal: int
    placement: Placement
    holes: tuple[int, ...]
    status: str
    missing_weights: tuple[int, ...] | None = None
    host_alternatives: tuple[tuple[HostCheck, ...], ...] = ()
    arm_inner_weight: int | None = None
    labels: dict[str, int] | None = None


class _Spectrum:
    def __init__(self, edges: tuple[EdgeInterval, ...], maximum: int, cuts: tuple[int, ...]):
        self.weights = [
            edge.upper - edge.lower + sum(edge.lower < cut <= edge.upper for cut in cuts)
            for edge in edges
        ]
        self.histogram = [0] * (maximum + 1)
        for weight in self.weights:
            self.histogram[weight] += 1
        self.collisions = sum(count > 1 for count in self.histogram)
        self.zero_sum = sum(w for w in range(1, maximum + 1) if not self.histogram[w])
        self.zero_squares = sum(w * w for w in range(1, maximum + 1) if not self.histogram[w])

    def _change(self, weight: int, delta: int) -> None:
        before = self.histogram[weight]
        after = before + delta
        self.histogram[weight] = after
        self.collisions += (after > 1) - (before > 1)
        zero_delta = (after == 0) - (before == 0)
        self.zero_sum += weight * zero_delta
        self.zero_squares += weight * weight * zero_delta

    def move(self, incidences: tuple[tuple[int, int], ...]) -> None:
        for edge, delta in incidences:
            before = self.weights[edge]
            after = before + delta
            self._change(before, -1)
            self._change(after, 1)
            self.weights[edge] = after

    def missing(self, size: int) -> tuple[int, ...] | None:
        if self.collisions:
            return None
        total = self.zero_sum
        maximum = len(self.histogram) - 1
        if size == 1:
            if 1 <= total <= maximum and self.histogram[total] == 0:
                return (total,)
        else:
            square = 2 * self.zero_squares - total * total
            if square > 0:
                difference = isqrt(square)
                smaller, larger = (total - difference) // 2, (total + difference) // 2
                if (difference * difference == square and (total - difference) % 2 == 0
                        and 1 <= smaller < larger <= maximum
                        and self.histogram[smaller] == self.histogram[larger] == 0):
                    return smaller, larger
        raise ArithmeticError("Indexed missing-weight invariant failed")


def _old_candidates(hole: int, weight: int, holes: tuple[int, ...], maximum: int) -> tuple[int, ...]:
    return tuple(
        expanded - sum(vacancy < expanded for vacancy in holes)
        for expanded in (hole - weight, hole + weight)
        if 0 <= expanded <= maximum and expanded not in holes
    )


class CutIndex:
    """Sweep an independently supplied map on the exact actual retained names.

    The caller freezes the original's checker digest and establishes independent
    source lineage. History is supplied separately as verified full-key buckets.
    No tuple is suppressed on a partial key or a solver context alone.
    """

    def __init__(
        self,
        original: dict,
        removed: Iterable[str],
        source_labels: dict[str, int],
        *,
        expected_graph_digest: str,
    ):
        self._original = deepcopy(original)
        report = verify_graph(self._original)
        if not report["valid"]:
            raise ValueError(f"Invalid named original: {report['errors']}")
        digest = report["graph_digest"]
        if type(expected_graph_digest) is not str or expected_graph_digest.lower() != digest:
            raise ValueError("Original graph differs from the frozen checker identity")
        vertices = tuple(sorted(self._original["vertices"]))
        edges = tuple(sorted(tuple(sorted(edge)) for edge in self._original["edges"]))
        removed_names = tuple(removed)
        if (len(removed_names) not in (1, 2)
                or any(type(v) is not str for v in removed_names)
                or len(set(removed_names)) != len(removed_names)):
            raise ValueError("A deletion needs one or two distinct actual names")
        deleted = frozenset(removed_names)
        if not deleted < set(vertices):
            raise ValueError("Deletion must leave a nonempty actual retained tree")
        self._size = len(deleted)
        self._maximum = report["m"]
        self._old_names = tuple(v for v in vertices if v not in deleted)
        old_edges = tuple(edge for edge in edges if deleted.isdisjoint(edge))
        retained = {"vertices": list(self._old_names), "edges": list(old_edges)}
        labels = deepcopy(source_labels)
        source = verify_certificate(retained, labels)
        if not source["valid"]:
            raise ValueError(f"Supplied map is not graceful on the actual retained tree: {source['errors']}")
        self._retained_labels = labels
        self._parents = {}
        inner_edges = []
        for u, v in edges:
            if u in deleted and v in deleted:
                inner_edges.append((u, v))
            elif u in deleted or v in deleted:
                new, parent = (u, v) if u in deleted else (v, u)
                if new in self._parents:
                    raise ValueError("A deleted name has multiple retained parents")
                self._parents[new] = parent
        if inner_edges:
            if self._size != 2 or len(inner_edges) != 1 or len(self._parents) != 1:
                raise ValueError("Expected exactly one actual terminal arm")
            self._middle = next(iter(self._parents))
        else:
            if set(self._parents) != deleted:
                raise ValueError("Expected an actual leaf or two actual leaves")
            self._middle = None

        ordered_deleted = tuple(sorted(deleted))
        self._slots = (ordered_deleted,)
        if self._size == 2:
            self._slots += (ordered_deleted[::-1],)
        self.identity = SourceIdentity(
            digest, vertices, edges, ordered_deleted, tuple(labels[v] for v in self._old_names)
        )
        intervals = [EdgeInterval(edge, *sorted(labels[v] for v in edge)) for edge in old_edges]
        self.intervals = tuple(sorted(intervals, key=lambda edge: edge.upper - edge.lower))
        incidence = [[] for _ in self._old_names]
        for i, edge in enumerate(self.intervals):
            incidence[edge.lower].append((i, 1))
            incidence[edge.upper].append((i, -1))
        self._incidence = tuple(tuple(row) for row in incidence)

    @property
    def row_count(self) -> int:
        return len(self._old_names) + 1

    @property
    def legal_assignment_count(self) -> int:
        rows = self.row_count
        return rows if self._size == 1 else rows * (rows + 1)

    def _history_bucket(self, history: Mapping[SourceIdentity, frozenset[Placement]] | None) -> frozenset[Placement]:
        if history is None:
            return frozenset()
        bucket = history.get(self.identity, frozenset())
        if type(bucket) is not frozenset:
            raise ValueError("Historical placements must be supplied in a frozen exact-key bucket")
        for placement in bucket:
            if (type(placement) is not Placement or len(placement.cuts) != self._size
                    or not all(0 <= cut < self.row_count for cut in placement.cuts)
                    or tuple(sorted(placement.cuts)) != placement.cuts
                    or placement.slot_names not in self._slots):
                raise ValueError("Invalid historical placement for this exact source identity")
        return bucket

    def _check_host(self, slot: int, name: str, weight: int, holes: tuple[int, ...]) -> HostCheck:
        parent = self._parents[name]
        ranks = _old_candidates(holes[slot], weight, holes, self._maximum)
        return HostCheck(slot, name, parent, weight, self._retained_labels[parent], ranks)

    def _outcome(
        self, ordinal: int, placement: Placement, holes: tuple[int, ...], missing: tuple[int, ...]
    ) -> Outcome:
        names = placement.slot_names
        inner = None
        if self._middle is not None:
            inner = holes[1] - holes[0]
            if inner not in missing:
                return Outcome(ordinal, placement, holes, "inner_weight_reject", missing, arm_inner_weight=inner)
            slot = names.index(self._middle)
            weight = missing[1] if inner == missing[0] else missing[0]
            alternatives = ((self._check_host(slot, self._middle, weight, holes),),)
        else:
            orders = (missing,) if self._size == 1 else (missing, missing[::-1])
            alternatives = tuple(
                tuple(self._check_host(i, name, weights[i], holes) for i, name in enumerate(names))
                for weights in orders
            )
        if not any(all(check.ready for check in checks) for checks in alternatives):
            return Outcome(ordinal, placement, holes, "host_reject", missing, alternatives, inner)
        labels = {
            name: rank + sum(cut <= rank for cut in placement.cuts)
            for name, rank in self._retained_labels.items()
        }
        labels.update(zip(names, holes, strict=True))
        report = verify_certificate(self._original, labels, self.identity.original_graph_digest)
        if not report["valid"]:
            raise ArithmeticError(f"Unchanged named target checker rejected indexed positive: {report['errors']}")
        return Outcome(ordinal, placement, holes, "positive", missing, alternatives, inner, labels)

    def _assignments(
        self, cuts: tuple[int, ...], first_ordinal: int, spectrum: _Spectrum, historical: frozenset[Placement]
    ) -> Iterator[Outcome]:
        holes = tuple(cut + i for i, cut in enumerate(cuts))
        placements = tuple(Placement(cuts, names) for names in self._slots)
        missing = spectrum.missing(self._size) if any(p not in historical for p in placements) else None
        for ordinal, placement in enumerate(placements, first_ordinal):
            if placement in historical:
                yield Outcome(ordinal, placement, holes, "historical")
            elif missing is None:
                yield Outcome(ordinal, placement, holes, "retained_collision")
            else:
                yield self._outcome(ordinal, placement, holes, missing)

    def sweep(
        self,
        history: Mapping[SourceIdentity, frozenset[Placement]] | None = None,
        *,
        first_row: int = 0,
        stop_row: int | None = None,
    ) -> Iterator[Outcome]:
        """Yield a stable ordinal for each raw legal placement in a half-open row range.

        Historical outcomes carry no recomputed verdict, missing weights or labels.
        Row range ownership and charging are responsibilities of the caller.
        """
        rows = self.row_count
        stop = rows if stop_row is None else stop_row
        if type(first_row) is not int or type(stop) is not int or not 0 <= first_row <= stop <= rows:
            raise ValueError("Invalid half-open cut row range")
        historical = self._history_bucket(history)
        if first_row == stop:
            return
        if self._size == 1:
            spectrum = _Spectrum(self.intervals, self._maximum, (first_row,))
            for cut in range(first_row, stop):
                yield from self._assignments((cut,), cut, spectrum, historical)
                if cut + 1 < stop:
                    spectrum.move(self._incidence[cut])
        else:
            for first in range(first_row, stop):
                spectrum = _Spectrum(self.intervals, self._maximum, (first, first))
                ordinal = first * (2 * rows - first + 1)
                for second in range(first, rows):
                    yield from self._assignments((first, second), ordinal, spectrum, historical)
                    if second + 1 < rows:
                        spectrum.move(self._incidence[second])
                    ordinal += 2
