import unittest
from fractions import Fraction
from experiments.seating import approvals
from experiments.two_doors import arrivals, bell, check, copy_letter


class TwoDoors(unittest.TestCase):
    def test_all_triangles(self):
        self.assertGreater(check(), 13000)

    def test_delivery_and_spending(self):
        for sides, answer, approval in [((3, 4, 6), "B", (False, True)),
                                        ((4, 3, 6), "C", (True, False))]:
            it = iter(arrivals(*sides))
            letter = bell(it)
            self.assertEqual(letter, answer)
            self.assertEqual(approvals((copy_letter(letter),)*2, "AB"), approval)
            self.assertEqual(len(list(it)), 1)
        self.assertEqual(bell(iter(arrivals(2, 3, 3))), "=")
        with self.assertRaises(ValueError):
            copy_letter("=")

    def test_door_erasure(self):
        for sides in ((3, 4, 6), (4, 3, 6)):
            self.assertEqual(tuple(map(len, arrivals(*sides))), (1, 1, 1))
        eps = Fraction(1, 10**50)
        for difference, expected in ((-eps, "B"), (eps, "C")):
            self.assertEqual(bell(iter(arrivals(2+difference, 3, 3))), expected)
