import pygame
import random
import math
import sys

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
WIDTH, HEIGHT = 1000, 650
FPS = 60
WIN_SCORE = 7

# Colours
BLACK       = (0,   0,   0)
WHITE       = (255, 255, 255)
CYAN        = (0,   220, 255)
MAGENTA     = (220, 0,   255)
YELLOW      = (255, 220, 0)
DARK_CYAN   = (0,   80,  120)
DARK_MAG    = (80,  0,   120)
GREY        = (100, 100, 100)
BG_COLOR    = (5,   5,   20)

PADDLE_W, PADDLE_H = 14, 90
BALL_R = 10
PADDLE_SPEED = 6
BALL_SPEED_INIT = 6
BALL_SPEED_MAX  = 16
BOT_SPEED       = 5      # easy bot – intentionally slower than max ball speed


# ─────────────────────────────────────────────
#  STAR FIELD
# ─────────────────────────────────────────────
class Star:
    def __init__(self):
        self.reset(random.randint(0, WIDTH))

    def reset(self, x=0):
        self.x   = x
        self.y   = random.randint(0, HEIGHT)
        self.spd = random.uniform(0.3, 1.5)
        self.r   = random.randint(1, 3)
        self.alpha = random.randint(80, 255)

    def update(self):
        self.x -= self.spd
        if self.x < 0:
            self.reset()
            self.x = WIDTH

    def draw(self, surf):
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*WHITE, self.alpha), (self.r, self.r), self.r)
        surf.blit(s, (int(self.x - self.r), int(self.y - self.r)))


# ─────────────────────────────────────────────
#  PARTICLE (ball trail / hit sparks)
# ─────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color):
        self.x  = x
        self.y  = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.life = random.randint(15, 30)
        self.max_life = self.life
        self.r  = random.randint(2, 5)
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surf):
        alpha = int(255 * (self.life / self.max_life))
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.r, self.r), self.r)
        surf.blit(s, (int(self.x - self.r), int(self.y - self.r)))


# ─────────────────────────────────────────────
#  PADDLE
# ─────────────────────────────────────────────
class Paddle:
    def __init__(self, x, color):
        self.x = x
        self.y = HEIGHT // 2 - PADDLE_H // 2
        self.w = PADDLE_W
        self.h = PADDLE_H
        self.color = color
        self.score = 0
        self.vy = 0

    def rect(self):
        return pygame.Rect(self.x, int(self.y), self.w, self.h)

    def move(self, up, down):
        if up:
            self.vy = -PADDLE_SPEED
        elif down:
            self.vy = PADDLE_SPEED
        else:
            self.vy = 0
        self.y = max(0, min(HEIGHT - self.h, self.y + self.vy))

    def bot_move(self, ball_y):
        center = self.y + self.h / 2
        if center < ball_y - 5:
            self.vy = BOT_SPEED
        elif center > ball_y + 5:
            self.vy = -BOT_SPEED
        else:
            self.vy = 0
        self.y = max(0, min(HEIGHT - self.h, self.y + self.vy))

    def draw(self, surf):
        # glow
        glow = pygame.Surface((self.w + 20, self.h + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*self.color, 50), (0, 0, self.w + 20, self.h + 20), border_radius=8)
        surf.blit(glow, (self.x - 10, int(self.y) - 10))
        # paddle body
        pygame.draw.rect(surf, self.color, self.rect(), border_radius=6)
        # inner highlight
        inner = pygame.Rect(self.x + 3, int(self.y) + 3, self.w - 6, self.h - 6)
        pygame.draw.rect(surf, tuple(min(255, c + 60) for c in self.color), inner, border_radius=4)


