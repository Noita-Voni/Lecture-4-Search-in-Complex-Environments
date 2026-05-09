# Lecture 4: Search in Complex Environments

Three interactive Pygame simulations that build on each other to cover the full
scope of Lecture 4 — from basic local search all the way to agents that must
act in partially observable, nondeterministic worlds.

> **Prerequisite:** `pip install pygame`  
> **Run each version from inside its own folder:** `cd VersionX_... && python main.py`

---

## The Big Picture: How the Three Versions Connect

Lecture 4 is really one long question:

> *What does an AI agent do when the search space is too large, the world is
> uncertain, or the agent cannot see the full state?*

The three versions answer this question in escalating order of complexity:

```
Version 1                  Version 2                  Version 3
8-Queens                   Knapsack                   Vacuum World
---------                  ---------                  ------------
Single state at a time     Population of states       Belief over states
Deterministic world        Fitness landscape          Nondeterministic world
Local search               Evolutionary search        Online search
No uncertainty             No uncertainty             Partial observability
```

- **Version 1** shows what happens when you search by *improving a single
  candidate solution* — you hit local optima.
- **Version 2** shows that maintaining a *population* of solutions and
  combining them (crossover + mutation) can escape those traps.
- **Version 3** shows what happens when the *world itself is uncertain*:
  the agent cannot rely on a fixed solution; it must maintain beliefs and
  replan continuously.

---

## Version 1 — 8-Queens Local Search

> *Folder:* `Version1_8Queens_Local_Search/`

**Core concept:** Local search on a single candidate state.

The 8-Queens problem asks you to place 8 queens on a chessboard so no two
attack each other. The board is encoded as a list of 8 row numbers (one per
column), giving 8^8 = 16 million possible states. Local search navigates this
space by moving one queen at a time and measuring *conflicts* (attacking pairs).

### Screenshot 1 — Hill-Climbing hits a local optimum

![HC stuck at local optimum](Version1_8Queens_Local_Search/v1_image1.png)

Hill-Climbing always moves to the neighbour with the fewest conflicts. After
only **5 steps** it reaches a state with **2 conflicts** where every neighbour
is worse or equal — a **local optimum**. It cannot escape on its own. This is
the fundamental weakness of greedy local search and the motivation for every
other algorithm in this version.

> **Key observation:** Two queens (red) are still attacking each other. No
> neighbouring move reduces conflicts below 2, so the algorithm declares done.

---

### Screenshot 2 — Simulated Annealing at high temperature

![SA high temperature](Version1_8Queens_Local_Search/v1_image2.png)

Simulated Annealing starts at **T = 30** and accepts worse moves with
probability `exp(-delta/T)`. At step 13, temperature is still **28.1** — nearly
maximum — so the algorithm is almost random. Most queens are attacking (red).
This is intentional: high temperature lets SA escape any basin before settling.

> **Key observation:** Conflicts = 8, which is *worse* than HC after the same
> steps. SA deliberately sacrifices early quality to avoid getting trapped.

---

### Screenshot 3 — Simulated Annealing cooling down

![SA cooling](Version1_8Queens_Local_Search/v1_image3.png)

At step **725**, temperature has dropped to **0.79** (from 30.0). SA now rarely
accepts worse moves. Only 2 conflicts remain — the same plateau HC got stuck
on — but SA's probabilistic exploration earlier let it approach from a
different angle. It is still refining.

> **Key observation:** Temperature controls the explore/exploit balance.
> Compare steps 13 vs 725: SA spent hundreds of steps finding a good basin
> before committing to it.

---

### Screenshot 4 — Simulated Annealing solves the board

![SA solved](Version1_8Queens_Local_Search/v1_image4.png)

At step **1112**, temperature = **0.11**, SA finds the solution: **0 conflicts**,
all 8 queens turn green, no red lines. Status shows "Solved!".

> **Key observation:** SA needed ~220× more steps than HC (1112 vs 5) but
> actually *found* the solution. HC gave up at a local optimum. This is the
> core trade-off: thoroughness vs. speed.

