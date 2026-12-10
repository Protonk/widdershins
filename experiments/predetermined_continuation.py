"""One public credit schedule. Request progress is counted at acknowledgements."""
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


if __name__ == "__main__":
    for initial in (Q(1, 12), Q(1, 4)):
        print("private mixed-grid audit", initial, mixed_audit(initial))
