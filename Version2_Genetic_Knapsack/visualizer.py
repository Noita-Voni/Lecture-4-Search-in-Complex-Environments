"""
Pygame visualizer for the Genetic Knapsack demo.

Displays:
  - Item list with weight / value and selection state
  - Current best chromosome as a binary string
  - Selected items
  - Weight capacity bar
  - Fitness history graph
  - Algorithm metadata sidebar
"""

import pygame
from knapsack_problem import ITEMS, NUM_ITEMS, CAPACITY, total_weight, total_value, fitness

# --- Colours ------------------------------------------------------------------
BLACK       = (0,   0,   0)
WHITE       = (255, 255, 255)
DARK_BG     = (20,  20,  35)
PANEL_BG    = (30,  30,  50)
SIDEBAR_BG  = (25,  25,  40)
TEXT_COL    = (210, 210, 210)
ACCENT_COL  = (100, 200, 255)
SEL_COL     = (80,  200, 100)
UNSEL_COL   = (120, 120, 140)
BAR_GOOD    = (60,  180,  80)
BAR_OVER    = (220,  60,  60)
BAR_BG      = (50,   50,  70)
GRAPH_COL   = (100, 200, 255)
GRAPH_AVG   = (255, 180,  50)
HEADER_COL  = (255, 220,  80)
BIT_1       = (80,  200, 100)
BIT_0       = (80,   80, 100)

# --- Layout -------------------------------------------------------------------
WINDOW_W    = 1100
WINDOW_H    = 700
ITEM_COL_W  = 380
GRAPH_H     = 180
SIDEBAR_W   = 280


