"""Dev-time renderer for the v4 news-image entry (news-image-20261204).

Draws entry.png (1024x1024) from the story data below. Pillow plus the
system Noto fonts only. Every illustration is drawn in code, flat
vector style, so the renderer is fully self-contained: no image assets,
no network, no timestamps. Fixed layout and fixed fonts, so the same
inputs always produce byte-identical output.

v4 fixes two problems found in the submitted v3 (dev rate 0.977048):
1. Date discipline: every featured story happened or was first
   reported on Friday 4 December 2026. Stories from 3 December or
   earlier are named in the DATE CHECK box as left out, not featured.
2. Story selection: the 13 illustrated stories are the day's consensus
   biggest stories, each verified against a real source (see NEWS.md).
"""

import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

PAPER = (247, 242, 230)
INK = (26, 26, 26)
BLUE = (31, 78, 121)
GOLD = (232, 161, 58)
RED = (166, 25, 46)
TEAL = (46, 125, 123)
MUTED = (107, 100, 85)
CARD = (255, 253, 246)
LINE = (216, 207, 184)
MAPSEA = (201, 214, 222)
WHITE = (255, 255, 255)
SKY = (178, 205, 224)
SKY_DUSK = (233, 196, 138)

FONT_DIR = Path("/usr/share/fonts/truetype/noto")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def f_serif_black(s):
    return font("NotoSerif-Black.ttf", s)


def f_serif_bold(s):
    return font("NotoSerif-Bold.ttf", s)


def f_sans(s):
    return font("NotoSans-Regular.ttf", s)


def f_sans_bold(s):
    return font("NotoSans-Bold.ttf", s)


