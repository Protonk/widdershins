import unittest

from experiments.dial_pauses import FOUR, SEAM, SIX, TICK, delivered_positions
from experiments.request_wheel import HomeCompletion, Stage


class CoveredPauses(unittest.TestCase):
    def test_delivered_prefixes(self):
        at = delivered_positions()
        self.assertEqual([(m.row, m.spent) for m in at[SIX]], [(h, 6) for h in range(7, 13)])
        self.assertEqual(
            [(m.row, m.spent, m.dial, m.pending, m.stage) for m in at[TICK]],
            [(h, h, 0, 10 - h, Stage.TICK_DELIVERED) for h in range(7, 11)],
        )
        self.assertEqual(
            [(m.row, m.spent, m.dial) for m in at[FOUR]], [(7, 10, 3), (8, 10, 2), (9, 10, 1)]
        )
        exact = at[TICK + (HomeCompletion(True),)]
        self.assertEqual([(m.row, m.spent, m.dial, m.stage) for m in exact], [(10, 10, 0, Stage.IDLE)])

    def test_one_row_through_the_seam(self):
        at = delivered_positions()
        self.assertEqual([m.row for m in at[()]], list(range(1, 13)))
        self.assertEqual(
            [(m.row, m.spent, m.dial) for m in at[SEAM]], [(7, 12, 5), (8, 12, 4), (9, 12, 3)]
        )
        for marks in at.values():
            for m in marks:
                self.assertEqual(m.dial, (m.spent - m.row) % 12)
        ticks = sorted(
            (m.row, m.spent) for prefix, marks in at.items() if prefix[-1:] == ("tick",) for m in marks
        )
        self.assertEqual(ticks, [(h, h) for h in range(1, 13)])
        for m in at[SEAM]:
            start = at[()][m.row - 1]
            self.assertEqual((m.row, m.dial, m.stage), (start.row, start.dial, Stage.IDLE))
