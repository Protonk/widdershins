"""Reusable phase messages at acknowledged handoffs. Request sizes are grid units."""
from fractions import Fraction as Q

if __package__:
    from .request_wheel import HomeCompletion
else:
    from request_wheel import HomeCompletion


def grid_class(grid, phase):
    if not isinstance(grid, int) or grid < 1:
        raise ValueError("the grid size must be a positive integer")
    if not isinstance(phase, (Q, int)) or not 0 <= phase < 1:
        raise ValueError("an exact phase in [0,1) is required")
    return (grid * phase) // 1


class GridReceiver:
    def __init__(self, grid, residue):
        if not isinstance(grid, int) or grid < 1:
            raise ValueError("the grid size must be a positive integer")
        if not isinstance(residue, int) or not 0 <= residue < grid:
            raise ValueError("residue outside the grid")
        self.grid = grid
        self.residue = residue
        self._busy = False

    def _completion(self):
        return "complete"

    def accept(self, units):
        """Stream one request. The updated phase message is reusable on acknowledgement."""
        if self._busy:
            raise RuntimeError("the preceding request is still active")
        if not isinstance(units, int) or units < 0:
            raise ValueError("a nonnegative integer grid request is required")
        count, next_residue = divmod(self.residue + units, self.grid)
        self._busy = True

        def deliveries():
            for _ in range(count):
                yield "tick"
            self.residue = next_residue
            self._busy = False
            yield self._completion()

        return deliveries()


class HomeGridReceiver(GridReceiver):
    def __init__(self, grid, residue, aligned):
        super().__init__(grid, residue)
        if not isinstance(aligned, bool):
            raise ValueError("an alignment bit is required")
        self.aligned = aligned

    def _completion(self):
        return HomeCompletion(self.residue == 0 and self.aligned)


def home_message(grid, phase):
    residue = grid_class(grid, phase)
    return HomeGridReceiver(grid, residue, grid * phase == residue)


if __name__ == "__main__":
    for phase in (Q(1, 3), Q(1, 2)):
        ordinary = GridReceiver(3, grid_class(3, phase))
        enriched = home_message(3, phase)
        print("phase", phase, "credit 2/3", tuple(ordinary.accept(2)), tuple(enriched.accept(2)))
