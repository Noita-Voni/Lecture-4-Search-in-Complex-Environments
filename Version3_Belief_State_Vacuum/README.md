# Version 3: Belief-State Vacuum World

## What This Version Demonstrates

This version shows how an AI agent must reason and act in a world that is:

1. **Partially observable** — the agent cannot see the entire grid; it only
   senses its own position and whether the current cell is dirty.
2. **Nondeterministic** — actions may fail (movement fails 15 % of the time;
   SUCK fails or spreads dirt in 15 % of cases).

These are the conditions under which **belief states**, **AND-OR search**, and
**online search** become necessary.

## Problem Setting

A **5 × 4 vacuum world** where some cells are dirty.  The agent must clean all
cells using only local sensory information and its internal belief model.

## Algorithms / Components Implemented

### 1. Belief Update (`belief_update.py`)
Maintains a map of cell states from the agent's perspective:
- `UNKNOWN` — never visited.
- `POSSIBLY_DIRTY` — may have become dirty from a spread-dirt action.
- `KNOWN_DIRTY` — directly observed as dirty.
- `KNOWN_CLEAN` — cleaned and not subsequently disturbed.

After every percept and action outcome the belief map is updated accordingly.

**Teaches:** How an agent accumulates knowledge over time despite incomplete
information.

### 2. Nondeterministic Actions (`nondeterministic_actions.py`)
Documents the probabilistic action model:
- Movement succeeds with p=0.85, fails silently with p=0.15.
- SUCK cleans (p=0.85), fails (p=0.10), or spreads dirt (p=0.05).

**Teaches:** The gap between intended and actual action outcomes in real-world
environments.

### 3. AND-OR Search (`and_or_search.py`)
Builds a shallow lookahead tree:
- **OR nodes** — agent chooses an action.
- **AND nodes** — each possible outcome must be planned for.

The planner selects the action with the lowest expected heuristic cost across
all outcomes, weighted by probability.

**Teaches:** Why a simple sequence of actions is insufficient under
nondeterminism; conditional plans handle all possible worlds.

### 4. Online Search Agent (`online_search_agent.py`)
Interleaves sensing and acting:
1. Sense current cell.
2. Update belief.
3. BFS toward nearest dirty or unknown cell.
4. Act and observe outcome.

**Teaches:** Online planning — making decisions based on partial information
and updating the plan as new percepts arrive.

### 5. Simple Policy Agent (`simple_policy_agent.py`)
Baseline reflex policy:
- Suck if dirty.
- Move toward nearest known dirty cell.
- Explore unknown cells.
- Random move if nothing is known.

**Teaches:** The limitation of reactive policies without planning: they may
miss dirt due to belief errors from failed actions.

## How to Run

```bash
cd Version3_Belief_State_Vacuum
python main.py
```

Requires `pygame` (`pip install pygame`).

## Controls

| Key     | Action                                      |
|---------|---------------------------------------------|
| `SPACE` | Single manual step (or pause/resume agent)  |
| `R`     | Reset world and beliefs                     |
| `V`     | Toggle actual world visibility              |
| `N`     | Toggle nondeterministic actions             |
| `P`     | Toggle partial observability                |
| `A`     | Toggle AND-OR tree preview in sidebar       |
| `O`     | Start online search agent (auto-runs)       |
| `B`     | Start simple policy agent (auto-runs)       |

## What to Observe

- **Left panel** shows the true world (hidden when V is pressed) — red = dirty,
  green = clean, blue circle = agent.
- **Right panel** shows the agent's belief map — grey = unknown, orange =
  possibly dirty, red = known dirty, green = known clean.
- With **partial observability ON**, the agent cannot see the full grid; watch
  the belief map fill in as the agent explores.
- With **nondeterministic actions ON**, movement sometimes fails (agent stays
  put) and suck sometimes spreads dirt — watch the belief map develop
  POSSIBLY_DIRTY cells.
- Compare `O` (online agent) vs `B` (simple policy): the online agent tends to
  be more systematic in handling the nondeterministic cases.
- **AND-OR tree preview** (`A`) shows the expected-cost calculation the planner
  uses to choose actions.
