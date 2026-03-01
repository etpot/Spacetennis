"""
constants.py
============
Centralizovane konstante igrice Space Tennis.

Sve dimenzije, brzine, boje i granične vrijednosti definirane su
na jednom mjestu kako bi izmjena jednog parametra imala neposredan
efekt na cijelu aplikaciju bez potrebe za traženjem po više datoteka.
"""

# ── Dimenzije prozora ──────────────────────────────────────────────
WIDTH:  int = 1000   # širina ekrana u pikselima
HEIGHT: int = 650    # visina ekrana u pikselima

# ── Okvir brzine ──────────────────────────────────────────────────
FPS: int = 60        # ciljni broj kadrova u sekundi

# ── Pravila igre ───────────────────────────────────────────────────
WIN_SCORE: int = 7   # broj poena potreban za pobjedu

# ── Palete (palette/paddle) ────────────────────────────────────────
PADDLE_W: int   = 14    # širina palete u pikselima
PADDLE_H: int   = 90    # visina palete u pikselima
PADDLE_SPEED: int = 6   # brzina kretanja palete (pikseli/kadar)

# ── Loptica ────────────────────────────────────────────────────────
BALL_R: int           = 10   # polumjer loptice u pikselima
BALL_SPEED_INIT: int  = 6    # početna brzina loptice
BALL_SPEED_MAX:  int  = 16   # maksimalna dozvoljena brzina loptice

# ── Bot ────────────────────────────────────────────────────────────
BOT_SPEED: int = 5   # brzina bota – namjerno ispod BALL_SPEED_MAX

# ── Boje (RGB) ────────────────────────────────────────────────────
BLACK:    tuple = (0,   0,   0)
WHITE:    tuple = (255, 255, 255)
CYAN:     tuple = (0,   220, 255)   # boja igrača 1
MAGENTA:  tuple = (220, 0,   255)   # boja igrača 2 / bota
YELLOW:   tuple = (255, 220, 0)     # boja loptice
DARK_CYAN:tuple = (0,   80,  120)
DARK_MAG: tuple = (80,  0,   120)
GREY:     tuple = (100, 100, 100)
BG_COLOR: tuple = (5,   5,   20)    # tamno-plava pozadina (svemir)
