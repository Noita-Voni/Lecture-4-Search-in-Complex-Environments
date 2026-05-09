# Version 2: Genetic Knapsack Solver

## What This Version Demonstrates

This version shows **evolutionary computation** — specifically a **Genetic
Algorithm (GA)** applied to the classic **0/1 Knapsack Problem**.

The knapsack problem is NP-hard: with N items there are 2^N possible subsets.
Exhaustive search is infeasible for large N.  A GA can find near-optimal
solutions efficiently by mimicking biological evolution: selection, crossover,
and mutation applied to a population of candidate solutions.

## Problem Encoding

Each candidate solution (**chromosome**) is a binary list of length N:
`chromosome[i] = 1` means item i is included in the knapsack.

**Fitness** = total value of selected items, penalised when total weight exceeds
the capacity (penalty = 3 × excess weight).

## Algorithms / Components Implemented

### 1. Genetic Algorithm (`genetic_algorithm.py`)
The main evolutionary loop:
1. Initialise random population.
2. Evaluate fitness for each chromosome.
3. Select parents (tournament selection).
4. Apply crossover to produce children.
5. Apply mutation to introduce variation.
6. Apply elitism to protect the best.
7. Repeat from step 2.

**Teaches:** How evolution-inspired search works as a complete system.

### 2. Selection (`selection.py`)
- **Tournament selection** — sample k individuals, keep the best.  Controls
  selection pressure without requiring fitness to be non-negative.
- **Roulette-wheel selection** — proportional to fitness; provided as an
  alternative.

**Teaches:** How selection pressure shapes which solutions contribute to the
next generation.

### 3. Crossover (`crossover.py`)
- **One-point crossover** — split parents at a random point and swap tails.
- **Two-point crossover** — swap the middle segment between two cut points.

**Teaches:** Recombination: combining good partial solutions from two parents.

### 4. Mutation (`mutation.py`)
Bit-flip mutation: independently flip each bit with probability `mutation_rate`.

**Teaches:** Variation and escaping premature convergence.  Without mutation
the population can only explore what crossover provides.

### 5. Elitism (`elitism.py`)
Copy the top `elite_count` individuals unchanged into the next generation.

**Teaches:** How to guarantee the best solution found is never lost, at the
cost of slightly reducing diversity.

## How to Run

```bash
cd Version2_Genetic_Knapsack
python main.py
```

Requires `pygame` (`pip install pygame`).

## Controls

| Key          | Action                                    |
|--------------|-------------------------------------------|
| `SPACE`      | Run / pause evolution                     |
| `N`          | Advance exactly one generation            |
| `R`          | Reset population                          |
| `UP / DOWN`  | Increase / decrease mutation rate by 0.005|
| `LEFT / RIGHT` | Decrease / increase crossover rate by 0.05|
| `S`          | Run 100 generations instantly             |

## What to Observe

- **Fitness graph** — the best (blue) line should rise quickly then plateau;
  the average (yellow) line follows more slowly.
- **Chromosome display** — green bits = selected items; watch it stabilise as
  evolution converges.
- **Weight bar** — turns red when an infeasible (overweight) individual is the
  best; should turn green as the GA learns the capacity constraint.
- **Mutation rate** — increase it when the population is stuck; decrease it
  once a good region is found (fine-tuning phase).
- **Crossover rate** — lowering it means more parents survive unchanged into
  the next generation.
- **Elitism** — the best fitness line never decreases, proving elitism works.
