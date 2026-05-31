# ============================================================
# player.py — Player Character
#
# The player is drawn as a glowing circle with a brain icon
# (all via Pygame shapes — no image files needed).
# Movement is grid-based: the player moves one full cell at a
# time, with a smooth pixel-interpolation animation.
# ============================================================

import pygame
from maze import CELL_SIZE

# ── Visual constants ──────────────────────────────────────────
PLAYER_COLOR      = (100, 220, 255)   # bright cyan
PLAYER_GLOW       = (60,  160, 220)   # outer glow ring
PLAYER_EYE        = (255, 255, 255)
MOVE_SPEED        = 6                  # pixels per frame during animation

# How many game-loops between each BFS recalculation for enemies
# (not used in player, but defined here as project-wide constant)
ENEMY_AI_INTERVAL = 20


class Player:
    """
    Represents the player.

    Attributes
    ----------
    row, col  : int   current grid position
    px,  py   : float pixel position (used for smooth animation)
    score     : int   tokens collected
    alive     : bool
    """

    def __init__(self, start_row, start_col):
        self.row  = start_row
        self.col  = start_col

        # Pixel position tracks the visual location during smooth movement
        self.px   = float(start_col * CELL_SIZE)
        self.py   = float(start_row * CELL_SIZE)

        # Target pixel position the player is moving toward
        self.target_px = self.px
        self.target_py = self.py

        self.score    = 0
        self.alive    = True
        self.moving   = False       # True while sliding between cells

        # Facing direction for a subtle visual tilt (optional)
        self.face_dir = (0, 1)      # (dr, dc)

    # ── Input handling ────────────────────────────────────────
    def handle_input(self, maze):
        """
        Called once per frame.  Reads arrow keys and attempts to move
        the player one cell in the pressed direction, if that cell is
        not a wall.
        """
        if self.moving:
            return    # wait until current slide finishes

        keys = pygame.key.get_pressed()

        dr, dc = 0, 0
        if keys[pygame.K_UP]:    dr, dc = -1,  0
        elif keys[pygame.K_DOWN]:  dr, dc =  1,  0
        elif keys[pygame.K_LEFT]:  dr, dc =  0, -1
        elif keys[pygame.K_RIGHT]: dr, dc =  0,  1

        if dr == 0 and dc == 0:
            return    # no key pressed

        new_r = self.row + dr
        new_c = self.col + dc

        if maze.is_open(new_r, new_c):
            self.row       = new_r
            self.col       = new_c
            self.target_px = float(new_c * CELL_SIZE)
            self.target_py = float(new_r * CELL_SIZE)
            self.moving    = True
            self.face_dir  = (dr, dc)

    # ── Update (called every frame) ───────────────────────────
    def update(self):
        """Smoothly slide the player sprite toward the target cell."""
        if not self.moving:
            return

        # Move px toward target_px
        dx = self.target_px - self.px
        dy = self.target_py - self.py

        dist = (dx**2 + dy**2) ** 0.5

        if dist < MOVE_SPEED:
            # Close enough — snap to target
            self.px     = self.target_px
            self.py     = self.target_py
            self.moving = False
        else:
            self.px += (dx / dist) * MOVE_SPEED
            self.py += (dy / dist) * MOVE_SPEED

    # ── Drawing ───────────────────────────────────────────────
    def draw(self, surface, anim_tick):
        """
        Draw the player as a glowing circle.
        anim_tick : global tick counter for pulsing effect.
        """
        cx = int(self.px + CELL_SIZE // 2)
        cy = int(self.py + CELL_SIZE // 2)
        r  = CELL_SIZE // 2 - 4

        # Outer glow (slightly larger, semi-transparent feel)
        glow_r = r + 4 + (anim_tick // 10 % 3)
        pygame.draw.circle(surface, PLAYER_GLOW, (cx, cy), glow_r)

        # Main body
        pygame.draw.circle(surface, PLAYER_COLOR, (cx, cy), r)

        # Eyes (two small white dots)
        eye_offset = r // 3
        pygame.draw.circle(surface, PLAYER_EYE, (cx - eye_offset, cy - 3), 3)
        pygame.draw.circle(surface, PLAYER_EYE, (cx + eye_offset, cy - 3), 3)

        # Smile
        smile_rect = pygame.Rect(cx - 6, cy + 1, 12, 6)
        pygame.draw.arc(surface, PLAYER_EYE, smile_rect, 3.14, 0, 2)

    # ── Grid rect (for collision checks) ──────────────────────
    @property
    def rect(self):
        """Return a pygame.Rect based on current pixel position."""
        return pygame.Rect(
            int(self.px) + 4, int(self.py) + 4,
            CELL_SIZE - 8,     CELL_SIZE - 8
        )
