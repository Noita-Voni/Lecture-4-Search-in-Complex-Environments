"""
Random-Restart Hill Climbing for the 8-Queens problem.

Runs standard hill climbing until it gets stuck, then randomly generates a brand
new board and repeats.  Given enough restarts it will eventually find a solution
with probability 1, demonstrating that local optima can be escaped through
multiple independent runs from different starting points.
"""

import random
from board import get_neighbors, count_conflicts, random_board
from algorithms.hill_climbing import hill_climbing_step


def random_restart_step(board, stuck):
    """
    Perform one step of random-restart hill climbing.

    Parameters
    ----------
    board : list[int]  — current board state
    stuck : bool       — True when hill climbing reached a local optimum last step

    Returns
    -------
    (new_board, new_conflicts, done, restarted)
        restarted : True if a new random board was generated this step
    """
    if stuck:
        # Generate a completely new random board
        new_board = random_board()
        return new_board, count_conflicts(new_board), False, True

    new_board, new_conflicts, done = hill_climbing_step(board)
    return new_board, new_conflicts, done, False
