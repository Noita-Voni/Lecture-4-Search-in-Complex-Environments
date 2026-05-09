"""
Main entry point for Version 2: Genetic Knapsack Solver.

Handles the Pygame event loop, parameter controls, and connects the genetic
algorithm to the visualizer.  All GA logic lives in algorithms/.
"""

import sys
import pygame

sys.path.insert(0, ".")

from visualizer import Visualizer
from algorithms.genetic_algorithm import (
    init_population, evaluate, next_generation,
    best_individual, average_fitness
)

STEP_DELAY_MS    = 100
MUT_RATE_STEP    = 0.005
CROSS_RATE_STEP  = 0.05
MUT_RATE_MIN     = 0.001
MUT_RATE_MAX     = 0.20
CROSS_RATE_MIN   = 0.2
CROSS_RATE_MAX   = 1.0


def make_state():
    pop      = init_population()
    fits     = evaluate(pop)
    best, bf = best_individual(pop, fits)
    return {
        "population":       pop,
        "fitnesses":        fits,
        "generation":       0,
        "best_chrom":       best,
        "best_fitness":     bf,
        "avg_fitness":      average_fitness(fits),
        "fitness_history":  [bf],
        "avg_history":      [average_fitness(fits)],
        "mutation_rate":    0.02,
        "crossover_rate":   0.8,
        "running":          False,
        "last_tick":        0,
    }


def advance(state):
    pop, fits = next_generation(
        state["population"],
        state["fitnesses"],
        mutation_rate=state["mutation_rate"],
        crossover_rate=state["crossover_rate"],
    )
    best, bf = best_individual(pop, fits)
    avg      = average_fitness(fits)

    state["population"]       = pop
    state["fitnesses"]        = fits
    state["generation"]      += 1
    state["best_chrom"]       = best
    state["best_fitness"]     = max(state["best_fitness"], bf)
    state["avg_fitness"]      = avg
    state["fitness_history"].append(state["best_fitness"])
    state["avg_history"].append(avg)


def main():
    vis   = Visualizer()
    state = make_state()

    running = True
    while running:
        now = pygame.time.get_ticks()

        for event in vis.poll_events():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    state["running"] = not state["running"]

                elif event.key == pygame.K_n:
                    state["running"] = False
                    advance(state)

                elif event.key == pygame.K_r:
                    state = make_state()

                elif event.key == pygame.K_UP:
                    state["mutation_rate"] = min(
                        state["mutation_rate"] + MUT_RATE_STEP, MUT_RATE_MAX
                    )
                elif event.key == pygame.K_DOWN:
                    state["mutation_rate"] = max(
                        state["mutation_rate"] - MUT_RATE_STEP, MUT_RATE_MIN
                    )
                elif event.key == pygame.K_RIGHT:
                    state["crossover_rate"] = min(
                        state["crossover_rate"] + CROSS_RATE_STEP, CROSS_RATE_MAX
                    )
                elif event.key == pygame.K_LEFT:
                    state["crossover_rate"] = max(
                        state["crossover_rate"] - CROSS_RATE_STEP, CROSS_RATE_MIN
                    )
                elif event.key == pygame.K_s:
                    state["running"] = False
                    for _ in range(100):
                        advance(state)
                    print(f"After 100 fast generations: best={state['best_fitness']}, "
                          f"gen={state['generation']}")

        if state["running"] and (now - state["last_tick"]) >= STEP_DELAY_MS:
            advance(state)
            state["last_tick"] = now

        vis.render(
            best_chrom      = state["best_chrom"],
            generation      = state["generation"],
            best_fitness    = state["best_fitness"],
            avg_fitness     = state["avg_fitness"],
            fitness_history = state["fitness_history"],
            avg_history     = state["avg_history"],
            mutation_rate   = state["mutation_rate"],
            crossover_rate  = state["crossover_rate"],
            running         = state["running"],
        )

    vis.quit()


if __name__ == "__main__":
    main()
