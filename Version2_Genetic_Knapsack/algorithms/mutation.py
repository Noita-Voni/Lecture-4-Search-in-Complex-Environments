"""
Mutation operator for the genetic algorithm.

Mutation introduces random variation into the population, preventing premature
convergence by exploring new regions of the search space.  For binary
chromosomes, bit-flip mutation independently flips each bit with probability
`mutation_rate`.
"""

import random


def bit_flip_mutation(chromosome, mutation_rate=0.02):
    """
    Bit-flip mutation.

    Each gene is independently flipped (0→1 or 1→0) with probability
    `mutation_rate`.  Returns a new chromosome; the original is unchanged.
    """
    return [
        1 - gene if random.random() < mutation_rate else gene
        for gene in chromosome
    ]
