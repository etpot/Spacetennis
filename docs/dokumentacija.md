# Space Tennis – Tehnička dokumentacija

**Predmet:** Razvoj softvera / Programiranje igrica  
**Autor:** Đorđe  
**Datum:** 1. mart 2026.  
**Programski jezik:** Python 3.12  
**Biblioteka:** Pygame 2.6.1 (SDL 2.28.4)  

---

## Sadržaj

1. [Uvod](#1-uvod)
2. [Specifikacija zahtjeva](#2-specifikacija-zahtjeva)
3. [Tehnologije i alati](#3-tehnologije-i-alati)
4. [Arhitektura sistema](#4-arhitektura-sistema)
5. [Opis modula](#5-opis-modula)
6. [Fizika igrice](#6-fizika-igrice)
7. [Algoritam bota](#7-algoritam-bota)
8. [Vizualni efekti](#8-vizualni-efekti)
9. [Kontrole i unos korisnika](#9-kontrole-i-unos-korisnika)
10. [Upravljanje scenama](#10-upravljanje-scenama)
11. [Pokretanje aplikacije](#11-pokretanje-aplikacije)
12. [Struktura direktorija](#12-struktura-direktorija)
13. [Zaključak](#13-zaključak)

---

## 1. Uvod

**Space Tennis** je dvodimenzionalna arkadna igrica bazirana na klasičnoj igrici
*Pong* (Atari, 1972.), smještena u kosmički vizualni ambijent.  Implementirana je
u programskom jeziku Python uz korištenje biblioteke **Pygame**, koja pruža
alate za crtanje, obradu ulaza i upravljanje vremenskim okvirom.

Cilj igrice je pobijediti protivnika osvajanjem **7 poena**.  Poen se postiže
kada loptica prođe pored protivnikove palete i dotakne odgovarajući rub ekrana.

Igrica nudi dva načina igranja:

| Način       | Opis                                        |
|-------------|---------------------------------------------|
| Singleplayer | Igrač se mjeri s jednostavnim reaktivnim botom |
| Multiplayer  | Dva igrača igraju na istoj tipkovnici (lokalno) |

---

## 2. Specifikacija zahtjeva

### 2.1 Funkcionalni zahtjevi

| ID   | Zahtjev |
|------|---------|
| F-01 | Igrica mora imati naslovni ekran s opcijama načina igre i izlaza. |
| F-02 | U singleplayer načinu igra se odvija između jednog igrača i automatskog bota. |
| F-03 | U multiplayer načinu dva igrača koriste iste tipkovnice s različitim tipkama. |
| F-04 | Loptica se ubrzava pri svakom odboju od palete (do maksimalne brzine). |
| F-05 | Igrica završava kada jedan od igrača postigne 7 poena. |
| F-06 | Ekran pobjednika prikazuje konačni rezultat i nudi nastavak ili povratak. |
| F-07 | Igrač može pauzirati igru tipkom P i vratiti se na meni tipkom ESC. |

### 2.2 Nefunkcionalni zahtjevi

| ID   | Zahtjev |
|------|---------|
| N-01 | Igrica mora raditi stabilno na 60 fps. |
| N-02 | Vizualni efekti (glow, trag, čestice) moraju biti vidljivi na svim sistemima koji podržavaju pygame SRCALPHA. |
| N-03 | Kod mora biti modularan – svaka klasa u zasebnoj datoteci. |
| N-04 | Sve konstante moraju biti centralizirane u jednoj datoteci radi lake izmjene. |

---

## 3. Tehnologije i alati

### Python 3.12
Python je interpretirani programski jezik visoke razine opće namjene.
Odabran je zbog čitljivosti sintakse, bogatog ekosistema biblioteka i
dobre podrške za razvoj igrica putem biblioteke Pygame.

### Pygame 2.6.1
Pygame je višeplatformska biblioteka za razvoj igrica u Pythonu.  Bazira
se na SDL (Simple DirectMedia Layer) biblioteci napisanoj u C-u, što
omogućuje hardverski ubrzano crtanje, upravljanje zvukom i obradu ulaza.

Ključni Pygame moduli korišteni u projektu:

| Modul                 | Namjena |
|-----------------------|---------|
| `pygame.display`      | Kreiranje i upravljanje prozorom igrice |
| `pygame.draw`         | Crtanje geometrijskih oblika |
| `pygame.Surface`      | Rad s površinama i alfa-kanalom |
| `pygame.font`         | Renderovanje teksta |
| `pygame.event`        | Obrada događaja (tipkovnica, miš, zatvaranje) |
| `pygame.key`          | Čitanje stanja tipkovnice u realnom vremenu |
| `pygame.time.Clock`   | Upravljanje brojem kadrova u sekundi (FPS) |

### Virtualnom okruženje (venv)
Projekt koristi Python virtualno okruženje (`.venv`) za izolaciju zavisnosti.
Jedina vanjska zavisnost je Pygame, definisana u datoteci `requirements.txt`.

---

## 4. Arhitektura sistema

Projekt je organizovan po principu **Scene-based arhitekture** u kombinaciji
s **objektno-orijentisanim programiranjem (OOP)**.

### 4.1 Scene-based arhitektura

Aplikacija je podijeljena na tri scene:

```
Pokretanje
    │
    ▼
┌─────────────┐   odabir načina   ┌─────────────┐   pobjednik  ┌──────────────┐
│ menu_scene  │ ───────────────►  │ game_scene  │ ────────────► │  win_scene   │
│  (meni)     │                   │  (igra)     │               │  (kraj meča) │
└─────────────┘ ◄──────────────── └─────────────┘ ◄──────────── └──────────────┘
                    ESC / menu        "again"           "menu"
```

Svaka scena je implementirana kao zasebna funkcija u `src/scenes.py` koja
sadrži event petlju i vraća string koji određuje sljedeću scenu.

### 4.2 Dijagram klasa

```
┌──────────────┐     sadrži     ┌──────────────┐
│     Ball     │ ─────────────► │   Particle   │
│  ─────────── │                │  ─────────── │
│ x, y, vx, vy│                │ x, y, vx, vy │
│ trail[]      │                │ life, color  │
│ particles[]  │                ├──────────────┤
│  ─────────── │                │ update()     │
│ reset()      │                │ draw()       │
│ update()     │                └──────────────┘
│ draw()       │
└──────┬───────┘
       │ koristi
       ▼
┌──────────────┐     koristi    ┌──────────────┐
│    Paddle    │                │     Star     │
│  ─────────── │                │  ─────────── │
│ x, y, w, h  │                │ x, y, spd   │
│ color, score │                │ r, alpha     │
│  ─────────── │                │  ─────────── │
│ move()       │                │ reset()      │
│ bot_move()   │                │ update()     │
│ draw()       │                │ draw()       │
└──────────────┘                └──────────────┘

┌──────────────┐
│    Button    │
│  ─────────── │
│ text, rect   │
│ color        │
│  ─────────── │
│ draw()       │
│ is_clicked() │
└──────────────┘
```

---

## 5. Opis modula

Izvorni kod je organizovan u direktorij `src/` s jednom klasom po datoteci,
što olakšava održavanje, testiranje i proširivanje projekta.

### `src/constants.py`
Centralna datoteka s konstantama.  Sve dimenzije, brzine, boje i granične
vrijednosti definirane su ovdje. Izmjena jednog parametra (npr. `WIN_SCORE`)
odmah utječe na cijelu aplikaciju.

**Ključne konstante:**

| Konstanta         | Vrijednost | Opis |
|-------------------|-----------|------|
| `WIDTH`, `HEIGHT` | 1000, 650 | Dimenzije prozora u pikselima |
| `FPS`             | 60        | Ciljni broj kadrova u sekundi |
| `WIN_SCORE`       | 7         | Poeni potrebni za pobjedu |
| `PADDLE_SPEED`    | 6         | Brzina kretanja palete (px/kadar) |
| `BALL_SPEED_INIT` | 6         | Početna brzina loptice |
| `BALL_SPEED_MAX`  | 16        | Maksimalna brzina loptice |
| `BOT_SPEED`       | 5         | Maximalna brzina bota |

---

### `src/particle.py` – klasa `Particle`

Čestica je kratkotrajna vizualna tačka koja se koristi za:
- iskre pri sudaru loptice s palatom ili zidom,
- konfete-efekt na ekranu pobjednika.

**Atributi:** `x`, `y`, `vx`, `vy`, `life`, `max_life`, `r`, `color`

**Metode:**

| Metoda    | Opis |
|-----------|------|
| `update()` | Pomjeri česticu za `(vx, vy)` i smanji `life` za 1 |
| `draw(surf)` | Crta krug s alfa-transparentnošću proporcionalnom preostalom životnom vijeku: $\alpha = 255 \cdot \frac{\text{life}}{\text{max\_life}}$ |

---

### `src/star.py` – klasa `Star`

Zvijezda u parallax pozadinskom polju.  180 objekata ove klase čini
iluziju letenja kroz svemir.

**Atributi:** `x`, `y`, `spd`, `r`, `alpha`

**Metode:**

| Metoda       | Opis |
|--------------|------|
| `reset(x)`   | Nasumično postavi sve atribute; koristi se i pri inicijalizaciji i pri izlasku s ekrana |
| `update()`   | Pomjeri zvijezdu ulijevo za `spd`; resetuj je na desnoj strani kad izađe |
| `draw(surf)` | Crta krug s alfa-transparentnošću |

---

### `src/paddle.py` – klasa `Paddle`

Paleta predstavlja igrača ili bota i kreće se isključivo vertikalno.

**Atributi:** `x`, `y`, `w`, `h`, `color`, `score`, `vy`

**Metode:**

| Metoda             | Opis |
|--------------------|------|
| `rect()`           | Vraća `pygame.Rect` za detekciju sudara |
| `move(up, down)`   | Pomjeri paletu na osnovu stanja tipki |
| `bot_move(ball_y)` | Reaktivni bot – prati y-koordinatu loptice brzinom `BOT_SPEED` |
| `draw(surf)`       | Crta glow, tijelo i highlight palete |

---

### `src/ball.py` – klasa `Ball`

Loptica je centralni fizički objekat igrice.  Sadrži vektor brzine,
trag od 18 prethodnih pozicija i listu aktivnih čestica.

**Atributi:** `x`, `y`, `vx`, `vy`, `trail`, `particles`

**Metode:**

| Metoda              | Opis |
|---------------------|------|
| `reset(direction)`  | Postavi lopticu na centar s nasumičnim uglom prema zadanom smjeru |
| `speed()`           | Skalarna brzina: $v = \sqrt{v_x^2 + v_y^2}$ |
| `update(p1, p2)`    | Jedan kadar fizike; vraća 0/1/2 (nema/p1 boduje/p2 boduje) |
| `_collides(p)`      | Provjera AABB preklapanja loptice s palетom |
| `_bounce_off(p)`    | Izračun novog vektora brzine nakon odboja |
| `_spark(color)`     | Generiše 8 čestica na trenutnoj poziciji |
| `draw(surf)`        | Crta trag, čestice, glow auru i tijelo loptice |

---

### `src/button.py` – funkcija `draw_text` i klasa `Button`

#### Funkcija `draw_text`
Renderuje tekst centriran na zadanu tačku.  Glow efekt se postiže
crtanjem tamnijeg teksta u 4 kardinalnog smjera prije originalnog.

#### Klasa `Button`
Interaktivni gumb (280 × 55 px) s hover efektom i detector klika.

**Metode:**

| Metoda           | Opis |
|------------------|------|
| `draw(surf)`     | Crta pozadinu, obrub i tekst; vraća `True` ako miš lebdi iznad |
| `is_clicked(ev)` | Vraća `True` za `MOUSEBUTTONDOWN` lijevim dugmetom unutar gumba |

---

### `src/scenes.py` – funkcije scena

Svaka funkcija je samostalna event petlja koja se izvršava dok korisnik
ne napravi odabir.

| Funkcija      | Vraća          | Opis |
|---------------|----------------|------|
| `menu_scene`  | `"1p"`, `"2p"` | Naslovni ekran |
| `game_scene`  | `"again"`, `"menu"` | Glavna igračka petlja |
| `win_scene`   | `"again"`, `"menu"` | Ekran pobjednika |

---

### `main.py`

Ulazna tačka aplikacije.  Inicijalizuje pygame, učitava fontove, kreira
zvjezdano polje i pokreće petlju izmjene scena.

```
pygame.init()
    ↓
Kreiranje prozora i fontova
    ↓
Generisanje zvjezdanog polja (180 Star objekata)
    ↓
Petlja: menu_scene → game_scene → win_scene → ...
```

---

## 6. Fizika igrice

### 6.1 Kretanje loptice

Loptica se kreće linearno dodavanjem vektora brzine $(v_x, v_y)$ na
poziciju $(x, y)$ pri svakom kadru:

$$x_{t+1} = x_t + v_x, \quad y_{t+1} = y_t + v_y$$

### 6.2 Odboj od zida

Pri sudaru s gornjim ili donjim zidom, vertikalna komponenta brzine
mijenja predznak (refleksija):

$$v_y \leftarrow -v_y$$

Horizontalna komponenta ostaje nepromijenjena, što znači ugao upada
jednak uglu odboja.

### 6.3 Odboj od palete

Odboj od palete je sofisticiraniji od odboja od zida.  Ugao odboja
zavisi od mjesta udara na paleti:

$$\text{rel} = \frac{y_{\text{ball}} - y_{\text{centar}}}{h/2} \in [-1,\; 1]$$

$$\theta = \text{rel} \cdot \frac{\pi}{3} \quad \Rightarrow \quad \theta \in \left[-60°,\; +60°\right]$$

$$v_x = \cos(\theta) \cdot v \cdot d, \quad v_y = \sin(\theta) \cdot v$$

gdje je $d \in \{-1, +1\}$ smjer (prema desno ili prema lijevo), a
nova skalarna brzina:

$$v = \min(v_{\text{stara}} \cdot 1{,}05,\; v_{\text{max}})$$

Svaki odboj povećava brzinu za **5 %** do maksimalne vrijednosti
`BALL_SPEED_MAX = 16`.

---

## 7. Algoritam bota

Bot koristi **reaktivni algoritam praćenja** (engl. *tracking AI*):

```
centar_palete = y_palete + h_palete / 2

ako centar_palete < y_loptice - 5:
    bot se kreće dolje  (bot_speed = +5)
ako centar_palete > y_loptice + 5:
    bot se kreće gore   (bot_speed = -5)
inače:
    bot stoji
```

**Mrtva zona** od 5 piksela sprječava osciliranje palete oko tačne pozicije.

**Balans težine:** Brzina bota (`BOT_SPEED = 5`) je namjerno postavljena
ispod maksimalne brzine loptice (`BALL_SPEED_MAX = 16`).  Kada loptica
dostigne visoke brzine pri kasnijem toku meča, bot više nije u stanju
dosegnuti svaku lopticu, što igraču daje realnu šansu za pobjedu.

---

## 8. Vizualni efekti

### 8.1 Zvjezdano polje (parallax)

180 zvijezda kreće se s desna ulijevo različitim brzinama (0.3–1.5 px/kadar),
stvarajući iluziju dubine i kretanja kroz svemir.  Brže zvijezde izgledaju
bliže (prednji plan), a sporije dalje (pozadina).

### 8.2 Glow efekt

Sjaj se postiže crtanjem polutransparentne (alfa = 50) površine većeg
polumjera prije samog objekta.  Primijenjeno na: lopticu, palete, dugmad.

### 8.3 Trag loptice

Poslednje 18 pozicija loptice čuva se u listi `trail`.  Svaka tačka
traga crta se s opadajućom veličinom i alfa-vrijednošću:

$$\alpha_i = 180 \cdot \frac{i}{N}, \quad r_i = \left\lfloor 0{,}6 \cdot r_{\text{ball}} \cdot \frac{i}{N} \right\rfloor$$

gdje je $i$ indeks (0 = najstarija pozicija, $N$=18 = najnovija).

### 8.4 Čestice (iskre)

Pri svakom sudaru generišu se 8 čestica metodom `_spark()`.  Svaka
čestica ima nasumičan vektor brzine $(\pm3, \pm3)$ px/kadar, polumjer 2–5 px
i životni vijek 15–30 kadrova.  Alfa-transparentnost linearno opada.

---

## 9. Kontrole i unos korisnika

### 9.1 Tipkovnica

| Tipka        | Akcija |
|--------------|--------|
| `W`          | Igrac 1 gore |
| `S`          | Igrac 1 dolje |
| `↑`          | Igrac 2 gore (samo u 2-player modu) |
| `↓`          | Igrac 2 dolje (samo u 2-player modu) |
| `P`          | Pauza / Nastavak |
| `ESC`        | Povratak na glavni meni |

Stanje tipkovnice očitava se pozivom `pygame.key.get_pressed()` svaki
kadar, što omogućuje glatko kontinuirano kretanje bez čekanja na
ponavljanje tipke.

### 9.2 Miš

Miš se koristi isključivo za klikanje gumba u scenama menija.
Detekcija se vrši metodom `Button.is_clicked(event)` koja reagira na
`pygame.MOUSEBUTTONDOWN` event.

---

## 10. Upravljanje scenama

Aplikacija koristi **string-based state machine** (mašina stanja):

```python
# main.py
while True:
    mode = menu_scene(...)         # blokira dok igrač ne odabere mod
    while True:
        result = game_scene(...)   # blokira dok meč ne završi
        if result == "again":
            continue               # ponovi isti mod
        break                      # result == "menu" → vrati se na meni
```

Prednost ovakvog pristupa je jednostavnost – nema potrebe za eksplicitnim
upravljačem stanja (state manager), a svaka scena je jasno odvojena
funkcija s definisanim ulazima i izlazima.

---

## 11. Pokretanje aplikacije

### Preduvjeti
- Python 3.10 ili noviji
- pip paket menadžer

### Instalacija i pokretanje

```bash
# Kloniranje / preuzimanje projekta
cd /home/djordje/Goku/SpaceTenis

# Kreiranje virtualnog okruženja (jednom)
python3 -m venv .venv

# Aktivacija virtualnog okruženja
source .venv/bin/activate  # Linux/macOS

# Instalacija zavisnosti
pip install -r requirements.txt

# Pokretanje igrice
python main.py
```

### Alternativno (bez aktivacije okruženja)
```bash
.venv/bin/python main.py
```

---

## 12. Struktura direktorija

```
SpaceTenis/
│
├── main.py                  # Ulazna tačka – inicijalizacija i petlja scena
├── requirements.txt         # Python zavisnosti (pygame>=2.0)
├── space_tennis.py          # Originalna monolitna skripta (legacy)
│
├── src/                     # Paket izvornog koda
│   ├── __init__.py          # Označava src kao Python paket
│   ├── constants.py         # Sve konstante i konfiguracija
│   ├── particle.py          # Klasa Particle – vizualne čestice
│   ├── star.py              # Klasa Star – zvjezdano polje
│   ├── paddle.py            # Klasa Paddle – paleta igrača/bota
│   ├── ball.py              # Klasa Ball – loptica s fizikom
│   ├── button.py            # draw_text helper + klasa Button
│   └── scenes.py            # Scene: menu_scene, game_scene, win_scene
│
└── docs/
    └── dokumentacija.md     # Ovaj dokument
```

### Zavisnosti između modula

```
constants  ◄────────────────────────────────────────┐
    ▲                                                │
    │ uvozi                                          │
particle ◄──── ball                                 │
star     ◄──── scenes ◄──── main.py                 │
paddle   ◄──── ball, scenes                         │
button   ◄──── scenes                               │
```

Modul `constants` nema internih zavisnosti, dok ga uvozi svaki drugi modul.
Ovim se izbjegaju cirkularni uvozi.

---

## 13. Zaključak

Space Tennis demonstrira primjenu nekoliko ključnih principa softverskog
inženjerstva u razvoju igrica:

1. **Modularnost** – svaka klasa u zasebnoj datoteci olakšava testiranje i proširivanje.
2. **Centralizacija konfiguracije** – sve konstante na jednom mjestu (`constants.py`).
3. **Odvajanje logike od prikaza** – svaka klasa ima `update()` za logiku i `draw()` za prikaz.
4. **Enkapsulacija** – interne metode (prefiks `_`) skrivaju detalje implementacije.
5. **Scene-based arhitektura** – jasna podjela aplikacije na zasebne ekrane s definisanim prijelazima.

Moguća proširenja projekta:
- Dodavanje zvučnih efekata (pygame.mixer)
- Implementacija AI bota s višim nivoima težine (prediktivni algoritam)
- Online multiplayer putem Python socket biblioteke
- Sistem highscore tablice s čuvanjem u JSON datoteku
- Prikaz animirane intro sekvence pri pokretanju