**What to try:** Press `1` (HC), then `SPACE`. It gets stuck fast. Press `4`
(SA), then `SPACE`. Watch temperature fall in the sidebar while queens shuffle.
Press `3` (Random-Restart HC) to see how multiple independent restarts
also escape local optima — compare restart counts vs SA steps.

---

## Version 2 — Genetic Knapsack Solver

> *Folder:* `Version2_Genetic_Knapsack/`

**Core concept:** Evolutionary computation — search with a *population* of
candidate solutions instead of just one.

The 0/1 Knapsack problem asks: given 15 items each with a weight and value,
choose a subset that maximises total value without exceeding weight 50.
With 2^15 = 32 768 possible subsets, exhaustive search is tractable here but
the GA demonstrates the technique at a visible scale. Each candidate solution
(chromosome) is a binary string of length 15.

### Screenshot 5 — Generation 0 (random population)

![Gen 0 initial population](Version2_Genetic_Knapsack/v2_image1.png)

The population is randomly initialised. The best chromosome found so far has
**fitness 86** at **weight 33/50**. The chromosome display shows which items
are selected (green bits) and which are not (dark bits). The fitness graph has
only one point — evolution has not started yet.

> **Key observation:** Even a random chromosome scores 86 purely by chance,
> because many items have high value-to-weight ratios and the capacity is
> generous. The GA's job is to find a combination that scores significantly
> higher.

---

### Screenshot 6 — Generation 5 (early convergence)

![Gen 5 early progress](Version2_Genetic_Knapsack/v2_image2.png)

After just **5 generations**, the best fitness has jumped to **106** at
weight 46/50. The fitness graph shows the blue (best) line rising sharply and
the orange (average) line following behind. Almost all items are now selected
(nearly all green bits in the chromosome row).

> **Key observation:** The GA converges fast in early generations because
> selection pressure quickly promotes highly-fit individuals. The gap between
> best (blue) and average (orange) shows *selection pressure* — the best
> individuals dominate reproduction.

---

### Screenshot 7 — Generation 1005 (converged)

![Gen 1005 converged](Version2_Genetic_Knapsack/v2_image3.png)

At **generation 1005**, best fitness is **110** at weight **47/50**. The
fitness graph has gone almost flat — both best and average are plateaued.
Elitism has preserved the best chromosome; mutation continues to explore tiny
variations but the population has largely converged.

> **Key observation:** The graph plateau is the GA equivalent of a local
> optimum. Unlike HC (Version 1), the GA reached a *much better* plateau
> because crossover combined good partial solutions from different individuals.
> Increase mutation rate (UP arrow) to break out of convergence.

**What to try:** Reset (`R`), run (`SPACE`), watch the graph climb. Then press
`UP` to raise mutation rate — notice the average fitness gets noisier but
may find a better solution. Press `S` to fast-forward 100 generations at once.

---

## Version 3 — Belief-State Vacuum World

> *Folder:* `Version3_Belief_State_Vacuum/`

**Core concept:** When the world is *partially observable* and *nondeterministic*,
a single state is not enough. The agent must maintain a **belief state** — a
map of what it thinks the world looks like — and update it after every action.

The vacuum world is a 5×4 grid. Some cells are dirty. The agent:
- **Cannot see** the full grid (partial observability ON by default).
- Has actions that **sometimes fail** (movement fails 15% of the time; SUCK
  sometimes spreads dirt instead of cleaning).

Left panel = true world. Right panel = agent's belief map.

### Screenshot 8 — Initial state (all unknown)

![Belief state initial](Version3_Belief_State_Vacuum/v3_image1.png)

At **step 0**, the agent only knows its starting position. The belief map
(right panel) is almost entirely **grey (UNKNOWN)**. The actual world (left)
shows red (dirty) and green (clean) cells. The AND-OR tree preview in the
sidebar shows that SUCK has the lowest expected heuristic cost — the agent's
first action will be to clean its starting cell.

> **Key observation:** The belief map and the true world look completely
> different. The agent must act despite knowing almost nothing. This is the
> defining challenge of partially observable environments.

