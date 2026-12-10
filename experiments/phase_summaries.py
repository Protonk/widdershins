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

    def _advance(self, units):
        if not isinstance(units, int) or units < 0:
            raise ValueError("a nonnegative integer grid request is required")
        count, self.residue = divmod(self.residue + units, self.grid)
        return count

    def accept(self, units):
        count = self._advance(units)
        return ("tick",) * count + ("complete",)


class HomeGridReceiver(GridReceiver):
    def __init__(self, grid, residue, aligned):
        super().__init__(grid, residue)
        if not isinstance(aligned, bool):
            raise ValueError("an alignment bit is required")
        self.aligned = aligned

    def accept(self, units):
        count = self._advance(units)
        return ("tick",) * count + (HomeCompletion(self.residue == 0 and self.aligned),)


def home_message(grid, phase):
    residue = grid_class(grid, phase)
    return HomeGridReceiver(grid, residue, grid * phase == residue)


if __name__ == "__main__":
    for phase in (Q(1, 3), Q(1, 2)):
        ordinary = GridReceiver(3, grid_class(3, phase))
        enriched = home_message(3, phase)
        print("phase", phase, "credit 2/3", ordinary.accept(2), enriched.accept(2))
