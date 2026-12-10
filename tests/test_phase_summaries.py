import unittest
from fractions import Fraction as Q
from itertools import combinations

from experiments.phase_summaries import GridReceiver, grid_class, home_message
from experiments.request_wheel import Executor, HomeCompletion, home_request, request


class GridTests(unittest.TestCase):
    def test_repeated_grid_requests_against_motion(self):
        for m in range(1, 9):
            for d in range(1, 10):
                for i in range(d):
                    phase = Q(i, d)
                    machine = Executor(phase, 4)
                    receiver = GridReceiver(m, grid_class(m, phase))
                    for k in (0, 1, 2*m + 1, m - 1, m, 0, m + 3):
                        self.assertEqual(receiver.accept(k), tuple(request(machine, Q(k, m))))
                        self.assertEqual(receiver.residue, (machine.inspect().phase * m) // 1)

    def test_grid_separator_against_full_phase(self):
        for m in range(1, 10):
            for lower, upper in combinations(range(m), 2):
                u = Q(m-upper, m)
                for offset in (Q(0), Q(1, 9), Q(8, 9)):
                    self.assertEqual(tuple(request(Executor((lower+offset)/m), u)), ("complete",))
                    self.assertEqual(tuple(request(Executor((upper+offset)/m), u)), ("tick", "complete"))

    def test_arbitrary_rational_separator(self):
        phases = sorted({Q(i, d) for d in range(1, 11) for i in range(d)})
        for s, t in combinations(phases, 2):
            u = 1-t
            self.assertEqual(tuple(request(Executor(s), u)), ("complete",))
            self.assertEqual(tuple(request(Executor(t), u)), ("tick", "complete"))

    def test_home_grid_reuse_and_adjacent_phases(self):
        for m in range(1, 10):
            for r in range(m):
                for offset in (Q(0), Q(1, 17), Q(1, 2), Q(16, 17)):
                    s = (r + offset)/m
                    wheel, receiver = Executor(s), home_message(m, s)
                    for k in (0, m-r, 1, m-1, 2*m, 0):
                        actual = tuple(home_request(wheel, Q(k, m)))
                        self.assertEqual(receiver.accept(k), actual)
                        self.assertEqual(actual[-1], HomeCompletion(wheel.inspect().phase == 0))
                        self.assertEqual(receiver.aligned, offset == 0)

    def test_alignment_challenge_uses_full_phase(self):
        for m in range(1, 11):
            for r in range(m):
                for offset in (Q(0), Q(1, 2)):
                    phase = (r+offset)/m
                    credit = Q(m-r, m)
                    self.assertEqual(tuple(request(Executor(phase), credit)), ("tick", "complete"))
                    self.assertEqual(tuple(home_request(Executor(phase), credit)),
                                     ("tick", HomeCompletion(offset == 0)))

    def test_integer_home_observation(self):
        for k in (0, 1, 5):
            for phase in (Q(0), Q(1, 13)):
                self.assertEqual(tuple(home_request(Executor(phase), k)),
                                 ("tick",)*k + (HomeCompletion(phase == 0),))
        # Grid-aligned 1/3 is away from home on a zero request.
        self.assertEqual(home_message(3, Q(1, 3)).accept(0), (HomeCompletion(False),))

    def test_integer_grid_needs_one_state(self):
        for i in range(9):
            receiver, wheel = GridReceiver(1, 0), Executor(Q(i, 9))
            for k in (0, 2, 1, 0, 4):
                self.assertEqual(receiver.accept(k), ("tick",)*k + ("complete",))
                self.assertEqual(tuple(request(wheel, k)), ("tick",)*k + ("complete",))
                self.assertEqual((receiver.residue, wheel.inspect().phase), (0, Q(i, 9)))
