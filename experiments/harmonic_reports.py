"""Rational threshold events and a wheel that can report the same crossings."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import count


def crossing_indices(how_many):
    if how_many < 0:
        raise ValueError("negative crossing count")
    total = Fraction(0)
    indices = []
    for n in count(1):
        if len(indices) == how_many:
            break
        total += Fraction(1, n)
        if total >= len(indices) + 1:
            indices.append(n)
    return tuple(indices)


HALF = Fraction(1, 2)


@dataclass
class Wheel:
    # One full cycle spends one unit. Distance from home ranges from 0 to 1/2.
    position: Fraction = Fraction(0)
    returning: bool = False
    cycles: int = 0

    @property
    def phase(self):
        return 1 - self.position if self.returning else self.position

    def spend(self, credit):
        """Spend the full rational credit, then return the receipts in order.

        Each inward arrival home records the credit still unspent at that instant.
        The wheel spends any remainder before the caller receives the tuple.
        Negative credit raises ValueError.
        """
        if credit < 0:
            raise ValueError("negative credit")
        receipts = []
        while credit:
            to_gate = self.position if self.returning else HALF - self.position
            travel = min(credit, to_gate)
            self.position += -travel if self.returning else travel
            credit -= travel
            if travel == to_gate:
                if self.returning:
                    self.cycles += 1
                    receipts.append(credit)
                self.returning = not self.returning
        return tuple(receipts)


def wheel_crossings(how_many):
    if how_many < 0:
        raise ValueError("negative crossing count")
    wheel = Wheel()
    for n in count(1):
        if wheel.cycles >= how_many:
            return
        for overshoot in wheel.spend(Fraction(1, n)):
            # Each harmonic term earns at most one return, so the final count identifies it.
            yield n, wheel.cycles, overshoot


def probe(n, depth, t):
    """Floating-point illustration of the paper's statistics, outside the wheel."""
    from cmath import exp
    from math import log
    if n < 1 or depth < 0 or t == 0:
        raise ValueError("use a positive endpoint, nonnegative depth and nonzero mode")
    level_sums = [0j] * depth
    weighted_sum, weight = 0j, 0.0
    for j in range(1, n + 1):
        value = exp(1j * t * log(j))
        weighted_sum += value / j
        weight += 1 / j
        for level in range(depth):
            level_sums[level] += value
            value = level_sums[level] / j
    return value, weighted_sum / weight


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="also illustrate floating-point mode averages")
    args = parser.parse_args()
    print("crossing events", crossing_indices(8))
    print("wheel return indices", [n for n, _, _ in wheel_crossings(8)])
    if args.probe:
        print("numerical illustration at N=10000, depth 2, t=1", probe(10000, 2, 1))
