# ============================================================
# enemy.py — Enemy (Negative Thought Monster)
#
# Each enemy uses BFS (from pathfinding.py) to find the
# shortest path to the player and moves along that path.
#
# AI loop (called every AI_INTERVAL frames):
#   1. Ask BFS for the next grid cell to step into.
#   2. Set that as the enemy's movement target.
#   3. Animate the sprite sliding toward the target.
#
# Three enemy types with unique colours and names:
#   - Stress Monster   (red)
#   - Anxiety Monster  (orange)
#   - Fear Monster     (purple)
# ============================================================

import pygame
from maze        import CELL_SIZE
from pathfinding import bfs

# ── How often (in game frames) each enemy recalculates path ──
AI_INTERVAL = 25      # lower = smarter but more CPU usage

# Enemy type definitions: (name, body_color, eye_color, speed)
ENEMY_TYPES = [
    ("Stress",   (220,  50,  50), (255, 200, 200), 3),
    ("Anxiety",  (230, 130,  20), (255, 230, 180), 3),
    ("Fear",     (150,  40, 200), (220, 180, 255), 3),
]


class Enemy:
    """
    An AI-controlled enemy that chases the player using BFS.

    Parameters
    ----------
    start_row, start_col : int   initial grid position
    enemy_index          : int   0=Stress, 1=Anxiety, 2=Fear
    """

    def __init__(self, start_row, start_col, enemy_index):
        self.row = start_row
        self.col = start_col

        self.px  = float(start_col * CELL_SIZE)
        self.py  = float(start_row * CELL_SIZE)
        self.target_px = self.px
        self.target_py = self.py
        self.moving    = False

        # Look up type data
        idx = enemy_index % len(ENEMY_TYPES)
        self.name, self.color, self.eye_color, self.speed = ENEMY_TYPES[idx]

        # AI timer — stagger enemies so they don't all recalculate at once
        self.ai_timer = enemy_index * (AI_INTERVAL // 3)

    # ── AI Update ─────────────────────────────────────────────
    def update(self, maze, player_row, player_col):
        """
        Called every game frame.
        1. Runs BFS every AI_INTERVAL frames to find next step.
        2. Smoothly animates the enemy toward that step.
        """

        # ── Step 1: Recalculate path ────────────────────────
        self.ai_timer += 1
        if self.ai_timer >= AI_INTERVAL and not self.moving:
            self.ai_timer = 0

            start = (self.row, self.col)
            goal  = (player_row, player_col)

            # BFS returns the next cell to move into
            next_cell = bfs(maze.grid, start, goal)

            nr, nc = next_cell

            # Only move if the cell is genuinely different and open
            if (nr, nc) != (self.row, self.col) and maze.is_open(nr, nc):
                self.row       = nr
                self.col       = nc
                self.target_px = float(nc * CELL_SIZE)
                self.target_py = float(nr * CELL_SIZE)
                self.moving    = True

        # ── Step 2: Smooth animation ─────────────────────────
        if self.moving:
            dx = self.target_px - self.px
            dy = self.target_py - self.py
            dist = (dx**2 + dy**2) ** 0.5

            if dist < self.speed:
                self.px     = self.target_px
                self.py     = self.target_py
                self.moving = False
            else:
                self.px += (dx / dist) * self.speed
                self.py += (dy / dist) * self.speed

    # ── Drawing ───────────────────────────────────────────────
    def draw(self, surface, anim_tick):
        """
        Draw enemy as a spiky monster circle with glowing eyes.
        anim_tick is used for a wobble effect.
        """
        cx = int(self.px + CELL_SIZE // 2)
        cy = int(self.py + CELL_SIZE // 2)
        r  = CELL_SIZE // 2 - 4

        # Wobble: alternate between two radii every 15 frames
        if (anim_tick // 15) % 2 == 0:
            r_draw = r
        else:
            r_draw = r - 2

        # Shadow
        shadow_color = tuple(max(0, c - 60) for c in self.color)
        pygame.draw.circle(surface, shadow_color, (cx + 2, cy + 2), r_draw + 2)

        # Main body
        pygame.draw.circle(surface, self.color, (cx, cy), r_draw)

        # Spiky outline (draw small triangles around the circle)
        self._draw_spikes(surface, cx, cy, r_draw, anim_tick)

        # Eyes (angry slanted)
        eye_off = r_draw // 3
        # Left eye
        pygame.draw.circle(surface, self.eye_color, (cx - eye_off, cy - 4), 4)
        pygame.draw.circle(surface, (0, 0, 0),       (cx - eye_off, cy - 4), 2)
        # Right eye
        pygame.draw.circle(surface, self.eye_color, (cx + eye_off, cy - 4), 4)
        pygame.draw.circle(surface, (0, 0, 0),       (cx + eye_off, cy - 4), 2)

        # Angry brow
        pygame.draw.line(surface, (0,0,0),
                         (cx - eye_off - 5, cy - 10),
                         (cx - eye_off + 3, cy - 7), 2)
        pygame.draw.line(surface, (0,0,0),
                         (cx + eye_off - 3, cy - 7),
                         (cx + eye_off + 5, cy - 10), 2)

        # Name label (small text)
        font = pygame.font.SysFont("arial", 9, bold=True)
        label = font.render(self.name, True, (255, 255, 255))
        surface.blit(label, (cx - label.get_width()//2, cy + r_draw + 2))

    def _draw_spikes(self, surface, cx, cy, r, anim_tick):
        """Draw 8 small spike triangles around the enemy body."""
        import math
        spike_len = 5 + (anim_tick // 10 % 3)
        for i in range(8):
            angle = math.radians(i * 45 + anim_tick * 0.5)
            ox = math.cos(angle)
            oy = math.sin(angle)
            # Spike tip
            tx = int(cx + ox * (r + spike_len))
            ty = int(cy + oy * (r + spike_len))
            # Spike base left & right
            perp_angle = angle + math.pi / 2
            bx1 = int(cx + ox * (r - 2) + math.cos(perp_angle) * 3)
            by1 = int(cy + oy * (r - 2) + math.sin(perp_angle) * 3)
            bx2 = int(cx + ox * (r - 2) - math.cos(perp_angle) * 3)
            by2 = int(cy + oy * (r - 2) - math.sin(perp_angle) * 3)
            pygame.draw.polygon(surface, self.color, [(tx, ty), (bx1, by1), (bx2, by2)])

    # ── Collision rect ────────────────────────────────────────
    @property
    def rect(self):
        return pygame.Rect(
            int(self.px) + 6, int(self.py) + 6,
            CELL_SIZE - 12,    CELL_SIZE - 12
        )
