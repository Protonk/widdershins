import unittest
from fractions import Fraction as Q

from experiments.harmonic_reports import Wheel
from experiments.request_wheel import (Executor, HomeCompletion, Stage, remaining_deliveries,
                                       remaining_home_deliveries, request)


def suffix(machine, transfer_every_time=False):
    events = []
    while machine.inspect().stage != Stage.IDLE:
        if transfer_every_time:
            machine = Executor.restore(machine.export())
        event = machine.step()
        if event is not None:
            events.append(event)
    return events, machine.inspect()


class RequestTests(unittest.TestCase):
    def test_second_return_is_an_interruption(self):
        w = Executor()
        for n in range(1, 4):
            tuple(request(w, Q(1, n)))
        w.accept(Q(1, 4))
        w.move()
        s = w.inspect()
        self.assertEqual((s.cycles, s.phase, s.pending, s.stage),
                         (2, 0, Q(1, 12), Stage.TICK_DUE))
        self.assertEqual(w.deliver(), "tick")
        self.assertEqual(w.inspect().pending, Q(1, 12))
        with self.assertRaises(RuntimeError):
            w.move()
        events, s = suffix(Executor.restore(w.export()))
        self.assertEqual((events, s.cycles, s.phase, s.pending), (["complete"], 2, Q(1, 12), 0))

    def test_admission_and_order_at_exact_exhaustion(self):
        w = Executor()
        with self.assertRaises(ValueError):
            w.accept(Q(-1, 2))
        self.assertEqual(w.inspect(), Executor().inspect())
        for credit, expected in [(0, ["complete"]), (Q(1, 2), ["complete"]),
                                 (Q(1, 2), ["tick", "complete"])]:
            w.accept(credit)
            actual = []
            while w.inspect().stage != Stage.IDLE:
                with self.assertRaises(RuntimeError):
                    w.accept(0)
                if w.inspect().stage not in (Stage.TICK_DUE, Stage.COMPLETE_DUE):
                    with self.assertRaises(RuntimeError):
                        w.deliver()
                event = w.step()
                if event is not None:
                    actual.append(event)
            self.assertEqual(actual, expected)
            for act in (w.deliver, w.resume, w.move, w.step):
                with self.assertRaises(RuntimeError):
                    act()

    def test_public_suffix_moves_to_the_new_owner(self):
        for delivered in (False, True):
            owner = Executor()
            owner.accept(1)
            owner.move()
            owner.move()
            if delivered:
                self.assertEqual(owner.deliver(), "tick")
            stale = remaining_deliveries(owner)
            new_owner = Executor.restore(owner.export())
            with self.assertRaises(RuntimeError):
                next(stale)
            expected = ["complete"] if delivered else ["tick", "complete"]
            self.assertEqual(list(remaining_deliveries(new_owner)), expected)
            self.assertEqual(list(remaining_deliveries(new_owner)), [])

    def test_home_port_reconnects_before_and_after_delivery(self):
        for credit, home in [(1, True), (Q(7, 6), False)]:
            for delivered in (False, True):
                owner = Executor()
                owner.accept(credit)
                owner.move()
                owner.move()
                if delivered:
                    owner.deliver()
                new_owner = Executor.restore(owner.export())
                expected = ([] if delivered else ["tick"]) + [HomeCompletion(home)]
                self.assertEqual(list(remaining_home_deliveries(new_owner)), expected)

    def test_exact_transfers_beyond_decimal_conversion_limit(self):
        denominator = 10**5000
        credit = Q(1, denominator)
        owner = Executor(cycles=denominator)
        owner.accept(credit)
        imported = Executor.restore(owner.export())
        self.assertEqual(imported.inspect().request, credit)
        self.assertEqual(list(remaining_deliveries(imported)), ["complete"])
        imported = Executor.restore(imported.export())
        self.assertEqual((imported.inspect().cycles, imported.inspect().phase), (denominator, credit))

    def test_batch_correspondence_and_conservation(self):
        for d in range(1, 7):
            for i in range(d):
                phase = Q(i, d)
                for k in range(29):
                    credit = Q(k, 7)
                    w = Executor(phase, 3)
                    start = w.inspect()
                    batch = Wheel(start.position, start.inward, start.cycles)
                    receipts = batch.spend(credit)
                    w.accept(credit)
                    audit, events = [], []
                    while w.inspect().stage != Stage.IDLE:
                        s = w.inspect()
                        self.assertEqual(s.accounted, 3 + phase + credit)
                        if s.stage == Stage.TICK_DUE:
                            audit.append(s.pending)
                        event = w.step()
                        if event is not None:
                            events.append(event)
                    final = w.inspect()
                    self.assertEqual(final.accounted, 3 + phase + credit)
                    self.assertEqual((final.cycles, final.position, final.inward),
                                     (batch.cycles, batch.position, batch.returning))
                    self.assertEqual(tuple(audit), receipts)
                    self.assertEqual(events, ["tick"] * len(receipts) + ["complete"])

    def test_handoff_at_every_cut(self):
        # Every prefix, including issued/undelivered and delivered/unresumed.
        for i in range(6):
            for k in range(16):
                phase, credit = Q(i, 6), Q(k, 6)
                original = Executor(phase, 7)
                original.accept(credit)
                cuts, delivered = [], []
                while original.inspect().stage != Stage.IDLE:
                    cuts.append((original.inspect(), len(delivered)))
                    event = original.step()
                    if event is not None:
                        delivered.append(event)
                final = original.inspect()
                cuts.append((final, len(delivered)))
                for index, (state, prefix) in enumerate(cuts):
                    owner = Executor(phase, 7)
                    owner.accept(credit)
                    for _ in range(index):
                        owner.step()
                    packet = owner.export()
                    self.assertIsInstance(packet, bytes)
                    with self.assertRaises(RuntimeError):
                        owner.step()
                    new_owner = Executor.restore(packet)
                    self.assertEqual(new_owner.inspect(), state)
                    self.assertEqual(suffix(new_owner, transfer_every_time=True),
                                     (delivered[prefix:], final))
