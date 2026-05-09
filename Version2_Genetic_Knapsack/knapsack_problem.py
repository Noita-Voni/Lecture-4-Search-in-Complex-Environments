"""
Knapsack problem definition and fitness evaluation.

The 0/1 knapsack problem: given a set of items each with a weight and a value,
select a subset that maximises total value without exceeding the weight capacity.

A chromosome is a binary list where chromosome[i] = 1 means item i is selected.
"""

import random

CAPACITY = 50

# Each item: (name, weight, value)
ITEMS = [
    ("Laptop",    8,  15),
    ("Phone",     2,   8),
    ("Camera",    3,  10),
    ("Watch",     1,   7),
    ("Headphones",2,   6),
    ("Tablet",    5,  12),
    ("Charger",   1,   3),
    ("Book",      4,   5),
    ("Jacket",    6,   9),
    ("Shoes",     7,   8),
    ("Sunglasses",1,   4),
    ("Wallet",    1,   6),
    ("Keys",      1,   5),
    ("Medicine",  2,   8),
    ("Snacks",    3,   4),
]

NUM_ITEMS = len(ITEMS)


def random_chromosome():
    """Return a random binary chromosome."""
    return [random.randint(0, 1) for _ in range(NUM_ITEMS)]


def total_weight(chromosome):
    return sum(ITEMS[i][1] for i in range(NUM_ITEMS) if chromosome[i])


def total_value(chromosome):
    return sum(ITEMS[i][2] for i in range(NUM_ITEMS) if chromosome[i])


def fitness(chromosome):
    """
    Fitness = total value if within capacity, else penalised.
    Over-weight chromosomes get a negative penalty proportional to excess.
    """
    w = total_weight(chromosome)
    v = total_value(chromosome)
    if w > CAPACITY:
        excess = w - CAPACITY
        return max(0, v - excess * 3)  # penalise excess weight heavily
    return v


def selected_items(chromosome):
    """Return list of (name, weight, value) tuples for selected items."""
    return [ITEMS[i] for i in range(NUM_ITEMS) if chromosome[i]]
