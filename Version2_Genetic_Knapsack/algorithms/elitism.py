"""
Elitism for the genetic algorithm.

Elitism guarantees that the best individual(s) from one generation survive
unchanged into the next.  Without elitism, crossover and mutation may destroy
the best solution found so far.  With too much elitism the population loses
diversity.
"""


def apply_elitism(old_population, old_fitnesses, new_population, elite_count=1):
    """
    Replace the `elite_count` worst individuals in `new_population` with the
    `elite_count` best from `old_population`.

    Returns the updated new_population (modified in place and returned).
    """
    # Sort old population by fitness descending and pick top elite_count
    sorted_old = sorted(
        zip(old_population, old_fitnesses),
        key=lambda x: x[1],
        reverse=True
    )
    elites = [chrom[:] for chrom, _ in sorted_old[:elite_count]]

    # Replace the last elite_count individuals (typically the weakest after GA step)
    for i, elite in enumerate(elites):
        new_population[-(i + 1)] = elite

    return new_population
