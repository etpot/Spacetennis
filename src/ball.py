"""
ball.py
=======
Klasa ``Ball`` – fizika i vizualizacija loptice.

Loptica je centralni dinamički element igrice.  Klasa pokriva:

  * **Fiziku kretanja** – linearna trajektorija s odbojem od gornjeg
    i donjeg zida (refleksija normalnog vektora).
  * **Odboj od palete** – ugao odboja zavisi od mjesta udara u paletu:
    udarci bliže ivicama palete daju oštriji ugao (do ±60°), a každim
    odbojem brzina se povećava za 5 % (do ``BALL_SPEED_MAX``).
  * **Trag (trail)** – lista zadnjih 18 pozicija crta se s
    postepeno opadajućom veličinom i alfa-vrijednošću.
  * **Čestice (sparks)** – pri svakom sudaru kreira 8 čestica.
  * **Detekcija poena** – loptica koja pređe lijevi ili desni rub
    vraća 2 odnosno 1 (igrač koji je bodovao).
"""

import math
import random
import pygame

from src.constants import (
    WIDTH, HEIGHT, BALL_R, BALL_SPEED_INIT, BALL_SPEED_MAX,
    CYAN, YELLOW, WHITE,
)
from src.particle import Particle
from src.paddle import Paddle


class Ball:
    """Loptica s fizikom odboja, tragom i česticama."""

    def __init__(self) -> None:
        self.trail:     list  = []   # lista (x, y) – trag kretanja
        self.particles: list  = []   # aktivne čestice
        self.reset()

    # ── inicijalizacija runde ────────────────────────────────────────

    def reset(self, direction: int = 1) -> None:
        """
        Postavi lopticu na sredinu ekrana i dodijeli joj nasumičan ugao.

        Parametri
        ----------
        direction : int
            ``+1`` → kreće prema desno (prema igraču 2 / botu).
            ``-1`` → kreće prema lijevo (prema igraču 1).
        """
        self.x  = WIDTH  // 2
        self.y  = HEIGHT // 2
        angle   = random.uniform(-math.pi / 4, math.pi / 4)
        spd     = BALL_SPEED_INIT
        self.vx = math.cos(angle) * spd * direction
        self.vy = math.sin(angle) * spd
        self.trail.clear()

    # ── fizika ──────────────────────────────────────────────────────

    def speed(self) -> float:
        """Vrati trenutnu skalarnu brzinu loptice (pikseli/kadar)."""
        return math.sqrt(self.vx ** 2 + self.vy ** 2)

    def update(self, p1: Paddle, p2: Paddle) -> int:
        """
        Ažuriraj poziciju loptice za jedan kadar.

        Redosljed koraka:
          1. Dodaj trenutnu poziciju u trag.
          2. Pomjeri lopticu.
          3. Provjeri sudare sa zidovima.
          4. Provjeri sudare s palatetama.
          5. Ažuriraj čestice.
          6. Provjeri je li postignut poen.

        Parametri
        ----------
        p1, p2 : Paddle  – lijevа i desna paleta.

        Vraća
        ------
        int  – ``1`` ako je p1 bodovao (lopta prošla desno),
               ``2`` ako je p2 bodovao (lopta prošla lijevo),
               ``0`` ako nema poena.
        """
        # trag
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 18:
            self.trail.pop(0)

        self.x += self.vx
        self.y += self.vy

        # gornji i donji zid
        if self.y - BALL_R <= 0:
            self.y  = BALL_R
            self.vy = abs(self.vy)
            self._spark(CYAN)
        elif self.y + BALL_R >= HEIGHT:
            self.y  = HEIGHT - BALL_R
            self.vy = -abs(self.vy)
            self._spark(CYAN)

        # palete
        for paddle in (p1, p2):
            if self._collides(paddle):
                self._bounce_off(paddle)

        self._update_particles()
        return self._check_score()

    def _collides(self, p: Paddle) -> bool:
        """Vrati ``True`` ako se loptica preklapa s palетom ``p``."""
        pr = p.rect()
        return (
            pr.left <= self.x + BALL_R and self.x - BALL_R <= pr.right and
            pr.top  <= self.y + BALL_R and self.y - BALL_R <= pr.bottom
        )

    def _bounce_off(self, p: Paddle) -> None:
        """
        Izračunaj novi vektor brzine nakon odboja od palete ``p``.

        Ugao odboja je proporcionalan relativnoj poziciji udara
        na paleti, u rasponu od -60° (vrh) do +60° (dno).
        Brzina se povećava za 5 % pri svakom odboju (do maksimuma).
        """
        center_y = p.y + p.h / 2
        rel_hit  = (self.y - center_y) / (p.h / 2)        # [-1, +1]
        angle    = rel_hit * (math.pi / 3)                 # ±60°
        spd      = min(self.speed() * 1.05, BALL_SPEED_MAX)

        direction = 1 if self.x < WIDTH // 2 else -1
        self.vx   = math.cos(angle) * spd * direction
        self.vy   = math.sin(angle) * spd

        # izbaci lopticu iz palete da ne ostane zalijepljena
        if direction == 1:
            self.x = p.x + p.w + BALL_R + 1
        else:
            self.x = p.x - BALL_R - 1
        self._spark(p.color)

    def _spark(self, color: tuple) -> None:
        """Generiraj 8 čestica u boji ``color`` na trenutnoj poziciji loptice."""
        for _ in range(8):
            self.particles.append(Particle(self.x, self.y, color))

    def _update_particles(self) -> None:
        """Ažuriraj sve čestice i ukloni mrtve."""
        for part in self.particles:
            part.update()
        self.particles = [pt for pt in self.particles if pt.life > 0]

    def _check_score(self) -> int:
        """
        Provjeri je li loptica izišla s ekrana i vrati ko boduje.

        Vraća
        ------
        ``1`` – lopta prošla desni rub  → p1 (lijevi igrač) boduje.
        ``2`` – lopta prošla lijevi rub → p2 (desni igrač) boduje.
        ``0`` – loptica je i dalje u igri.
        """
        if self.x - BALL_R < 0:
            return 2
        if self.x + BALL_R > WIDTH:
            return 1
        return 0

    # ── crtanje ─────────────────────────────────────────────────────

    def draw(self, surf: pygame.Surface) -> None:
        """
        Nacrtaj trag, čestice, glow i tijelo loptice.

        Slojevi crtanja:
          1. Trag – opadajuće krugove duž zadnjih 18 pozicija.
          2. Čestice – iskre iz aktivne liste.
          3. Glow aura – polutransparentni veći krug.
          4. Tijelo loptice – žuti puni krug s bijelom ivicom.
        """
        # 1 – trag
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(180 * (i / len(self.trail)))
            r     = max(2, int(BALL_R * 0.6 * (i / len(self.trail))))
            s     = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*YELLOW, alpha), (r, r), r)
            surf.blit(s, (tx - r, ty - r))

        # 2 – čestice
        for pt in self.particles:
            pt.draw(surf)

        # 3 – glow
        g = pygame.Surface((BALL_R * 5, BALL_R * 5), pygame.SRCALPHA)
        pygame.draw.circle(
            g, (*YELLOW, 60),
            (BALL_R * 2 + 2, BALL_R * 2 + 2), BALL_R * 2
        )
        surf.blit(g, (int(self.x) - BALL_R * 2 - 2, int(self.y) - BALL_R * 2 - 2))

        # 4 – tijelo
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), BALL_R)
        pygame.draw.circle(surf, WHITE,  (int(self.x), int(self.y)), BALL_R, 2)
