"""Two planar circuits with the same station report and different reusable marks."""
from dataclasses import dataclass

if __package__:
    from .triangle_continuation import Plane, Point, Similarity, circuit, point
else:
    from triangle_continuation import Plane, Point, Similarity, circuit, point


@dataclass(frozen=True)
class Carried:
    station: Point
    mark: Point


def half_turn(plane, a):
    return Similarity(plane, point(-1, 0), a+a)


def comparisons(plane, a, b, c, weakened=False):
    fa, fb, fc = circuit(plane, a, b, c)
    return fa, fb, half_turn(plane, a).after(fc) if weakened else fc


def traverse(local, carried):
    for f in local:
        carried = Carried(f(carried.station), f(carried.mark))
    return carried


def station_report(carried, a):
    return "at A" if carried.station == a else "away"


def accepts(mark, retained_b):
    return mark == retained_b


def reflect_in_axis(plane, a, b, p):
    # Express p-a in the directed AB basis, conjugate, then restore the fixed chart.
    relative = plane.divide(p-a, b-a)
    return a + plane.times(b-a, Point(relative.x, -relative.v))


if __name__ == "__main__":
    plane, a, b, c = Plane(), point(0, 0), point(1, 0), point(0, 1)
    for weak in (False, True):
        local = comparisons(plane, a, b, c, weak)
        end = traverse(local, Carried(a, b))
        print(station_report(end, a), "accepted", accepts(end.mark, b),
              "unguarded next image", local[1](end.mark), "with supplied B", local[1](b))
