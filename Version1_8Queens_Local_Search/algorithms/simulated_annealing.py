"""
Simulated Annealing for the 8-Queens problem.

At high temperature the algorithm freely accepts worse moves, allowing it to
escape local optima.  As temperature cools the behaviour converges to greedy
hill climbing.  The acceptance probability for a worsening move of magnitude
delta is exp(-delta / T).
"""

import math
import random
from board import get_neighbors, count_conflicts, random_board


# Cooling schedule parameters
INITIAL_TEMPERATURE = 30.0
COOLING_RATE = 0.995          # multiply T by this each step
MIN_TEMPERATURE = 0.01        # stop cooling below this


def simulated_annealing_step(board, temperature):
    """
    Perform one SA step.

    Returns
    -------
    (new_board, new_conflicts, new_temperature, done)
    """
    current_conflicts = count_conflicts(board)

    if current_conflicts == 0:
        return board, 0, temperature, True

    if temperature < MIN_TEMPERATURE:
        # Frozen — treat like hill climbing; if stuck, declare done
        return board, current_conflicts, temperature, True

    neighbours = get_neighbors(board)
    if not neighbours:
        return board, current_conflicts, temperature * COOLING_RATE, False

    chosen = random.choice(neighbours)
    chosen_conflicts = count_conflicts(chosen)
    delta = chosen_conflicts - current_conflicts  # positive = worse

    if delta < 0:
        # Improvement — always accept
        new_board = chosen
    else:
        # Accept worse move probabilistically
        prob = math.exp(-delta / temperature) if temperature > 0 else 0.0
        new_board = chosen if random.random() < prob else board

    new_temperature = temperature * COOLING_RATE
    new_conflicts = count_conflicts(new_board)
    return new_board, new_conflicts, new_temperature, new_conflicts == 0