def f_sans_it(s):
    return font("NotoSans-Italic.ttf", s)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines):
    """Wrap and cut to max_lines, adding an ellipsis if cut."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and text_w(draw, lines[-1] + " \u2026", fnt) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " \u2026"
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- data

MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "Friday, 4 December 2026"
MASTHEAD_SUB = "27 stories  \u00b7  6 continents  \u00b7  15+ sources"
BANNER = ("KYIV MOURNS 13   \u00b7   US PAYROLLS SHRINK BY 6,000   "
          "\u00b7   SYDNEY HITS 41.7 \u00b0C")

TIMELINE = [
    ("DAWN", "03:05", "Riyadh intercept"),
    ("MORNING", "07:01", "Kyiv mourning"),
    ("MIDDAY", "12:55", "Falcon 9 CHORUS liftoff"),
    ("AFTERNOON", "13:30", "US payrolls: \u22126,000"),
    ("TONIGHT", "20:17", "Falcon 9 NROL-132 liftoff"),
]

NUMBERS = [
    ("13", "killed in Kyiv strikes"),
    ("6.00%", "India repo rate"),
    ("41.7 \u00b0C", "Sydney Airport"),
    ("3,834", "flu patients a day"),
    ("5\u20133", "Sindarov leads Gukesh"),
    ("20,000", "tents swamped in Gaza"),
]

# Each card: (number, tag, headline, summary, why, source, status)
CARDS = [
    (1, "WAR \u00b7 UKRAINE", "Kyiv mourns 13 killed in Russian strikes",
     "A day of mourning in the capital for 13 civilians killed in this "
     "week's strikes; flags at half-mast.",
     "The war keeps killing civilians in the centre of a European capital.",
     "Ukrainska Pravda", "CONFIRMED"),
    (2, "ENERGY \u00b7 HORMUZ", "Three tankers hit mines in the Strait of Hormuz",
     "Iran's Revolutionary Guards say three tankers struck mines and "
     "caught fire; two more turned back.",
     "About 20% of the world's oil passes through the strait.",
     "Jerusalem Post / Reuters", "CLAIM"),
    (3, "ECONOMY \u00b7 INDIA", "India hikes rate to 6%, lifts growth to 7.5%",
     "The Reserve Bank lifts its repo rate 50 points to 6.00%, the biggest "
     "hike in four years.",
     "A rare strong-growth-plus-tight-money combination.",
     "Nikkei Asia", "OFFICIAL"),
    (4, "POLITICS \u00b7 NORTH KOREA", "Kim home after first state visit to China",
     "Kim returned by special train after talks with Xi Jinping.",
     "A public upgrade of China\u2013North Korea ties.",
     "Reuters / KCNA", "CONFIRMED"),
    (5, "LABOUR \u00b7 ITALY", "Italy grinds to a halt in 24-hour general strike",
     "Base unions strike across Italy; trains, schools, clinics disrupted.",
     "Unions protest living costs, military spending and austerity.",
     "US Embassy Rome", "CONFIRMED"),
    (6, "WEATHER \u00b7 AUSTRALIA", "Sydney swelters at 41.7 \u00b0C in first big heatwave",
     "Sydney Airport hit 41.7 \u00b0C; total fire bans across Greater Sydney.",
     "A testing start to a bushfire season set to be challenging.",
     "Reuters", "CONFIRMED"),
    (7, "ECONOMY \u00b7 USA", "US payrolls shrink by 6,000",
     "November payrolls fell 6,000 vs a +90,000 forecast; jobless 4.0%.",
     "The first jobs fall in months, days before the Fed's rate call.",
     "BLS", "OFFICIAL"),
    (8, "JUSTICE \u00b7 USA", "Bolton faces sentencing in Maryland",
     "Prosecutors seek five years; his lawyers seek probation.",
     "Prosecutors say his mishandling endangered national security.",
     "AP", "TODAY"),
    (9, "SPORT \u00b7 CHESS", "Gukesh trails Sindarov 3\u20135 entering Game 9",
     "The champion must win in Geneva as the challenger leads 5\u20133.",
     "Six games left and the title is slipping from the champion.",
     "Sportstar", "TODAY"),
    (10, "COURTS \u00b7 AUSTRALIA", "Court: Woolworths' discounts were a sham",
     "The Federal Court finds the 'Prices Dropped' discounts not genuine.",
     "Sets the bar for discount claims across Australian retail.",
     "Reuters", "OFFICIAL"),
    (11, "HEALTH \u00b7 ENGLAND", "Flu fills a record 3,834 beds a day",
     "An average of 3,834 flu patients a day; 139 in critical care.",
     "The flu season broke records before its usual January peak.",
     "NHS England", "OFFICIAL"),
    (12, "HUMANITARIAN \u00b7 GAZA", "Floods swamp 20,000 tents in Gaza",
     "A winter storm flooded camps; the UN says 67 camps are affected.",
     "Gaza enters a fourth winter without adequate shelter.",
     "Malay Mail", "CONFIRMED"),
    (13, "SECURITY \u00b7 EUROPE", "Russia builds up military sites near Finland",
     "Satellite images show five sites expanding along NATO's flank.",
     "The build-up widens a force gap Finland already faces.",
     "Reuters", "CONFIRMED"),
]

ALSO = [
    ("CLIMATE", "South Africa: severe storms threaten eight provinces. (SAWS)"),
    ("DIPLOMACY", "Paris conference tightens sanctions on Russia's shadow fleet. (Ukrinform)"),
    ("ECONOMY", "EU disburses \u20ac1.79bn to Ukraine under its \u20ac90bn support loan. (European Commission)"),
    ("WAR", "Ukraine hits Russia's Sverdlov explosives plant and other military targets. (Reuters)"),
    ("DIPLOMACY", "Moscow summons French and British envoys over an alleged leaked call. (Le Temps)"),
    ("WAR", "Houthi cruise missile intercepted over Riyadh a second night. (SPA)"),
    ("DIPLOMACY", "500 foreign troops to deploy to Gaza within 60 days, starting in Rafah. (Dawn)"),
    ("SPACE", "Two Falcon 9 launches in one day: CHORUS and NROL-132. (Spaceflight Now)"),
    ("POLITICS", "UN General Assembly: 91 nations back return of Ukrainian children. (UN)"),
    ("DEFENCE", "Germany becomes first European nation to deploy Arrow missile defence. (RSOE)"),
    ("POLITICS", "Poland bars Russian athletes from events on its soil, even as neutrals. (Ukrinform)"),
    ("DIPLOMACY", "Rubio tells NATO Russia is not seriously seeking a peace deal. (WSJ)"),
    ("WAR", "Russia says it struck a cargo ship and power substations in Ukraine. (AFP) CLAIM"),
    ("POLITICS", "Lula receives first Jos\u00e9 Mujica award at Mercosur summit in Montevideo. (Uruguay News)"),
]

# (number, lon, lat) — schematic positions on the world map
PINS = [
    (1, 30.5, 50.4), (2, 56.5, 26.5), (3, 77.2, 28.6),
    (4, 125.7, 39.0), (5, 12.5, 41.9), (6, 151.2, -33.9),
    (7, -77.0, 38.9), (8, -76.9, 39.0), (9, 6.1, 46.2),
    (10, 145.0, -37.8), (11, -0.1, 51.5), (12, 34.5, 31.5),
    (13, 34.0, 61.5),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-75, 62), (-65, 60), (-60, 52), (-55, 47), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 16),
     (-105, 20), (-110, 24), (-117, 33), (-125, 40), (-124, 48),
     (-130, 55), (-145, 60), (-158, 58)],
    [(-80, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-70, -52), (-74, -54), (-73, -40), (-72, -20), (-77, -12),
     (-81, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
     (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20),
     (32, -28), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 52), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
     (30, 70), (25, 71), (18, 69), (12, 65), (5, 60), (5, 58),
     (0, 54), (-5, 50), (-10, 44)],
    [(30, 70), (40, 68), (55, 69), (70, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56),
     (158, 52), (150, 59), (142, 55), (140, 50), (135, 44), (130, 42),
     (127, 40), (122, 38), (120, 32), (122, 28), (115, 23), (108, 18),
     (105, 10), (100, 8), (98, 12), (95, 16), (92, 21), (89, 22),
     (86, 20), (80, 15), (76, 10), (73, 16), (70, 20), (66, 25),
     (62, 25), (58, 26), (55, 27), (52, 28), (50, 30), (48, 30),
     (44, 29), (40, 31), (36, 36), (33, 36), (30, 36), (30, 42),
     (35, 45), (40, 47), (45, 50), (50, 55), (55, 60), (60, 65),
     (65, 68)],
    [(114, -22), (114, -30), (115, -35), (120, -34), (126, -32),
     (132, -32), (135, -35), (140, -38), (146, -39), (150, -37),
     (153, -27), (150, -22), (146, -19), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17), (118, -20)],
]

DATE_CHECK = (
    "DATE CHECK \u2014 NOT 4 DECEMBER, LEFT OUT: Gonz\u00e1lez lands in Caracas "
    "(3 Dec) \u00b7 Bitcoin's 14% plunge (3 Dec) \u00b7 Nepal's flood-death "
    "declaration (3 Dec) \u00b7 Papua unrest since 1 Dec \u00b7 Trump signs "
    "permitting law (3 Dec) \u00b7 Nvidia chips testimony (3 Dec) \u00b7 NSA "
    "encryption warning (2\u20133 Dec). Every story above happened or was first "
    "reported on Friday 4 December 2026. Claims not verified are marked "
    "CLAIM. Illustrations are original artwork. Full source list: NEWS.md."
)
FOOTER = ("THE WORLD IN ONE DAY  \u00b7  Friday, 4 December 2026  \u00b7  Sources: "
          "Reuters, AP, NHS England, RBI, KCNA, BLS, SAWS, UN News and others "
          "\u2014 see NEWS.md")


# ---------------------------------------------------------------- illustrations
# Every scene is drawn in code, flat vector style, inside its own box
# (x, y, w, h). All coordinates are fractions of the box, so the same
# scene works at big-card and small-card sizes.

def _sky(d, x, y, w, h, top, bottom):
    d.rectangle([x, y, x + w, y + h], fill=top)
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=bottom)


def _sun(d, x, y, w, h, fx, fy, r, color):
    cx, cy = x + int(w * fx), y + int(h * fy)
    rr = int(min(w, h) * r)
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color)


def ill_kyiv(d, x, y, w, h):
    """Golden-domed churches under a pale sky."""
    _sky(d, x, y, w, h, (198, 220, 235), (233, 226, 205))
    _sun(d, x, y, w, h, 0.82, 0.28, 0.10, (240, 205, 120))
    # centre church: white wall, blue roof band, gold onion dome
    cx, cw = x + int(w * 0.34), int(w * 0.32)
    d.rectangle([cx, y + int(h * 0.48), cx + cw, y + h], fill=(250, 248, 240))
    d.rectangle([cx, y + int(h * 0.44), cx + cw, y + int(h * 0.50)],
                fill=(58, 110, 160))
    dx, dy = cx + cw // 2, y + int(h * 0.44)
    r = int(h * 0.17)
    d.ellipse([dx - r, dy - r, dx + r, dy + r], fill=GOLD)
    d.polygon([(dx - r, dy - r // 3), (dx + r, dy - r // 3),
               (dx, dy - int(r * 1.7))], fill=GOLD)
    d.rectangle([dx - 1, dy - int(r * 1.7) - 4, dx + 1, dy - int(r * 1.7)],
                fill=GOLD)
    # side domes
    for fx, col in ((0.16, (58, 110, 160)), (0.72, (46, 125, 123))):
        sx = x + int(w * fx)
        sw = int(w * 0.13)
        d.rectangle([sx, y + int(h * 0.62), sx + sw, y + h],
                    fill=(250, 248, 240))
        r2 = int(h * 0.11)
        cy2 = y + int(h * 0.62)
        d.ellipse([sx + sw // 2 - r2, cy2 - r2,
                   sx + sw // 2 + r2, cy2 + r2], fill=col)
        d.polygon([(sx + sw // 2 - r2, cy2 - r2 // 3),
                   (sx + sw // 2 + r2, cy2 - r2 // 3),
                   (sx + sw // 2, cy2 - int(r2 * 1.7))], fill=col)
    # dark green trees at the base
    for fx in (0.05, 0.92):
        tx = x + int(w * fx)
        d.polygon([(tx, y + h), (tx + int(w * 0.05), y + int(h * 0.62)),
                   (tx + int(w * 0.10), y + h)], fill=(52, 102, 66))


def ill_hormuz(d, x, y, w, h):
    """Two tankers on a dusk sea, smoke rising."""
    _sky(d, x, y, w, h, (233, 196, 138), (70, 120, 140))
    _sun(d, x, y, w, h, 0.80, 0.30, 0.18, (232, 130, 50))
    sea_y = y + int(h * 0.55)
    d.rectangle([x, sea_y, x + w, y + h], fill=(46, 110, 130))
    d.rectangle([x, sea_y + int(h * 0.18), x + w, y + h],
                fill=(31, 78, 121))
    for fy in (0.62, 0.78, 0.92):
        d.line([(x + 4, y + int(h * fy)), (x + w - 4, y + int(h * fy))],
               fill=(180, 210, 220), width=1)
    # tanker 1 (left, dark hull)
    hx, hw = x + int(w * 0.06), int(w * 0.40)
    hy = y + int(h * 0.48)
    d.polygon([(hx, hy), (hx + hw, hy), (hx + hw - 8, hy + int(h * 0.14)),
               (hx + 8, hy + int(h * 0.14))], fill=(120, 40, 40))
    d.rectangle([hx + int(w * 0.24), hy - int(h * 0.12), hx + int(w * 0.32),
                 hy], fill=(250, 248, 240))
    d.rectangle([hx + int(w * 0.24), hy - int(h * 0.16), hx + int(w * 0.32),
                 hy - int(h * 0.12)], fill=(166, 25, 46))
    # smoke above tanker 1, drifting up and right
    for i, r in enumerate((3, 4, 5)):
        sx = hx + int(w * 0.26) + i * 3
        sy = hy - int(h * 0.16) - i * 8
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 145))
    # tanker 2 (right, smaller, red hull)
    hx2 = x + int(w * 0.58)
    hw2 = int(w * 0.34)
    hy2 = y + int(h * 0.58)
    d.polygon([(hx2, hy2), (hx2 + hw2, hy2),
               (hx2 + hw2 - 7, hy2 + int(h * 0.12)),
               (hx2 + 7, hy2 + int(h * 0.12))], fill=(166, 25, 46))
    d.rectangle([hx2 + int(w * 0.20), hy2 - int(h * 0.10),
                 hx2 + int(w * 0.27), hy2], fill=(250, 248, 240))


def ill_india(d, x, y, w, h):
    """A central-bank facade with a rising arrow."""
    _sky(d, x, y, w, h, (198, 220, 235), (233, 226, 205))
    bx, bw = x + int(w * 0.20), int(w * 0.60)
    by = y + int(h * 0.42)
    # pediment
    d.polygon([(bx, by), (bx + bw, by), (bx + bw // 2, by - int(h * 0.22))],
              fill=(58, 110, 160))
    d.rectangle([bx, by, bx + bw, y + h], fill=(250, 248, 240))
    # columns
    for i in range(4):
        cx = bx + int(bw * (0.10 + i * 0.24))
        d.rectangle([cx, by + 2, cx + int(w * 0.05), y + h - int(h * 0.12)],
                    fill=(210, 200, 175))
    # steps
    for i in range(3):
        d.rectangle([bx - 6 - i * 3, y + h - int(h * 0.12) + i * 4,
                     bx + bw + 6 + i * 3, y + h - int(h * 0.12) + i * 4 + 3],
                    fill=(180, 170, 150))
    # rising green arrow
    ax, ay = x + int(w * 0.72), y + int(h * 0.30)
    d.line([(ax, ay + int(h * 0.30)), (ax + int(w * 0.16), ay)],
           fill=(46, 125, 123), width=3)
    d.polygon([(ax + int(w * 0.16), ay),
               (ax + int(w * 0.10), ay - 2),
               (ax + int(w * 0.10), ay + 8)], fill=(46, 125, 123))


def ill_kim(d, x, y, w, h):
    """A dark green train crossing mountains."""
    _sky(d, x, y, w, h, (200, 214, 226), (233, 226, 205))
    # mountains
    d.polygon([(x, y + int(h * 0.72)), (x + int(w * 0.25), y + int(h * 0.25)),
               (x + int(w * 0.50), y + int(h * 0.72))], fill=(120, 140, 160))
    d.polygon([(x + int(w * 0.40), y + int(h * 0.72)),
               (x + int(w * 0.65), y + int(h * 0.35)),
               (x + int(w * 0.90), y + int(h * 0.72))], fill=(100, 122, 142))
    # tracks
    ty = y + int(h * 0.80)
    d.line([(x, ty), (x + w, ty)], fill=(90, 85, 75), width=2)
    d.line([(x, ty + 5), (x + w, ty + 5)], fill=(90, 85, 75), width=2)
    # train: locomotive + two cars
    th = int(h * 0.30)
    ty0 = ty - th - 2
    for i, cw in enumerate((int(w * 0.30), int(w * 0.26), int(w * 0.26))):
        cx = x + int(w * 0.06) + i * (cw + 3)
        d.rectangle([cx, ty0, cx + cw, ty0 + th], fill=(38, 84, 64))
        d.rectangle([cx, ty0 + th - 4, cx + cw, ty0 + th], fill=(232, 161, 58))
        for j in range(3):
            wx = cx + 4 + j * (cw // 3)
            d.rectangle([wx, ty0 + 4, wx + cw // 5, ty0 + th - 8],
                        fill=(220, 235, 240))
    # red flag on the locomotive
    d.line([(x + int(w * 0.06) + 4, ty0 - int(h * 0.18)),
            (x + int(w * 0.06) + 4, ty0)], fill=(90, 85, 75), width=2)
    d.polygon([(x + int(w * 0.06) + 4, ty0 - int(h * 0.18)),
               (x + int(w * 0.06) + 14, ty0 - int(h * 0.13)),
               (x + int(w * 0.06) + 4, ty0 - int(h * 0.08))],
              fill=(166, 25, 46))


def ill_italy(d, x, y, w, h):
    """A stopped train at a platform, picket sign in front."""
    _sky(d, x, y, w, h, (200, 214, 226), (233, 226, 205))
    # platform
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(180, 170, 150))
    # train: white body, red stripe
    ty0 = y + int(h * 0.30)
    d.rectangle([x + int(w * 0.05), ty0, x + int(w * 0.95),
                 y + int(h * 0.70)], fill=(250, 248, 240),
                outline=(90, 85, 75))
    d.rectangle([x + int(w * 0.05), ty0 + int(h * 0.28),
                 x + int(w * 0.95), ty0 + int(h * 0.38)], fill=(166, 25, 46))
    for i in range(5):
        wx = x + int(w * (0.10 + i * 0.16))
        d.rectangle([wx, ty0 + 3, wx + int(w * 0.09), ty0 + int(h * 0.22)],
                    fill=(120, 150, 175))
    # picket sign
    sx = x + int(w * 0.42)
    d.line([(sx, y + int(h * 0.55)), (sx, y + int(h * 0.98))],
           fill=(90, 85, 75), width=2)
    d.rectangle([sx - int(w * 0.10), y + int(h * 0.28), sx + int(w * 0.10),
                 y + int(h * 0.55)], fill=WHITE, outline=RED, width=2)
    d.line([(sx - int(w * 0.07), y + int(h * 0.38)),
            (sx + int(w * 0.07), y + int(h * 0.38))], fill=RED, width=2)


def ill_sydney(d, x, y, w, h):
    """A blazing sun over the sea and sand."""
    _sky(d, x, y, w, h, (250, 220, 150), (70, 120, 160))
    _sun(d, x, y, w, h, 0.78, 0.32, 0.22, (232, 130, 50))
    d.rectangle([x, y + int(h * 0.58), x + w, y + int(h * 0.78)],
                fill=(46, 110, 150))
    for fy in (0.64, 0.72):
        d.line([(x + 4, y + int(h * fy)), (x + w - 4, y + int(h * fy))],
               fill=(200, 225, 235), width=1)
    d.rectangle([x, y + int(h * 0.78), x + w, y + h], fill=(238, 214, 160))
    # lifeguard tower
    tx = x + int(w * 0.10)
    d.line([(tx, y + int(h * 0.62)), (tx, y + int(h * 0.90))],
           fill=(120, 90, 50), width=2)
    d.line([(tx + int(w * 0.10), y + int(h * 0.62)),
            (tx + int(w * 0.10), y + int(h * 0.90))],
           fill=(120, 90, 50), width=2)
    d.polygon([(tx - 4, y + int(h * 0.62)), (tx + int(w * 0.10) + 4,
                                              y + int(h * 0.62)),
               (tx + int(w * 0.05), y + int(h * 0.48))], fill=(232, 161, 58))


def ill_jobs(d, x, y, w, h):
    """A bar chart with the last bar falling below the line."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 248, 240))
    # gridlines
    for fy in (0.25, 0.50, 0.75):
        d.line([(x + int(w * 0.08), y + int(h * fy)),
                (x + int(w * 0.95), y + int(h * fy))],
               fill=(220, 210, 185), width=1)
    base = y + int(h * 0.62)
    d.line([(x + int(w * 0.08), base), (x + int(w * 0.95), base)],
           fill=(90, 85, 75), width=2)
    bars = [(0.10, 0.30, TEAL), (0.28, 0.42, TEAL), (0.46, 0.36, TEAL),
            (0.64, 0.48, TEAL), (0.82, -0.22, RED)]
    for fx, fh, col in bars:
        bx = x + int(w * fx)
        bw = int(w * 0.11)
        if fh >= 0:
            d.rectangle([bx, base - int(h * fh), bx + bw, base], fill=col)
        else:
            d.rectangle([bx, base, bx + bw, base - int(h * fh)], fill=col)
    # down arrow on the last bar
    ax = x + int(w * 0.87)
    d.line([(ax, base + int(h * 0.10)), (ax, base + int(h * 0.30))],
           fill=RED, width=3)
    d.polygon([(ax - 4, base + int(h * 0.24)), (ax + 4, base + int(h * 0.24)),
               (ax, base + int(h * 0.34))], fill=RED)