class Visualizer:

    def __init__(self):
        pygame.init()
        self.screen  = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("Genetic Algorithm - Knapsack Solver")
        self.font_lg = pygame.font.SysFont("consolas", 17, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 13)
        self.font_xs = pygame.font.SysFont("consolas", 11)
        self.clock   = pygame.time.Clock()

    # --- Public API -----------------------------------------------------------

    def render(self, best_chrom, generation, best_fitness, avg_fitness,
               fitness_history, avg_history, mutation_rate, crossover_rate,
               running):
        self.screen.fill(DARK_BG)

        self._draw_items(best_chrom)
        self._draw_chromosome(best_chrom)
        self._draw_weight_bar(best_chrom)
        self._draw_graph(fitness_history, avg_history)
        self._draw_sidebar(generation, best_fitness, avg_fitness,
                           mutation_rate, crossover_rate, running)

        pygame.display.flip()
        self.clock.tick(60)

    def poll_events(self):
        return pygame.event.get()

    def quit(self):
        pygame.quit()

    # --- Internal drawing helpers ---------------------------------------------

    def _draw_items(self, best_chrom):
        """Left panel: item list."""
        x0, y0 = 10, 10
        w, h   = ITEM_COL_W - 20, WINDOW_H - 20
        pygame.draw.rect(self.screen, PANEL_BG, (x0, y0, w, h), border_radius=8)

        def txt(s, x, y, colour=TEXT_COL, font=None):
            f = font or self.font_sm
            surf = f.render(s, True, colour)
            self.screen.blit(surf, (x, y))

        txt("Items", x0 + 10, y0 + 8, HEADER_COL, self.font_lg)
        txt(f"{'Name':<14}{'W':>4}{'V':>4}  Sel", x0 + 10, y0 + 32, ACCENT_COL, self.font_xs)

        row_h = 28
        for i, (name, w_item, v_item) in enumerate(ITEMS):
            ry     = y0 + 52 + i * row_h
            sel    = best_chrom[i] == 1
            colour = SEL_COL if sel else UNSEL_COL
            mark   = "[X]" if sel else "[ ]"
            line   = f"{name:<14}{w_item:>4}{v_item:>4}  {mark}"
            txt(line, x0 + 10, ry, colour, self.font_xs)

    def _draw_chromosome(self, best_chrom):
        """Binary string representation of the best chromosome."""
        x0     = ITEM_COL_W + 10
        y0     = 10
        cw, ch = 28, 28
        margin = 4

        label_surf = self.font_sm.render("Best Chromosome:", True, ACCENT_COL)
        self.screen.blit(label_surf, (x0, y0))

        for i, bit in enumerate(best_chrom):
            bx = x0 + i * (cw + margin)
            by = y0 + 24
            col = BIT_1 if bit else BIT_0
            pygame.draw.rect(self.screen, col, (bx, by, cw, ch), border_radius=4)
            ts  = self.font_sm.render(str(bit), True, WHITE)
            self.screen.blit(ts, (bx + 8, by + 6))

    def _draw_weight_bar(self, best_chrom):
        """Horizontal weight capacity bar."""
        x0   = ITEM_COL_W + 10
        y0   = 75
        bw   = WINDOW_W - SIDEBAR_W - ITEM_COL_W - 30
        bh   = 26
        w    = total_weight(best_chrom)
        v    = total_value(best_chrom)
        fill = min(w / CAPACITY, 1.0)
        col  = BAR_OVER if w > CAPACITY else BAR_GOOD

        pygame.draw.rect(self.screen, BAR_BG, (x0, y0, bw, bh), border_radius=6)
        if fill > 0:
            pygame.draw.rect(self.screen, col,
                             (x0, y0, int(bw * fill), bh), border_radius=6)
        pygame.draw.rect(self.screen, ACCENT_COL, (x0, y0, bw, bh), 2, border_radius=6)

        label = f"Weight: {w}/{CAPACITY}   Value: {v}"
        ls    = self.font_sm.render(label, True, WHITE)
        self.screen.blit(ls, (x0 + 6, y0 + 5))

    def _draw_graph(self, fitness_history, avg_history):
        """Fitness history graph in the centre-bottom area."""
        x0, y0 = ITEM_COL_W + 10, 120
        gw      = WINDOW_W - SIDEBAR_W - ITEM_COL_W - 30
        gh      = GRAPH_H

        pygame.draw.rect(self.screen, PANEL_BG, (x0, y0, gw, gh), border_radius=6)

        label = self.font_sm.render("Fitness Over Generations", True, ACCENT_COL)
        self.screen.blit(label, (x0 + 8, y0 + 6))

        if len(fitness_history) < 2:
            return

        max_f = max(max(fitness_history), 1)
        # Limit drawn points to gw for readability
        history = fitness_history[-gw:]
        avg_h   = avg_history[-gw:]
        n       = len(history)
        step    = gw / max(n - 1, 1)

        def plot(h, colour):
            pts = []
            for idx, val in enumerate(h):
                px = int(x0 + idx * step)
                py = int(y0 + gh - 30 - (val / max_f) * (gh - 40))
                pts.append((px, py))
            if len(pts) > 1:
                pygame.draw.lines(self.screen, colour, False, pts, 2)

        plot(history, GRAPH_COL)
        plot(avg_h,   GRAPH_AVG)

        # Legend
        pygame.draw.line(self.screen, GRAPH_COL,  (x0 + gw - 150, y0 + 12),
                         (x0 + gw - 120, y0 + 12), 2)
        self.screen.blit(self.font_xs.render("Best", True, GRAPH_COL),
                         (x0 + gw - 115, y0 + 6))
        pygame.draw.line(self.screen, GRAPH_AVG,  (x0 + gw - 150, y0 + 26),
                         (x0 + gw - 120, y0 + 26), 2)
        self.screen.blit(self.font_xs.render("Avg",  True, GRAPH_AVG),
                         (x0 + gw - 115, y0 + 20))

    def _draw_sidebar(self, generation, best_fitness, avg_fitness,
                      mutation_rate, crossover_rate, running):
        """Right sidebar with algorithm metadata and controls."""
        sx = WINDOW_W - SIDEBAR_W
        pygame.draw.rect(self.screen, SIDEBAR_BG, (sx, 0, SIDEBAR_W, WINDOW_H))

        m = 12

        def txt(s, y, colour=TEXT_COL, font=None):
            f = font or self.font_sm
            surf = f.render(s, True, colour)
            self.screen.blit(surf, (sx + m, y))
            return y + surf.get_height() + 5

        y = m
        y = txt("Genetic Knapsack", y, HEADER_COL, self.font_lg)
        y += 4
        pygame.draw.line(self.screen, ACCENT_COL, (sx + m, y), (sx + SIDEBAR_W - m, y))
        y += 8

        y = txt(f"Generation   : {generation}", y)
        y = txt(f"Best Fitness : {best_fitness}", y, SEL_COL)
        y = txt(f"Avg  Fitness : {avg_fitness:.1f}", y)
        y += 6
        y = txt(f"Mutation Rate: {mutation_rate:.3f}", y)
        y = txt(f"Crossover    : {crossover_rate:.2f}", y)
        y += 10
        pygame.draw.line(self.screen, ACCENT_COL, (sx + m, y), (sx + SIDEBAR_W - m, y))
        y += 10

        controls = [
            "Controls:",
            "SPACE = run/pause",
            "N     = next gen",
            "R     = reset",
            "UP/DN = mut rate",
            "LT/RT = cross rate",
            "S     = 100 gens fast",
        ]
        for line in controls:
            colour = ACCENT_COL if line == "Controls:" else TEXT_COL
            y = txt(line, y, colour)

        if running:
            tick = (pygame.time.get_ticks() // 500) % 2
            ind  = "[*] RUNNING" if tick else "[ ] RUNNING"
            txt(ind, WINDOW_H - 30, SEL_COL)
