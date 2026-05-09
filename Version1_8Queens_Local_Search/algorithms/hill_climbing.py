"""
Hill Climbing for the 8-Queens problem.

Greedy local search: always move to the neighbour with the fewest conflicts.
Stops when no neighbour improves the current state (local optimum).
"""

from board import get_neighbors, count_conflicts


def hill_climbing_step(board):
    """
    Perform one step of steepest-ascent hill climbing.

    Returns
    -------
    (new_board, new_conflicts, done)
        new_board      : the board after the step (same object if no improvement)
        new_conflicts  : number of attacking pairs in new_board
        done           : True if a local optimum or solution was reached
    """
    current_conflicts = count_conflicts(board)

    if current_conflicts == 0:
        return board, 0, True  # already solved

    best_board = board
    best_conflicts = current_conflicts

    for neighbour in get_neighbors(board):
        c = count_conflicts(neighbour)
        if c < best_conflicts:
            best_board = neighbour
            best_conflicts = c

    if best_conflicts >= current_conflicts:
        # No improvement found — local optimum
        return board, current_conflicts, True

    return best_board, best_conflicts, best_conflicts == 0