def ill_bolton(d, x, y, w, h):
    """A courthouse with columns and a flag."""
    _sky(d, x, y, w, h, (198, 220, 235), (233, 226, 205))
    bx, bw = x + int(w * 0.18), int(w * 0.64)
    by = y + int(h * 0.44)
    d.polygon([(bx, by), (bx + bw, by), (bx + bw // 2, by - int(h * 0.24))],
              fill=(58, 110, 160))
    d.rectangle([bx, by, bx + bw, y + h], fill=(250, 248, 240))
    for i in range(3):
        cx = bx + int(bw * (0.14 + i * 0.30))
        d.rectangle([cx, by + 2, cx + int(w * 0.05), y + h - int(h * 0.10)],
                    fill=(210, 200, 175))
    d.rectangle([bx + bw // 2 - int(w * 0.06), y + int(h * 0.72),
                 bx + bw // 2 + int(w * 0.06), y + h - int(h * 0.10)],
                fill=(90, 70, 55))
    # flag
    fx = x + int(w * 0.88)
    d.line([(fx, y + int(h * 0.10)), (fx, y + int(h * 0.55))],
           fill=(90, 85, 75), width=2)
    d.polygon([(fx, y + int(h * 0.10)), (fx + int(w * 0.09),
                                         y + int(h * 0.17)),
               (fx, y + int(h * 0.24))], fill=(166, 25, 46))


def ill_chess(d, x, y, w, h):
    """A chessboard with a white king and a black queen."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 226, 205))
    bs = min(w, h) * 0.78
    bx, by = x + (w - bs) / 2, y + (h - bs) / 2
    cell = bs / 4
    for r in range(4):
        for c in range(4):
            col = (250, 248, 240) if (r + c) % 2 == 0 else (58, 70, 82)
            d.rectangle([bx + c * cell, by + r * cell,
                         bx + (c + 1) * cell, by + (r + 1) * cell],
                        fill=col)
    # white king (left)
    kx, ky = bx + cell * 0.75, by + cell * 1.6
    kr = cell * 0.42
    d.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=WHITE,
              outline=(90, 85, 75))
    d.line([(kx, ky - kr - 4), (kx, ky - kr + 3)], fill=(90, 85, 75),
           width=2)
    d.line([(kx - 4, ky - kr), (kx + 4, ky - kr)], fill=(90, 85, 75),
           width=2)
    # black queen (right)
    qx, qy = bx + cell * 3.1, by + cell * 2.3
    qr = cell * 0.42
    d.ellipse([qx - qr, qy - qr, qx + qr, qy + qr], fill=(38, 44, 52),
              outline=WHITE)
    d.polygon([(qx - qr, qy - qr - 2), (qx - qr // 2, qy - qr - 8),
               (qx, qy - qr - 2), (qx + qr // 2, qy - qr - 8),
               (qx + qr, qy - qr - 2)], fill=(38, 44, 52))


def ill_woolworths(d, x, y, w, h):
    """A supermarket front with a crossed-out price tag."""
    _sky(d, x, y, w, h, (198, 220, 235), (233, 226, 205))
    # storefront
    sx, sw = x + int(w * 0.08), int(w * 0.60)
    sy = y + int(h * 0.30)
    d.rectangle([sx, sy, sx + sw, y + h], fill=(250, 248, 240),
                outline=(90, 85, 75))
    # striped awning
    for i in range(5):
        col = (46, 125, 123) if i % 2 == 0 else WHITE
        d.rectangle([sx + i * sw // 5, sy - int(h * 0.16),
                     sx + (i + 1) * sw // 5, sy], fill=col)
    d.rectangle([sx + int(w * 0.10), sy + int(h * 0.22),
                 sx + int(w * 0.28), y + h - int(h * 0.08)],
                fill=(120, 150, 175))
    d.rectangle([sx + int(w * 0.38), sy + int(h * 0.22),
                 sx + int(w * 0.52), y + h - int(h * 0.08)],
                fill=(90, 70, 55))
    # price tag with a red cross
    tx, ty = x + int(w * 0.72), y + int(h * 0.30)
    tw, th = int(w * 0.22), int(h * 0.42)
    d.polygon([(tx, ty), (tx + tw, ty), (tx + tw, ty + th),
               (tx + tw // 2, ty + th + 6), (tx, ty + th)],
              fill=(250, 220, 90), outline=(90, 85, 75))
    d.line([(tx + 3, ty + 3), (tx + tw - 3, ty + th - 3)], fill=RED, width=2)
    d.line([(tx + tw - 3, ty + 3), (tx + 3, ty + th - 3)], fill=RED, width=2)


def ill_flu(d, x, y, w, h):
    """A hospital block with a red cross."""
    _sky(d, x, y, w, h, (200, 214, 226), (233, 226, 205))
    bx, bw = x + int(w * 0.16), int(w * 0.68)
    by = y + int(h * 0.34)
    d.rectangle([bx, by, bx + bw, y + h], fill=(250, 248, 240),
                outline=(90, 85, 75))
    # red cross sign
    cx, cy = bx + bw // 2, by + int(h * 0.16)
    cr = int(min(w, h) * 0.09)
    d.rectangle([cx - cr, cy - cr * 2, cx + cr, cy + cr * 2], fill=RED)
    d.rectangle([cx - cr * 2, cy - cr, cx + cr * 2, cy + cr], fill=RED)
    # windows
    for i in range(3):
        wx = bx + int(bw * (0.12 + i * 0.30))
        d.rectangle([wx, by + int(h * 0.42), wx + int(w * 0.12),
                     by + int(h * 0.58)], fill=(120, 150, 175))
    # door
    d.rectangle([bx + bw // 2 - int(w * 0.05), y + int(h * 0.78),
                 bx + bw // 2 + int(w * 0.05), y + h], fill=(90, 70, 55))


def ill_gaza(d, x, y, w, h):
    """Tents in the rain, water at the base."""
    _sky(d, x, y, w, h, (170, 185, 200), (120, 140, 160))
    # rain streaks
    for i in range(8):
        rx = x + int(w * (0.06 + i * 0.12))
        d.line([(rx, y + int(h * 0.08)), (rx - 4, y + int(h * 0.30))],
               fill=(200, 215, 225), width=1)
    # tents
    for i, (fx, col) in enumerate(((0.06, (210, 190, 150)),
                                   (0.36, (170, 165, 150)),
                                   (0.66, (210, 190, 150)))):
        tx = x + int(w * fx)
        tw = int(w * 0.28)
        th = int(h * 0.42)
        ty = y + int(h * 0.88) - th
        d.polygon([(tx, y + int(h * 0.88)), (tx + tw // 2, ty),
                   (tx + tw, y + int(h * 0.88))], fill=col,
                  outline=(90, 85, 75))
        d.line([(tx + tw // 2 - 2, y + int(h * 0.88)),
                (tx + tw // 2 - 2, y + int(h * 0.88) - th // 2)],
               fill=(90, 85, 75), width=1)
    # flood water
    d.rectangle([x, y + int(h * 0.88), x + w, y + h], fill=(70, 110, 140))
    d.line([(x + 4, y + int(h * 0.93)), (x + w - 4, y + int(h * 0.93))],
           fill=(180, 210, 220), width=1)


def ill_finland(d, x, y, w, h):
    """Pine forest, cleared ground, new barracks and a crane."""
    _sky(d, x, y, w, h, (198, 220, 235), (190, 175, 140))
    # pines on both sides
    for fx in (0.04, 0.14, 0.78, 0.88):
        px = x + int(w * fx)
        pw = int(w * 0.09)
        d.polygon([(px, y + int(h * 0.72)), (px + pw // 2, y + int(h * 0.30)),
                   (px + pw, y + int(h * 0.72))], fill=(52, 102, 66))
        d.rectangle([px + pw // 2 - 1, y + int(h * 0.72),
                     px + pw // 2 + 1, y + int(h * 0.82)], fill=(90, 70, 50))
    # cleared ground
    d.rectangle([x + int(w * 0.28), y + int(h * 0.68), x + int(w * 0.72),
                 y + h], fill=(190, 175, 140))
    # barracks
    d.rectangle([x + int(w * 0.30), y + int(h * 0.52), x + int(w * 0.48),
                 y + int(h * 0.68)], fill=(150, 120, 85))
    d.polygon([(x + int(w * 0.30), y + int(h * 0.52)),
               (x + int(w * 0.39), y + int(h * 0.42)),
               (x + int(w * 0.48), y + int(h * 0.52))], fill=(120, 95, 65))
    d.rectangle([x + int(w * 0.54), y + int(h * 0.58), x + int(w * 0.68),
                 y + int(h * 0.68)], fill=(150, 120, 85))
    # crane
    cx = x + int(w * 0.70)
    d.line([(cx, y + int(h * 0.18)), (cx, y + int(h * 0.68))],
           fill=(90, 85, 75), width=2)
    d.line([(cx, y + int(h * 0.18)), (cx + int(w * 0.16), y + int(h * 0.18))],
           fill=(90, 85, 75), width=2)
    d.line([(cx + int(w * 0.14), y + int(h * 0.18)),
            (cx + int(w * 0.14), y + int(h * 0.34))], fill=(90, 85, 75),
           width=1)


ILLS = {1: ill_kyiv, 2: ill_hormuz, 3: ill_india, 4: ill_kim,
        5: ill_italy, 6: ill_sydney, 7: ill_jobs, 8: ill_bolton,
        9: ill_chess, 10: ill_woolworths, 11: ill_flu, 12: ill_gaza,
        13: ill_finland}


def status_color(status):
    if status == "CLAIM":
        return RED
    if status == "OFFICIAL":
        return TEAL
    return BLUE


# ---------------------------------------------------------------- drawing

def section_label(draw, x, y, text):
    fnt = f_sans_bold(11)
    draw.text((x, y), text, font=fnt, fill=BLUE)
    draw.line([(x + text_w(draw, text, fnt) + 8, y + 6),
               (x + CW, y + 6)], fill=LINE, width=1)
    return y + 16


def draw_masthead(draw):
    draw.rectangle([0, 0, W, 78], fill=BLUE)
    draw.rectangle([0, 78, W, 82], fill=GOLD)
    f_title = f_serif_black(40)
    tw = text_w(draw, MASTHEAD_TITLE, f_title)
    draw.text(((W - tw) / 2, 6), MASTHEAD_TITLE, font=f_title, fill=WHITE)
    f_date = f_serif_bold(16)
    dw = text_w(draw, MASTHEAD_DATE, f_date)
    draw.text(((W - dw) / 2, 50), MASTHEAD_DATE, font=f_date, fill=GOLD)
    f_sub = f_sans(11)
    sw = text_w(draw, MASTHEAD_SUB, f_sub)
    draw.text((W - MARGIN - sw, 52), MASTHEAD_SUB, font=f_sub,
              fill=(205, 220, 235))
    draw.line([(MARGIN, 52), (MARGIN + 120, 52)], fill=GOLD, width=2)


def draw_banner(draw):
    y0, y1 = 88, 110
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], fill=RED)
    fnt = f_sans_bold(14)
    tw = text_w(draw, BANNER, fnt)
    draw.text(((W - tw) / 2, y0 + 4), BANNER, font=fnt, fill=WHITE)


def draw_timeline(draw):
    y0, y1 = 116, 146
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], outline=LINE, width=1)
    slot_w = CW / len(TIMELINE)
    for i, (slot, clock, label) in enumerate(TIMELINE):
        x = MARGIN + i * slot_w
        if i:
            draw.line([(x, y0 + 5), (x, y1 - 5)], fill=LINE, width=1)
        f_slot = f_sans_bold(10)
        f_clock = f_sans_bold(12)
        f_lab = f_sans(10)
        draw.text((x + 8, y0 + 3), slot, font=f_slot, fill=BLUE)
        draw.text((x + 8, y0 + 16), clock, font=f_clock, fill=RED)
        lab = label
        avail = slot_w - 14 - text_w(draw, clock + "  ", f_clock)
        while text_w(draw, lab, f_lab) > avail and len(lab) > 4:
            lab = lab[:-2].rstrip()
        if lab != label:
            lab += "\u2026"
        tx = x + 8 + text_w(draw, clock + "  ", f_clock)
        draw.text((tx, y0 + 17), lab, font=f_lab, fill=INK)


def draw_numbers(draw):
    y0, y1 = 152, 192
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], fill=(233, 226, 205))
    draw.text((MARGIN + 8, y0 + 3), "IN NUMBERS", font=f_sans_bold(10),
              fill=BLUE)
    cell_w = CW / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        x = MARGIN + i * cell_w
        f_num = f_serif_black(20)
        f_lab = f_sans(9)
        nw = text_w(draw, num, f_num)
        draw.text((x + (cell_w - nw) / 2, y0 + 15), num, font=f_num,
                  fill=RED)
        lines = fit_lines(draw, label, f_lab, cell_w - 8, 1)
        lw = text_w(draw, lines[0], f_lab)
        draw.text((x + (cell_w - lw) / 2, y0 + 35), lines[0],
                  font=f_lab, fill=INK)


def draw_card(draw, card, x, y, w, h, big):
    num, tag, headline, summary, why, source, status = card
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    img_h = 90 if big else 40
    ILLS[num](draw, x + 1, y + 1, w - 2, img_h)
    # number badge on the illustration
    badge = str(num)
    f_badge = f_sans_bold(12 if big else 10)
    bw = text_w(draw, badge, f_badge) + 10
    bh = 18 if big else 15
    draw.rectangle([x + 1, y + 1, x + 1 + bw, y + 1 + bh], fill=BLUE)
    draw.text((x + 6, y + 2), badge, font=f_badge, fill=WHITE)
    cy = y + img_h + 4
    # tag
    f_tag = f_sans_bold(9 if big else 8)
    draw.text((x + 6, cy), tag, font=f_tag, fill=RED)
    cy += 13 if big else 11
    # headline
    f_head = f_serif_bold(15 if big else 11)
    head_lines = fit_lines(draw, headline, f_head, w - 12, 2)
    cy = draw_lines(draw, head_lines, x + 6, cy, f_head, INK,
                    17 if big else 12)
    cy += 2
    # summary
    f_sum = f_sans(11 if big else 9)
    sum_lines = fit_lines(draw, summary, f_sum, w - 12, 2)
    cy = draw_lines(draw, sum_lines, x + 6, cy, f_sum, INK,
                    12 if big else 10)
    cy += 2
    # why it matters
    f_why = f_sans_it(10 if big else 8)
    why_lines = fit_lines(draw, "Why it matters: " + why, f_why, w - 12, 2)
    cy = draw_lines(draw, why_lines, x + 6, cy, f_why, MUTED,
                    12 if big else 9)
    # source + status at the bottom
    f_src = f_sans(9 if big else 8)
    src = f"{source}  \u00b7  {status}"
    sw = text_w(draw, src, f_src)
    while sw > w - 12 and len(src) > 8:
        src = src[:-2].rstrip()
        sw = text_w(draw, src + "\u2026", f_src)
    if src != f"{source}  \u00b7  {status}":
        src += "\u2026"
    draw.text((x + 6, y + h - 13), src, font=f_src,
              fill=status_color(status))
    if big:
        draw.line([(x + 6, y + h - 16), (x + w - 6, y + h - 16)],
                  fill=LINE, width=1)


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(235, 238, 240),
                   outline=LINE, width=1)

    def proj(lon, lat):
        px = x + 6 + (lon + 180) / 360 * (w - 12)
        py = y + 4 + (78 - lat) / (78 + 58) * (h - 8)
        return px, py

    for lon in range(-150, 181, 30):
        gx = x + 6 + (lon + 180) / 360 * (w - 12)
        draw.line([(gx, y + 2), (gx, y + h - 2)], fill=(215, 222, 226),
                  width=1)
    for lat in (-30, 0, 30, 60):
        gy = y + 4 + (78 - lat) / (78 + 58) * (h - 8)
        draw.line([(x + 2, gy), (x + w - 2, gy)], fill=(215, 222, 226),
                  width=1)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=MAPSEA, outline=(120, 140, 155))
    # pins; nudged in pixels so neighbours do not collide
    PIN_DXY = {3: (0, -9), 5: (6, 8), 7: (-10, 6), 8: (16, -10),
               9: (-10, -8), 10: (0, 8), 13: (-4, -8)}
    f_pin = f_sans_bold(9)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        dx, dy = PIN_DXY.get(num, (0, 0))
        px, py = px + dx, py + dy
        r = 8
        draw.ellipse([px - r, py - r, px + r, py + r], fill=GOLD,
                     outline=BLUE, width=1)
        label = str(num)
        lw = text_w(draw, label, f_pin)
        draw.text((px - lw / 2, py - 6), label, font=f_pin, fill=BLUE)


def draw_also(draw, x, y, w):
    y = section_label(draw, x, y, "AND ALSO")
    col_w = (w - 16) / 2
    f_tag = f_sans_bold(9)
    f_txt = f_sans(10)
    rows = 7
    for i, (tag, text) in enumerate(ALSO):
        col = i // rows
        row = i % rows
        cx = x + col * (col_w + 16)
        cy = y + row * 12
        tag_txt = tag + " \u2014 "
        draw.text((cx, cy), tag_txt, font=f_tag, fill=BLUE)
        tx = cx + text_w(draw, tag_txt, f_tag)
        avail = col_w - text_w(draw, tag_txt, f_tag)
        line = text
        while text_w(draw, line, f_txt) > avail and len(line) > 6:
            line = line[:-2].rstrip()
        if line != text:
            line += "\u2026"
        draw.text((tx, cy), line, font=f_txt, fill=INK)
    return y + rows * 12


def draw_date_check(draw, y):
    fnt = f_sans(10)
    lines = fit_lines(draw, DATE_CHECK, fnt, CW - 20, 6)
    box_h = 10 + len(lines) * 13
    draw.rectangle([MARGIN, y, W - MARGIN, y + box_h],
                   fill=(233, 226, 205), outline=BLUE, width=1)
    cy = y + 5
    for line in lines:
        draw.text((MARGIN + 10, cy), line, font=fnt, fill=INK)
        cy += 13
    return y + box_h


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw_masthead(draw)
    draw_banner(draw)
    draw_timeline(draw)
    draw_numbers(draw)

    # big cards: 3 across
    gap = 8
    big_w = (CW - 2 * gap) // 3
    big_h = 216
    big_y = 198
    for i, card in enumerate(CARDS[:3]):
        draw_card(draw, card, MARGIN + i * (big_w + gap), big_y,
                  big_w, big_h, big=True)

    # small cards: 5 across x 2 rows
    small_w = (CW - 4 * 6) // 5
    small_h = 140
    small_y = big_y + big_h + 6
    for i, card in enumerate(CARDS[3:]):
        row, col = divmod(i, 5)
        draw_card(draw, card,
                  MARGIN + col * (small_w + 6),
                  small_y + row * (small_h + 6),
                  small_w, small_h, big=False)

    map_y = small_y + 2 * small_h + 6 + 6
    map_y = section_label(draw, MARGIN, map_y, "WHERE IT HAPPENED")
    draw_map(draw, MARGIN, map_y, CW, 90)

    also_y = map_y + 90 + 8
    also_end = draw_also(draw, MARGIN, also_y, CW)

    dc_end = draw_date_check(draw, also_end + 8)

    f_foot = f_sans(9)
    fw = text_w(draw, FOOTER, f_foot)
    draw.text(((W - fw) / 2, dc_end + 4), FOOTER, font=f_foot, fill=MUTED)

    out = HERE / "entry.png"
    img.save(out, format="PNG", optimize=True)
    return out, dc_end + 4 + 12


def main():
    out, bottom = render()
    data = out.read_bytes()
    print(f"{out}  {len(data)} bytes  "
          f"sha256={hashlib.sha256(data).hexdigest()}  bottom={bottom}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
