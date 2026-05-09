"""
Actual world environment for the Belief-State Vacuum demo.

The world is a GRID_W × GRID_H grid of cells.  Each cell is either CLEAN or
DIRTY.  The agent occupies one cell at a time.

This module is the ground truth — the agent cannot directly read it when
partial observability is active.
"""

import random

GRID_W = 5
GRID_H = 4

CLEAN = 0
DIRTY = 1

DIRT_PROB = 0.4   # probability a cell starts dirty


def make_world(dirty_prob=DIRT_PROB):
    """Return a fresh random grid and a starting agent position."""
    grid = [[DIRTY if random.random() < dirty_prob else CLEAN
             for _ in range(GRID_W)] for _ in range(GRID_H)]
    pos  = (random.randint(0, GRID_H - 1), random.randint(0, GRID_W - 1))
    return grid, pos


def get_percept(grid, pos, partial_obs=True):
    """
    Return what the agent senses at its current position.

    In the fully observable case the agent receives the complete grid.
    In the partial-observation case it only receives its position and
    whether the current cell is dirty.
    """
    r, c  = pos
    local = grid[r][c]
    if partial_obs:
        return {"pos": pos, "local": local}
    else:
        # Full observation (for comparison baseline)
        return {"pos": pos, "local": local, "grid": [row[:] for row in grid]}


def apply_action(grid, pos, action, nondeterministic=True):
    """
    Apply an action to the world and return (new_grid, new_pos, outcome).

    Actions: 'UP', 'DOWN', 'LEFT', 'RIGHT', 'SUCK', 'NOOP'

    In nondeterministic mode:
      - Movement fails (stays put) with probability 0.15.
      - SUCK cleans with probability 0.85; with prob 0.10 it fails;
        with prob 0.05 it spreads dirt to a random adjacent cell.
    """
    r, c = pos
    new_grid = [row[:] for row in grid]  # copy
    outcome  = "ok"

    if action == "NOOP":
        return new_grid, pos, "noop"

    if action == "SUCK":
        roll = random.random() if nondeterministic else 0.0
        if roll < 0.85:
            new_grid[r][c] = CLEAN
            outcome = "cleaned"
        elif roll < 0.95:
            outcome = "suck_failed"
        else:
            # Spread dirt
            new_grid[r][c] = CLEAN
            neighbours = _neighbours(r, c)
            if neighbours:
                nr, nc = random.choice(neighbours)
                new_grid[nr][nc] = DIRTY
            outcome = "spread_dirt"
        return new_grid, pos, outcome

    # Movement
    deltas = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
    dr, dc = deltas[action]
    nr, nc = r + dr, c + dc

    if nondeterministic and random.random() < 0.15:
        outcome = "move_failed"
        return new_grid, pos, outcome  # movement failed

    if 0 <= nr < GRID_H and 0 <= nc < GRID_W:
        new_pos = (nr, nc)
    else:
        new_pos = pos   # wall collision
        outcome = "wall"

    return new_grid, new_pos, outcome


def is_all_clean(grid):
    return all(grid[r][c] == CLEAN for r in range(GRID_H) for c in range(GRID_W))


def dirty_count(grid):
    return sum(grid[r][c] == DIRTY for r in range(GRID_H) for c in range(GRID_W))


def _neighbours(r, c):
    result = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < GRID_H and 0 <= nc < GRID_W:
            result.append((nr, nc))
    return result