---

### Screenshot 9 — Online agent mid-run (36 steps)

![Online agent mid-run](Version3_Belief_State_Vacuum/v3_image2.png)

After **36 steps** with the online search agent (`O`), uncertainty has dropped
to **4 cells**. Most of the belief map is now green (KNOWN_CLEAN). The agent
is actively navigating toward the remaining red (KNOWN_DIRTY) cell. The AND-OR
tree shows that SUCK and directional moves all have E[h]=5 — it is near the
remaining dirty cells.

> **Key observation:** The agent's belief map tracks closely with the true
> world because nondeterministic failures have been detected via percepts.
> When the agent moves but the percept position does not change, it infers the
> move failed — a form of belief update from negative evidence.

---

### Screenshot 10 — Online agent finishes (103 steps)

![Online agent complete](Version3_Belief_State_Vacuum/v3_image3.png)

At **step 103**, uncertainty = **0 cells**, the entire belief map is green
(KNOWN_CLEAN), matching the true world. The agent reports NOOP — it believes
all cells are clean and there is nothing left to do. The AND-OR tree shows
E[h] = 0.00 for all actions.

> **Key observation:** 103 steps for a 5×4 grid (20 cells) shows the cost of
> nondeterminism — a deterministic agent would need roughly 20 steps. Each
> failed move or failed suck forces the agent to revisit or re-verify cells.
> Press `N` to toggle nondeterminism off and compare how many steps it takes.

**What to try:** Press `V` to hide the true world — now you see exactly what
the agent "sees". Press `A` to open the AND-OR tree preview and watch it
update as the agent learns. Run `B` (simple policy) and compare step counts
with `O` (online search agent) to see the value of belief-state planning.

---

## Lecture 4 Concepts Map

| Concept | Where it appears | What you observe |
|---------|-----------------|-----------------|
| **Local optima** | V1 — HC gets stuck | Status = "Local optimum", queens still red |
| **Plateaus** | V1 — SA plateau | Temperature drops but conflicts stall |
| **Simulated annealing** | V1 — Algorithm 4 | Temperature counter; worse moves accepted early |
| **Local beam search** | V1 — Algorithm 5 | Ghost queens on board; beam collapse |
| **Random restart** | V1 — Algorithm 3 | Restart counter climbing |
| **Chromosome encoding** | V2 — bit display | Green/dark bits = selected/not selected items |
| **Fitness function** | V2 — weight bar | Bar turns red when over capacity |
| **Selection pressure** | V2 — graph gap | Blue (best) vs orange (average) divergence |
| **Crossover** | V2 — each generation | Bit patterns mix between runs |
| **Mutation** | V2 — UP/DOWN keys | Increase rate → noisier average fitness |
| **Elitism** | V2 — graph | Blue line never decreases |
| **Partial observability** | V3 — grey belief map | Agent cannot see full grid |
| **Nondeterminism** | V3 — failed moves | Percept position unchanged after a move action |
| **Belief states** | V3 — right panel | Belief map fills in as agent explores |
| **AND-OR search** | V3 — `A` key | Tree shows OR choices and AND outcomes |
| **Online search** | V3 — `O` key | Agent replans at every step from percepts |

---

## Key Observations

**Version 1:**
Hill-climbing may stop at a local optimum even when conflicts remain. Simulated
annealing can continue exploring and eventually reach a zero-conflict solution.

**Version 2:**
The genetic algorithm improves best fitness over generations. The population
converges when average fitness approaches best fitness.

**Version 3:**
The actual world and the belief map can differ. The agent must update its
belief state through perception and action outcomes instead of assuming full
knowledge.

---

## Running the Project

```powershell
# Version 1 -- must be run from its own folder
cd Version1_8Queens_Local_Search
python main.py

# Version 2
cd ..\Version2_Genetic_Knapsack
python main.py

# Version 3
cd ..\Version3_Belief_State_Vacuum
python main.py
```

See each version's `README.md` for full algorithm explanations and controls.
