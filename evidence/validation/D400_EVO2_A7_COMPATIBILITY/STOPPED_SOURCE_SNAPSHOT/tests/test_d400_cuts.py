"""Independent literal-complement fixtures for the D400 cut kernel only."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import combinations_with_replacement, permutations
import unittest
from unittest.mock import patch

from lcl.verify import verify_certificate, verify_graph
from tools.d400_cuts import CutIndex, Placement


PATH = [("a", "b"), ("b", "c")]
PATH_LABELS = {"a": 0, "b": 2, "c": 1}
ARM = [("b", "x"), ("x", "y")]


def fixture(labels, old_edges, restored_edges):
    graph = {
        "vertices": sorted(set(labels) | {v for edge in restored_edges for v in edge}),
        "edges": [*old_edges, *restored_edges],
    }
    removed = tuple(v for v in graph["vertices"] if v not in labels)
    return graph, removed, labels


FIXTURES = (
    fixture(PATH_LABELS, PATH, [("b", "x")]),
    fixture(PATH_LABELS, PATH, [("c", "x")]),
    fixture(PATH_LABELS, PATH, [("b", "x"), ("b", "y")]),
    fixture(PATH_LABELS, PATH, [("a", "x"), ("a", "y")]),
    fixture(PATH_LABELS, PATH, [("a", "x"), ("c", "y")]),
    fixture(PATH_LABELS, PATH, ARM),
    fixture({"b": 0, "a": 1, "c": 2}, PATH, ARM),
    fixture(dict(zip("abcde", (1, 4, 0, 2, 3))), list(zip("abcd", "bcde")), [("a", "x")]),
    fixture({"a": 0}, [], [("a", "x")]),
    fixture({"a": 0}, [], [("a", "x"), ("a", "y")]),
    fixture({"a": 0}, [], [("a", "x"), ("x", "y")]),
)


def build(case):
    graph, removed, labels = case
    digest = verify_graph(graph)["graph_digest"]
    return CutIndex(graph, removed, labels, expected_graph_digest=digest)


def direct_menu(case):
    """Build old positions by the sorted complement and use the unchanged checker."""
    graph, removed, labels = case
    maximum = len(graph["edges"])
    digest = verify_graph(graph)["graph_digest"]
    for cuts in combinations_with_replacement(range(len(labels) + 1), len(removed)):
        holes = tuple(c + i for i, c in enumerate(cuts))
        kept_ranks = [i for i in range(maximum + 1) if i not in holes]
        kept_labels = {v: kept_ranks[rank] for v, rank in labels.items()}
        old_weights = [abs(kept_labels[u] - kept_labels[v]) for u, v in graph["edges"]
                       if u in kept_labels and v in kept_labels]
        missing = None
        if len(old_weights) == len(set(old_weights)):
            missing = tuple(w for w in range(1, maximum + 1) if w not in old_weights)
        for names in permutations(sorted(removed)):
            target = {**kept_labels, **dict(zip(names, holes))}
            valid = verify_certificate(graph, target, digest)["valid"]
            yield Placement(cuts, names), holes, missing, target if valid else None


class TestCutIndex(unittest.TestCase):
    def test_all_fixed_outcomes_against_direct_checker(self):
        totals = [0, 0]
        for i, case in enumerate(FIXTURES):
            with self.subTest(fixture=i):
                selector = build(case)
                actual = list(selector.sweep())
                expected = list(direct_menu(case))
                self.assertEqual(len(actual), selector.legal_assignment_count)
                for ordinal, (result, receipt) in enumerate(zip(actual, expected, strict=True)):
                    placement, holes, missing, labels = receipt
                    self.assertEqual((result.ordinal, result.placement, result.holes), (ordinal, placement, holes))
                    self.assertEqual(result.missing_weights, missing)
                    self.assertEqual(result.labels, labels)
                    self.assertEqual(result.status == "positive", labels is not None)
                    self.assertEqual(result.status == "retained_collision", missing is None)
                    totals[0] += 1
                    totals[1] += labels is not None
        self.assertEqual(totals, [128, 39])

    def test_ready_rank_uses_actual_parent_and_named_order(self):
        siblings = {x.placement: x for x in build(FIXTURES[2]).sweep()}
        result = siblings[Placement((1, 1), ("x", "y"))]
        self.assertEqual(result.status, "positive")
        checks = next(a for a in result.host_alternatives if all(h.ready for h in a))
        self.assertEqual([(h.leaf_or_middle, h.parent, h.old_rank, h.weight) for h in checks],
                         [("x", "b", 2, 3), ("y", "b", 2, 2)])
        arm = {x.placement: x for x in build(FIXTURES[5]).sweep()}
        self.assertEqual(arm[Placement((0, 3), ("x", "y"))].arm_inner_weight, 4)
        self.assertEqual(arm[Placement((0, 3), ("x", "y"))].status, "positive")
        self.assertEqual(arm[Placement((0, 3), ("y", "x"))].status, "host_reject")
        self.assertEqual(arm[Placement((1, 1), ("x", "y"))].status, "inner_weight_reject")

    def test_literal_history_binds_map_original_deletion_and_slot_order(self):
        selector = build(FIXTURES[5])
        prior = Placement((0, 3), ("x", "y"))
        reverse = Placement((0, 3), ("y", "x"))
        history = {selector.identity: frozenset({prior})}
        expected = {r.placement: r for r in selector.sweep()}
        visited = {r.placement: r for r in selector.sweep(history)}
        self.assertEqual(visited[prior].status, "historical")
        self.assertIsNone(visited[prior].missing_weights)
        self.assertIsNone(visited[prior].labels)
        self.assertEqual(visited[reverse], expected[reverse])
        self.assertEqual(sum(r.status == "historical" for r in visited.values()), 1)
        graph, removed, labels = FIXTURES[5]
        complemented = {v: max(labels.values()) - rank for v, rank in labels.items()}
        different_map = build((graph, removed, complemented))
        self.assertNotIn("historical", [r.status for r in different_map.sweep(history)])
        changed_parent = build(fixture(labels, PATH, [("c", "x"), ("x", "y")]))
        self.assertNotIn("historical", [r.status for r in changed_parent.sweep(history)])
        changed_deletion = replace(selector.identity, removed=("a", "x"))
        self.assertEqual(list(selector.sweep({changed_deletion: frozenset({prior})})), list(selector.sweep()))

    def test_complete_history_row_has_no_fresh_arithmetic_or_checker_hit(self):
        selector = build(FIXTURES[6])
        rows = [r.placement for r in selector.sweep(first_row=1, stop_row=2)]
        with patch("tools.d400_cuts._Spectrum.missing", side_effect=AssertionError("unexpected evaluation")):
            with patch("tools.d400_cuts.verify_certificate", side_effect=AssertionError("unexpected checker")):
                reused = list(selector.sweep({selector.identity: frozenset(rows)}, first_row=1, stop_row=2))
        self.assertEqual([r.placement for r in reused], rows)
        self.assertTrue(all(r.status == "historical" for r in reused))

    def test_reject_invalid_historical_placement_and_boolean_ranks(self):
        selector = build(FIXTURES[5])
        for placement in (Placement((1, 0), ("x", "y")), Placement((0, 1), ("x", "z")),
                          Placement((1,), ("x",)), Placement((0, 4), ("x", "y"))):
            with self.subTest(placement=placement), self.assertRaises(ValueError):
                list(selector.sweep({selector.identity: frozenset({placement})}))
        with self.assertRaises(ValueError):
            Placement((False, 1), ("x", "y"))
        with self.assertRaises(ValueError):
            replace(selector.identity, ranks=(False, 1, 2))

    def test_partitions_preserve_complete_ordinals_and_results(self):
        for case in (FIXTURES[0], FIXTURES[4], FIXTURES[7]):
            selector = build(case)
            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(lambda r: list(selector.sweep(first_row=r, stop_row=r + 1)), i)
                        for i in range(selector.row_count)]
            observed = [outcome for job in jobs for outcome in job.result()]
            self.assertEqual(observed, list(selector.sweep()))
            self.assertEqual(list(selector.sweep(first_row=selector.row_count)), [])
            with self.assertRaises(ValueError):
                list(selector.sweep(first_row=-1))
            with self.assertRaises(ValueError):
                list(selector.sweep(stop_row=selector.row_count + 1))

    def test_named_source_target_identity_and_checker_fail_closed(self):
        graph, removed, labels = FIXTURES[0]
        with self.assertRaisesRegex(ValueError, "frozen checker identity"):
            CutIndex(graph, removed, labels, expected_graph_digest="0" * 64)
        with self.assertRaisesRegex(ValueError, "actual retained tree"):
            build((graph, ("b",), labels))
        with self.assertRaisesRegex(ValueError, "actual retained tree"):
            build((graph, removed, {"a": 0, "b": 1, "c": 2}))
        with self.assertRaisesRegex(ValueError, "actual retained tree"):
            build((graph, removed, {"a": False, "b": 2, "c": 1}))
        endpoint = build(fixture(PATH_LABELS, PATH, [("a", "x")]))
        with patch("tools.d400_cuts.verify_certificate", return_value={"valid": False, "errors": ["forced"]}):
            with self.assertRaisesRegex(ArithmeticError, "named target checker rejected"):
                list(endpoint.sweep(first_row=3, stop_row=4))

    def test_order_96_legal_ceiling_without_search(self):
        labels = {"host": 0, **{f"leaf-{rank}": rank for rank in range(1, 94)}}
        retained = [("host", name) for name in labels if name != "host"]
        selector = build(fixture(labels, retained, [("host", "x"), ("host", "y")]))
        self.assertEqual(selector.legal_assignment_count, 96 * 95)


if __name__ == "__main__":
    unittest.main()
