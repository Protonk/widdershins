from fractions import Fraction
from itertools import product
import unittest

from experiments import seating as s


class Seating(unittest.TestCase):
    def test_cards_and_all_starts(self):
        reverse = ("C", "A", "B")
        self.assertEqual(set(s.legal_pairs()), {(s.FIRST, s.FIRST), (reverse, reverse)})
        for slips in product(s.SLIPS, repeat=2):
            scores = [sum(s.approvals(slips, p)) for p in s.PLACES]
            self.assertEqual(sum(scores), 6)
            self.assertEqual(0 in scores, 2 in scores)
        for cards in s.legal_pairs():
            for start in s.PLACES:
                game = list(s.replay(s.Table.open(start, cards), 6))
                self.assertEqual({t.seats for t in game[:-1:2]}, set(s.PLACES))
                self.assertEqual(game[-1].seats, start)
                self.assertEqual(game[-1].movers(), game[0].movers())
                for i, t in enumerate(game):
                    a, d = t.guests
                    if i % 2:
                        self.assertFalse(t.movers())
                        self.assertEqual(abs(len(a.letters) - len(d.letters)), 1)
                        self.assertTrue(
                            a.letters.startswith(d.letters) or d.letters.startswith(a.letters)
                        )
                    else:
                        self.assertEqual(a.letters, d.letters)
                        self.assertEqual(t.movers(), ((game[1].sender + i // 2) % 2,))
                        with self.assertRaises(ValueError):
                            t.deliver()

    def test_permission_comes_from_local_slips(self):
        for slips in s.legal_pairs() + [(s.AMENDED, s.FIRST)]:
            for start in s.PLACES:
                for t in s.replay(s.Table.open(start, slips), 6):
                    if t.sender is None:
                        continue
                    self.assertFalse(any(g.objection() for g in t.guests))
                    self.assertTrue(t.guests[t.sender].armed)
                    self.assertEqual(
                        len(t.deliver().movers()),
                        0 if (slips[0] == s.AMENDED and t.seats == "AB") else 1,
                    )

    def test_knock_supplies_no_letter(self):
        for cards in s.legal_pairs():
            for start in s.PLACES:
                for table in s.replay(s.Table.open(start, cards), 6):
                    if table.sender is not None:
                        i = 1 - table.sender
                        listener = table.guests[i]
                        self.assertEqual(listener.knock(), table.deliver().guests[i])

        # The same Dido could be about to receive B or still waiting for A
        # to reach Alice. Acting on the predicted B would risk a collision.
        sent = s.Table.open().send().deliver().send()
        reply = sent.deliver().send()
        dido = sent.guests[1]
        self.assertEqual(dido, reply.guests[1])
        self.assertEqual(dido.vacant(), "B")
        self.assertEqual(dido.knock().move().own, sent.guests[0].own)
        self.assertNotEqual(dido.knock().move().own, reply.guests[0].own)

    def test_equal_score_without_alternation(self):
        for p in s.PLACES:
            self.assertEqual(sum(s.approvals(s.FIDGET, p)), 1)
        run = list(s.replay(s.Table.open("AB", s.FIDGET), 12))
        self.assertEqual([t.seats for t in run[::2]], ["AB", "CB"] * 6 + ["AB"])
        for t in run:
            self.assertEqual(t.movers(), (0,))
            self.assertEqual(t.bells, (0, 0))
        self.assertEqual(run[-1].guests[1].letters, "CA" * 6)

    def test_two_roads_and_three_returns(self):
        table = s.Table.open()
        positions = [0, 1]
        for n in range(7):
            self.assertEqual(table.seats, "".join("ABC"[x % 3] for x in positions))
            self.assertEqual(positions[1] - positions[0], (-1) ** n)
            self.assertEqual(table.seats == "AB", n in (0, 6))
            if n < 6:
                moving = positions.index(min(positions))
                self.assertEqual(table.movers(), (moving,))
                positions[moving] += 2
                table = table.send().deliver()

    def test_last_tick(self):
        firm, soft = (
            list(s.replay(s.Table.open("CB", (a, s.FIRST)), 5)) for a in (s.FIRST, s.AMENDED)
        )
        self.assertEqual([t.guests[1] for t in firm], [t.guests[1] for t in soft])
        self.assertEqual(firm[-1].guests[1].letters, "ABCAB")
        self.assertEqual(
            [t.bells for t in firm],
            [
                (0, 0),
                (0, 0),
                (0, 0),
                (0, 0),
                (0, 1),
                (0, 1),
                (1, 1),
                (1, 1),
                (1, 2),
                (1, 2),
                (2, 2),
            ],
        )
        self.assertTrue(soft[-1].guests[1].armed)
        self.assertFalse(soft[-1].movers())
        self.assertEqual(firm[-1].movers(), (0,))
        self.assertEqual(firm[-1].send().deliver().bells, (2, 3))
        for steps, start in enumerate("AB AC BC BA CA CB".split()):
            run = list(s.replay(s.Table.open(start, (s.AMENDED, s.FIRST)), 10))
            self.assertEqual(len(run), 2 * steps + 1)
            self.assertEqual(run[-1].seats, "AB")

    def test_lap_at_contact(self):
        for n in range(4, 162, 2):
            run = list(s.lap(n))
            width = Fraction(1, n)
            self.assertEqual(len(run), 2 * n + 1)
            for (_, before), (t, after) in zip(run, run[1:]):
                self.assertEqual(abs(after[0] - after[1]), width)
                for i in (0, 1):
                    self.assertEqual(after[i] - before[i], 2 * width if t.sender == i else 0)
            self.assertEqual(run[-1][1], (1 - width, 1))
            self.assertEqual(run[-2][0].bells, (n // 2 - 1, n // 2 - 1))
            self.assertEqual(run[-1][0].bells, (n // 2, n // 2 - 1))
            self.assertEqual(run[-1][0].seats, ("AB", "CA", "BC")[(n // 2) % 3])
