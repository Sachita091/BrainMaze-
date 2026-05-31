# ============================================================
# main.py — Brain Maze: Escape the Negative Thoughts
#
# Entry point.  Manages game states and the main loop.
#
# Game States:
#   START      → Show title / instructions screen
#   PLAYING    → Active gameplay
#   GAME_OVER  → Player caught by an enemy
#   WIN        → Player reached the exit portal
#
# Run with:  python main.py
# ============================================================

import pygame
import sys
import math
import random

from maze        import Maze, CELL_SIZE, ROWS, COLS
from player      import Player
from enemy       import Enemy

# ── Window / FPS ──────────────────────────────────────────────
SCREEN_W  = COLS * CELL_SIZE          # 21 * 40 = 840
SCREEN_H  = ROWS * CELL_SIZE + 60     # maze + 60px HUD bar
FPS       = 60

# ── Colours ───────────────────────────────────────────────────
BLACK       = (0,    0,   0)
WHITE       = (255, 255, 255)
DARK_BG     = (8,   15,  35)          # deep space background
CYAN        = (100, 220, 255)
GOLD        = (255, 215,   0)
RED         = (220,  50,  50)
GREEN       = (80,  220, 120)
ORANGE      = (255, 165,   0)
PURPLE      = (180,  80, 220)
GRAY        = (120, 120, 140)
HUD_BG      = (12,  25,  55)

# ── Token definitions ─────────────────────────────────────────
# Each token: (row, col, label, colour)
TOKEN_DATA = [
    (3,  3,  "Confidence", (255, 215,   0)),   # gold
    (1, 13,  "Motivation", (100, 220, 255)),   # cyan
    (5, 17,  "Focus",      ( 80, 220, 120)),   # green
    (9,  3,  "Hope",       (255, 180, 100)),   # warm orange
    (13, 17, "Courage",    (200,  80, 220)),   # purple
    (7,  9,  "Joy",        (255, 100, 150)),   # pink
    (11, 13, "Calm",       (100, 200, 255)),   # light blue
    (15, 15, "Strength",   (255, 230,  80)),   # yellow
]

# ── State constants ───────────────────────────────────────────
STATE_START    = "start"
STATE_PLAYING  = "playing"
STATE_GAMEOVER = "gameover"
STATE_WIN      = "win"


