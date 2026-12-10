import unittest
from fractions import Fraction as Q

from experiments.discarded_credit import DiscardingControl, harmonic_audit
from experiments.request_wheel import Executor, Stage, request


class LossTests(unittest.TestCase):
    def test_public_challenge_and_bare_listener(self):
        for kind, indices, challenge in [
                (Executor, [1, 4, 11, 31], ["tick", "complete"]),
                (DiscardingControl, [1, 4, 12, 34], ["complete"])]:
            machine = kind()
            harmonic_audit(machine, 4)
            self.assertEqual(list(request(machine, Q(11, 12))), challenge)
            self.assertEqual(harmonic_audit(kind(), 34)[:4], indices)
            machine, bare = kind(), []
            for term in range(1, 35):
                bare.extend(e for e in request(machine, Q(1, term)) if e == "tick")
            self.assertEqual(bare[:4], ["tick"] * 4)

    def test_private_loss_survives_exact_transfer(self):
        small = Q(1, 10**5000)
        owner = DiscardingControl()
        self.assertEqual(tuple(request(owner, 1 + small)), ("tick", "complete"))
        self.assertEqual(DiscardingControl.restore(owner.export()).loss, small)

    def test_positive_loss_explains_false_acknowledgement(self):
        machine = DiscardingControl()
        total = Q(0)
        for credit in [Q(1, n) for n in range(1, 5)] + [Q(11, 12), Q(5, 2), Q(0)]:
            total += credit
            machine.accept(credit)
            while machine.inspect().stage != Stage.IDLE:
                s = machine.inspect()
                self.assertEqual(s.accounted + machine.loss, total)
                if s.stage == Stage.TICK_DUE:
                    machine = DiscardingControl.restore(machine.export())
                machine.step()
            self.assertEqual(machine.inspect().accounted + machine.loss, total)
            if credit == Q(1, 4):
                self.assertEqual((machine.inspect().phase, machine.loss), (0, Q(1, 12)))
                self.assertLess(machine.inspect().accounted, total)
