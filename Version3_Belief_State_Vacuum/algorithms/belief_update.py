"""
Belief update logic for the Belief-State Vacuum agent.

After the agent receives a percept and issues an action (and learns the
outcome), this module updates the agent's internal belief map accordingly.

Key ideas:
  - Observation → directly update the current cell.
  - Successful SUCK → mark current cell as KNOWN_CLEAN.
  - Failed SUCK / spread_dirt → introduce POSSIBLY_DIRTY uncertainty.
  - Failed movement → position belief stays unchanged.
"""

from belief_state import (
    UNKNOWN, POSSIBLY_DIRTY, KNOWN_DIRTY, KNOWN_CLEAN,
    update_uncertainty
)
from environment import GRID_W, GRID_H, CLEAN, DIRTY


def _neighbours(r, c):
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < GRID_H and 0 <= nc < GRID_W:
            yield nr, nc


def update_belief(belief, percept, action, outcome):
    """
    Update the agent's belief grid given a percept, the action it just took,
    and the outcome reported by the environment.

    Parameters
    ----------
    belief  : dict  — the agent's current belief state (modified in place)
    percept : dict  — {'pos': (r,c), 'local': CLEAN|DIRTY, ...}
    action  : str   — the action the agent issued
    outcome : str   — the result string from environment.apply_action

    Returns the updated belief dict.
    """
    pos = percept["pos"]
    r, c = pos

    # Update agent's known position from percept
    belief["pos"] = pos

    # Update local cell based on direct observation
    local = percept["local"]
    if local == DIRTY:
        belief["grid"][r][c] = KNOWN_DIRTY
    else:
        belief["grid"][r][c] = KNOWN_CLEAN

    # Refine beliefs based on action outcomes
    if action == "SUCK":
        if outcome == "cleaned":
            belief["grid"][r][c] = KNOWN_CLEAN
        elif outcome == "suck_failed":
            # Still dirty, but we know about this cell
            belief["grid"][r][c] = KNOWN_DIRTY
        elif outcome == "spread_dirt":
            # We cleaned here but may have dirtied a neighbour
            belief["grid"][r][c] = KNOWN_CLEAN
            for nr, nc in _neighbours(r, c):
                if belief["grid"][nr][nc] == KNOWN_CLEAN:
                    belief["grid"][nr][nc] = POSSIBLY_DIRTY

    elif action in ("UP", "DOWN", "LEFT", "RIGHT"):
        if outcome == "move_failed":
            # We didn't move — position already corrected by percept
            pass
        # No further belief changes needed for movement success

    update_uncertainty(belief)
    return belief