# ─────────────────────────────────────────────
#  BALL
# ─────────────────────────────────────────────
class Ball:
    def __init__(self):
        self.trail = []            # list of (x, y)
        self.particles = []
        self.reset()

    def reset(self, direction=1):
        self.x  = WIDTH  // 2
        self.y  = HEIGHT // 2
        angle   = random.uniform(-math.pi / 4, math.pi / 4)
        spd     = BALL_SPEED_INIT
        self.vx = math.cos(angle) * spd * direction
        self.vy = math.sin(angle) * spd
        self.trail.clear()

    def speed(self):
        return math.sqrt(self.vx ** 2 + self.vy ** 2)

    def update(self, p1: Paddle, p2: Paddle):
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 18:
            self.trail.pop(0)

        self.x += self.vx
        self.y += self.vy

        # top / bottom wall bounce
        if self.y - BALL_R <= 0:
            self.y  = BALL_R
            self.vy = abs(self.vy)
            self._spark(CYAN)
        elif self.y + BALL_R >= HEIGHT:
            self.y  = HEIGHT - BALL_R
            self.vy = -abs(self.vy)
            self._spark(CYAN)

        # paddle collisions
        for paddle in (p1, p2):
            if self._collides(paddle):
                self._bounce_off(paddle)

        self._update_particles()
        return self._check_score()

    def _collides(self, p: Paddle) -> bool:
        pr = p.rect()
        return (pr.left <= self.x + BALL_R and self.x - BALL_R <= pr.right and
                pr.top  <= self.y + BALL_R and self.y - BALL_R <= pr.bottom)

    def _bounce_off(self, p: Paddle):
        center_y    = p.y + p.h / 2
        rel_hit     = (self.y - center_y) / (p.h / 2)   # -1 … +1
        angle       = rel_hit * (math.pi / 3)            # max ±60°
        spd         = min(self.speed() * 1.05, BALL_SPEED_MAX)

        direction   = 1 if self.x < WIDTH // 2 else -1
        self.vx     = math.cos(angle) * spd * direction
        self.vy     = math.sin(angle) * spd
        # push ball out of paddle
        if direction == 1:
            self.x = p.x + p.w + BALL_R + 1
        else:
            self.x = p.x - BALL_R - 1
        self._spark(p.color)

    def _spark(self, color):
        for _ in range(8):
            self.particles.append(Particle(self.x, self.y, color))

    def _update_particles(self):
        for part in self.particles:
            part.update()
        self.particles = [pt for pt in self.particles if pt.life > 0]

    def _check_score(self):
        """Returns 1, 2, or 0 (no score)."""
        if self.x - BALL_R < 0:
            return 2          # player 2 scores
        if self.x + BALL_R > WIDTH:
            return 1          # player 1 scores
        return 0

    def draw(self, surf):
        # trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(180 * (i / len(self.trail)))
            r     = max(2, int(BALL_R * 0.6 * (i / len(self.trail))))
            s     = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*YELLOW, alpha), (r, r), r)
            surf.blit(s, (tx - r, ty - r))

        # particles
        for pt in self.particles:
            pt.draw(surf)

        # glow
        g = pygame.Surface((BALL_R * 5, BALL_R * 5), pygame.SRCALPHA)
        pygame.draw.circle(g, (*YELLOW, 60), (BALL_R * 2 + 2, BALL_R * 2 + 2), BALL_R * 2)
        surf.blit(g, (int(self.x) - BALL_R * 2 - 2, int(self.y) - BALL_R * 2 - 2))

        # ball
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), BALL_R)
        pygame.draw.circle(surf, WHITE,  (int(self.x), int(self.y)), BALL_R, 2)


