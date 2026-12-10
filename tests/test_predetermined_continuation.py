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

    def test_ordinary_partitions_through_64(self):
        for n in range(1, 65):
            cells = pc.Partition(n)
            self.assertEqual(len(cells.edges), n+1)
            seen = set()
            sums = tuple(pc.harmonic_sums(n))
            for i, (left, right) in enumerate(zip(cells.edges, cells.edges[1:])):
                reference = tuple(pc.emulate(n, i))
                seen.add(reference)
                for s in (left, (left+right)/2):
                    self.assertEqual(cells.encode(s), i)
                    self.assertEqual(tuple(pc.floor_oracle(s, pc.harmonic_credits(n))), reference)
                    self.assertEqual(list(pc.cumulative_counts(reference)), [(s+h)//1 for h in sums])
                observer = pc.IdentifyingObserver()
                for e in reference:
                    observer.receive(e)
                self.assertEqual((observer.lower, observer.upper), (left, right))
                self.assertEqual(observer.acknowledgements, n)
            self.assertEqual(len(seen), n)

    def test_split_location_and_local_refinement(self):
        self.assertEqual(tuple(pc.emulate(0, 0)), ())
        for n in range(1, 33):
            cells, after = pc.Partition(n), pc.Partition(n+1)
            cut = after.cuts[-1]
            i = cells.encode(cut)
            self.assertLess(cells.edges[i], cut)
            self.assertLess(cut, cells.edges[i+1])
            self.assertEqual(after.edges, cells.edges[:i+1] + (cut,) + cells.edges[i+1:])
            for s in cells.edges[:-1]:
                watcher = pc.IdentifyingObserver()
                for event in pc.floor_oracle(s, pc.harmonic_credits(n+1)):
                    watcher.receive(event)
                self.assertEqual(watcher.last_refinement == n+1, cells.encode(s) == i)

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
