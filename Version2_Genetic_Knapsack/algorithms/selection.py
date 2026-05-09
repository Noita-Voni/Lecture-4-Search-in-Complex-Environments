"""
Selection operators for the genetic algorithm.

Selection pressure determines which chromosomes are more likely to become
parents.  Too much pressure causes premature convergence; too little slows
learning.
"""

import random


def tournament_selection(population, fitnesses, k=3):
    """
    Tournament selection: randomly sample k individuals and return the fittest.

    k=3 is a common default.  Larger k = more selection pressure.
    """
    indices  = random.sample(range(len(population)), k)
    best_idx = max(indices, key=lambda i: fitnesses[i])
    return population[best_idx][:]


def roulette_wheel_selection(population, fitnesses):
    """
    Fitness-proportionate (roulette-wheel) selection.

    Each individual's probability of being chosen is proportional to its
    fitness.  Fails when fitnesses are negative or close to zero.
    """
    total = sum(fitnesses)
    if total == 0:
        return random.choice(population)[:]

    r      = random.uniform(0, total)
    cumsum = 0
    for chrom, fit in zip(population, fitnesses):
        cumsum += fit
        if cumsum >= r:
            return chrom[:]
    return population[-1][:]
