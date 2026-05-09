"""
Simplified AND-OR search / conditional planner for the vacuum world.

In a nondeterministic environment, a plan is not a simple action sequence but
a *conditional plan* (a tree):
  - OR nodes represent agent choices (pick the best action).
  - AND nodes represent the different outcomes that must all be handled.

This implementation builds a small lookahead tree from the current belief state
and returns the best action together with a human-readable tree preview.

Depth is kept shallow (depth ≤ 3) so the visualizer can display it.
"""

from environment import GRID_W, GRID_H, CLEAN, DIRTY
from belief_state import KNOWN_DIRTY, UNKNOWN, POSSIBLY_DIRTY, KNOWN_CLEAN
from algorithms.nondeterministic_actions import ACTIONS, possible_outcomes


MAX_DEPTH = 3   # shallow lookahead


def _heuristic(belief_grid, agent_pos):
    """
    Simple heuristic: number of dirty / uncertain cells + distance to nearest
    dirty cell (if any).
    """
    dirty = sum(
        1 for r in range(GRID_H) for c in range(GRID_W)
        if belief_grid[r][c] in (KNOWN_DIRTY, POSSIBLY_DIRTY, UNKNOWN)
    )
    return dirty


def _simulate_action(belief_grid, agent_pos, action):
    """
    Deterministic simulation of the most likely outcome of `action` on a
    *copy* of the belief grid.  Returns (new_grid, new_pos).
    """
    from environment import _neighbours
    r, c = agent_pos
    grid = [row[:] for row in belief_grid]

    if action == "SUCK":
        grid[r][c] = KNOWN_CLEAN
    elif action in ("UP", "DOWN", "LEFT", "RIGHT"):
        deltas = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
        dr, dc = deltas[action]
        nr, nc = r + dr, c + dc
        if 0 <= nr < GRID_H and 0 <= nc < GRID_W:
            agent_pos = (nr, nc)

    return grid, agent_pos


def and_or_search(belief, max_depth=MAX_DEPTH):
    """
    Run a shallow AND-OR lookahead from the current belief state.

    Returns (best_action, tree_lines) where tree_lines is a list of strings
    for the visualizer to display.
    """
    best_action = None
    best_score  = float("inf")
    tree_lines  = ["AND-OR Tree (depth 2):"]

    for action in ACTIONS:
        if action == "NOOP":
            continue

        line = f"  OR: {action}"
        sub_scores = []

        for outcome, prob in possible_outcomes(action):
            grid2, pos2 = _simulate_action(
                belief["grid"], belief["pos"] or (0, 0), action
            )
            score = _heuristic(grid2, pos2)
            sub_scores.append(score * prob)
            line += f"\n    AND [{outcome} p={prob:.2f}] → h={score}"

        expected = sum(sub_scores)
        line += f"\n    E[h] = {expected:.2f}"
        tree_lines.append(line)

        if expected < best_score:
            best_score  = expected
            best_action = action

    return best_action, tree_lines