# ══════════════════════════════════════════════════════════════
class Token:
    """A collectible positive-emotion token."""

    def __init__(self, row, col, label, color):
        self.row    = row
        self.col    = col
        self.label  = label
        self.color  = color
        self.active = True          # False once collected
        self.anim   = random.randint(0, 360)   # stagger pulse

    def draw(self, surface, tick):
        if not self.active:
            return

        self.anim = (self.anim + 2) % 360
        cx = self.col * CELL_SIZE + CELL_SIZE // 2
        cy = self.row * CELL_SIZE + CELL_SIZE // 2
        pulse = abs(math.sin(math.radians(self.anim)))
        r = int(10 + 4 * pulse)

        # Glow ring
        glow = tuple(min(255, c + 80) for c in self.color)
        pygame.draw.circle(surface, glow, (cx, cy), r + 4)
        # Core circle
        pygame.draw.circle(surface, self.color, (cx, cy), r)
        # Star shape (4 points)
        for angle in range(0, 360, 90):
            rad = math.radians(angle + tick * 0.5)
            ex = int(cx + math.cos(rad) * (r + 3))
            ey = int(cy + math.sin(rad) * (r + 3))
            pygame.draw.line(surface, WHITE, (cx, cy), (ex, ey), 1)

        # Label
        font = pygame.font.SysFont("arial", 8, bold=True)
        text = font.render(self.label, True, WHITE)
        surface.blit(text, (cx - text.get_width()//2, cy + r + 4))

    @property
    def rect(self):
        return pygame.Rect(
            self.col * CELL_SIZE + 8, self.row * CELL_SIZE + 8,
            CELL_SIZE - 16, CELL_SIZE - 16
        )


# ══════════════════════════════════════════════════════════════
class Game:
    """Main game controller."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Brain Maze – Escape the Negative Thoughts")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock  = pygame.time.Clock()
        self.state  = STATE_START
        self.tick   = 0

        # Fonts
        self.font_xl  = pygame.font.SysFont("georgia",    52, bold=True)
        self.font_lg  = pygame.font.SysFont("georgia",    32, bold=True)
        self.font_md  = pygame.font.SysFont("arial",      22, bold=True)
        self.font_sm  = pygame.font.SysFont("arial",      16)
        self.font_xs  = pygame.font.SysFont("arial",      13)

        self._init_game_objects()

    # ── Initialise / reset all game objects ───────────────────
    def _init_game_objects(self):
        """Create fresh instances of maze, player, enemies, tokens."""
        self.maze    = Maze()
        pr, pc       = self.maze.player_start
        self.player  = Player(pr, pc)

        self.enemies = [
            Enemy(r, c, i)
            for i, (r, c) in enumerate(self.maze.enemy_starts)
        ]

        self.tokens = [
            Token(r, c, lbl, col)
            for r, c, lbl, col in TOKEN_DATA
        ]

        self.start_ticks = pygame.time.get_ticks()   # for timer
        self.elapsed     = 0
        self.particles   = []   # list of visual particle effects

    # ══════════════════════════════════════════════════════════
    # MAIN LOOP
    # ══════════════════════════════════════════════════════════
    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            self._handle_events()

            if self.state == STATE_PLAYING:
                self._update()

            self._draw()
            pygame.display.flip()
            self.tick += 1

    # ── Event handling ────────────────────────────────────────
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                # START screen → begin game
                if self.state == STATE_START and event.key == pygame.K_RETURN:
                    self.state = STATE_PLAYING

                # GAME OVER / WIN → restart
                if self.state in (STATE_GAMEOVER, STATE_WIN):
                    if event.key == pygame.K_r:
                        self._init_game_objects()
                        self.state = STATE_PLAYING

            # Mouse click on buttons
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                self._handle_click(mx, my)

    def _handle_click(self, mx, my):
        """Check if a UI button was clicked."""
        if self.state == STATE_START:
            # "Start Game" button
            btn = self._center_rect(300, 55, SCREEN_H // 2 + 80)
            if btn.collidepoint(mx, my):
                self.state = STATE_PLAYING

        elif self.state in (STATE_GAMEOVER, STATE_WIN):
            # "Play Again" button
            btn = self._center_rect(260, 55, SCREEN_H // 2 + 60)
            if btn.collidepoint(mx, my):
                self._init_game_objects()
                self.state = STATE_PLAYING

    # ── Update (game logic) ───────────────────────────────────
    def _update(self):
        """Called every frame while playing."""

        # Timer
        self.elapsed = (pygame.time.get_ticks() - self.start_ticks) // 1000

        # Player input & movement
        self.player.handle_input(self.maze)
        self.player.update()

        # Enemy AI & movement
        for enemy in self.enemies:
            enemy.update(self.maze, self.player.row, self.player.col)

        # Token collection
        for token in self.tokens:
            if token.active and self.player.rect.colliderect(token.rect):
                token.active = False
                self.player.score += 10
                self._spawn_particles(token.col * CELL_SIZE + CELL_SIZE//2,
                                      token.row * CELL_SIZE + CELL_SIZE//2,
                                      token.color)

        # Update particles
        self.particles = [
            p for p in self.particles
            if self._update_particle(p)
        ]

        # Enemy collision → Game Over
        for enemy in self.enemies:
            if self.player.rect.colliderect(enemy.rect):
                self.state = STATE_GAMEOVER
                return

        # Portal collision → Win
        por_r, por_c = self.maze.portal_pos
        por_rect = pygame.Rect(
            por_c * CELL_SIZE + 4, por_r * CELL_SIZE + 4,
            CELL_SIZE - 8, CELL_SIZE - 8
        )
        if self.player.rect.colliderect(por_rect):
            self.state = STATE_WIN

    # ── Particle system (visual flair on token collect) ───────
    def _spawn_particles(self, x, y, color, count=18):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.5, 5.0)
            self.particles.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": 35,
                "color": color,
                "r": random.randint(3, 6)
            })

    def _update_particle(self, p):
        """Move and age one particle.  Returns False when dead."""
        p["x"]    += p["vx"]
        p["y"]    += p["vy"]
        p["vy"]   += 0.12    # gravity
        p["life"] -= 1
        return p["life"] > 0

    def _draw_particles(self, surface):
        for p in self.particles:
            alpha = int(255 * p["life"] / 35)
            col   = tuple(min(255, c) for c in p["color"])
            pygame.draw.circle(surface, col,
                               (int(p["x"]), int(p["y"])), p["r"])

    # ══════════════════════════════════════════════════════════
    # DRAWING
    # ══════════════════════════════════════════════════════════
    def _draw(self):
        self.screen.fill(DARK_BG)

        if self.state == STATE_START:
            self._draw_start_screen()
        elif self.state == STATE_PLAYING:
            self._draw_game()
        elif self.state == STATE_GAMEOVER:
            self._draw_gameover_screen()
        elif self.state == STATE_WIN:
            self._draw_win_screen()

    # ── Start Screen ──────────────────────────────────────────
    def _draw_start_screen(self):
        # Animated background stars
        self._draw_stars()

        # Title
        self._draw_glow_text(self.font_xl, "BRAIN MAZE",
                             SCREEN_W // 2, SCREEN_H // 2 - 140,
                             CYAN, (0, 80, 120))
        self._draw_glow_text(self.font_md, "Escape the Negative Thoughts",
                             SCREEN_W // 2, SCREEN_H // 2 - 80,
                             WHITE, GRAY)

        # Divider
        pygame.draw.line(self.screen, CYAN,
                         (SCREEN_W//2 - 200, SCREEN_H//2 - 55),
                         (SCREEN_W//2 + 200, SCREEN_H//2 - 55), 1)

        # Instructions
        lines = [
            ("🎮  Arrow Keys — Move",           WHITE),
            ("⭐  Collect positive emotions — +10 pts", GOLD),
            ("👾  Avoid the monsters!",          RED),
            ("🌀  Reach the portal to escape",   GREEN),
        ]
        y = SCREEN_H // 2 - 35
        for line, col in lines:
            txt = self.font_sm.render(line, True, col)
            self.screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, y))
            y += 30

        # Start button
        self._draw_button("▶  START GAME", SCREEN_W//2, SCREEN_H//2 + 107, CYAN)

        # Footer
        footer = self.font_xs.render("ESC to quit  |  A VITU AIML Project", True, GRAY)
        self.screen.blit(footer, (SCREEN_W//2 - footer.get_width()//2, SCREEN_H - 28))

    # ── Main Game ─────────────────────────────────────────────
    def _draw_game(self):
        # Maze + tokens + enemies + player
        self.maze.draw(self.screen)

        for token in self.tokens:
            token.draw(self.screen, self.tick)

        for enemy in self.enemies:
            enemy.draw(self.screen, self.tick)

        self.player.draw(self.screen, self.tick)

        self._draw_particles(self.screen)

        # HUD bar at bottom
        self._draw_hud()

    def _draw_hud(self):
        """Score, timer, and token counter strip at the bottom."""
        hud_y = ROWS * CELL_SIZE
        pygame.draw.rect(self.screen, HUD_BG,
                         pygame.Rect(0, hud_y, SCREEN_W, 60))
        pygame.draw.line(self.screen, CYAN,
                         (0, hud_y), (SCREEN_W, hud_y), 1)

        # Score
        score_txt = self.font_md.render(f"⭐ Score: {self.player.score}", True, GOLD)
        self.screen.blit(score_txt, (18, hud_y + 14))

        # Timer
        mins = self.elapsed // 60
        secs = self.elapsed % 60
        timer_txt = self.font_md.render(f"⏱  {mins:02d}:{secs:02d}", True, CYAN)
        self.screen.blit(timer_txt, (SCREEN_W // 2 - timer_txt.get_width()//2,
                                     hud_y + 14))

        # Tokens remaining
        remaining = sum(1 for t in self.tokens if t.active)
        tok_txt = self.font_md.render(f"💫 Tokens left: {remaining}", True, GREEN)
        self.screen.blit(tok_txt, (SCREEN_W - tok_txt.get_width() - 18, hud_y + 14))

    # ── Game Over Screen ──────────────────────────────────────
    def _draw_gameover_screen(self):
        self._draw_stars()
        self._draw_overlay(RED, 0.18)

        self._draw_glow_text(self.font_xl, "MIND OVERWHELMED",
                             SCREEN_W//2, SCREEN_H//2 - 120, RED, (80, 0, 0))

        lines = [
            "A negative thought caught you!",
            f"Final Score: {self.player.score}",
            f"Time Survived: {self.elapsed}s",
        ]
        y = SCREEN_H // 2 - 50
        for line in lines:
            col = GOLD if "Score" in line else WHITE
            txt = self.font_md.render(line, True, col)
            self.screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, y))
            y += 40

        self._draw_button("🔄  PLAY AGAIN  (R)", SCREEN_W//2, SCREEN_H//2 + 90, RED)

        tip = self.font_xs.render("Tip: Use the maze walls to block enemies!", True, GRAY)
        self.screen.blit(tip, (SCREEN_W//2 - tip.get_width()//2, SCREEN_H//2 + 145))

    # ── Win Screen ────────────────────────────────────────────
    def _draw_win_screen(self):
        self._draw_stars()
        self._draw_overlay(GREEN, 0.12)

        self._draw_glow_text(self.font_xl, "MIND FREED!",
                             SCREEN_W//2, SCREEN_H//2 - 130,
                             GREEN, (0, 60, 20))

        lines = [
            "You escaped the negative thoughts!",
            f"Final Score: {self.player.score}",
            f"Completion Time: {self.elapsed}s",
        ]
        y = SCREEN_H // 2 - 55
        for line in lines:
            col = GOLD if "Score" in line else WHITE
            txt = self.font_md.render(line, True, col)
            self.screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, y))
            y += 40

        # Celebration particles (static sparkles)
        for i in range(30):
            sx = (i * 73 + self.tick * 2) % SCREEN_W
            sy = (i * 47 + self.tick) % (SCREEN_H - 60)
            pygame.draw.circle(self.screen, GOLD, (sx, sy), 3)

        self._draw_button("🔄  PLAY AGAIN  (R)", SCREEN_W//2, SCREEN_H//2 + 90, GREEN)

    # ── UI Helpers ────────────────────────────────────────────
    def _draw_glow_text(self, font, text, cx, cy, color, shadow_color):
        """Draw text with a coloured shadow/glow effect."""
        shadow = font.render(text, True, shadow_color)
        self.screen.blit(shadow, (cx - shadow.get_width()//2 + 3, cy + 3))
        main   = font.render(text, True, color)
        self.screen.blit(main, (cx - main.get_width()//2, cy))

    def _draw_button(self, label, cx, cy, color):
        """Draw a rounded rectangle button, centred at (cx, cy)."""
        btn_rect = self._center_rect(300, 55, cy)
        # Shadow
        shadow_rect = btn_rect.move(3, 3)
        pygame.draw.rect(self.screen, (20, 20, 40), shadow_rect, border_radius=12)
        # Fill
        pygame.draw.rect(self.screen, (20, 30, 60), btn_rect, border_radius=12)
        # Border (glow on hover)
        mx, my = pygame.mouse.get_pos()
        border_col = WHITE if btn_rect.collidepoint(mx, my) else color
        pygame.draw.rect(self.screen, border_col, btn_rect, 2, border_radius=12)
        # Label
        txt = self.font_md.render(label, True, border_col)
        self.screen.blit(txt, (cx - txt.get_width()//2, cy - txt.get_height()//2))

    def _center_rect(self, w, h, cy):
        """Return a pygame.Rect centred horizontally at cy."""
        return pygame.Rect(SCREEN_W//2 - w//2, cy - h//2, w, h)

    def _draw_overlay(self, color, alpha_frac):
        """Draw a semi-transparent coloured overlay over the screen."""
        overlay = pygame.Surface((SCREEN_W, SCREEN_H))
        overlay.set_alpha(int(255 * alpha_frac))
        overlay.fill(color)
        self.screen.blit(overlay, (0, 0))

    def _draw_stars(self):
        """Draw a static star field (seed-based so it doesn't flicker)."""
        rng = random.Random(42)    # fixed seed = same stars every frame
        for _ in range(90):
            sx = rng.randint(0, SCREEN_W)
            sy = rng.randint(0, SCREEN_H)
            sz = rng.choice([1, 1, 1, 2])
            br = rng.randint(100, 230)
            twinkle = (self.tick // 30 + sx) % 2 == 0
            col = (br, br, br) if not twinkle else (200, 230, 255)
            pygame.draw.circle(self.screen, col, (sx, sy), sz)


# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    game = Game()
    game.run()
