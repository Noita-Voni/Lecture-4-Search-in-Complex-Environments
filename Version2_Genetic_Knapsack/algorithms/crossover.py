"""
Crossover operators for the genetic algorithm.

Crossover combines two parent chromosomes to produce offspring that share
traits from both parents.  One-point crossover is simple yet effective for
binary representations.
"""

import random


def one_point_crossover(parent1, parent2, crossover_rate=0.8):
    """
    One-point crossover.

    With probability `crossover_rate`, pick a random cut point and swap
    the tails of the two parents to produce two children.  Otherwise
    return copies of the parents unchanged.
    """
    if random.random() > crossover_rate:
        return parent1[:], parent2[:]

    n     = len(parent1)
    point = random.randint(1, n - 1)

    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]
    return child1, child2


def two_point_crossover(parent1, parent2, crossover_rate=0.8):
    """
    Two-point crossover.

    Swaps the segment between two randomly chosen cut points.  Preserves
    more of each parent's structure than one-point crossover.
    """
    if random.random() > crossover_rate:
        return parent1[:], parent2[:]

    n      = len(parent1)
    p1, p2 = sorted(random.sample(range(1, n), 2))

    child1 = parent1[:p1] + parent2[p1:p2] + parent1[p2:]
    child2 = parent2[:p1] + parent1[p1:p2] + parent2[p2:]
    return child1, child2
