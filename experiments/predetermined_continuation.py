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
