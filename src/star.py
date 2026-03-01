"""
star.py
=======
Klasa ``Star`` – element dekorativnog zvjezdanog polja.

Zvjezdano polje je kompozicija 180 objekata klase ``Star`` koji se
kreću s lijeva na desno simulirajući parallax efekat kretanja kroz
svemir.  Kada zvijezda izađe s lijevog ruba ekrana, reset-uje se
s nasumičnim parametrima ponovo na desnom rubu.

Svaka zvijezda ima:
  - Nasumičnu poziciju (x, y)
  - Nasumičnu brzinu (``spd``): sporije zvijezde su u pozadini
  - Nasumičan polumjer (1–3 px) koji sugerira dubinu
  - Nasumičnu alfa-prozirnost (80–255)
"""

import random
import pygame

from src.constants import WIDTH, HEIGHT, WHITE


class Star:
    """Jedna zvijezda u parallax pozadinskom polju."""

    def __init__(self) -> None:
        """Inicijalizacija s nasumičnom pozicijom duž cijele širine ekrana."""
        self.reset(random.randint(0, WIDTH))

    # ── logika ──────────────────────────────────────────────────────

    def reset(self, x: int = 0) -> None:
        """
        Postavi ili resetuj zvijezdu na poziciju ``x`` s novim
        nasumičnim atributima.

        Parametri
        ----------
        x : int
            Horizontalna startna pozicija (0 = lijevi rub, WIDTH = desni rub).
        """
        self.x     = x
        self.y     = random.randint(0, HEIGHT)
        self.spd   = random.uniform(0.3, 1.5)
        self.r     = random.randint(1, 3)
        self.alpha = random.randint(80, 255)

    def update(self) -> None:
        """Pomjeri zvijezdu ulijevo i resetuj je ako izađe s ekrana."""
        self.x -= self.spd
        if self.x < 0:
            self.reset()
            self.x = WIDTH

    # ── crtanje ─────────────────────────────────────────────────────

    def draw(self, surf: pygame.Surface) -> None:
        """Nacrtaj zvijezdu kao krug s alfa-transparentnošću."""
        s = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*WHITE, self.alpha), (self.r, self.r), self.r)
        surf.blit(s, (int(self.x - self.r), int(self.y - self.r)))
