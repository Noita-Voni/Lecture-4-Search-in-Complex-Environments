"""
Main entry point for Version 1: 8-Queens Local Search.

Handles the Pygame event loop, algorithm selection, and wires algorithm
outputs into the visualizer.  All search logic lives in algorithms/.
"""

import sys
import time
import random
import pygame

# Allow importing board from this directory and algorithms as a package
sys.path.insert(0, ".")

from board import random_board, count_conflicts, is_solved
from visualizer import Visualizer

from algorithms.hill_climbing          import hill_climbing_step
from algorithms.stochastic_hill_climbing import stochastic_hill_climbing_step
from algorithms.random_restart         import random_restart_step
from algorithms.simulated_annealing    import (
    simulated_annealing_step, INITIAL_TEMPERATURE
)
from algorithms.local_beam_search      import (
    local_beam_search_step, init_beam, DEFAULT_BEAM_WIDTH
)

# ── Algorithm IDs ──────────────────────────────────────────────────────────────
ALG_HC      = 1
ALG_SHC     = 2
ALG_RR      = 3
ALG_SA      = 4
ALG_LBS     = 5

ALG_NAMES = {
    ALG_HC:  "Hill-Climbing",
    ALG_SHC: "Stochastic HC",
    ALG_RR:  "Random-Restart HC",
    ALG_SA:  "Simulated Annealing",
    ALG_LBS: "Local Beam Search",
}

STEP_DELAY_MS = 120   # milliseconds between auto-run steps


def run_comparison():
    """Run each algorithm 20 times and print a summary to the terminal."""
    print("\n" + "=" * 60)
    print("  Comparison: 20 runs per algorithm, max 2000 steps each")
    print("=" * 60)

    for alg_id, name in ALG_NAMES.items():
        successes, total_steps = 0, 0
        for _ in range(20):
            board  = random_board()
            steps  = 0
            solved = False
            temperature = INITIAL_TEMPERATURE
            stuck  = False
            beams  = init_beam(DEFAULT_BEAM_WIDTH)

            for s in range(2000):
                steps += 1
                if alg_id == ALG_HC:
                    board, _, done = hill_climbing_step(board)
                    if count_conflicts(board) == 0: solved = True; break
                    if done: break
                elif alg_id == ALG_SHC:
                    board, _, done = stochastic_hill_climbing_step(board)
                    if count_conflicts(board) == 0: solved = True; break
                    if done: break
                elif alg_id == ALG_RR:
                    board, _, done, _ = random_restart_step(board, stuck)
                    stuck = done
                    if count_conflicts(board) == 0: solved = True; break
                elif alg_id == ALG_SA:
                    board, _, temperature, done = simulated_annealing_step(board, temperature)
                    if count_conflicts(board) == 0: solved = True; break
                    if done: break
                elif alg_id == ALG_LBS:
                    beams, best_c, done = local_beam_search_step(beams)
                    board = beams[0]
                    if best_c == 0: solved = True; break
                    if done: break

            if solved:
                successes += 1
            total_steps += steps

        avg = total_steps / 20
        print(f"  {name:<25} solved {successes:2}/20   avg steps: {avg:6.1f}")
    print("=" * 60 + "\n")


def make_state(alg_id):
    """Return a fresh algorithm state dict for the given algorithm."""
    board = random_board()
    state = {
        "alg_id":      alg_id,
        "board":       board,
        "conflicts":   count_conflicts(board),
        "steps":       0,
        "status":      "Ready",
        "running":     False,
        "done":        False,
        "last_tick":   0,
    }
    if alg_id == ALG_SA:
        state["temperature"] = INITIAL_TEMPERATURE
    if alg_id == ALG_RR:
        state["restarts"] = 0
        state["stuck"]    = False
    if alg_id == ALG_LBS:
        state["beams"]     = init_beam(DEFAULT_BEAM_WIDTH)
        state["beam_size"] = DEFAULT_BEAM_WIDTH
        state["board"]     = state["beams"][0]
        state["conflicts"] = count_conflicts(state["board"])
    return state


def step(state):
    """Advance the algorithm by one step, mutating state in place."""
    if state["done"]:
        return

    alg = state["alg_id"]
    board = state["board"]

    if alg == ALG_HC:
        board, conflicts, done = hill_climbing_step(board)
        state.update(board=board, conflicts=conflicts, done=done)
        state["status"] = "Solved!" if conflicts == 0 else ("Local optimum" if done else "Running")

    elif alg == ALG_SHC:
        board, conflicts, done = stochastic_hill_climbing_step(board)
        state.update(board=board, conflicts=conflicts, done=done)
        state["status"] = "Solved!" if conflicts == 0 else ("Local optimum" if done else "Running")

    elif alg == ALG_RR:
        board, conflicts, done, restarted = random_restart_step(board, state["stuck"])
        state["stuck"] = done
        if restarted:
            state["restarts"] += 1
        state.update(board=board, conflicts=conflicts, done=False)
        state["status"] = "Solved!" if conflicts == 0 else ("Restarted" if restarted else "Running")
        if conflicts == 0:
            state["done"] = True

    elif alg == ALG_SA:
        board, conflicts, temp, done = simulated_annealing_step(board, state["temperature"])
        state.update(board=board, conflicts=conflicts, temperature=temp, done=done)
        state["status"] = "Solved!" if conflicts == 0 else ("Frozen" if done else "Running")

    elif alg == ALG_LBS:
        beams, best_c, done = local_beam_search_step(state["beams"])
        state["beams"]   = beams
        state["board"]   = beams[0]
        state["conflicts"] = best_c
        state["done"]    = done
        state["status"]  = "Solved!" if best_c == 0 else ("Converged" if done else "Running")

    state["steps"] += 1


def build_info(state):
    info = {
        "algorithm": ALG_NAMES[state["alg_id"]],
        "conflicts": state["conflicts"],
        "steps":     state["steps"],
        "status":    state["status"],
        "running":   state["running"],
    }
    if "temperature" in state:
        info["temperature"] = state["temperature"]
    if "restarts" in state:
        info["restarts"] = state["restarts"]
    if "beams" in state:
        info["beam_size"]   = state["beam_size"]
        info["beam_boards"] = len(state["beams"])
    return info


def main():
    vis   = Visualizer()
    state = make_state(ALG_HC)

    running = True
    while running:
        now = pygame.time.get_ticks()

        for event in vis.poll_events():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3,
                                 pygame.K_4, pygame.K_5):
                    alg_map = {
                        pygame.K_1: ALG_HC,
                        pygame.K_2: ALG_SHC,
                        pygame.K_3: ALG_RR,
                        pygame.K_4: ALG_SA,
                        pygame.K_5: ALG_LBS,
                    }
                    state = make_state(alg_map[event.key])

                elif event.key == pygame.K_SPACE:
                    state["running"] = not state["running"]
                    state["status"]  = "Running" if state["running"] else "Paused"

                elif event.key == pygame.K_n:
                    state["running"] = False
                    step(state)

                elif event.key == pygame.K_r:
                    state = make_state(state["alg_id"])

                elif event.key == pygame.K_s:
                    run_comparison()

        # Auto-run: advance one step per STEP_DELAY_MS
        if state["running"] and not state["done"] and (now - state["last_tick"]) >= STEP_DELAY_MS:
            step(state)
            state["last_tick"] = now
            if state["done"]:
                state["running"] = False

        beam = state.get("beams") if state["alg_id"] == ALG_LBS else None
        vis.render(state["board"], build_info(state), beam=beam)

    vis.quit()


if __name__ == "__main__":
    main()
