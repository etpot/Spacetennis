"""
main.py
=======
Ulazna tačka aplikacije Space Tennis.

Inicijalizuje pygame, kreira prozor i fontove, generiše zvjezdano
polje te pokreće glavnu petlju izmjene scena:

  1. ``menu_scene``  – igrač odabire način igre.
  2. ``game_scene``  – odvija se meč.
  3. ``win_scene``   – prikazuje pobjednika (poziva se iznutra iz game_scene).
  4. Povratak na korak 1 ili ponavljanje koraka 2 bez ponovnog prolaza kroz meni.

Pokretanje
----------
::

    python main.py
    # ili unutar virtualnog okruženja:
    .venv/bin/python main.py
"""

import sys
import pygame

from src.constants import WIDTH, HEIGHT, FPS
from src.star      import Star
from src.scenes    import menu_scene, game_scene


def main() -> None:
    """
    Inicijalizuj pygame i pokreni petlju izmjene scena.

    Fontovi
    -------
    Aplikacija pokušava učitati font **Orbitron** (sci-fi monospaced font).
    Ako font nije instaliran na sistemu, koristi se fallback font
    ``monospace`` koji je uvijek dostupan.

    Zvjezde
    -------
    Lista od 180 ``Star`` objekata kreira se jednom i dijeli između
    svih scena kako se zvjezdano polje ne bi resetovalo pri promjeni scene.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Space Tennis")
    clock  = pygame.time.Clock()

    # ── fontovi ─────────────────────────────────────────────────────
    try:
        font_big   = pygame.font.SysFont("orbitron", 64, bold=True)
        font_med   = pygame.font.SysFont("orbitron", 32)
        font_small = pygame.font.SysFont("orbitron", 20)
    except Exception:
        font_big   = pygame.font.SysFont("monospace", 64, bold=True)
        font_med   = pygame.font.SysFont("monospace", 32)
        font_small = pygame.font.SysFont("monospace", 20)

    # ── zvjezdano polje (dijeljeno između scena) ─────────────────────
    stars = [Star() for _ in range(180)]

    # ── glavna petlja scena ──────────────────────────────────────────
    while True:
        mode = menu_scene(screen, clock, stars, font_big, font_med, font_small)

        while True:
            result = game_scene(screen, clock, stars, font_big, font_med, font_small, mode)
            if result == "again":
                continue   # ponovi isti način igre
            break          # "menu" → vrati se na naslovni ekran


if __name__ == "__main__":
    main()
