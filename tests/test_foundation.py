import unittest
from fractions import Fraction as Q
from itertools import combinations
from math import gcd

from experiments import affine_halt as affine
from experiments import carry_deadlines as carry
from experiments import harmonic_reports as harmonic
from experiments import reciprocal_returns as returns
from experiments import triangle_continuation as tri


class ReturnTests(unittest.TestCase):
    def test_flag_and_refinement(self):
        for refined, steps in ((False, 2), (True, 4)):
            runs = [returns.excursion(h, refined=refined) for h in (1, 2)]
            for history, display in runs:
                self.assertEqual((0, 1, steps), display)
                self.assertEqual((("tick",),), returns.listen(history))
                self.assertEqual(steps, len(returns.listen(history, "blanks")))
            short, long = [r[0] for r in runs]
            self.assertEqual((("tick", False),), returns.listen(short, "flag"))
            self.assertEqual((("tick", True),), returns.listen(long, "flag"))
            self.assertNotEqual(returns.listen(short, "legs"), returns.listen(long, "legs"))
            if refined:
                self.assertEqual([Q(1, 2), 1, Q(1, 2), 0], [m.position for m, _ in short])
                self.assertEqual((("out", 1), ("turn", 2), ("in", 1), ("tick",)),
                                 returns.listen(long, "legs"))

    def test_arming_and_issuance(self):
        clock = returns.ReturnClock()
        self.assertIsNone(clock.issue())
        clock.move(1, reverse=True)
        self.assertIsNone(clock.issue())
        with self.assertRaises(ValueError):
            clock.move(2)
        clock.move(0)
        self.assertEqual(("pending", 1), (clock.phase, clock.cycles))
        self.assertEqual(("tick",), clock.issue())
        self.assertIsNone(clock.issue())
        clock.move(2, reverse=True)
        clock.move(0)
        self.assertEqual(2, clock.cycles)
        self.assertTrue(clock.visited_two)


class TriangleTests(unittest.TestCase):
    def test_rational_maps(self):
        p, plane = tri.point, tri.Plane()
        a, b, c = tri.ZERO, tri.ONE, p(0, 1)
        fa, fb, fc = tri.circuit(plane, a, b, c)
        # Images of an affine basis determine every coefficient of each map.
        for z in (a, b, c, p(Q(-3, 2), Q(4, 7))):
            x, y = z.x, z.v
            self.assertEqual(fa(z), p(1-x-y, x-y))
            self.assertEqual(fb(z), p((1-x-y)/2, (1+x-y)/2))
            self.assertEqual(fc(z), p(1-y, x))
        self.assertEqual(tuple(f.fixed() for f in (fa, fb, fc)),
                         (p(Q(2, 5), Q(1, 5)), p(Q(1, 5), Q(2, 5)), p(Q(1, 2), Q(1, 2))))
        self.assertEqual(fc.after(fb).after(fa), tri.Similarity(plane, b, a))

    def test_first_informative_report(self):
        a, b, plane = tri.ZERO, tri.ONE, tri.Plane()
        recovered = []
        for c in (tri.point(0, 1), tri.point(0, -1), tri.point(Q(5, 7), Q(2, 3))):
            maps = tri.circuit(plane, a, b, c)
            segment = tri.first_report(maps[0], a, b)
            refs = tri.from_report(plane, a, b, segment)
            self.assertEqual(refs, tuple(f.fixed() for f in maps))
            self.assertEqual(refs, tuple(f(ref) for f, ref in zip(maps, refs)))
            recovered.append(refs)
        self.assertTrue(all(x != y for x, y in zip(recovered[0], recovered[1])))
        with self.assertRaises(ValueError):
            tri.circuit(plane, a, b, tri.point(2, 0))

    def test_equilateral_reflection(self):
        records, bits, next_labels = [], [], []
        for mirror in (False, True):
            triangle = tri.equilateral(mirror)
            a, b, c = triangle
            fa, fb, fc = tri.circuit(tri.Plane(3), a, b, c)
            self.assertEqual((fa, fa), (fb, fc))
            self.assertEqual((b, c, a), (fa(a), fa(b), fa(c)))
            self.assertEqual(tri.ZERO, fa.fixed())
            record = tri.distances_and_centre(triangle)
            bit = tri.observe_side(triangle, record[1])
            records.append(record)
            bits.append(bit)
            # Independent ground truth from the orientation of the labelled triangle.
            next_label = "B" if tri.determinant(b-a, c-a) > 0 else "C"
            self.assertEqual(next_label, tri.name_next(bit))
            next_labels.append(next_label)
        self.assertEqual([((3, 3, 3), tri.ZERO)] * 2, records)
        self.assertEqual([True, False], bits)
        self.assertEqual(["B", "C"], next_labels)


class AffineTests(unittest.TestCase):
    def test_bracket_and_channels(self):
        with self.assertRaises(ValueError):
            list(affine.trace(Q(1, 2)))
        for k in range(15):
            for x in (2**k, 2**(k+1) - Q(1, 3)):
                trace = list(affine.trace(x))
                self.assertEqual((2**k, k), trace[-1])
                self.assertEqual(list(range(k+1)), [i for _, i in trace])
                self.assertEqual((("result", k),), affine.deliver(x, "data"))
        self.assertEqual(affine.deliver(4, "halt"), affine.deliver(8, "halt"))
        self.assertEqual(3, affine.deliver(8, "iterations").count(("step",)))


