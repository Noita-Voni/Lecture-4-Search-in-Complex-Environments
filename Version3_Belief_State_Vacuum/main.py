"""
Main entry point for Version 3: Belief-State Vacuum World.

Wires together:
  - environment.py  (true world state)
  - belief_state.py (agent's internal model)
  - algorithms/     (belief update, agents, AND-OR search)
  - visualizer.py   (Pygame rendering)
"""

import sys
import pygame

sys.path.insert(0, ".")

from environment  import make_world, get_percept, apply_action, GRID_W, GRID_H
from belief_state import make_belief
from visualizer   import Visualizer

from algorithms.belief_update       import update_belief
from algorithms.and_or_search       import and_or_search
from algorithms.online_search_agent import online_agent_action
from algorithms.simple_policy_agent import simple_policy_action

STEP_DELAY_MS = 350
MODE_MANUAL   = "manual"
MODE_ONLINE   = "online"
MODE_SIMPLE   = "simple"


def make_state():
    grid, pos = make_world()
    belief    = make_belief()
    # Give the agent its starting position from the first percept (full pos)
    initial_percept = get_percept(grid, pos, partial_obs=False)
    return {
        "grid":          grid,
        "pos":           pos,
        "belief":        belief,
        "percept":       initial_percept,
        "last_action":   None,
        "outcome":       None,
        "steps":         0,
        "hidden_world":  False,
        "nondeterministic": True,
        "partial_obs":   True,
        "show_and_or":   False,
        "and_or_lines":  [],
        "agent_mode":    MODE_MANUAL,
        "running":       False,
        "last_tick":     0,
    }


def agent_step(state):
    """Run one sense → decide → act cycle."""
    # Sense
    percept = get_percept(state["grid"], state["pos"],
                          partial_obs=state["partial_obs"])
    state["percept"] = percept

    # Update belief
    if state["last_action"]:
        update_belief(state["belief"], percept,
                      state["last_action"], state["outcome"] or "ok")
    else:
        # First step: bootstrap belief from initial position
        update_belief(state["belief"], percept, "NOOP", "noop")

    # Decide
    mode   = state["agent_mode"]
    belief = state["belief"]

    if mode == MODE_ONLINE:
        # Ensure belief has up-to-date position
        belief["pos"] = percept["pos"]
        action = online_agent_action(belief)
    elif mode == MODE_SIMPLE:
        belief["pos"] = percept["pos"]
        action = simple_policy_action(belief, percept)
    else:
        # Manual mode — do not auto-act
        return

    # Act
    new_grid, new_pos, outcome = apply_action(
        state["grid"], state["pos"], action,
        nondeterministic=state["nondeterministic"]
    )

    state["grid"]        = new_grid
    state["pos"]         = new_pos
    state["last_action"] = action
    state["outcome"]     = outcome
    state["steps"]      += 1

    # Refresh AND-OR tree preview if enabled
    if state["show_and_or"]:
        belief["pos"] = new_pos
        _, lines = and_or_search(belief)
        state["and_or_lines"] = lines


def manual_step(state):
    """Perform a single manual step: sense + update belief only (no auto-action)."""
    percept = get_percept(state["grid"], state["pos"],
                          partial_obs=state["partial_obs"])
    state["percept"] = percept
    update_belief(state["belief"], percept,
                  state["last_action"] or "NOOP", state["outcome"] or "noop")
    state["belief"]["pos"] = percept["pos"]

    if state["show_and_or"]:
        _, lines = and_or_search(state["belief"])
        state["and_or_lines"] = lines


def main():
    vis   = Visualizer()
    state = make_state()
    # Bootstrap belief on first frame
    manual_step(state)

    running = True
    while running:
        now = pygame.time.get_ticks()

        for event in vis.poll_events():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    state = make_state()
                    manual_step(state)

                elif event.key == pygame.K_v:
                    state["hidden_world"] = not state["hidden_world"]

                elif event.key == pygame.K_n:
                    state["nondeterministic"] = not state["nondeterministic"]

                elif event.key == pygame.K_p:
                    state["partial_obs"] = not state["partial_obs"]

                elif event.key == pygame.K_a:
                    state["show_and_or"] = not state["show_and_or"]
                    if state["show_and_or"]:
                        state["belief"]["pos"] = state["pos"]
                        _, lines = and_or_search(state["belief"])
                        state["and_or_lines"] = lines
                    else:
                        state["and_or_lines"] = []

                elif event.key == pygame.K_o:
                    state["agent_mode"] = MODE_ONLINE
                    state["running"]    = True

                elif event.key == pygame.K_b:
                    state["agent_mode"] = MODE_SIMPLE
                    state["running"]    = True

                elif event.key == pygame.K_SPACE:
                    if state["agent_mode"] == MODE_MANUAL:
                        # Single manual step
                        manual_step(state)
                    else:
                        state["running"] = not state["running"]

        # Auto-run for online / simple modes
        if state["running"] and state["agent_mode"] != MODE_MANUAL:
            if (now - state["last_tick"]) >= STEP_DELAY_MS:
                agent_step(state)
                state["last_tick"] = now

        vis.render(
            world_grid       = state["grid"],
            world_pos        = state["pos"],
            belief           = state["belief"],
            percept          = state["percept"],
            last_action      = state["last_action"],
            outcome          = state["outcome"],
            hidden_world     = state["hidden_world"],
            nondeterministic = state["nondeterministic"],
            partial_obs      = state["partial_obs"],
            show_and_or      = state["show_and_or"],
            and_or_lines     = state["and_or_lines"],
            agent_mode       = state["agent_mode"],
            steps            = state["steps"],
        )

    vis.quit()


if __name__ == "__main__":
    main()
