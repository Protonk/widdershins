import unittest

from experiments.carried_mark import (Carried, accepts, comparisons, half_turn,
                                      reflect_in_axis, station_report, traverse)
from experiments.triangle_continuation import Plane, point


class CarriedMarkTests(unittest.TestCase):
    def test_incidence_and_map_equality(self):
        for plane, a, b, c in [(Plane(), point(0, 0), point(1, 0), point(0, 1)),
                                (Plane(3), point(2, -1), point(1, 3), point(-2, 1))]:
            for weak in (False, True):
                fa, fb, fc = comparisons(plane, a, b, c, weak)
                total = fc.after(fb).after(fa)
                self.assertEqual(fc(c), a)
                self.assertEqual(fc(a) == b, not weak)
                self.assertEqual(total, half_turn(plane, a) if weak else plane.comparison(a, b, a, b))
                end = traverse((fa, fb, fc), Carried(a, b))
                self.assertEqual(station_report(end, a), "at A")
                self.assertEqual(end.mark, a+a-b if weak else b)
                self.assertEqual(accepts(end.mark, b), not weak)
                self.assertEqual(fb(end.mark) == c, not weak)
                self.assertTrue(accepts(b, b))
                self.assertEqual(fb(b), c)
            self.assertEqual(reflect_in_axis(plane, a, b, a), a)
            self.assertEqual(reflect_in_axis(plane, a, b, b), b)
            self.assertNotEqual(reflect_in_axis(plane, a, b, c), c)

    def test_actual_next_images(self):
        plane, a, b, c = Plane(), point(0, 0), point(1, 0), point(0, 1)
        for weak, expected in [(False, point(0, 1)), (True, point(1, 0))]:
            local = comparisons(plane, a, b, c, weak)
            end = traverse(local, Carried(a, b))
            self.assertEqual(local[1](end.mark), expected)
