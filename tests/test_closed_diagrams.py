from fractions import Fraction as Q
from itertools import product
from math import ceil
import unittest

from experiments import closed_diagrams as d
from experiments.predetermined_continuation import Partition, floor_oracle, harmonic_credits
from experiments.request_wheel import Executor, HomeCompletion, Stage, home_request, request


class ClosedDiagrams(unittest.TestCase):
    def test_close_at_idle_and_predict_last_word(self):
        for s in (Q(0), Q(1, 4), Q(7, 8)):
            for us in ((), (Q(0),), (Q(1, 8),), (Q(2), Q(3)), (Q(5, 2), Q(1, 8))):
                total = sum(us, Q(0))
                machine = Executor(s, 7)
                events = [e for u in us for e in request(machine, u)]
                expected = ["tick"] * (ceil(total) - events.count("tick"))
                self.assertEqual(list(home_request(machine, d.closing(total))), expected + [HomeCompletion(s == 0)])
                state = machine.inspect()
                self.assertEqual((state.phase, state.cycles, state.pending, state.stage),
                                 (s, 7 + ceil(total), 0, Stage.IDLE))

    def test_three_counts_and_sign_pairing(self):
        c = d.join_tables(12, d.FIRST)
        self.assertEqual(c, d.interior_table(12, d.FIRST))
        self.assertEqual(c, d.wheel_table(12, d.FIRST))
        self.assertEqual(d.polynomial(c), "x1(5+y1) + x2(3+y2) + x3(1+y3)")
        self.assertEqual(sum(c.values()), 12)
        self.assertEqual(d.sign_moment(12), [[int(i == j) for j in range(12)] for i in range(12)])
        matrices = (((1, 2), (0, 5)), ((3, 1), (2, -1)), ((4, 0), (1, 2)))
        a, b, c = matrices
        trace = sum(a[i][j] * b[j][k] * c[k][i] for i, j, k in product(range(2), repeat=3))
        self.assertEqual(d.signed_pairing(matrices), trace)

    def test_rivals_close_then_separate(self):
        for a, expected in [(3, (2, False)), (4, (1, True))]:
            m = Executor(Q(a, 12))
            submit = lambda k: home_request(m, Q(k, 12))
            self.assertEqual(d.receive(d.FIRST, submit), ((0, False), (1, False), (0, False)))
            self.assertEqual(m.inspect().phase, Q(a, 12))
            self.assertEqual(d.compact(d.receive(d.AT_EIGHT, submit)), expected)
            self.assertEqual(m.inspect().phase, Q(a, 12))

    def test_all_covered_settings_without_a_reset(self):
        self.assertEqual(len(d.DECODER), 12)
        for a in range(12):
            machine = Executor(Q(a, 12))
            private, orders = [], []

            def submit(k):
                orders.append(k)
                # The harness alone can inspect Alice's state.
                events = tuple(home_request(machine, Q(k, 12)))
                private.append(machine.inspect())
                return events

            one, two, answer = d.play(submit)
            self.assertEqual(answer, a)
            self.assertEqual(tuple(orders), d.FIRST + d.departure(one))
            self.assertEqual(d.expanded(two), tuple((right.cycles - left.cycles, right.phase == 0)
                                                    for left, right in zip(private[2:5], private[3:])))
            for laps, state in enumerate(private[2::3], 1):
                self.assertEqual((state.phase, state.cycles, state.stage), (Q(a, 12), laps, Stage.IDLE))

    def test_fixed_pairs(self):
        histogram = d.fixed_pairs()
        self.assertEqual(sum(histogram.values()), 55 ** 2)
        self.assertEqual(max(histogram), 10)
        self.assertEqual(len({(d.lap_report(a, d.FIRST), d.lap_report(a, (4, 4, 4))) for a in range(12)}), 10)

    def test_closed_grid_counts_and_exact_partition(self):
        for n in (1, 2, 3, 4, 5, 6, 32, 64, 128):
            size, reps = d.closed_partition(n)
            self.assertEqual(len(reps), n)
            self.assertEqual(len({x for pair in reps for x in pair}), 2 * n)
            if n > 6:
                continue
            us = list(harmonic_credits(n))
            short = us[1:] + [d.closing(sum(us))]
            for enhanced in (False, True):
                records = {}
                for a in range(size):
                    s = Q(a, size)
                    wire = tuple(floor_oracle(s, short, enhanced))
                    old = tuple(floor_oracle(s, us, enhanced))
                    self.assertEqual(records.setdefault(wire, old), old)
                self.assertEqual(len(records), n * (1 + enhanced))
                self.assertEqual(len(set(records.values())), len(records))

    def test_third_open_cell_at_each_horizon(self):
        for n in (1, 3, 10, 27, 64):
            part = Partition(n)
            s = Q(1, 3)
            lo, hi = part.edges[part.encode(s):part.encode(s) + 2]
            self.assertLess(lo, s)
            other = (s + hi) / 2
            us = list(harmonic_credits(n))
            us.append(d.closing(sum(us)))
            records = [tuple(floor_oracle(p, us, True)) for p in (s, other)]
            self.assertEqual(*records)
            self.assertNotIn(HomeCompletion(True), records[0])
