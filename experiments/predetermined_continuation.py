"""One public credit schedule. Request progress is counted at acknowledgements."""
from bisect import bisect_right
from fractions import Fraction as Q

if __package__:
    from .request_wheel import Executor, HomeCompletion, home_request, request
else:
    from request_wheel import Executor, HomeCompletion, home_request, request


def harmonic_credits(horizon):
    if not isinstance(horizon, int) or horizon < 0:
        raise ValueError("the announced horizon must be a nonnegative integer")
    return (Q(1, n) for n in range(1, horizon + 1))


def deliveries(credits, submit):
    """Drain each accepted request through its acknowledgement before submitting again."""
    for credit in credits:
        for event in submit(credit):
            yield event
            if event == "complete" or isinstance(event, HomeCompletion):
                break
        else:
            raise RuntimeError("the request ended before its acknowledgement")


def harmonic_sums(horizon):
    total = Q(0)
    for credit in harmonic_credits(horizon):
        total += credit
        yield total


def initial_cuts(horizon):
    """Cut positions in the initial phase space, in request order."""
    return ((-h) % 1 for h in harmonic_sums(horizon))


def floor_oracle(phase, credits, enhanced=False):
    """Independent lifted-coordinate calculation for a legal initial phase."""
    if not isinstance(phase, (Q, int)) or not 0 <= phase < 1:
        raise ValueError("an exact phase in [0,1) is required")
    lifted, previous = Q(phase), 0
    for credit in credits:
        if not isinstance(credit, (Q, int)) or credit < 0:
            raise ValueError("a nonnegative exact credit is required")
        lifted += credit
        ticks = lifted // 1
        for _ in range(ticks - previous):
            yield "tick"
        yield HomeCompletion(lifted == ticks) if enhanced else "complete"
        previous = ticks


def cumulative_counts(events):
    ticks = 0
    for event in events:
        if event == "tick":
            ticks += 1
        elif event == "complete" or isinstance(event, HomeCompletion):
            yield ticks
        else:
            raise ValueError("unrecognized delivery")


def mixed_audit(phase):
    machine = Executor(phase)
    states = []
    for credit in (Q(1, 2), Q(1, 3)):
        record = tuple(request(machine, credit))
        states.append((machine.inspect().phase, record))
    return states


class Partition:
    """Initial-phase cells for a public horizon, in increasing order."""
    def __init__(self, horizon):
        self.cuts = tuple(initial_cuts(horizon))
        self.edges = tuple(sorted({Q(0), *self.cuts})) + (Q(1),)

    def encode(self, phase):
        if not isinstance(phase, (Q, int)) or not 0 <= phase < 1:
            raise ValueError("expected an exact phase in [0,1)")
        return bisect_right(self.edges, phase) - 1

    def representative(self, message):
        if not isinstance(message, int) or not 0 <= message < len(self.edges)-1:
            raise ValueError("message outside the announced partition")
        return self.edges[message]


def emulate(horizon, message):
    """The public receiver has only the horizon and the single encoded message."""
    phase = Partition(horizon).representative(message)
    machine = Executor(phase)
    return deliveries(harmonic_credits(horizon), lambda u: request(machine, u))


class IdentifyingObserver:
    """Public ordinary port. Bounds refer to the original phase."""
    def __init__(self):
        self.lower, self.upper = Q(0), Q(1)
        self.acknowledgements = self.ticks = 0
        self.harmonic_sum = Q(0)
        self.last_refinement = None

    def receive(self, event):
        if event == "tick":
            self.ticks += 1
            return
        if event != "complete":
            raise ValueError("expected an ordinary delivery")
        self.acknowledgements += 1
        self.harmonic_sum += Q(1, self.acknowledgements)
        candidate = self.ticks - self.harmonic_sum
        bounds = max(self.lower, candidate), min(self.upper, candidate + 1)
        if bounds[0] >= bounds[1]:
            raise ValueError("inconsistent delivered tallies")
        if bounds != (self.lower, self.upper):
            self.last_refinement = self.acknowledgements
        self.lower, self.upper = bounds


def demonstrate(phase, horizon, audit=False):
    machine, observer = Executor(phase), IdentifyingObserver()
    for event in deliveries(harmonic_credits(horizon), lambda u: request(machine, u)):
        observer.receive(event)
        if event == "complete":
            print(f"ack {observer.acknowledgements}: compatible [{observer.lower}, "
                  f"{observer.upper}), last refinement {observer.last_refinement}")
            if audit:
                print(f"  private audit: initial {phase}, current {machine.inspect().phase}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Q, default=Q(1, 3), help="private simulator input")
    parser.add_argument("--horizon", type=int, default=8)
    parser.add_argument("--audit", action="store_true", help="also display private wheel values")
    args = parser.parse_args()
    demonstrate(args.initial, args.horizon, args.audit)
