"""
scenes.py
=========
Scene aplikacije Space Tennis.

Svaka scena je beskonačna petlja koja obrađuje pygame evente,
ažurira stanje i crta kadar, a zatim vraća string koji govori
glavnoj petlji koja scena slijedi.

Scene
-----
``menu_scene``
    Naslovni ekran s gumbovima za odabir načina igre i izlaz.
    Vraća: ``"1p"`` (singleplayer) ili ``"2p"`` (dva igrača).

``game_scene``
    Glavna igračka petlja – upravljanje igrača/bota, fizika lopte,
    prikaz rezultata i provjera pobjednika.
    Vraća: ``"again"`` (ponoviti istu igru) ili ``"menu"``.

``win_scene``
    Ekran pobjednika s česticama-konfetima i gumbovima za nastavak.
    Vraća: ``"again"`` ili ``"menu"``.
"""

import random
import sys
import pygame

from src.constants import (
    WIDTH, HEIGHT, FPS, WIN_SCORE,
    CYAN, MAGENTA, YELLOW, GREY, WHITE, BG_COLOR,
    PADDLE_W,
)
from src.star     import Star
from src.particle import Particle
from src.paddle   import Paddle
from src.ball     import Ball
from src.button   import Button, draw_text


# ── MENU SCENA ───────────────────────────────────────────────────────────────

