"""
Board representation and utility functions for the 8-Queens problem.

The board is encoded as a list of 8 integers where board[col] = row gives the
row position of the queen in that column (0-indexed).  This encoding guarantees
exactly one queen per column, so only row and diagonal conflicts matter.
"""

import random

N = 8  # board size


def random_board():
    """Return a random board: one queen per column at a random row."""
    return [random.randint(0, N - 1) for _ in range(N)]


def count_conflicts(board):
    """
    Count the number of attacking queen pairs.

    Two queens attack each other if they share a row or diagonal.
    (Column conflicts are impossible by construction.)
    """
    conflicts = 0
    for i in range(N):
        for j in range(i + 1, N):
            if board[i] == board[j]:                    # same row
                conflicts += 1
            if abs(board[i] - board[j]) == abs(i - j): # same diagonal
                conflicts += 1
    return conflicts


def get_attacking_pairs(board):
    """
    Return a set of column indices involved in at least one conflict.
    Used by the visualizer to highlight queens.
    """
    attacking = set()
    for i in range(N):
        for j in range(i + 1, N):
            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
                attacking.add(i)
                attacking.add(j)
    return attacking


def get_neighbors(board):
    """
    Generate all neighbours reachable by moving one queen within its column.

    For each column, move the queen to every other row (N-1 alternatives each),
    producing N*(N-1) = 56 neighbours for the 8-Queens problem.
    """
    neighbours = []
    for col in range(N):
        for row in range(N):
            if row != board[col]:
                neighbour = board[:]
                neighbour[col] = row
                neighbours.append(neighbour)
    return neighbours


def is_solved(board):
    return count_conflicts(board) == 0
