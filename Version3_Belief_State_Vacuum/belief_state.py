"""
Agent belief state for the Belief-State Vacuum demo.

The agent maintains a grid of *belief values* for each cell:
    UNKNOWN      — the agent has never visited this cell.
    POSSIBLY_DIRTY — the agent suspects the cell may be dirty (e.g., after a
                    failed suck that could have spread dirt).
    KNOWN_DIRTY  — the agent has directly observed the cell as dirty.
    KNOWN_CLEAN  — the agent has directly observed the cell as clean.

The belief state is the agent's internal model — it may differ from the true
world when actions fail or when partial observability hides information.
"""

from environment import GRID_W, GRID_H

UNKNOWN        = 0
POSSIBLY_DIRTY = 1
KNOWN_DIRTY    = 2
KNOWN_CLEAN    = 3


def make_belief():
    """Return a fresh belief map (all cells unknown) and an unknown position."""
    grid = [[UNKNOWN] * GRID_W for _ in range(GRID_H)]
    return {"grid": grid, "pos": None, "uncertainty": GRID_W * GRID_H}


def update_uncertainty(belief):
    """Recompute how many cells are UNKNOWN or POSSIBLY_DIRTY."""
    count = sum(
        1 for r in range(GRID_H) for c in range(GRID_W)
        if belief["grid"][r][c] in (UNKNOWN, POSSIBLY_DIRTY)
    )
    belief["uncertainty"] = count


def known_dirty_cells(belief):
    """Return list of (row, col) cells the agent believes are dirty."""
    return [
        (r, c)
        for r in range(GRID_H) for c in range(GRID_W)
        if belief["grid"][r][c] == KNOWN_DIRTY
    ]


def unknown_cells(belief):
    """Return cells that are UNKNOWN or POSSIBLY_DIRTY."""
    return [
        (r, c)
        for r in range(GRID_H) for c in range(GRID_W)
        if belief["grid"][r][c] in (UNKNOWN, POSSIBLY_DIRTY)
    ]
