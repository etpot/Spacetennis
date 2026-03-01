"""
button.py
=========
Pomoćna funkcija ``draw_text`` i klasa ``Button``.

``draw_text``
-------------
Crta tekst centriran na zadanu tačku s opcionalnim glow efektom.
Glow se postiže crtanjem tamnijeg primjerka teksta u 4 kardinalnog
smjera (lijevo, desno, gore, dolje) -2 px od originala prije nego
što se crta originalni tekst.

``Button``
----------
Interaktivni gumb s:
  * Hover efektom – boja se mijenja kad miš prijeđe preko gumba.
  * Polutransparentnom pozadinom i obrisom u boji gumba.
  * Metodom ``is_clicked`` za detekciju klika mišem.
"""

import pygame

from src.constants import WHITE


# ── pomoćna funkcija ─────────────────────────────────────────────────────────

def draw_text(
    surf:  pygame.Surface,
    text:  str,
    font:  pygame.font.Font,
    color: tuple,
    cx:    int,
    cy:    int,
    glow:  bool = True,
) -> pygame.Rect:
    """
    Nacrtaj tekst centriran na točku ``(cx, cy)`` s opcionalnim glow efektom.

    Parametri
    ----------
    surf  : pygame.Surface – površina na koju se crta.
    text  : str            – sadržaj teksta.
    font  : pygame.font.Font – font za renderovanje.
    color : tuple (R,G,B)  – boja teksta.
    cx, cy: int            – centar teksta u pikselima.
    glow  : bool           – ako je ``True``, crta sjaj oko teksta.

    Vraća
    ------
    pygame.Rect – pravougaonik koji zauzima nacrtani tekst.
    """
    if glow:
        g_surf = font.render(text, True, tuple(min(255, c // 2) for c in color))
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            r = g_surf.get_rect(center=(cx + dx, cy + dy))
            surf.blit(g_surf, r)
    t_surf = font.render(text, True, color)
    r      = t_surf.get_rect(center=(cx, cy))
    surf.blit(t_surf, r)
    return r


# ── klasa Button ─────────────────────────────────────────────────────────────

class Button:
    """
    Pravougaoni interaktivni gumb s hover bojom i glow tekstom.

    Atributi
    ---------
    text        : str              – natpis gumba.
    cx, cy      : int              – centar gumba.
    font        : pygame.font.Font – font natpisa.
    color       : tuple (R,G,B)    – normalna boja gumba.
    hover_color : tuple (R,G,B)    – boja kada miš lebdi iznad gumba.
    rect        : pygame.Rect      – klikabilno područje (280 × 55 px).
    """

    def __init__(
        self,
        text:        str,
        cx:          int,
        cy:          int,
        font:        pygame.font.Font,
        color:       tuple,
        hover_color: tuple,
    ) -> None:
        self.text        = text
        self.cx, self.cy = cx, cy
        self.font        = font
        self.color       = color
        self.hover_color = hover_color
        self.rect        = pygame.Rect(0, 0, 280, 55)
        self.rect.center = (cx, cy)

    # ── crtanje ──────────────────────────────────────────────────────

    def draw(self, surf: pygame.Surface) -> bool:
        """
        Nacrtaj gumb i vrati ``True`` ako miš lebdi iznad njega.

        Slojevi crtanja:
          1. Polutransparentna pozadinska površina (alfa = 40).
          2. Obrub u aktivnoj boji (2 px).
          3. Glow tekst centriran na gumb.
        """
        mx, my  = pygame.mouse.get_pos()
        hovered = self.rect.collidepoint(mx, my)
        col     = self.hover_color if hovered else self.color

        bg = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        bg.fill((*col, 40))
        surf.blit(bg, self.rect.topleft)
        pygame.draw.rect(surf, col, self.rect, 2, border_radius=10)
        draw_text(surf, self.text, self.font, col, self.cx, self.cy, glow=True)
        return hovered

    # ── eventi ───────────────────────────────────────────────────────

    def is_clicked(self, event: pygame.event.Event) -> bool:
        """
        Vrati ``True`` ako je zadani event klik lijevim dugmetom miša
        unutar oblasti gumba.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False