def menu_scene(
    screen:     pygame.Surface,
    clock:      pygame.time.Clock,
    stars:      list,
    font_big:   pygame.font.Font,
    font_med:   pygame.font.Font,
    font_small: pygame.font.Font,
) -> str:
    """
    Prikaži naslovni ekran i čekaj odabir načina igre.

    Kontrole
    ---------
    * Klik na „1 IGRAC  (vs Bot)"    → vraća ``"1p"``.
    * Klik na „2 IGRACA (lokalno)"   → vraća ``"2p"``.
    * Klik na „IZLAZ"                → zatvori aplikaciju.

    Parametri
    ----------
    screen, clock       : pygame objekti prozora i sata.
    stars               : lista Star objekata dijeljenih između scena.
    font_big/med/small  : renderovani fontovi triju veličina.

    Vraća
    ------
    str – ``"1p"`` ili ``"2p"``.
    """
    btn_1p   = Button("1 IGRAC  (vs Bot)",  WIDTH // 2, 290, font_med, CYAN,    WHITE)
    btn_2p   = Button("2 IGRACA (lokalno)", WIDTH // 2, 365, font_med, MAGENTA, WHITE)
    btn_quit = Button("IZLAZ",              WIDTH // 2, 440, font_med, GREY,    WHITE)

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

        # dekorativna centralna linija
        for i in range(0, HEIGHT, 20):
            pygame.draw.line(screen, (30, 30, 60), (WIDTH // 2, i), (WIDTH // 2, i + 10), 2)

        draw_text(screen, "SPACE  TENNIS",          font_big,   CYAN,    WIDTH // 2, 140)
        draw_text(screen, "★  GALAKTIČKI  DVOBOJ  ★", font_small, MAGENTA, WIDTH // 2, 205)

        btn_1p.draw(screen)
        btn_2p.draw(screen)
        btn_quit.draw(screen)

        draw_text(screen, "P1: W / S          P2: ↑ / ↓",
                  font_small, GREY, WIDTH // 2, 530, glow=False)

        pygame.display.flip()


# ── GAME SCENA ───────────────────────────────────────────────────────────────

def game_scene(
    screen:     pygame.Surface,
    clock:      pygame.time.Clock,
    stars:      list,
    font_big:   pygame.font.Font,
    font_med:   pygame.font.Font,
    font_small: pygame.font.Font,
    mode:       str,
) -> str:
    """
    Glavna igračka petlja.

    Kontrole
    ---------
    * Igrac 1:  W (gore) / S (dolje)
    * Igrac 2:  ↑ (gore) / ↓ (dolje)  – samo u načinu ``"2p"``
    * P        – pauza / nastavak
    * ESC      – povratak na meni

    Parametri
    ----------
    mode : str – ``"1p"`` (singleplayer vs bot) ili ``"2p"`` (dva igrača).

    Vraća
    ------
    str – ``"again"`` ili ``"menu"``.
    """
    p1   = Paddle(30, CYAN)
    p2   = Paddle(WIDTH - 30 - PADDLE_W, MAGENTA)
    ball = Ball()
    ball.reset(direction=random.choice([-1, 1]))
    paused = False

    while True:
        clock.tick(FPS)

        # ── eventi ──────────────────────────────────────────────────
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
            p1.move(keys[pygame.K_w], keys[pygame.K_s])

            if mode == "2p":
                p2.move(keys[pygame.K_UP], keys[pygame.K_DOWN])
            else:
                p2.bot_move(ball.y)

            scored = ball.update(p1, p2)
            if scored == 1:
                p1.score += 1
                ball.reset(direction=-1)
            elif scored == 2:
                p2.score += 1
                ball.reset(direction=1)

        # ── crtanje ─────────────────────────────────────────────────
        for s in stars:
            s.update()
        screen.fill(BG_COLOR)
        for s in stars:
            s.draw(screen)

        for i in range(0, HEIGHT, 20):
            pygame.draw.line(screen, (30, 30, 60), (WIDTH // 2, i), (WIDTH // 2, i + 10), 2)

        p1.draw(screen)
        p2.draw(screen)
        ball.draw(screen)

        draw_text(screen, str(p1.score), font_big, CYAN,    WIDTH // 4,     50)
        draw_text(screen, str(p2.score), font_big, MAGENTA, WIDTH * 3 // 4, 50)

        p1_label = "IGRAC 1" if mode == "2p" else "IGRAC"
        p2_label = "IGRAC 2" if mode == "2p" else "BOT"
        draw_text(screen, p1_label, font_small, CYAN,    WIDTH // 4,     100, glow=False)
        draw_text(screen, p2_label, font_small, MAGENTA, WIDTH * 3 // 4, 100, glow=False)

        draw_text(screen, "P = pauza   |   ESC = meni",
                  font_small, GREY, WIDTH // 2, HEIGHT - 22, glow=False)

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "PAUZA", font_big, YELLOW, WIDTH // 2, HEIGHT // 2)

        # ── provjera pobjednika ──────────────────────────────────────
        if p1.score >= WIN_SCORE or p2.score >= WIN_SCORE:
            winner       = "IGRAC 1" if p1.score >= WIN_SCORE else ("BOT" if mode == "1p" else "IGRAC 2")
            winner_color = CYAN if p1.score >= WIN_SCORE else MAGENTA
            pygame.display.flip()
            return win_scene(screen, clock, stars, font_big, font_med,
                             font_small, winner, winner_color, p1.score, p2.score)

        pygame.display.flip()


# ── WIN SCENA ────────────────────────────────────────────────────────────────

def win_scene(
    screen:       pygame.Surface,
    clock:        pygame.time.Clock,
    stars:        list,
    font_big:     pygame.font.Font,
    font_med:     pygame.font.Font,
    font_small:   pygame.font.Font,
    winner:       str,
    color:        tuple,
    s1:           int,
    s2:           int,
) -> str:
    """
    Ekran koji prikazuje pobjednika i konačni rezultat meča.

    Animirani konfeti-čestice u pozadini doprinose vizualnom dojmu
    završetka meča.  Scena ostaje aktivna dok igrač ne odabere opciju.

    Parametri
    ----------
    winner : str   – ime pobjednika (npr. ``"IGRAC 1"`` ili ``"BOT"``).
    color  : tuple – RGB boja pobjednika.
    s1, s2 : int   – konačni rezultati igrača 1 i 2.

    Vraća
    ------
    str – ``"again"`` ili ``"menu"``.
    """
    btn_again = Button("IGRAJ OPET",  WIDTH // 2, 360, font_med, YELLOW, WHITE)
    btn_menu  = Button("GLAVNI MENI", WIDTH // 2, 435, font_med, CYAN,   WHITE)
    btn_quit  = Button("IZLAZ",       WIDTH // 2, 510, font_med, GREY,   WHITE)

    confetti = [
        Particle(
            random.randint(0, WIDTH),
            random.randint(0, HEIGHT),
            random.choice([CYAN, MAGENTA, YELLOW]),
        )
        for _ in range(60)
    ]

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

        for pt in confetti:
            pt.update()
            pt.draw(screen)
        confetti[:] = [pt for pt in confetti if pt.life > 0]
        while len(confetti) < 60:
            confetti.append(Particle(
                random.randint(0, WIDTH),
                random.randint(0, HEIGHT),
                random.choice([CYAN, MAGENTA, YELLOW]),
            ))

        draw_text(screen, "KRAJ MEČA!",         font_big, YELLOW, WIDTH // 2, 170)
        draw_text(screen, f"{winner}  POBJEĐUJE", font_big, color,  WIDTH // 2, 255)
        draw_text(screen, f"{s1}  :  {s2}",      font_med, WHITE,  WIDTH // 2, 310)

        btn_again.draw(screen)
        btn_menu.draw(screen)
        btn_quit.draw(screen)

        pygame.display.flip()
