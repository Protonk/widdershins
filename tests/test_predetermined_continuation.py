import unittest
from fractions import Fraction as Q

from experiments import predetermined_continuation as pc
from experiments.request_wheel import Executor, HomeCompletion, home_request, request


class PredeterminedTests(unittest.TestCase):
    def test_mixed_grid_collision(self):
        a, b = Q(1, 12), Q(1, 4)
        self.assertEqual([(2*s//1, 3*s//1) for s in (a, b)], [(0, 0)] * 2)
        low, high = pc.mixed_audit(a), pc.mixed_audit(b)
        self.assertEqual(low, [(Q(7, 12), ("complete",)), (Q(11, 12), ("complete",))])
        self.assertEqual(high, [(Q(3, 4), ("complete",)), (Q(1, 12), ("tick", "complete"))])
        self.assertEqual((3*low[0][0]//1, 3*high[0][0]//1), (1, 2))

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
