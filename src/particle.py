"""
particle.py
===========
Klasa ``Particle`` – vizualni efekt čestica.

Čestice se koriste na dva načina:
  * **Iskre pri sudaru** – generiraju se kada loptica udari paletu
    ili zid te letiju u nasumičnim smjerovima s postupnim nestajanjem.
  * **Proslava pobjednika** – nasumično rasute po zaslonu u sceni
    za kraj meča.

Svaka čestica ima vlastiti životni vijek (``life``), polumjer,
boju i vektor brzine, a crta se s alfa-transparentnošću koja
linearno opada prema nuli na kraju životnog vijeka.
"""

import random
import pygame

from src.constants import WHITE


class Particle:
    """Jednokratna vizualna čestica s alfa-nestajanjem."""

    def __init__(self, x: float, y: float, color: tuple) -> None:
        """
        Parametri
        ----------
        x, y  : float
            Početna pozicija čestice u pikselima.
        color : tuple
            RGB boja čestice, npr. ``(0, 220, 255)``.
        """
        self.x     = x
        self.y     = y
        self.vx    = random.uniform(-3, 3)   # horizontalna brzina
        self.vy    = random.uniform(-3, 3)   # vertikalna brzina
        self.life      = random.randint(15, 30)
        self.max_life  = self.life
        self.r     = random.randint(2, 5)    # polumjer u pikselima
        self.color = color

    # ── logika ──────────────────────────────────────────────────────

    def update(self) -> None:
        """Pomjeri česticu i smanji joj preostali životni vijek za 1."""
        self.x    += self.vx
        self.y    += self.vy
        self.life -= 1

    # ── crtanje ─────────────────────────────────────────────────────

    def draw(self, surf: pygame.Surface) -> None:
        """Nacrtaj česticu na *surf* s alfa-transparentnošću."""
        alpha = int(255 * (self.life / self.max_life))
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.r, self.r), self.r)
        surf.blit(s, (int(self.x - self.r), int(self.y - self.r)))
