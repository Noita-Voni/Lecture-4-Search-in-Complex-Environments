# Version 1: 8-Queens Local Search Lab

## What This Version Demonstrates

This version shows how **local search algorithms** navigate a search space to
find solutions without systematically exploring every state.  The **8-Queens
problem** — placing 8 non-attacking queens on a chessboard — is a classic
benchmark for local search because:

- The state space is huge (8^8 = 16 million possible placements).
- Checking whether a state is a solution is O(N²).
- Neighbours are only one queen-move away, making gradients cheap to compute.

## Problem Encoding

The board is a list of 8 integers `board[col] = row`.  One queen per column by
construction; only **row and diagonal conflicts** matter (56 neighbours per state).

## Algorithms Implemented

### 1. Hill-Climbing (`hill_climbing.py`)
Always moves to the **best** neighbour (lowest conflict count).  Guaranteed to
reach a local optimum but often gets stuck — roughly 86 % of random starts
reach a local optimum for 8-Queens.

**Teaches:** Greedy local search, the problem of local optima.

### 2. Stochastic Hill-Climbing (`stochastic_hill_climbing.py`)
Randomly picks **any improving** neighbour instead of the best one.  Slower on
average but explores different slopes and can avoid some basins that steepest-
ascent would fall into.

**Teaches:** Randomness as a source of diversity in local search.

### 3. Random-Restart Hill-Climbing (`random_restart.py`)
Runs hill-climbing; when it gets stuck generates a completely **new random
board** and repeats.  Each restart is independent, so probability of *never*
solving decreases exponentially with the number of restarts.

**Teaches:** Escaping local optima through multiple independent starting points.

### 4. Simulated Annealing (`simulated_annealing.py`)
Occasionally accepts **worse** moves with probability `exp(-Δ/T)`.  At high
temperature it walks nearly randomly; as temperature cools it settles.  With a
slow enough schedule it converges to a global optimum in theory.

**Teaches:** Probabilistic acceptance, temperature schedules, escaping local
optima continuously rather than through restarts.

### 5. Local Beam Search (`local_beam_search.py`)
Maintains **k boards** simultaneously.  Each step generates all neighbours from
all k boards and keeps the best k overall.  Information is shared across beams
(unlike k independent searches), but the beams can collapse to the same basin.

**Teaches:** Parallel search, information sharing, beam collapse.

## How to Run

```bash
cd Version1_8Queens_Local_Search
python main.py
```

Requires `pygame` (`pip install pygame`).

## Controls

| Key   | Action                              |
|-------|-------------------------------------|
| `1`   | Switch to Hill-Climbing             |
| `2`   | Switch to Stochastic HC             |
| `3`   | Switch to Random-Restart HC         |
| `4`   | Switch to Simulated Annealing       |
| `5`   | Switch to Local Beam Search         |
| `SPACE` | Run / pause auto-stepping         |
| `N`   | Advance exactly one step            |
| `R`   | Reset to a new random board         |
| `S`   | Run a 20-trial comparison (terminal)|

## What to Observe

- **Hill-Climbing** reaches 0 conflicts quickly when lucky but frequently gets
  stuck at 1–3 conflicts.
- **Stochastic HC** takes more steps but sometimes finds solutions HC misses.
- **Random-Restart HC** keeps restarting; watch the restart counter climb until
  a solution is found — usually within a few dozen restarts.
- **Simulated Annealing** shows the temperature dropping; at high T it moves
  erratically, then settles as it cools.
- **Local Beam Search** shows multiple ghost queens on the board (the beam);
  notice how quickly they cluster together (beam collapse).
- Red lines connect attacking pairs; when conflicts = 0 all queens turn green.
