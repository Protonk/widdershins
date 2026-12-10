"""Reusable phase messages at acknowledged handoffs. Request sizes are grid units."""
from fractions import Fraction as Q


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

    def accept(self, units):
        if not isinstance(units, int) or units < 0:
            raise ValueError("a nonnegative integer grid request is required")
        count, self.residue = divmod(self.residue + units, self.grid)
        return ("tick",) * count + ("complete",)
