"""
Pygame visualizer for the Belief-State Vacuum demo.

Left panel  -- actual world (can be hidden with 'V').
Right panel -- agent's belief map.
Bottom bar  -- status information.
Side panel  -- controls and metadata.
"""

import pygame
from environment  import GRID_W, GRID_H, CLEAN, DIRTY
from belief_state import UNKNOWN, POSSIBLY_DIRTY, KNOWN_DIRTY, KNOWN_CLEAN

# --- Colours ------------------------------------------------------------------
BLACK        = (0,   0,   0)
WHITE        = (255, 255, 255)
DARK_BG      = (20,  22,  35)
PANEL_BG     = (30,  33,  50)
SIDEBAR_BG   = (22,  22,  38)
TEXT_COL     = (210, 210, 210)
ACCENT_COL   = (100, 200, 255)
HEADER_COL   = (255, 220,  80)

CLEAN_COL    = (180, 220, 180)
DIRTY_COL    = (210,  80,  80)
AGENT_COL    = (80,  160, 240)
HIDDEN_COL   = (50,   50,  70)

# Belief colours
BEL_UNKNOWN  = (70,   70,  90)
BEL_POS_DIRTY= (200, 140,  50)
BEL_DIRTY    = (210,  70,  70)
BEL_CLEAN    = (80,  190, 100)

# --- Layout -------------------------------------------------------------------
CELL         = 80
BOARD_W      = GRID_W * CELL
BOARD_H      = GRID_H * CELL
STATUS_H     = 90
SIDEBAR_W    = 300
PANEL_GAP    = 30
WINDOW_W     = BOARD_W * 2 + PANEL_GAP + SIDEBAR_W + 20
WINDOW_H     = BOARD_H + STATUS_H + 20
MARGIN       = 10


def _cell_colour_world(state, agent_here, hidden):
    if hidden:
        return HIDDEN_COL
    if agent_here:
        return AGENT_COL
    return DIRTY_COL if state == DIRTY else CLEAN_COL


def _cell_colour_belief(bstate, agent_here):
    if agent_here:
        return AGENT_COL
    return {
        UNKNOWN:        BEL_UNKNOWN,
        POSSIBLY_DIRTY: BEL_POS_DIRTY,
        KNOWN_DIRTY:    BEL_DIRTY,
        KNOWN_CLEAN:    BEL_CLEAN,
    }.get(bstate, BEL_UNKNOWN)