class CarryTests(unittest.TestCase):
    def test_deadlines_and_accounting(self):
        arrivals, work = carry.walk(17)
        bits = carry.deliver(arrivals, "carries")
        rho = Q(3, 5)
        self.assertEqual((0, 1, 0, 1, 0), bits[:5])
        self.assertEqual(((5, 2, 1), None), carry.deadlines(bits[:16], rho))
        self.assertEqual((None, None), carry.deadlines(bits[:4], rho))
        self.assertEqual(((5, 2, 1), (17, 9, Q(6, 5))), carry.deadlines(bits, rho))
        self.assertEqual((17, 9, 34, 17, 17, 17, 34),
                         (work.multiplications, work.halvings, work.integer_products, work.doublings,
                          work.comparisons, work.gcd_calls, work.exact_divisions))
        self.assertEqual(("halve",)*9, carry.deliver(arrivals, "halvings"))
        self.assertEqual(carry.deliver(arrivals[:2], "halvings"), carry.deliver(arrivals[:3], "halvings"))
        self.assertNotEqual(bits[:2], bits[:3])
        # Independent product identity for every private step.
        for m in (Q(3, 2), Q(7, 6), Q(13, 8)):
            actual, _ = carry.walk(24, m)
            wraps = 0
            for n, arrival in enumerate(actual, 1):
                wraps += arrival.carry
                self.assertEqual(gcd(arrival.numerator, arrival.denominator), 1)
                self.assertTrue(1 <= arrival.position < 2)
                self.assertEqual(arrival.position * 2**wraps, m**n)

    def test_return_bound_and_an_unindexed_handoff(self):
        arrivals, _ = carry.walk(80)
        m = Q(3, 2)
        for k in (1, 2, 3, 7):
            for a, b in carry.return_intervals(arrivals, k):
                self.assertTrue(m**(b-a-1) < 2**k < m**(b-a+1))
        pairs = carry.return_intervals(arrivals, 3)
        self.assertIn((2, 7), pairs)
        self.assertIn((12, 18), pairs)
        self.assertEqual(carry.deliver(arrivals[2:7], "halvings"),
                         carry.deliver(arrivals[12:18], "halvings"))

    def test_race(self):
        alice, eve, won = carry.gate_replay("EA"*4 + "AE")
        other_alice, other_eve, other_won = carry.gate_replay("EA"*4 + "EA")
        self.assertEqual((alice, eve), (other_alice, other_eve))
        self.assertEqual(Q(5, 4)**32, alice[-1])
        self.assertEqual((True, False), (won, other_won))
        for slots in combinations(range(10), 5):
            order = "".join("A" if i in slots else "E" for i in range(10))
            a, e, accepted = carry.gate_replay(order)
            self.assertEqual((a, e, accepted), (alice, eve, order[-1] == "E"))


class HarmonicTests(unittest.TestCase):
    def test_exact_crossings_and_receipts(self):
        indices = (1, 4, 11, 31, 83, 227, 616, 1674)
        self.assertEqual(indices, harmonic.crossing_indices(8))
        receipts = list(harmonic.wheel_crossings(8))
        self.assertEqual(indices, tuple(n for n, _, _ in receipts))
        total = Q(0)
        wheel = harmonic.Wheel()
        for n in range(1, indices[-1]+1):
            term = Q(1, n)
            total += term
            emitted = wheel.spend(term)
            self.assertEqual(total, wheel.cycles + wheel.phase)
            if n in indices:
                overshoot, = emitted
                self.assertLess(total-term, wheel.cycles)
                self.assertGreaterEqual(total, wheel.cycles)
                self.assertEqual((n, wheel.cycles, total-wheel.cycles), receipts[wheel.cycles-1])
                self.assertEqual(overshoot, wheel.phase)
            else:
                self.assertFalse(emitted)

    def test_half_stroke_and_idle(self):
        wheel = harmonic.Wheel()
        self.assertEqual((), wheel.spend(Q(1, 2)))
        self.assertEqual((Q(1, 2), True, 0), (wheel.position, wheel.returning, wheel.cycles))
        self.assertEqual((0,), wheel.spend(Q(1, 2)))
        self.assertEqual((), wheel.spend(0))
        self.assertEqual((0, False, 1), (wheel.position, wheel.returning, wheel.cycles))

    def test_second_return_receipt_after_spending_term_four(self):
        wheel = harmonic.Wheel()
        for n in range(1, 4):
            wheel.spend(Q(1, n))
        receipts = wheel.spend(Q(1, 4))
        self.assertEqual((Q(1, 12),), receipts)
        self.assertEqual((2, Q(1, 12)), (wheel.cycles, wheel.phase))

    def test_several_returns_in_one_spend(self):
        wheel = harmonic.Wheel()
        receipts = wheel.spend(Q(5, 2))
        self.assertEqual((Q(3, 2), Q(1, 2)), receipts)
        self.assertEqual((2, Q(1, 2), True), (wheel.cycles, wheel.phase, wheel.returning))

    def test_negative_credit_preserves_state(self):
        wheel = harmonic.Wheel()
        wheel.spend(Q(7, 4))
        before = (wheel.position, wheel.returning, wheel.cycles)
        with self.assertRaises(ValueError):
            wheel.spend(Q(-1, 4))
        self.assertEqual(before, (wheel.position, wheel.returning, wheel.cycles))


if __name__ == "__main__":
    unittest.main()
