"""Fixed D436 controls and small independent permutation oracles."""

from copy import deepcopy
from itertools import permutations
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]

from d435_inputs import literal_shell, stock_operand
from d436_selector import allocate, donor_ranks, fixed_payment_set, noncrossing_counts, prepare
from d436_worker import run_row
from lcl.verify import verify_certificate, verify_graph


def graph(vertices, edges):
    return {'vertices': list(vertices), 'edges': [list(e) for e in edges]}


def fixture(profile, directs, stock, n, donor, port, labels, gap, *, hub='hub'):
    shell = literal_shell(profile, directs)
    source = stock_operand('fixture', shell, stock, n)
    inner = graph(labels, [(hub, v) for v in labels if v != hub])
    outer = shell['graph']
    original = graph(outer['vertices']+inner['vertices'],
                     outer['edges']+inner['edges']+[[donor, port]])
    frame = dict(id='fixture', lane='A', outer_graph=outer, inner_graph=inner, donor=donor, port=port,
                 bridge=[donor, port], inner_labels=labels, port_rank=labels[port], gap=gap,
                 spine=shell['spine'], banks=source['shell']['banks'], stock=list(stock),
                 auxiliary_graph=source['sweep']['graph'], aux_labels=source['sweep']['labels'],
                 source_names=source['source_names'], prior=None)
    return original, frame


def complement(frame):
    result = deepcopy(frame)
    m = len(frame['outer_graph']['edges'])
    n = len(frame['inner_graph']['vertices'])
    result['aux_labels'] = {u: m-x for u, x in frame['aux_labels'].items()}
    result['inner_labels'] = {v: n-1-y for v, y in frame['inner_labels'].items()}
    result['gap'] = m+1-frame['gap']
    result['port_rank'] = n-1-frame['port_rank']
    for bank in result['banks']:
        bank['h'] = m-bank['h']
        bank['tau'] *= -1
        bank['ranks'] = {k: m-x for k, x in bank['ranks'].items()}
    return result


def oracle(original, f):
    """Enumerate literal labels with only the frozen bank/host restrictions."""
    fixed = {u: f['aux_labels'][u] for u in f['spine']}
    off_spine = sorted(set(f['outer_graph']['vertices'])-fixed.keys())
    remaining = set(range(len(f['outer_graph']['vertices'])))-set(fixed.values())
    domains = {u: tuple(bank['ranks'].values()) for bank in f['banks']
               for u in [*bank['branches'], *bank['directs']]}
    gap, n = f['gap'], len(f['inner_graph']['vertices'])
    for ranks in permutations(sorted(remaining)):
        outer = fixed | dict(zip(off_spine, ranks, strict=True))
        if any(outer[u] not in available for u, available in domains.items()):
            continue
        labels = {u: rank if rank < gap else rank+n for u, rank in outer.items()}
        labels.update({v: gap+y for v, y in f['inner_labels'].items()})
        if abs(labels[f['donor']]-labels[f['port']]) != n:
            continue
        if sorted(abs(labels[u]-labels[v]) for u, v in original['edges']) == list(range(1, len(original['vertices']))):
            return True
    return False


