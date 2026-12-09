"""Private doubling trace and three receivers for it."""
from fractions import Fraction


def trace(x):
    x = Fraction(x)
    if x < 1:
        raise ValueError("the input must be at least one")
    y, k = 1, 0
    yield y, k
    while 2 * y <= x:
        y, k = 2 * y, k + 1
        yield y, k


def deliver(x, channel):
    if channel not in ("halt", "data", "iterations"):
        raise ValueError("unknown channel")
    events = []
    for _, k in trace(x):
        if k and channel == "iterations":
            events.append(("step",))
    events.append(("result", k) if channel == "data" else ("halt",))
    return tuple(events)


if __name__ == "__main__":
    for x in (4, Fraction(15, 2), 8):
        print(x, *(deliver(x, channel) for channel in ("data", "halt", "iterations")))
