"""
Stochastic Hill Climbing for the 8-Queens problem.

Instead of always picking the best neighbour, randomly selects one from the set
of neighbours that strictly improve the current conflict count.  This adds
diversity and can sometimes escape narrow basins that trap steepest-ascent HC.
"""

import random
from board import get_neighbors, count_conflicts


def stochastic_hill_climbing_step(board):
    """
    Perform one step of stochastic hill climbing.

    Returns
    -------
    (new_board, new_conflicts, done)
    """
    current_conflicts = count_conflicts(board)

    if current_conflicts == 0:
        return board, 0, True

    better_neighbours = []
    for neighbour in get_neighbors(board):
        c = count_conflicts(neighbour)
        if c < current_conflicts:
            better_neighbours.append((neighbour, c))

    if not better_neighbours:
        # Local optimum — no strictly improving neighbours
        return board, current_conflicts, True

    chosen_board, chosen_conflicts = random.choice(better_neighbours)
    return chosen_board, chosen_conflicts, chosen_conflicts == 0
