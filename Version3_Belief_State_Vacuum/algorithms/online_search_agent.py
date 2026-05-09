"""
Online Search Agent for the Belief-State Vacuum demo.

An online search agent interleaves sensing and acting: it cannot plan a
complete sequence in advance because it does not know the full world state.
Instead it:
  1. Senses the current cell.
  2. Updates its belief state.
  3. Chooses the next action based on what it knows so far.
  4. Acts and observes the outcome.
  5. Repeats.

Strategy: DFS-like exploration with backtracking.
- If current cell is KNOWN_DIRTY → SUCK.
- Else move toward the nearest UNKNOWN or POSSIBLY_DIRTY cell (BFS path).
- If all cells are KNOWN_CLEAN → done.
"""

from collections import deque
from belief_state import KNOWN_DIRTY, UNKNOWN, POSSIBLY_DIRTY, KNOWN_CLEAN
from environment  import GRID_W, GRID_H


def _bfs_next_move(start, targets, visited_set):
    """
    BFS from `start` toward the nearest cell in `targets`.
    Returns the first move direction ('UP'/'DOWN'/'LEFT'/'RIGHT') or None.
    `visited_set` is used to avoid re-visiting cells if needed.
    """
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


def online_agent_action(belief):
    """
    Choose the next action for the online search agent given its current belief.

    Returns an action string: 'SUCK', 'UP', 'DOWN', 'LEFT', 'RIGHT', or 'NOOP'.
    """
    pos = belief["pos"]
    if pos is None:
        return "NOOP"

    r, c       = pos
    cell_state = belief["grid"][r][c]

    # Priority 1: clean if the current cell is known dirty
    if cell_state == KNOWN_DIRTY:
        return "SUCK"

    # Priority 2: move toward a known dirty cell
    dirty_cells = [
        (br, bc) for br in range(GRID_H) for bc in range(GRID_W)
        if belief["grid"][br][bc] == KNOWN_DIRTY
    ]
    if dirty_cells:
        move = _bfs_next_move(pos, dirty_cells, set())
        if move:
            return move

    # Priority 3: explore unknown / possibly dirty cells
    unknown_cells = [
        (br, bc) for br in range(GRID_H) for bc in range(GRID_W)
        if belief["grid"][br][bc] in (UNKNOWN, POSSIBLY_DIRTY)
    ]
    if unknown_cells:
        move = _bfs_next_move(pos, unknown_cells, set())
        if move:
            return move

    # All cells known and clean
    return "NOOP"
