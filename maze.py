# ============================================================
# maze.py — Maze Layout & Rendering
#
# The maze is stored as a 2-D list:
#   1 = wall  (drawn as a coloured block)
#   0 = open path (drawn as floor)
#
# CELL_SIZE defines how many pixels each grid cell takes.
# ============================================================

import pygame

# ── Grid constants ────────────────────────────────────────────
CELL_SIZE  = 40          # pixels per grid cell
COLS       = 21          # must be odd for clean maze symmetry
ROWS       = 17

# ── Colour palette ────────────────────────────────────────────
# Deep-space theme: dark walls, soft cyan floors, neon accents
WALL_COLOR    = (15,  30,  60)    # deep navy
FLOOR_COLOR   = (20,  45,  80)    # slightly lighter navy
WALL_EDGE     = (40,  80, 140)    # subtle blue edge on walls
PORTAL_COLOR  = (0,  255, 200)    # teal-green portal glow
PORTAL_INNER  = (180, 255, 240)

# ── Maze layout ───────────────────────────────────────────────
# 1 = wall,  0 = open path
# Row 0 is the TOP of the screen.
# The exit portal is placed at position (1, COLS-2) — top-right area.
MAZE_LAYOUT = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1],
    [1,0,1,1,0,1,1,0,1,0,1,0,1,0,1,0,1,1,0,1,1],
    [1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,1,0,0,1],
    [1,0,1,0,1,1,1,1,1,1,1,1,1,0,1,1,0,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1],
    [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1],
    [1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,0,1,0,1,1,0,1,1,0,1,1,1,0,1,0,1],
    [1,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,1,0,1],
    [1,0,1,0,1,1,1,1,0,1,1,1,0,1,1,0,1,0,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1],
    [1,1,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,1,1],
    [1,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

# Portal location (open cell near top-right)
PORTAL_ROW = 1
PORTAL_COL = COLS - 2   # = 19

# Player start (bottom-left area)
PLAYER_START_ROW = 15
PLAYER_START_COL = 1

# Enemy start positions (spread around the maze)
ENEMY_STARTS = [
    (1,  7),   # top-center
    (9,  10),  # middle
    (15, 11),  # bottom-center
]


class Maze:
    """Handles maze data and drawing."""

    def __init__(self):
        self.grid = MAZE_LAYOUT          # 2-D list (1=wall, 0=open)
        self.rows = ROWS
        self.cols = COLS
        self.cell = CELL_SIZE

        # Pre-build portal animation state
        self.portal_anim = 0             # used for pulsing effect

    # ── Query helpers ─────────────────────────────────────────
    def is_wall(self, row, col):
        """Return True if (row, col) is a wall."""
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return True
        return self.grid[row][col] == 1

    def is_open(self, row, col):
        return not self.is_wall(row, col)

    def cell_rect(self, row, col):
        """Return the pygame.Rect for a given grid cell."""
        x = col * self.cell
        y = row * self.cell
        return pygame.Rect(x, y, self.cell, self.cell)

    # ── Drawing ───────────────────────────────────────────────
    def draw(self, surface):
        """Draw every cell of the maze onto `surface`."""
        for r in range(self.rows):
            for c in range(self.cols):
                rect = self.cell_rect(r, c)
                if self.grid[r][c] == 1:
                    # Wall: filled block with a thin highlight edge
                    pygame.draw.rect(surface, WALL_COLOR, rect)
                    pygame.draw.rect(surface, WALL_EDGE, rect, 1)
                else:
                    # Floor
                    pygame.draw.rect(surface, FLOOR_COLOR, rect)

        # ── Portal (animated glow) ─────────────────────────────
        self._draw_portal(surface)

    def _draw_portal(self, surface):
        """Draw a pulsing exit portal."""
        self.portal_anim = (self.portal_anim + 2) % 360
        pulse = abs(pygame.math.Vector2(1, 0).rotate(self.portal_anim).x)
        size  = int(self.cell * 0.5 + self.cell * 0.15 * pulse)

        pr = PORTAL_ROW
        pc = PORTAL_COL
        cx = pc * self.cell + self.cell // 2
        cy = pr * self.cell + self.cell // 2

        # Outer glow ring
        pygame.draw.circle(surface, PORTAL_COLOR, (cx, cy), size)
        # Inner bright core
        pygame.draw.circle(surface, PORTAL_INNER, (cx, cy), size // 2)

    @property
    def portal_pos(self):
        """Return (row, col) of the exit portal."""
        return (PORTAL_ROW, PORTAL_COL)

    @property
    def player_start(self):
        return (PLAYER_START_ROW, PLAYER_START_COL)

    @property
    def enemy_starts(self):
        return list(ENEMY_STARTS)
