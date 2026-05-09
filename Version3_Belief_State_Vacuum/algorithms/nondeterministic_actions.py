"""
Nondeterministic action model for the Belief-State Vacuum demo.

This module documents and encapsulates the probabilistic action model used by
the environment.  It is consulted by the AND-OR planner to reason about what
outcomes an action might produce.

Each action maps to a list of (outcome_label, probability) tuples.
"""

# Action outcome models — used by the AND-OR planner
ACTION_MODELS = {
    "SUCK": [
        ("cleaned",     0.85),
        ("suck_failed", 0.10),
        ("spread_dirt", 0.05),
    ],
    "UP":    [("ok", 0.85), ("move_failed", 0.15)],
    "DOWN":  [("ok", 0.85), ("move_failed", 0.15)],
    "LEFT":  [("ok", 0.85), ("move_failed", 0.15)],
    "RIGHT": [("ok", 0.85), ("move_failed", 0.15)],
    "NOOP":  [("noop", 1.0)],
}

ACTIONS = ["UP", "DOWN", "LEFT", "RIGHT", "SUCK", "NOOP"]


def possible_outcomes(action):
    """
    Return the list of (outcome_label, probability) for the given action.
    """
    return ACTION_MODELS.get(action, [("ok", 1.0)])


def deterministic_outcome(action):
    """Return the most likely outcome for an action (used in simplified planning)."""
    outcomes = possible_outcomes(action)
    return max(outcomes, key=lambda x: x[1])[0]
