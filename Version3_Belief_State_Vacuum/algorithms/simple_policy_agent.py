"""
Simple Policy Agent for the Belief-State Vacuum demo.

A baseline reflex-like policy:
  1. If the current cell is dirty → SUCK.
  2. Else if there are any known dirty cells → move toward the nearest one.
  3. Else → move toward an unknown cell (random direction if none found).

This is compared to the online search agent to show the value of maintaining
an explicit belief state and planning ahead.
"""

import random
from collections import deque
from belief_state import KNOWN_DIRTY, UNKNOWN, POSSIBLY_DIRTY
from environment  import GRID_W, GRID_H

DIRECTIONS = ["UP", "DOWN", "LEFT", "RIGHT"]


def _bfs_step(start, targets):
    """Return first move toward nearest target, or None."""
    if not targets:
        return None
    target_set = set(targets)
    queue      = deque([(start, [])])
    seen       = {start}
    while queue:
        (r, c), path = queue.popleft()
        if (r, c) in target_set:
            return path[0] if path else None
        for action, (dr, dc) in [
            ("UP",    (-1, 0)), ("DOWN",  (1, 0)),
            ("LEFT",  (0, -1)), ("RIGHT", (0, 1))
        ]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_H and 0 <= nc < GRID_W and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append(((nr, nc), path + [action]))
    return None


def simple_policy_action(belief, percept):
    """
    Choose action using the simple policy.

    Parameters
    ----------
    belief  : dict — agent's belief state
    percept : dict — current percept (pos, local dirt status)
    """
    from environment import DIRTY
    pos = percept["pos"]
    r, c = pos

    # Rule 1: suck if dirty
    if percept["local"] == DIRTY:
        return "SUCK"

    # Rule 2: move toward a known dirty cell in belief
    dirty_cells = [
        (br, bc) for br in range(GRID_H) for bc in range(GRID_W)
        if belief["grid"][br][bc] == KNOWN_DIRTY
    ]
    if dirty_cells:
        move = _bfs_step(pos, dirty_cells)
        if move:
            return move

    # Rule 3: explore unknown cells
    unknown = [
        (br, bc) for br in range(GRID_H) for bc in range(GRID_W)
        if belief["grid"][br][bc] in (UNKNOWN, POSSIBLY_DIRTY)
    ]
    if unknown:
        move = _bfs_step(pos, unknown)
        if move:
            return move

    # Rule 4: random move as last resort
    return random.choice(DIRECTIONS)