class FixedControls(unittest.TestCase):
    def search(self, original, f):
        charged = [0, 0]

        def tick(ops, states=0):
            charged[0] += ops
            charged[1] += states
            self.assertLessEqual(charged[0], 5_000_000)
            self.assertLessEqual(charged[1], 100_000)

        return allocate(original, f, tick)

    def test_leaf_nonfacing_return_and_complement(self):
        original, f = fixture(((), (), (), ()), (0, 0, 0, 0), (0, 0, 0, 0),
                              3, 's1', 'port', {'hub': 0, 'port': 1, 'w': 2}, 2)
        result, _ = self.search(original, f)
        self.assertTrue(result['original_check']['valid'])
        self.assertEqual(result['labels']['hub'], 2)
        self.assertEqual(result['donor_rank'], 0)
        self.assertTrue(all((result['labels'][u] < 3) != (result['labels'][v] < 3)
                            for u, v in original['edges']))
        reverse, _ = self.search(original, complement(f))
        self.assertEqual(reverse['labels'], {u: len(original['edges'])-x for u, x in result['labels'].items()})
        bad = deepcopy(f)
        bad.update(port='hub', bridge=['s1', 'hub'], port_rank=1,
                   inner_labels={'hub': 1, 'port': 0, 'w': 2})
        wrong = graph(original['vertices'], [e for e in original['edges'] if e != ['s1', 'port']]
                      + [['s1', 'hub']])
        with self.assertRaisesRegex(ValueError, 'declared graceful star'):
            self.search(wrong, bad)

    def test_singleton_and_endpoint_gaps(self):
        for gap, labels in ((0, {'hub': 0, 'x': 1, 'y': 2}), (1, {'hub': 2, 'x': 1, 'y': 0}),
                            (1, {'hub': 0})):
            with self.subTest(gap=gap, order=len(labels)):
                original, f = fixture(((),), (0,), (0,), len(labels), 's0', 'hub', labels, gap)
                result, _ = self.search(original, f)
                self.assertEqual(result['payments'], [])
                self.assertTrue(result['original_check']['valid'])

    def test_authorized_marked_terminal_and_changed_owner(self):
        donor = 't:0:0:1'
        original, f = fixture(((2,), (), (2,)), (0, 0, 0), (0, 4, 0),
                              3, donor, 'port', {'hub': 0, 'port': 1, 'w': 2}, 6)
        result, _ = self.search(original, f)
        self.assertEqual(result['outer_labels'][donor], 4)
        self.assertEqual(set(donor_ranks(8, 3, 6, 1)), {4, 7})
        bad = deepcopy(f)
        bad['donor'] = 't:0:0:0'
        with self.assertRaisesRegex(ValueError, 'actual bridge'):
            self.search(original, bad)
        malformed = deepcopy(original)
        malformed['edges'][-1] = ['s1', 'port']
        with self.assertRaisesRegex(ValueError, 'actual bridge'):
            self.search(malformed, f)
        wrong_stock = deepcopy(f)
        wrong_stock['stock'][0] += 1
        with self.assertRaisesRegex(ValueError, 'bank counts'):
            self.search(original, wrong_stock)
        wrong_polarity = deepcopy(f)
        wrong_polarity['banks'][0]['tau'] *= -1
        with self.assertRaisesRegex(ValueError, 'offset or polarity'):
            self.search(original, wrong_polarity)

    def test_descending_recurrence_and_moved_payment_collision(self):
        self.assertEqual(noncrossing_counts(4, 2, [2, 3, 3, 4]), {4: 0, 3: 1, 2: 0, 1: 0})
        self.assertIsNone(noncrossing_counts(4, 2, [2, 2, 3, 4]))
        self.assertEqual(noncrossing_counts(0, 1, []), {})
        # Generic adverse, nonnested fixed ranks. The valid D330 fixed spans nest.
        self.assertEqual(fixed_payment_set([(0, 3), (3, 7)], 7, 1, 4), {2, 4})
        self.assertIsNone(fixed_payment_set([(0, 3), (3, 7)], 7, 1, 2))
        original, f = fixture(((), (), ()), (0, 0, 0), (0, 0, 0),
                              2, 's2', 'hub', {'hub': 0, 'x': 1}, 3)
        result, reason = self.search(original, f)
        self.assertIsNone(result)
        self.assertEqual(reason, 'FIXED_SPINE_PAYMENTS')

    def test_retained_strict_and_constructed_facing(self):
        # Exact M02:z0:N1 literal D435 witness, checked without reallocating it.
        hub = 'inner:M02:z0:N1:hub'
        original, f = fixture(((2, 2), (1,)), (0, 0), (3, 2), 1,
                              's1', hub, {hub: 0}, 6, hub=hub)
        outer = {'b:0:0': 1, 'b:0:1': 0, 'b:1:0': 7, 's0': 9, 's1': 5,
                 't:0:0:0': 3, 't:0:0:1': 8, 't:0:1:0': 4, 't:0:1:1': 6, 't:1:0:0': 2}
        geometry = prepare(original, f, lambda *_: None)
        self.assertTrue(all(outer[v] == r for v, r in geometry.initial.items()))
        self.assertTrue(all(outer[v] in geometry.ranks[h] for v, h, _ in geometry.fixed_names))
        actual = verify_certificate(original, {v: r+int(r >= 6) for v, r in outer.items()} | {hub: 6})
        self.assertTrue(actual['valid'])
        self.assertEqual(actual['graph_digest'], 'd0cc4172491405d8a60ad993fab9a558e286508a07857f3fd4629bdadf4ffaba')
        rows = [(outer[u], outer[v]) for u, v in f['outer_graph']['edges']]
        self.assertEqual(sum((x < 6) == (y < 6) for x, y in rows), 2)
        self.assertEqual(fixed_payment_set(rows, 9, 1, 6), set(range(1, 10)))
        actual, facing = fixture(((), (), ()), (0, 0, 0), (0, 0, 0),
                                  2, 's2', 'hub', {'hub': 1, 'x': 0}, 2)
        found, _ = self.search(actual, facing)
        self.assertFalse(found['strict'])
        self.assertTrue(found['original_check']['valid'])

    def test_exact_small_oracle(self):
        cases = 0
        for stock in ([0, 2], [1, 1], [2, 0]):
            original, f = fixture(((1,), (1,)), (0, 0), stock,
                                  2, 't:0:0:0', 'hub', {'hub': 1, 'x': 0}, 0)
            self.assertTrue(verify_graph(original)['valid'])
            for gap in range(len(f['outer_graph']['vertices'])+1):
                f['gap'] = gap
                for geometry in (f, complement(f)):
                    witness, _ = self.search(original, geometry)
                    self.assertEqual(witness is not None, oracle(original, geometry))
                    cases += 1
        self.assertEqual(cases, 42)

    def test_first_positive_caps_carry_and_unvisited(self):
        original, f = fixture(((), (), (), ()), (0, 0, 0, 0), (0, 0, 0, 0),
                              3, 's1', 'port', {'hub': 0, 'port': 1, 'w': 2}, 2)
        row = dict(key='FIXTURE:tiny', original_graph=original, original_digest=verify_graph(original)['graph_digest'],
                   lanes={'A': [f | {'id': 'historical', 'prior': {'status': 'UNVISITED'}},
                                f | {'id': 'a'}, f | {'id': 'b'}],
                          'B': [f | {'id': 'c', 'lane': 'B', 'gap': 0}]})
        budget = {'primitives': 500_000, 'states': 1_000, 'frames': 4}
        fixture_result = run_row(row, budget)
        self.assertEqual([v['status'] for v in fixture_result['lanes']['A']['frames']],
                         ['CARRIED', 'POSITIVE', 'UNVISITED'])
        self.assertEqual(fixture_result['lanes']['B']['status'], 'EXHAUSTED_CHANGED_SCOPE')
        capped = run_row(row, budget, frame_limits={'primitives': 11_000, 'states': 10})
        self.assertEqual(capped['lanes']['A']['status'], 'INCOMPLETE')
        self.assertEqual(capped['lanes']['A']['frames'][1]['status'], 'INCOMPLETE')
        self.assertGreater(capped['lanes']['A']['frames'][1]['spent']['primitives'], 0)
        one = run_row(row, budget | {'frames': 1})
        self.assertEqual(one['spent']['frames'], 1)
        self.assertEqual(one['lanes']['B']['status'], 'INCOMPLETE')
        self.assertEqual(one['lanes']['B']['frames'][0]['status'], 'UNVISITED')
