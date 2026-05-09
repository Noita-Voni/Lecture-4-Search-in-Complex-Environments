"""
Pygame visualizer for the 8-Queens Local Search demo.

Renders the chessboard, queen positions, attacking-pair highlights, and a
sidebar with algorithm metadata.  Keeps all rendering logic here and imports
only pure data from board.py.
"""

import pygame
from board import N, get_attacking_pairs, count_conflicts

# --- Colours ------------------------------------------------------------------
WHITE       = (255, 255, 255)
BLACK       = (0,   0,   0)
LIGHT_SQ    = (240, 217, 181)
DARK_SQ     = (181, 136,  99)
QUEEN_COL   = (30,  30, 180)
ATTACK_COL  = (220,  30,  30)
SAFE_COL    = (30, 160,  30)
SIDEBAR_BG  = (30,  30,  45)
TEXT_COL    = (220, 220, 220)
ACCENT_COL  = (100, 200, 255)
BEAM_COL    = (255, 200,  50)

# --- Layout -------------------------------------------------------------------
CELL        = 70          # pixels per board square
BOARD_SIZE  = N * CELL    # 560
SIDEBAR_W   = 320
WINDOW_W    = BOARD_SIZE + SIDEBAR_W
WINDOW_H    = BOARD_SIZE
MARGIN      = 12


def _draw_board(surface, board, beam=None):
    """Draw the chessboard squares, queens, and conflict highlights."""
    attacking = get_attacking_pairs(board)

    for col in range(N):
        for row in range(N):
            x = col * CELL
            y = row * CELL
            colour = LIGHT_SQ if (col + row) % 2 == 0 else DARK_SQ
            pygame.draw.rect(surface, colour, (x, y, CELL, CELL))

    # Draw beam boards as faint outlines (Local Beam Search only)
    if beam and len(beam) > 1:
        for b in beam[1:]:            # skip index 0 -- that IS the main board
            for col in range(N):
                x = col * CELL + CELL // 2
                y = b[col] * CELL + CELL // 2
                pygame.draw.circle(surface, BEAM_COL, (x, y), CELL // 5, 2)

    # Draw queens
    for col in range(N):
        row = board[col]
        cx = col * CELL + CELL // 2
        cy = row * CELL + CELL // 2
        r  = CELL // 2 - 8

        colour = ATTACK_COL if col in attacking else SAFE_COL
        pygame.draw.circle(surface, colour, (cx, cy), r)
        pygame.draw.circle(surface, BLACK,  (cx, cy), r, 2)

        # Crown symbol (simple cross)
        pygame.draw.line(surface, WHITE, (cx - r//2, cy), (cx + r//2, cy), 3)
        pygame.draw.line(surface, WHITE, (cx, cy - r//2), (cx, cy + r//2), 3)

    # Draw conflict lines between attacking queens
    pairs = []
    for i in range(N):
        for j in range(i + 1, N):
            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
                pairs.append((i, j))

    for i, j in pairs:
        x1 = i * CELL + CELL // 2
        y1 = board[i] * CELL + CELL // 2
        x2 = j * CELL + CELL // 2
        y2 = board[j] * CELL + CELL // 2
        pygame.draw.line(surface, ATTACK_COL, (x1, y1), (x2, y2), 2)


def _draw_sidebar(surface, font_lg, font_sm, info):
    """Draw the information sidebar to the right of the board."""
    sx = BOARD_SIZE
    pygame.draw.rect(surface, SIDEBAR_BG, (sx, 0, SIDEBAR_W, WINDOW_H))

    def txt(text, y, colour=TEXT_COL, font=None):
        f = font or font_sm
        surf = f.render(text, True, colour)
        surface.blit(surf, (sx + MARGIN, y))
        return y + surf.get_height() + 4

    y = MARGIN
    y = txt("8-Queens Local Search", y, ACCENT_COL, font_lg)
    y += 6
    pygame.draw.line(surface, ACCENT_COL, (sx + MARGIN, y), (sx + SIDEBAR_W - MARGIN, y), 1)
    y += 8

    alg  = info.get('algorithm', '?')
    stat = info.get('status', '?')
    y = txt(f"Algorithm : {alg}", y)
    y = txt(f"Status    : {stat}", y)
    y += 6
    y = txt(f"Conflicts : {info.get('conflicts', 0)}", y,
            SAFE_COL if info.get('conflicts', 1) == 0 else ATTACK_COL)
    y = txt(f"Steps     : {info.get('steps', 0)}", y)

    if 'restarts' in info:
        y = txt(f"Restarts  : {info['restarts']}", y)
    if 'temperature' in info:
        y = txt(f"Temperature: {info['temperature']:.4f}", y)
    if 'beam_size' in info:
        y = txt(f"Beam Size : {info['beam_size']}", y)
        y = txt(f"Beam Boards: {info.get('beam_boards', 1)}", y)

    y += 10
    pygame.draw.line(surface, ACCENT_COL, (sx + MARGIN, y), (sx + SIDEBAR_W - MARGIN, y), 1)
    y += 10

    controls = [
        "Controls:",
        "1 = Hill-Climbing",
        "2 = Stochastic HC",
        "3 = Random-Restart HC",
        "4 = Simulated Annealing",
        "5 = Local Beam Search",
        "SPACE = run / pause",
        "N = next step",
        "R = reset board",
        "S = run comparison",
    ]
    for line in controls:
        y = txt(line, y, ACCENT_COL if line == "Controls:" else TEXT_COL)

    # Running indicator
    if info.get('running'):
        indicator = "[*] RUNNING" if (pygame.time.get_ticks() // 500) % 2 == 0 else "[ ] RUNNING"
        y = WINDOW_H - 30
        txt(indicator, y, SAFE_COL)


class Visualizer:
    """Encapsulates the Pygame window and all drawing operations."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("8-Queens Local Search")
        self.font_lg = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 14)
        self.clock  = pygame.time.Clock()

    def render(self, board, info, beam=None):
        """Render one frame."""
        self.screen.fill(BLACK)
        _draw_board(self.screen, board, beam)
        _draw_sidebar(self.screen, self.font_lg, self.font_sm, info)
        pygame.display.flip()
        self.clock.tick(60)

    def poll_events(self):
        """Return list of pygame events this frame."""
        return pygame.event.get()

    def quit(self):
        pygame.quit()
