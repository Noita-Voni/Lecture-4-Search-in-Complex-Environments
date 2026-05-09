"""
Local Beam Search for the 8-Queens problem.

Maintains k candidate boards simultaneously.  Each step generates all neighbours
of every board in the beam and keeps the best k across the combined pool.
Unlike running k independent hill-climbing searches, information is shared across
the beams, giving the search more power but also the risk of converging to the
same local optimum (beam collapse).
"""

import random
from board import get_neighbors, count_conflicts, random_board

DEFAULT_BEAM_WIDTH = 4


def init_beam(k=DEFAULT_BEAM_WIDTH):
    """Return k random boards as the initial beam."""
    return [random_board() for _ in range(k)]


def local_beam_search_step(beams):
    """
    Perform one step of local beam search.

    Parameters
    ----------
    beams : list[list[int]]  — current beam (k boards)

    Returns
    -------
    (new_beams, best_conflicts, done)
        new_beams      : updated beam of k boards
        best_conflicts : conflict count of the best board in the beam
        done           : True if a solution was found
    """
    k = len(beams)

    # Check if any current board is already a solution
    for b in beams:
        if count_conflicts(b) == 0:
            return beams, 0, True

    # Generate all neighbours from all boards in the beam
    all_neighbours = []
    for b in beams:
        for nb in get_neighbors(b):
            all_neighbours.append((nb, count_conflicts(nb)))

    if not all_neighbours:
        return beams, min(count_conflicts(b) for b in beams), True

    # Sort by conflict count and keep the best k
    all_neighbours.sort(key=lambda x: x[1])
    new_beams = [nb for nb, _ in all_neighbours[:k]]
    best_conflicts = all_neighbours[0][1]

    return new_beams, best_conflicts, best_conflicts == 0