def _draw_grid(surface, font, grid_data, agent_pos, ox, oy, cell_fn, label):
    """Generic grid drawing routine."""
    pygame.draw.rect(surface, PANEL_BG, (ox - 4, oy - 24, BOARD_W + 8, BOARD_H + 28),
                     border_radius=6)
    ls = font.render(label, True, ACCENT_COL)
    surface.blit(ls, (ox, oy - 20))

    for r in range(GRID_H):
        for c in range(GRID_W):
            x = ox + c * CELL
            y = oy + r * CELL
            here   = (r, c) == agent_pos
            colour = cell_fn(grid_data, r, c, here)
            pygame.draw.rect(surface, colour, (x + 2, y + 2, CELL - 4, CELL - 4),
                             border_radius=6)
            if here:
                pygame.draw.circle(surface, WHITE, (x + CELL//2, y + CELL//2),
                                   CELL // 4)
                pygame.draw.circle(surface, AGENT_COL, (x + CELL//2, y + CELL//2),
                                   CELL // 4 - 3)

            # Grid lines
            pygame.draw.rect(surface, DARK_BG, (x, y, CELL, CELL), 1)


class Visualizer:

    def __init__(self):
        pygame.init()
        self.screen  = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("Belief-State Vacuum World")
        self.font_lg = pygame.font.SysFont("consolas", 16, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 13)
        self.font_xs = pygame.font.SysFont("consolas", 11)
        self.clock   = pygame.time.Clock()

    # --- Public API -----------------------------------------------------------

    def render(self, world_grid, world_pos, belief, percept, last_action,
               outcome, hidden_world, nondeterministic, partial_obs,
               show_and_or, and_or_lines, agent_mode, steps):

        self.screen.fill(DARK_BG)

        # Left panel -- actual world
        ox_world = MARGIN
        oy       = STATUS_H + 5

        def world_cell(grid, r, c, here):
            return _cell_colour_world(grid[r][c], here, hidden_world)

        _draw_grid(self.screen, self.font_sm, world_grid, world_pos,
                   ox_world, oy, world_cell, "Actual World")

        # Right panel -- belief map
        ox_belief = MARGIN + BOARD_W + PANEL_GAP

        def belief_cell(bgrid, r, c, here):
            return _cell_colour_belief(bgrid[r][c], here)

        _draw_grid(self.screen, self.font_sm, belief["grid"],
                   belief.get("pos") or (0, 0),
                   ox_belief, oy, belief_cell, "Agent Belief Map")

        # Status bar
        self._draw_status(percept, last_action, outcome, hidden_world,
                          nondeterministic, partial_obs, agent_mode, steps,
                          belief.get("uncertainty", 0))

        # Sidebar
        self._draw_sidebar(show_and_or, and_or_lines)

        # Belief legend
        self._draw_legend(ox_belief, oy + BOARD_H + 6)

        pygame.display.flip()
        self.clock.tick(30)

    def poll_events(self):
        return pygame.event.get()

    def quit(self):
        pygame.quit()

    # --- Internal helpers -----------------------------------------------------

    def _draw_status(self, percept, last_action, outcome, hidden, nondet,
                     partial, agent_mode, steps, uncertainty):
        sx, sy = MARGIN, 6
        m      = self.font_sm

        def txt(s, x, y, colour=TEXT_COL):
            surf = m.render(s, True, colour)
            self.screen.blit(surf, (x, y))

        txt("Belief-State Vacuum World", sx, sy, HEADER_COL)
        pos_str  = str(percept.get("pos", "?")) if percept else "?"
        dirt_str = "DIRTY" if percept and percept.get("local") == DIRTY else "CLEAN"
        txt(f"Percept: pos={pos_str}  local={dirt_str}", sx, sy + 20)
        txt(f"Last action: {last_action or '--'}   Outcome: {outcome or '--'}", sx, sy + 38)
        txt(f"Steps: {steps}   Uncertainty: {uncertainty} cells", sx, sy + 56)

        flags = []
        flags.append(f"NonDet={'ON' if nondet else 'OFF'}")
        flags.append(f"PartialObs={'ON' if partial else 'OFF'}")
        flags.append(f"World={'hidden' if hidden else 'visible'}")
        flags.append(f"Agent={agent_mode}")
        txt("  ".join(flags), sx, sy + 72, ACCENT_COL)

    def _draw_sidebar(self, show_and_or, and_or_lines):
        sx = MARGIN + BOARD_W * 2 + PANEL_GAP + 10
        pygame.draw.rect(self.screen, SIDEBAR_BG,
                         (sx - 6, 0, SIDEBAR_W, WINDOW_H))

        m = 8

        def txt(s, y, colour=TEXT_COL, font=None):
            f    = font or self.font_sm
            surf = f.render(s, True, colour)
            self.screen.blit(surf, (sx + m, y))
            return y + surf.get_height() + 4

        y = 10
        y = txt("Controls", y, HEADER_COL, self.font_lg)
        pygame.draw.line(self.screen, ACCENT_COL,
                         (sx + m, y), (sx + SIDEBAR_W - m, y))
        y += 6

        controls = [
            "SPACE = step agent",
            "R     = reset world",
            "V     = toggle world view",
            "N     = toggle nondeterminism",
            "P     = toggle partial obs",
            "A     = toggle AND-OR preview",
            "O     = online search agent",
            "B     = simple policy agent",
        ]
        for line in controls:
            y = txt(line, y)

        if show_and_or and and_or_lines:
            y += 10
            pygame.draw.line(self.screen, ACCENT_COL,
                             (sx + m, y), (sx + SIDEBAR_W - m, y))
            y += 6
            y = txt("AND-OR Tree Preview", y, ACCENT_COL, self.font_sm)
            for line in and_or_lines[:18]:
                for sub in line.split("\n"):
                    y = txt(sub, y, TEXT_COL, self.font_xs)
                    if y > WINDOW_H - 20:
                        break

    def _draw_legend(self, x, y):
        items = [
            (BEL_UNKNOWN,   "Unknown"),
            (BEL_POS_DIRTY, "Possibly dirty"),
            (BEL_DIRTY,     "Known dirty"),
            (BEL_CLEAN,     "Known clean"),
            (AGENT_COL,     "Agent"),
        ]
        for i, (col, label) in enumerate(items):
            lx = x + i * 130
            pygame.draw.rect(self.screen, col, (lx, y, 16, 16), border_radius=3)
            surf = self.font_xs.render(label, True, TEXT_COL)
            self.screen.blit(surf, (lx + 20, y + 1))
