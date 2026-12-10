import unittest
from fractions import Fraction as Q

from experiments import predetermined_continuation as pc
from experiments.request_wheel import Executor, HomeCompletion, Stage, home_request, request


class PredeterminedTests(unittest.TestCase):
    def test_mixed_grid_collision(self):
        a, b = Q(1, 12), Q(1, 4)
        self.assertEqual([(2*s//1, 3*s//1) for s in (a, b)], [(0, 0)] * 2)
        low, high = pc.mixed_audit(a), pc.mixed_audit(b)
        self.assertEqual(low, [(Q(7, 12), ("complete",)), (Q(11, 12), ("complete",))])
        self.assertEqual(high, [(Q(3, 4), ("complete",)), (Q(1, 12), ("tick", "complete"))])
        self.assertEqual((3*low[0][0]//1, 3*high[0][0]//1), (1, 2))

    def test_lifted_oracle_with_private_handoffs(self):
        for s in (Q(0), Q(1, 6), Q(1, 3), Q(11, 12)):
            machine = Executor(s, 7)
            def submit(u):
                nonlocal machine
                machine.accept(u)
                while machine.inspect().stage != Stage.IDLE:
                    machine = Executor.restore(machine.export())
                    event = machine.step()
                    if event is not None:
                        yield event
            events = tuple(pc.deliveries(pc.harmonic_credits(16), submit))
            self.assertEqual(events, tuple(pc.floor_oracle(s, pc.harmonic_credits(16))))
            sums = list(pc.harmonic_sums(16))
            self.assertEqual(list(pc.cumulative_counts(events)), [(s+h)//1 for h in sums])
            self.assertEqual(machine.inspect().phase, (s+sums[-1]) % 1)
            self.assertEqual(machine.inspect().cycles, 7 + (s+sums[-1])//1)
        self.assertEqual(list(pc.harmonic_credits(0)), [])

    def test_cuts_and_reciprocal_blocks(self):
        from math import lcm
        cuts = list(pc.initial_cuts(64))
        self.assertEqual(cuts[:4], [0, Q(1, 2), Q(1, 6), Q(11, 12)])
        self.assertEqual(len(set(cuts)), 64)
        sums = [Q(0), *pc.harmonic_sums(32)]
        for n in range(1, 21):
            for m in range(n + 1, n + 13):
                block = sums[m] - sums[n]
                self.assertNotEqual(block.denominator, 1)
                if m > n + 1:
                    indices = range(n + 1, m + 1)
                    common = lcm(*indices)
                    numerators = [common // i for i in indices]
                    self.assertEqual(sum(x % 2 for x in numerators), 1)
                    self.assertEqual(common % 2, 0)
                    self.assertEqual(block, Q(sum(numerators), common))

    def test_generator_and_acknowledgements(self):
        for phase in (Q(0), Q(1, 3), Q(11, 12)):
            for port in (request, home_request):
                machine, submitted = Executor(phase), []
                def submit(credit):
                    submitted.append(credit)
                    return port(machine, credit)
                record = list(pc.deliveries(pc.harmonic_credits(12), submit))
                self.assertEqual(submitted, [Q(1, n) for n in range(1, 13)])
                self.assertEqual(sum(e == "complete" or isinstance(e, HomeCompletion)
                                     for e in record), 12)
        with self.assertRaises(RuntimeError):
            list(pc.deliveries([1, 2], lambda u: iter(["tick"])))
