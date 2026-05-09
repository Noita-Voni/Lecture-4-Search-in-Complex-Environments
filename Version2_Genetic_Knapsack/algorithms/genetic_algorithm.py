"""
Core genetic algorithm loop for the knapsack problem.

Orchestrates: initialisation → evaluation → selection → crossover →
mutation → elitism → next generation.

All operator implementations are imported from their own modules so that each
concept can be studied in isolation.
"""

import random
from knapsack_problem import random_chromosome, fitness, NUM_ITEMS
from algorithms.selection import tournament_selection
from algorithms.crossover import one_point_crossover
from algorithms.mutation  import bit_flip_mutation
from algorithms.elitism   import apply_elitism

POP_SIZE     = 30
ELITE_COUNT  = 2


def init_population(size=POP_SIZE):
    """Create an initial population of random chromosomes."""
    return [random_chromosome() for _ in range(size)]


def evaluate(population):
    """Return a list of fitness scores (one per chromosome)."""
    return [fitness(chrom) for chrom in population]


def next_generation(population, fitnesses, mutation_rate=0.02, crossover_rate=0.8):
    """
    Produce the next generation via selection, crossover, and mutation,
    then apply elitism to protect the best individuals.

    Returns (new_population, new_fitnesses).
    """
    new_pop = []

    # Fill new population with offspring
    while len(new_pop) < len(population):
        parent1 = tournament_selection(population, fitnesses)
        parent2 = tournament_selection(population, fitnesses)

        child1, child2 = one_point_crossover(parent1, parent2, crossover_rate)

        child1 = bit_flip_mutation(child1, mutation_rate)
        child2 = bit_flip_mutation(child2, mutation_rate)

        new_pop.append(child1)
        if len(new_pop) < len(population):
            new_pop.append(child2)

    # Elitism: carry over best from old generation
    new_pop = apply_elitism(population, fitnesses, new_pop, ELITE_COUNT)

    new_fitnesses = evaluate(new_pop)
    return new_pop, new_fitnesses


def best_individual(population, fitnesses):
    """Return (chromosome, fitness) of the fittest individual."""
    idx = max(range(len(fitnesses)), key=lambda i: fitnesses[i])
    return population[idx], fitnesses[idx]


def average_fitness(fitnesses):
    return sum(fitnesses) / len(fitnesses) if fitnesses else 0
