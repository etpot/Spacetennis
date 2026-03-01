"""
paddle.py
=========
Klasa ``Paddle`` – paleta igrača ili bota.

Svaka paleta je pravougaoni element koji se kreće isključivo
vertikalno duž svog ruba ekrana.  Klasa implementira:

  * **Ručno upravljanje** (``move``) – odgovor na pritisak tipki
    igrača proslijeđen iz scene.
  * **Bot upravljanje** (``bot_move``) – jednostavni reaktivni
    algoritam koji prati y-koordinatu loptice.
  * **Vizualni efekti** – glow-aura oko palete i unutrašnji
    highlight za neonski izgled.

Rezultat (``score``) se čuva unutar same palete radi jednostavnog
pristupa iz scene.
"""

import pygame

from src.constants import (
    HEIGHT, PADDLE_W, PADDLE_H, PADDLE_SPEED, BOT_SPEED
)


class Paddle:
    """Paleta igrice – koristi se i za ljudskog igrača i za bota."""

    def __init__(self, x: int, color: tuple) -> None:
        """
        Parametri
        ----------
        x     : int
            Horizontalna pozicija lijevog ruba palete (fiksna tokom igre).
        color : tuple
            RGB boja palete, npr. ``(0, 220, 255)`` za igrača 1.
        """
        self.x     = x
        self.y: float = HEIGHT // 2 - PADDLE_H // 2
        self.w     = PADDLE_W
        self.h     = PADDLE_H
        self.color = color
        self.score = 0       # broj poena ovog igrača/bota
        self.vy    = 0       # trenutna vertikalna brzina

    # ── geometrija ──────────────────────────────────────────────────

    def rect(self) -> pygame.Rect:
        """Vrati ``pygame.Rect`` koji odgovara trenutnoj poziciji palete."""
        return pygame.Rect(self.x, int(self.y), self.w, self.h)

    # ── kretanje ────────────────────────────────────────────────────

    def move(self, up: bool, down: bool) -> None:
        """
        Pomjeri paletu na osnovu stanja tipki igrača.

        Parametri
        ----------
        up   : bool  – tipka za kretanje gore je pritisnuta.
        down : bool  – tipka za kretanje dolje je pritisnuta.
        """
        if up:
            self.vy = -PADDLE_SPEED
        elif down:
            self.vy = PADDLE_SPEED
        else:
            self.vy = 0
        self.y = max(0, min(HEIGHT - self.h, self.y + self.vy))

    def bot_move(self, ball_y: float) -> None:
        """
        Reaktivni bot algoritam – prati vertikalnu poziciju loptice.

        Bot je ograničen na brzinu ``BOT_SPEED`` (< ``BALL_SPEED_MAX``)
        kako bi igrač uvijek imao šansu za pobjedu.

        Parametri
        ----------
        ball_y : float  – trenutna y-koordinata loptice.
        """
        center = self.y + self.h / 2
        if center < ball_y - 5:
            self.vy = BOT_SPEED
        elif center > ball_y + 5:
            self.vy = -BOT_SPEED
        else:
            self.vy = 0
        self.y = max(0, min(HEIGHT - self.h, self.y + self.vy))

    # ── crtanje ─────────────────────────────────────────────────────

    def draw(self, surf: pygame.Surface) -> None:
        """
        Nacrtaj paletu s neonskim glow efektom i unutrašnjim highlightom.

        Slojevi crtanja (od dna prema vrhu):
          1. Sjaj (glow) – polutransparentni veći pravougaonik
          2. Tijelo palete – puni pravougaonik u boji igrača
          3. Unutrašnji highlight – posvijetljeni uži pravougaonik
        """
        # 1 – glow
        glow = pygame.Surface((self.w + 20, self.h + 20), pygame.SRCALPHA)
        pygame.draw.rect(
            glow, (*self.color, 50),
            (0, 0, self.w + 20, self.h + 20), border_radius=8
        )
        surf.blit(glow, (self.x - 10, int(self.y) - 10))

        # 2 – tijelo
        pygame.draw.rect(surf, self.color, self.rect(), border_radius=6)

        # 3 – highlight
        inner = pygame.Rect(self.x + 3, int(self.y) + 3, self.w - 6, self.h - 6)
        pygame.draw.rect(
            surf,
            tuple(min(255, c + 60) for c in self.color),
            inner, border_radius=4
        )
