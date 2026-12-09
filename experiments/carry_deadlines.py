"""A private rational walk, two receivers, and a shared closing gate."""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd


@dataclass(frozen=True)
class Arrival:
    numerator: int
    denominator: int
    carry: int

    @property
    def position(self):
        return Fraction(self.numerator, self.denominator)


@dataclass
class Work:
    multiplications: int = 0
    halvings: int = 0
    integer_products: int = 0
    doublings: int = 0
    comparisons: int = 0
    gcd_calls: int = 0
    exact_divisions: int = 0


def walk(n, m=Fraction(3, 2)):
    if n < 0 or not 1 < m < 2:
        raise ValueError("use a nonnegative length and a multiplier strictly between 1 and 2")
    p, q = 1, 1
    arrivals, work = [], Work()
    for _ in range(n):
        p, q = p * m.numerator, q * m.denominator
        work.multiplications += 1
        work.integer_products += 2
        edge = q + q
        work.doublings += 1
        carry = int(p >= edge)
        work.comparisons += 1
        if carry:
            q = edge  # reuse the doubled denominator from the comparison
            work.halvings += 1
        common = gcd(p, q)
        p, q = p // common, q // common
        work.gcd_calls += 1
        work.exact_divisions += 2
        arrivals.append(Arrival(p, q, carry))
    return arrivals, work


def deliver(arrivals, channel):
    if channel == "carries":
        return tuple(a.carry for a in arrivals)
    if channel == "halvings":
        return tuple("halve" for a in arrivals if a.carry)
    raise ValueError("unknown channel")


def deadlines(bits, rho):
    """The rooted receiver gets one bit per multiplication, starting at one."""
    floor_failure = closed_failure = None
    count = 0
    for n, bit in enumerate(bits, start=1):
        count += bit
        product = n * rho
        residual = product - count
        if floor_failure is None and product // 1 != count:
            floor_failure = (n, count, residual)
        if closed_failure is None and not 0 <= residual <= 1:
            closed_failure = (n, count, residual)
    return floor_failure, closed_failure


def return_intervals(arrivals, k):
    if k < 1:
        raise ValueError("choose a positive number of later halvings")
    indices = [n for n, a in enumerate(arrivals, start=1) if a.carry]
    return tuple(zip(indices, indices[k:]))


def gate_replay(schedule):
    """E actuates one move; A squares once. The peg samples on Eve's last move."""
    if schedule.count("A") != 5 or schedule.count("E") != 5 or len(schedule) != 10:
        raise ValueError("a replay has five moves by each participant")
    arrivals, _ = walk(7)
    eve_segment = iter(arrivals[2:])  # open just after the halving at move 2
    x = Fraction(5, 4)
    target = x ** 32
    alice, eve = [], []
    posted = verdict = None
    later_halvings = 0
    for owner in schedule:
        if owner == "A":
            x = x * x
            alice.append(x)
            if len(alice) == 5:
                posted = x
        else:
            move = next(eve_segment)
            eve.append(move)
            later_halvings += move.carry
            if later_halvings == 3:
                verdict = posted == target
    return tuple(alice), tuple(eve), verdict


if __name__ == "__main__":
    arrivals, work = walk(18)
    for channel in ("carries", "halvings"):
        events = deliver(arrivals, channel)
        print(channel, events, "delivered", len(events))
    print("producer work", work)
    print("first failures", deadlines(deliver(arrivals, "carries"), Fraction(3, 5)))
    print("opening and third later halving", return_intervals(arrivals, 3))
    for ending in ("AE", "EA"):
        order = "EA" * 4 + ending
        print(order, "accepted", gate_replay(order)[2])