# ─────────────────────────────────────────────
#  HELPER – draw glowing text
# ─────────────────────────────────────────────
def draw_text(surf, text, font, color, cx, cy, glow=True):
    if glow:
        g_surf = font.render(text, True, tuple(min(255, c // 2) for c in color))
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            r = g_surf.get_rect(center=(cx + dx, cy + dy))
            surf.blit(g_surf, r)
    t_surf = font.render(text, True, color)
    r      = t_surf.get_rect(center=(cx, cy))
    surf.blit(t_surf, r)
    return r


# ─────────────────────────────────────────────
#  BUTTON
# ─────────────────────────────────────────────
class Button:
    def __init__(self, text, cx, cy, font, color, hover_color):
        self.text        = text
        self.cx, self.cy = cx, cy
        self.font        = font
        self.color       = color
        self.hover_color = hover_color
        self.rect        = pygame.Rect(0, 0, 280, 55)
        self.rect.center = (cx, cy)

    def draw(self, surf):
        mx, my = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mx, my)
        col = self.hover_color if hovered else self.color
        # bg
        pygame.draw.rect(surf, (*col, 40), self.rect, border_radius=10)
        pygame.draw.rect(surf, col, self.rect, 2, border_radius=10)
        draw_text(surf, self.text, self.font, col, self.cx, self.cy, glow=True)
        return hovered

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


# ─────────────────────────────────────────────
#  SCENES
# ─────────────────────────────────────────────
def menu_scene(screen, clock, stars, font_big, font_med, font_small):
    btn_1p  = Button("1 IGRAC  (vs Bot)",   WIDTH // 2, 290, font_med, CYAN,    WHITE)
    btn_2p  = Button("2 IGRACA (lokalno)",  WIDTH // 2, 365, font_med, MAGENTA, WHITE)
    btn_quit= Button("IZLAZ",               WIDTH // 2, 440, font_med, GREY,    WHITE)

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if btn_1p.is_clicked(event):
                return "1p"
            if btn_2p.is_clicked(event):
                return "2p"
            if btn_quit.is_clicked(event):
                pygame.quit(); sys.exit()

        for s in stars:
            s.update()

        screen.fill(BG_COLOR)
        for s in stars:
            s.draw(screen)

        # center line  (decorative)
        for i in range(0, HEIGHT, 20):
            pygame.draw.line(screen, (30, 30, 60), (WIDTH // 2, i), (WIDTH // 2, i + 10), 2)

        draw_text(screen, "SPACE  TENNIS", font_big, CYAN, WIDTH // 2, 140, glow=True)
        draw_text(screen, "★  GALAKTIČKI  DVOBOJ  ★", font_small, MAGENTA,
                  WIDTH // 2, 205, glow=True)

        btn_1p.draw(screen)
        btn_2p.draw(screen)
        btn_quit.draw(screen)

        # controls hint
        draw_text(screen, "P1: W / S          P2: ↑ / ↓",
                  font_small, GREY, WIDTH // 2, 530, glow=False)

        pygame.display.flip()


def game_scene(screen, clock, stars, font_big, font_med, font_small, mode):
    p1   = Paddle(30, CYAN)
    p2   = Paddle(WIDTH - 30 - PADDLE_W, MAGENTA)
    ball = Ball()
    ball.reset(direction=random.choice([-1, 1]))

    paused   = False
    win_delay = 0          # frames to wait after someone wins

    while True:
        clock.tick(FPS)

        # ── events ──────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_p:
                    paused = not paused

        if not paused:
            keys = pygame.key.get_pressed()

            # player 1 movement
            p1.move(keys[pygame.K_w], keys[pygame.K_s])

            # player 2 or bot
            if mode == "2p":
                p2.move(keys[pygame.K_UP], keys[pygame.K_DOWN])
            else:
                p2.bot_move(ball.y)

            # ball update
            scored = ball.update(p1, p2)
            if scored == 1:
                p1.score += 1
                ball.reset(direction=-1)
            elif scored == 2:
                p2.score += 1
                ball.reset(direction=1)

        # ── draw ────────────────────────────────
        for s in stars:
            s.update()
        screen.fill(BG_COLOR)
        for s in stars:
            s.draw(screen)

        # center dashes
        for i in range(0, HEIGHT, 20):
            pygame.draw.line(screen, (30, 30, 60), (WIDTH // 2, i), (WIDTH // 2, i + 10), 2)

        p1.draw(screen)
        p2.draw(screen)
        ball.draw(screen)

        # scores
        draw_text(screen, str(p1.score), font_big, CYAN,    WIDTH // 4,     50)
        draw_text(screen, str(p2.score), font_big, MAGENTA, WIDTH * 3 // 4, 50)

        # player labels
        p1_label = "IGRAC 1" if mode == "2p" else "IGRAC"
        p2_label = "IGRAC 2" if mode == "2p" else "BOT"
        draw_text(screen, p1_label, font_small, CYAN,    WIDTH // 4,     100, glow=False)
        draw_text(screen, p2_label, font_small, MAGENTA, WIDTH * 3 // 4, 100, glow=False)

        # pause hint
        draw_text(screen, "P = pauza   |   ESC = meni", font_small, GREY,
                  WIDTH // 2, HEIGHT - 22, glow=False)

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "PAUZA", font_big, YELLOW, WIDTH // 2, HEIGHT // 2)

        # ── win check ───────────────────────────
        if p1.score >= WIN_SCORE or p2.score >= WIN_SCORE:
            winner = "IGRAC 1" if p1.score >= WIN_SCORE else ("BOT" if mode == "1p" else "IGRAC 2")
            winner_color = CYAN if p1.score >= WIN_SCORE else MAGENTA
            pygame.display.flip()
            result = win_scene(screen, clock, stars, font_big, font_med,
                               font_small, winner, winner_color, p1.score, p2.score)
            return result

        pygame.display.flip()


def win_scene(screen, clock, stars, font_big, font_med, font_small,
              winner, color, s1, s2):
    btn_again = Button("IGRAJ OPET",    WIDTH // 2, 360, font_med, YELLOW,  WHITE)
    btn_menu  = Button("GLAVNI MENI",   WIDTH // 2, 435, font_med, CYAN,    WHITE)
    btn_quit  = Button("IZLAZ",         WIDTH // 2, 510, font_med, GREY,    WHITE)

    particles = [Particle(random.randint(0, WIDTH),
                          random.randint(0, HEIGHT),
                          random.choice([CYAN, MAGENTA, YELLOW]))
                 for _ in range(60)]

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if btn_again.is_clicked(event):
                return "again"
            if btn_menu.is_clicked(event):
                return "menu"
            if btn_quit.is_clicked(event):
                pygame.quit(); sys.exit()

        for s in stars:
            s.update()
        screen.fill(BG_COLOR)
        for s in stars:
            s.draw(screen)

        for pt in particles:
            pt.update()
            pt.draw(screen)
        particles[:] = [pt for pt in particles if pt.life > 0]
        while len(particles) < 60:
            particles.append(Particle(random.randint(0, WIDTH),
                                      random.randint(0, HEIGHT),
                                      random.choice([CYAN, MAGENTA, YELLOW])))

        draw_text(screen, "KRAJ MEČA!", font_big, YELLOW, WIDTH // 2, 170)
        draw_text(screen, f"{winner}  POBJEĐUJE", font_big, color, WIDTH // 2, 255)
        draw_text(screen, f"{s1}  :  {s2}", font_med, WHITE, WIDTH // 2, 310)

        btn_again.draw(screen)
        btn_menu.draw(screen)
        btn_quit.draw(screen)

        pygame.display.flip()


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Space Tennis")
    clock  = pygame.time.Clock()

    # fonts – try system font then fallback
    try:
        font_big   = pygame.font.SysFont("orbitron",   64, bold=True)
        font_med   = pygame.font.SysFont("orbitron",   32)
        font_small = pygame.font.SysFont("orbitron",   20)
    except Exception:
        font_big   = pygame.font.SysFont("monospace",  64, bold=True)
        font_med   = pygame.font.SysFont("monospace",  32)
        font_small = pygame.font.SysFont("monospace",  20)

    stars = [Star() for _ in range(180)]

    mode = None   # "1p" or "2p"

    while True:
        # ── menu ──
        action = menu_scene(screen, clock, stars, font_big, font_med, font_small)
        mode   = action    # "1p" or "2p"

        while True:
            result = game_scene(screen, clock, stars, font_big, font_med, font_small, mode)
            if result == "again":
                continue   # replay same mode
            break          # "menu" → back to main menu


if __name__ == "__main__":
    main()
