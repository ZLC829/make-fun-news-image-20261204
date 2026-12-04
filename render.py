"""Dev-time renderer for the v5 news-image entry (news-image-20261204).

Draws entry.png (1024x1024) from the story data below, newspaper
front-page style. Pillow plus the system Noto fonts; every
illustration is flat-vector artwork drawn in code, so the renderer
needs no image assets and no network. Layout and fonts are fixed, so
the output bytes are deterministic.

v5 keeps the v4 design and its 13 illustrated stories, and changes:
breadth (27 -> 31 stories, AND ALSO 14 -> 18 briefs), the DATE CHECK
footer claim (the flu figures were published on 3 December, so the
footer no longer says every story was first reported on 4 December),
and the artwork: each card's illustration is a bold, detailed scene
built around one large focal metaphor that reads at a glance
(golden domes and mourning candles, a naval mine by a tanker, a
judge's gavel, a virus particle, and so on).
"""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W = H = 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 px of content width

PAPER = (247, 242, 230)
CARD = (255, 253, 246)
INK = (26, 26, 26)
BLUE = (31, 78, 121)
GOLD = (232, 161, 58)
RED = (166, 25, 46)
TEAL = (46, 125, 123)
MUTED = (107, 100, 85)
LINE = (216, 207, 184)
LAND = (201, 214, 222)
WHITE = (255, 255, 255)

FONT_DIR = Path("/usr/share/fonts/truetype/noto")


def _font(filename, size):
    return ImageFont.truetype(str(FONT_DIR / filename), size)


def serif_black(size):
    return _font("NotoSerif-Black.ttf", size)


def serif_bold(size):
    return _font("NotoSerif-Bold.ttf", size)


def sans(size):
    return _font("NotoSans-Regular.ttf", size)


def sans_bold(size):
    return _font("NotoSans-Bold.ttf", size)


def sans_italic(size):
    return _font("NotoSans-Italic.ttf", size)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, width):
    """Greedy word wrap into lines no wider than width."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, width, max_lines):
    """Wrap, then cap at max_lines with an ellipsis if anything was cut."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and text_w(draw, last + " \u2026", fnt) > width:
        last = last[:-1].rstrip()
    lines[-1] = last + " \u2026"
    return lines


def draw_block(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def one_line(draw, text, fnt, width):
    """Truncate text with an ellipsis so it fits on one line."""
    if text_w(draw, text, fnt) <= width:
        return text
    cut = text
    while cut and text_w(draw, cut + "\u2026", fnt) > width:
        cut = cut[:-1].rstrip()
    return cut + "\u2026"


# ------------------------------------------------------------------ data

TITLE = "THE WORLD IN ONE DAY"
DATE_LINE = "Friday, 4 December 2026"
SUB_LINE = "31 stories  \u00b7  6 continents  \u00b7  25 sources"
BANNER = ("KYIV MOURNS 13   \u00b7   US PAYROLLS SHRINK BY 6,000   "
          "\u00b7   SYDNEY HITS 41.7 \u00b0C")

TIMELINE = [
    ("DAWN", "03:05", "Riyadh intercept"),
    ("MORNING", "07:01", "Kyiv mourning"),
    ("MIDDAY", "12:55", "Falcon 9 CHORUS liftoff"),
    ("AFTERNOON", "13:30", "US payrolls: \u20136,000"),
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

# (number, tag, headline, summary, why it matters, source, status)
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

# AND ALSO briefs: (tag, one-line text with source). The last four are
# the v5 additions, each verified against the named source (NEWS.md).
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
    ("DIPLOMACY", "Iran's president says Tehran is ready for dialogue with the US. (Reuters)"),
    ("HEALTH", "Pakistan confirms its 12th polio case of 2026, a boy aged five in Bannu. (Xinhua)"),
    ("MIGRATION", "A primary-school-age girl dies in a Channel small-boat crossing. (BBC)"),
    ("ECONOMY", "Mozambique says Paris Club debt-relief talks are at an advanced stage. (Reuters)"),
]

# (story number, longitude, latitude) for the map pins
PINS = [
    (1, 30.5, 50.4), (2, 56.5, 26.5), (3, 77.2, 28.6),
    (4, 125.7, 39.0), (5, 12.5, 41.9), (6, 151.2, -33.9),
    (7, -77.0, 38.9), (8, -76.9, 39.0), (9, 6.1, 46.2),
    (10, 145.0, -37.8), (11, -0.1, 51.5), (12, 34.5, 31.5),
    (13, 34.0, 61.5),
]

# Simplified continent outlines as (lon, lat) polygons, drawn by hand
# to read as a world map at small size; schematic, not surveyed.
CONTINENTS = [
    # North America
    [(-166, 64), (-150, 70), (-135, 69), (-120, 70), (-105, 68),
     (-92, 66), (-85, 69), (-80, 73), (-76, 68), (-68, 58), (-60, 52),
     (-56, 47), (-66, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32),
     (-81, 25), (-84, 30), (-89, 29), (-94, 29), (-97, 26), (-97, 20),
     (-94, 17), (-90, 21), (-87, 21), (-86, 13), (-83, 9), (-79, 9),
     (-83, 15), (-88, 14), (-92, 15), (-97, 16), (-102, 18), (-105, 20),
     (-110, 23), (-114, 29), (-117, 33), (-122, 37), (-124, 43),
     (-124, 48), (-130, 55), (-140, 60), (-152, 58), (-162, 58)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-51, 4), (-50, 0),
     (-44, -3), (-35, -8), (-39, -13), (-39, -18), (-41, -23),
     (-48, -26), (-52, -33), (-58, -35), (-62, -39), (-65, -41),
     (-65, -45), (-67, -50), (-69, -54), (-71, -54), (-74, -50),
     (-73, -44), (-73, -37), (-72, -30), (-70, -20), (-70, -18),
     (-75, -15), (-77, -12), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (3, 37), (10, 37), (11, 34), (20, 32), (30, 31),
     (32, 31), (34, 28), (35, 24), (38, 20), (40, 15), (43, 12),
     (48, 11), (51, 12), (51, 10), (48, 5), (42, -2), (40, -8),
     (40, -15), (36, -20), (35, -24), (33, -27), (28, -33), (25, -34),
     (20, -35), (18, -33), (17, -28), (15, -22), (13, -17), (12, -10),
     (13, -5), (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8),
     (-17, 15), (-16, 21), (-15, 25), (-10, 31)],
    # Europe (schematic; overlaps Asia in Russia, same fill)
    [(-9, 36), (-9, 43), (-2, 44), (-1, 47), (-5, 48), (-2, 50),
     (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (6, 59), (5, 61),
     (10, 64), (14, 67), (18, 69), (25, 71), (31, 70), (33, 67),
     (36, 65), (36, 61), (34, 58), (31, 57), (28, 58), (24, 58),
     (21, 56), (24, 54), (28, 54), (32, 53), (34, 50), (33, 47),
     (31, 46), (28, 45), (24, 45), (23, 42), (23, 37), (19, 40),
     (18, 40), (16, 38), (15, 40), (13, 42), (12, 44), (8, 44),
     (3, 43), (0, 39), (-2, 37), (-6, 36)],
    # Britain
    [(-5, 50), (-1, 51), (1, 52), (0, 54), (-2, 57), (-5, 58),
     (-7, 56), (-5, 54), (-5, 52)],
    # Asia
    [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73),
     (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72),
     (150, 70), (160, 70), (170, 67), (178, 65), (172, 61), (162, 60),
     (158, 52), (156, 51), (150, 59), (143, 54), (141, 50), (140, 46),
     (137, 44), (132, 43), (130, 42), (129, 40), (126, 38), (122, 37),
     (120, 34), (121, 31), (122, 29), (118, 25), (114, 22), (110, 20),
     (108, 17), (109, 13), (107, 9), (104, 8), (103, 5), (100, 6),
     (98, 10), (97, 15), (94, 17), (92, 21), (89, 22), (87, 21),
     (85, 19), (82, 16), (80, 13), (77, 8), (75, 11), (73, 16),
     (72, 19), (70, 21), (68, 23), (66, 25), (61, 25), (57, 26),
     (56, 27), (52, 26), (50, 29), (48, 30), (50, 24), (55, 24),
     (59, 22), (58, 20), (55, 17), (52, 15), (45, 12), (43, 12),
     (40, 15), (38, 21), (35, 28), (34, 31), (36, 36), (30, 36),
     (27, 37), (30, 41), (33, 42), (38, 41), (41, 41), (44, 42),
     (47, 42), (50, 44), (48, 47), (46, 51), (50, 51), (52, 55),
     (55, 58), (58, 62), (62, 66), (66, 69)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (136, -35), (138, -36),
     (140, -38), (144, -38), (147, -38), (150, -37), (151, -34),
     (153, -30), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -15), (142, -11), (141, -13), (141, -17), (139, -18),
     (136, -15), (136, -12), (133, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (114, -22)],
]

DATE_CHECK = (
    "DATE CHECK \u2014 NOT 4 DECEMBER, LEFT OUT: Gonz\u00e1lez lands in Caracas "
    "(3 Dec) \u00b7 Bitcoin's 14% plunge (3 Dec) \u00b7 Nepal's flood-death "
    "declaration (3 Dec) \u00b7 Papua unrest since 1 Dec \u00b7 Trump signs "
    "permitting law (3 Dec) \u00b7 Nvidia chips testimony (3 Dec) \u00b7 NSA "
    "encryption warning (2\u20133 Dec). Above: Friday 4 December's news. "
    "Claims not verified are marked CLAIM. Illustrations are original "
    "artwork. Full source list: NEWS.md."
)
FOOTER = ("THE WORLD IN ONE DAY  \u00b7  Friday, 4 December 2026  \u00b7  Sources: "
          "Reuters, AP, BBC, NHS England, RBI, KCNA, BLS, SAWS, UN News and "
          "others \u2014 see NEWS.md")


# ---------------------------------------------------------- illustrations
# Bold flat-vector scenes, each built around one large focal metaphor
# that reads at a glance: golden domes and mourning candles, a naval
# mine beside a tanker, a judge's gavel, a virus particle, a price
# tag, a thermometer. Drawn inside the card's picture box (x, y, w, h)
# with coordinates as fractions of the box, so one function serves
# the big cards (about 315x88) and the small cards (about 184x46).

import math

CREAM = (250, 248, 240)
DOME_BLUE = (58, 110, 160)
PINE = (44, 92, 60)
WOOD = (110, 78, 48)
GREY = (90, 85, 75)
DARK = (38, 44, 52)


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad_sky(d, x, y, w, h, top, bottom, bands=14):
    for i in range(bands):
        colour = _lerp(top, bottom, i / (bands - 1))
        y0 = y + h * i / bands
        y1 = y + h * (i + 1) / bands + 1
        d.rectangle([x, y0, x + w, y1], fill=colour)


def shadow(d, cx, cy, rx, ry, colour=(0, 0, 0)):
    # flat translucent-looking shadow: a muted ellipse under the subject
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=colour)


def sun_with_rays(d, cx, cy, r, colour, ray_colour=None):
    ray_colour = ray_colour or colour
    for k in range(12):
        a = math.radians(k * 30)
        x1, y1 = cx + math.cos(a) * r * 1.18, cy + math.sin(a) * r * 1.18
        x2, y2 = cx + math.cos(a) * r * 1.55, cy + math.sin(a) * r * 1.55
        d.line([(x1, y1), (x2, y2)], fill=ray_colour, width=max(2, int(r / 6)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62],
              fill=_lerp(colour, WHITE, 0.35))


def onion_dome(d, cx, base_y, r, colour):
    """Gold onion dome with a highlight facet and a cross."""
    d.ellipse([cx - r, base_y - r, cx + r, base_y + r], fill=colour)
    d.polygon([(cx - r, base_y - r * 0.35), (cx + r, base_y - r * 0.35),
               (cx, base_y - r * 1.8)], fill=colour)
    d.ellipse([cx - r * 0.55, base_y - r * 0.75, cx - r * 0.05,
               base_y - r * 0.1], fill=_lerp(colour, WHITE, 0.45))
    top = base_y - r * 1.8
    d.line([(cx, top - r * 0.42), (cx, top)], fill=colour, width=2)
    d.line([(cx - r * 0.16, top - r * 0.30), (cx + r * 0.16, top - r * 0.30)],
           fill=colour, width=2)


def ill_kyiv(d, x, y, w, h):
    """Golden domes, flags at half-mast, mourning candles."""
    grad_sky(d, x, y, w, h, (168, 200, 228), (240, 228, 200))
    sun_with_rays(d, x + w * 0.88, y + h * 0.24, h * 0.13, (244, 200, 110))
    # cathedral: white walls, arched windows, blue roof band
    cx, cw = x + w * 0.30, w * 0.40
    d.rectangle([cx, y + h * 0.52, cx + cw, y + h], fill=CREAM)
    d.rectangle([cx, y + h * 0.46, cx + cw, y + h * 0.54], fill=DOME_BLUE)
    for i in range(3):
        wx = cx + cw * (0.14 + i * 0.30)
        d.rectangle([wx, y + h * 0.62, wx + cw * 0.14, y + h * 0.86],
                    fill=(70, 100, 140))
        d.pieslice([wx, y + h * 0.56, wx + cw * 0.14, y + h * 0.68],
                   180, 360, fill=(70, 100, 140))
    onion_dome(d, cx + cw / 2, y + h * 0.46, h * 0.19, GOLD)
    for fx in (0.16, 0.74):  # side chapels with smaller domes
        sx, sw = x + w * fx, w * 0.13
        d.rectangle([sx, y + h * 0.66, sx + sw, y + h], fill=CREAM)
        onion_dome(d, sx + sw / 2, y + h * 0.66, h * 0.11, GOLD)
    # flagpoles with Ukrainian flags at half-mast
    for fx in (0.07, 0.90):
        px = x + w * fx
        d.line([(px, y + h * 0.18), (px, y + h)], fill=GREY, width=2)
        fy = y + h * 0.38  # half-mast
        d.rectangle([px, fy, px + w * 0.055, fy + h * 0.09],
                    fill=(58, 110, 190))
        d.rectangle([px, fy + h * 0.09, px + w * 0.055, fy + h * 0.18],
                    fill=(244, 200, 60))
    # pines at the edges
    for fx in (0.005, 0.955):
        tx = x + w * fx
        d.polygon([(tx, y + h), (tx + w * 0.022, y + h * 0.52),
                   (tx + w * 0.045, y + h)], fill=PINE)
    # mourning candles along the foreground
    for i in range(9):
        kx = x + w * (0.16 + i * 0.085)
        kh = h * (0.10 + (i % 3) * 0.025)
        d.rectangle([kx, y + h - kh, kx + w * 0.018, y + h],
                    fill=(252, 246, 230), outline=(200, 180, 150))
        fx_, fy_ = kx + w * 0.009, y + h - kh
        d.ellipse([fx_ - 3, fy_ - 7, fx_ + 3, fy_], fill=(250, 170, 60))
        d.ellipse([fx_ - 1.5, fy_ - 5, fx_ + 1.5, fy_], fill=(252, 220, 130))


def ill_hormuz(d, x, y, w, h):
    """A tanker and a huge naval mine in the strait at dusk."""
    grad_sky(d, x, y, w, h, (240, 180, 110), (250, 220, 170))
    sun_with_rays(d, x + w * 0.50, y + h * 0.34, h * 0.16, (238, 140, 60))
    sea = y + h * 0.58
    d.rectangle([x, sea, x + w, y + h], fill=(38, 96, 120))
    d.rectangle([x, sea + h * 0.22, x + w, y + h], fill=(28, 72, 102))
    # sun path on the water
    for i, fy in enumerate((0.64, 0.74, 0.85, 0.95)):
        half = w * (0.03 + i * 0.012)
        d.line([(x + w * 0.50 - half, y + h * fy),
                (x + w * 0.50 + half, y + h * fy)],
               fill=(250, 190, 110), width=2)
    for fy in (0.68, 0.82, 0.93):
        d.line([(x + 4, y + h * fy), (x + w * 0.30, y + h * fy)],
               fill=(170, 205, 218), width=1)
        d.line([(x + w * 0.72, y + h * fy), (x + w - 4, y + h * fy)],
               fill=(170, 205, 218), width=1)
    # headlands framing the strait
    d.polygon([(x, sea), (x + w * 0.10, y + h * 0.40), (x + w * 0.17, sea)],
              fill=(96, 84, 70))
    d.polygon([(x + w * 0.85, sea), (x + w * 0.93, y + h * 0.44),
               (x + w, sea)], fill=(96, 84, 70))
    # big tanker, left of centre
    hx, hw, hy = x + w * 0.13, w * 0.40, y + h * 0.50
    d.polygon([(hx, hy), (hx + hw, hy), (hx + hw - 10, hy + h * 0.16),
               (hx + 10, hy + h * 0.16)], fill=(110, 34, 36))
    d.rectangle([hx, hy, hx + hw, hy + h * 0.045], fill=(70, 24, 26))
    for i, colour in enumerate(((46, 125, 123), (232, 161, 58),
                                (58, 110, 160))):  # deck containers
        d.rectangle([hx + hw * (0.06 + i * 0.17), hy - h * 0.10,
                     hx + hw * (0.20 + i * 0.17), hy], fill=colour)
    d.rectangle([hx + hw * 0.62, hy - h * 0.20, hx + hw * 0.82, hy],
                fill=CREAM)  # bridge block
    d.rectangle([hx + hw * 0.62, hy - h * 0.20, hx + hw * 0.82,
                 hy - h * 0.15], fill=(70, 100, 140))
    d.rectangle([hx + hw * 0.84, hy - h * 0.16, hx + hw * 0.92, hy],
                fill=RED)  # funnel
    for i, r in enumerate((3, 4, 6)):  # smoke
        sx, sy = hx + hw * 0.88 + i * 5, hy - h * 0.20 - i * 7
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 138, 132))
    # wake
    d.polygon([(hx + 6, hy + h * 0.16), (hx - w * 0.05, y + h * 0.78),
               (hx + hw * 0.3, hy + h * 0.16)], fill=(120, 175, 195))
    # HUGE naval mine, right foreground
    mx, my, mr = x + w * 0.74, y + h * 0.62, h * 0.30
    shadow(d, mx, y + h * 0.94, mr * 1.15, h * 0.045, (22, 58, 82))
    for k in range(8):  # spikes with horn tips
        a = math.radians(k * 45 + 12)
        x1, y1 = mx + math.cos(a) * mr * 0.82, my + math.sin(a) * mr * 0.82
        x2, y2 = mx + math.cos(a) * mr * 1.28, my + math.sin(a) * mr * 1.28
        d.line([(x1, y1), (x2, y2)], fill=DARK, width=max(3, int(h / 22)))
        d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=DARK)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(52, 60, 70),
              outline=DARK, width=2)
    d.ellipse([mx - mr * 0.62, my - mr * 0.78, mx - mr * 0.05,
               my - mr * 0.18], fill=(110, 122, 136))  # highlight facet
    d.line([(mx, my + mr * 0.9), (mx - 4, y + h * 0.96)], fill=DARK, width=2)
    for rr in (mr * 1.25, mr * 1.6):  # splash rings
        d.arc([mx - rr, y + h * 0.90 - rr * 0.18, mx + rr,
               y + h * 0.90 + rr * 0.18], 15, 165, fill=(190, 218, 228),
              width=2)
    # small tanker turning away, far right
    sx, sw, sy = x + w * 0.90, w * 0.09, y + h * 0.54
    d.polygon([(sx, sy), (sx + sw, sy), (sx + sw - 4, sy + h * 0.08),
               (sx + 4, sy + h * 0.08)], fill=(110, 34, 36))
    d.rectangle([sx + sw * 0.55, sy - h * 0.09, sx + sw * 0.8, sy],
                fill=CREAM)


def ill_india(d, x, y, w, h):
    """Central-bank facade, sweeping rising arrow, percent badge."""
    grad_sky(d, x, y, w, h, (170, 205, 235), (240, 230, 205))
    sun_with_rays(d, x + w * 0.08, y + h * 0.20, h * 0.11, (244, 200, 110))
    bx, bw = x + w * 0.20, w * 0.58
    top = y + h * 0.40
    # side wings
    for wx in (bx - w * 0.09, bx + bw):
        d.rectangle([wx, y + h * 0.58, wx + w * 0.09, y + h], fill=(238, 232, 216))
        d.polygon([(wx - 2, y + h * 0.58), (wx + w * 0.09 + 2, y + h * 0.58),
                   (wx + w * 0.045, y + h * 0.48)], fill=DOME_BLUE)
    # pediment with emblem
    d.polygon([(bx - 4, top), (bx + bw + 4, top), (bx + bw / 2, top - h * 0.26)],
              fill=DOME_BLUE)
    d.ellipse([bx + bw / 2 - h * 0.07, top - h * 0.20, bx + bw / 2 + h * 0.07,
               top - h * 0.06], fill=GOLD)
    d.rectangle([bx, top, bx + bw, y + h], fill=CREAM)
    for i in range(6):  # columns with capitals and shading
        cx = bx + bw * (0.06 + i * 0.165)
        d.rectangle([cx, top + 4, cx + w * 0.035, y + h - h * 0.14],
                    fill=(222, 212, 188))
        d.rectangle([cx + w * 0.022, top + 4, cx + w * 0.035,
                     y + h - h * 0.14], fill=(198, 186, 160))
        d.rectangle([cx - 2, top + 2, cx + w * 0.035 + 2, top + 6],
                    fill=(198, 186, 160))
    d.rectangle([bx + bw / 2 - w * 0.035, y + h * 0.66,
                 bx + bw / 2 + w * 0.035, y + h - h * 0.14], fill=WOOD)
    for i in range(3):  # steps
        sy = y + h - h * 0.14 + i * 4
        d.rectangle([bx - 8 - i * 5, sy, bx + bw + 8 + i * 5, sy + 3],
                    fill=(180, 170, 150))
    # sweeping rising arrow across the facade
    pts = [(x + w * 0.16, y + h * 0.86), (x + w * 0.40, y + h * 0.62),
           (x + w * 0.58, y + h * 0.70), (x + w * 0.82, y + h * 0.30)]
    d.line(pts, fill=(24, 130, 76), width=max(4, int(h / 16)), joint="curve")
    d.polygon([(x + w * 0.82, y + h * 0.30), (x + w * 0.735, y + h * 0.30),
               (x + w * 0.80, y + h * 0.44)], fill=(24, 130, 76))
    # percent badge, top right
    px, py, pr = x + w * 0.90, y + h * 0.24, h * 0.20
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=RED, outline=WHITE,
              width=2)
    fnt = sans_bold(int(pr * 1.25))
    tw = text_w(d, "%", fnt)
    d.text((px - tw / 2, py - pr * 0.72), "%", font=fnt, fill=WHITE)


def ill_kim(d, x, y, w, h):
    """The special train, filling the frame, mountains behind."""
    grad_sky(d, x, y, w, h, (180, 205, 230), (240, 232, 210))
    d.polygon([(x, y + h * 0.78), (x + w * 0.24, y + h * 0.18),
               (x + w * 0.48, y + h * 0.78)], fill=(130, 150, 170))
    d.polygon([(x + w * 0.20, y + h * 0.30), (x + w * 0.24, y + h * 0.18),
               (x + w * 0.28, y + h * 0.30)], fill=WHITE)  # snow cap
    d.polygon([(x + w * 0.40, y + h * 0.78), (x + w * 0.66, y + h * 0.30),
               (x + w * 0.96, y + h * 0.78)], fill=(108, 130, 150))
    rail = y + h * 0.88
    for i in range(14):  # sleepers
        sx = x + w * (0.02 + i * 0.072)
        d.rectangle([sx, rail + 2, sx + w * 0.035, rail + 5], fill=WOOD)
    d.line([(x, rail), (x + w, rail)], fill=DARK, width=2)
    # train body: locomotive plus two cars, gold stripe, lit windows
    body_y, body_h = y + h * 0.34, h * 0.44
    cx = x + w * 0.03
    for ci, cw_frac in enumerate((0.34, 0.29, 0.29)):
        cw = w * cw_frac
        d.rectangle([cx, body_y, cx + cw, body_y + body_h],
                    fill=(32, 78, 58), outline=(20, 52, 38))
        d.rectangle([cx, body_y, cx + cw, body_y + body_h * 0.16],
                    fill=(24, 62, 46))
        d.rectangle([cx, body_y + body_h * 0.78, cx + cw, body_y + body_h],
                    fill=GOLD)
        for j in range(4):
            wx = cx + cw * (0.07 + j * 0.24)
            d.rectangle([wx, body_y + body_h * 0.26, wx + cw * 0.15,
                         body_y + body_h * 0.62], fill=(252, 232, 170))
        for wx in (cx + cw * 0.18, cx + cw * 0.55, cx + cw * 0.85):
            r = h * 0.085
            d.ellipse([wx - r, rail - r * 1.6, wx + r, rail + r * 0.4],
                      fill=DARK)
            d.ellipse([wx - r * 0.4, rail - r, wx + r * 0.4, rail - r * 0.2],
                      fill=(150, 155, 160))
        cx += cw + 3
    # red flag and steam
    fx = x + w * 0.15
    d.line([(fx, body_y - h * 0.24), (fx, body_y)], fill=DARK, width=2)
    d.polygon([(fx, body_y - h * 0.24), (fx + w * 0.07, body_y - h * 0.17),
               (fx, body_y - h * 0.10)], fill=RED)
    for i, r in enumerate((3, 4, 5)):
        sx, sy = x + w * (0.30 + i * 0.05), y + h * (0.22 - i * 0.05)
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(245, 245, 242))


def ill_italy(d, x, y, w, h):
    """Halted train behind a row of big picket signs."""
    grad_sky(d, x, y, w, h, (185, 210, 232), (240, 232, 210))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(176, 166, 146))
    # train
    ty = y + h * 0.16
    d.rectangle([x + w * 0.03, ty, x + w * 0.97, y + h * 0.66],
                fill=CREAM, outline=GREY)
    d.rectangle([x + w * 0.03, ty, x + w * 0.97, ty + h * 0.10],
                fill=(90, 110, 130))
    d.rectangle([x + w * 0.03, ty + h * 0.34, x + w * 0.97, ty + h * 0.46],
                fill=RED)
    for i in range(6):
        wx = x + w * (0.07 + i * 0.15)
        d.rectangle([wx, ty + h * 0.14, wx + w * 0.09, ty + h * 0.30],
                    fill=(120, 155, 185))
    # three picket signs in front
    for i, fx in enumerate((0.20, 0.47, 0.74)):
        sx = x + w * fx
        board_w, board_h = w * 0.20, h * 0.42
        by = y + h * (0.30 + (i % 2) * 0.06)
        d.line([(sx, by + board_h), (sx, y + h * 0.98)], fill=WOOD, width=3)
        d.rectangle([sx - board_w / 2, by, sx + board_w / 2, by + board_h],
                    fill=WHITE, outline=RED, width=2)
        for j in range(3):  # bold red bars as placard text
            ly = by + board_h * (0.22 + j * 0.28)
            d.line([(sx - board_w * 0.36, ly),
                    (sx + board_w * (0.36 if j < 2 else 0.12), ly)],
                   fill=RED, width=max(2, int(h / 18)))
        # small red pennant on the middle sign
        if i == 1:
            d.polygon([(sx, by - h * 0.16), (sx + w * 0.07, by - h * 0.09),
                       (sx, by - h * 0.02)], fill=RED)
            d.line([(sx, by - h * 0.16), (sx, by)], fill=WOOD, width=2)


def ill_sydney(d, x, y, w, h):
    """Blazing sun and a thermometer at 41.7."""
    grad_sky(d, x, y, w, h, (252, 214, 130), (250, 236, 190))
    sun_with_rays(d, x + w * 0.80, y + h * 0.34, h * 0.30, (240, 140, 40),
                  (244, 170, 70))
    d.rectangle([x, y + h * 0.66, x + w, y + h * 0.84], fill=(40, 110, 155))
    for fy in (0.71, 0.78):
        d.line([(x + w * 0.30, y + h * fy), (x + w - 4, y + h * fy)],
               fill=(205, 230, 240), width=1)
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(240, 216, 160))
    # thermometer, left: glass tube, red mercury near the top, bulb
    tx = x + w * 0.20
    tube_w = max(7, w * 0.045)
    top, bulb_cy = y + h * 0.08, y + h * 0.80
    d.rounded_rectangle([tx - tube_w / 2, top, tx + tube_w / 2, bulb_cy],
                        radius=tube_w / 2, fill=WHITE, outline=GREY, width=1)
    merc_top = y + h * 0.20
    d.rectangle([tx - tube_w * 0.28, merc_top, tx + tube_w * 0.28, bulb_cy],
                fill=RED)
    br = h * 0.13
    d.ellipse([tx - br, bulb_cy - br * 0.4, tx + br, bulb_cy + br * 1.6],
              fill=RED, outline=GREY)
    for i in range(4):  # tick marks
        ty = top + (bulb_cy - top) * (0.15 + i * 0.22)
        d.line([(tx + tube_w / 2 + 2, ty), (tx + tube_w / 2 + 7, ty)],
               fill=DARK, width=1)
    fnt = sans_bold(max(11, int(h * 0.30)))
    d.text((tx + tube_w, y + h * 0.10), "41.7\u00b0", font=fnt, fill=RED)
    # lifeguard tower on the sand
    lx = x + w * 0.52
    for px in (lx, lx + w * 0.09):
        d.line([(px, y + h * 0.62), (px, y + h * 0.96)], fill=WOOD, width=2)
    d.polygon([(lx - 4, y + h * 0.62), (lx + w * 0.09 + 4, y + h * 0.62),
               (lx + w * 0.045, y + h * 0.46)], fill=GOLD)
    d.rectangle([lx, y + h * 0.62, lx + w * 0.09, y + h * 0.72], fill=CREAM)


def ill_jobs(d, x, y, w, h):
    """Bar chart with a huge plunging red arrow."""
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    for fy in (0.22, 0.44, 0.66, 0.88):
        d.line([(x + w * 0.06, y + h * fy), (x + w * 0.97, y + h * fy)],
               fill=(222, 212, 188), width=1)
    base = y + h * 0.66
    d.line([(x + w * 0.06, base), (x + w * 0.97, base)], fill=DARK, width=2)
    bars = [(0.09, 0.34), (0.26, 0.46), (0.43, 0.40), (0.60, 0.52)]
    for fx, fh in bars:
        bx = x + w * fx
        d.rectangle([bx, base - h * fh, bx + w * 0.12, base], fill=TEAL)
        d.rectangle([bx, base - h * fh, bx + w * 0.12, base - h * fh + 3],
                    fill=_lerp(TEAL, WHITE, 0.35))
    bx = x + w * 0.77  # last bar below the line
    d.rectangle([bx, base, bx + w * 0.12, base + h * 0.24], fill=RED)
    # huge plunging arrow over the chart
    pts = [(x + w * 0.08, y + h * 0.16), (x + w * 0.42, y + h * 0.38),
           (x + w * 0.60, y + h * 0.30), (x + w * 0.90, y + h * 0.82)]
    d.line(pts, fill=RED, width=max(4, int(h / 11)), joint="curve")
    d.polygon([(x + w * 0.90, y + h * 0.82), (x + w * 0.79, y + h * 0.80),
               (x + w * 0.87, y + h * 0.64)], fill=RED)


def ill_bolton(d, x, y, w, h):
    """A huge judge's gavel over its sounding block."""
    grad_sky(d, x, y, w, h, (185, 210, 232), (240, 232, 210))
    # courthouse behind, left
    bx, bw = x + w * 0.04, w * 0.44
    top = y + h * 0.34
    d.polygon([(bx, top), (bx + bw, top), (bx + bw / 2, top - h * 0.26)],
              fill=DOME_BLUE)
    d.rectangle([bx, top, bx + bw, y + h], fill=CREAM)
    for i in range(3):
        cx = bx + bw * (0.12 + i * 0.32)
        d.rectangle([cx, top + 3, cx + w * 0.035, y + h - h * 0.10],
                    fill=(214, 204, 180))
    d.rectangle([bx - 3, y + h - h * 0.10, bx + bw + 3, y + h - h * 0.05],
                fill=(180, 170, 150))
    # sounding block
    shadow(d, x + w * 0.72, y + h * 0.95, w * 0.20, h * 0.05, (200, 190, 165))
    d.ellipse([x + w * 0.56, y + h * 0.80, x + w * 0.88, y + h * 0.96],
              fill=(96, 62, 36))
    d.ellipse([x + w * 0.56, y + h * 0.76, x + w * 0.88, y + h * 0.92],
              fill=(130, 86, 50))
    d.ellipse([x + w * 0.63, y + h * 0.79, x + w * 0.81, y + h * 0.89],
              fill=(160, 110, 66))
    # gavel: handle diagonal, head with gold bands, raised above block
    hx0, hy0 = x + w * 0.46, y + h * 0.88   # handle end (lower left)
    hx1, hy1 = x + w * 0.68, y + h * 0.40   # head centre
    d.line([(hx0, hy0), (hx1, hy1)], fill=(130, 86, 50),
           width=max(5, int(h / 9)))
    d.ellipse([hx0 - 4, hy0 - 4, hx0 + 4, hy0 + 4], fill=(96, 62, 36))
    # head: barrel across the handle direction
    ang = math.atan2(hy1 - hy0, hx1 - hx0) + math.pi / 2
    hl, hr = h * 0.34, h * 0.17  # half-length, radius of the barrel
    ex, ey = math.cos(ang) * hl, math.sin(ang) * hl
    d.line([(hx1 - ex, hy1 - ey), (hx1 + ex, hy1 + ey)],
           fill=(110, 72, 42), width=int(hr * 2))
    for t in (-0.72, 0.0, 0.72):  # gold bands / end caps
        gx, gy = hx1 + ex * t, hy1 + ey * t
        d.line([(gx - math.cos(ang + math.pi / 2) * hr,
                 gy - math.sin(ang + math.pi / 2) * hr),
                (gx + math.cos(ang + math.pi / 2) * hr,
                 gy + math.sin(ang + math.pi / 2) * hr)],
               fill=GOLD, width=max(3, int(h / 16)))
    # impact starburst where the gavel will land
    for k in range(6):
        a = math.radians(200 + k * 28)
        cx, cy = x + w * 0.72, y + h * 0.74
        d.line([(cx + math.cos(a) * h * 0.10, cy + math.sin(a) * h * 0.10),
                (cx + math.cos(a) * h * 0.20, cy + math.sin(a) * h * 0.20)],
               fill=GOLD, width=2)


def ill_chess(d, x, y, w, h):
    """King versus queen on a checkered board, a pawn toppled."""
    grad_sky(d, x, y, w, h, (240, 232, 210), (226, 214, 188))
    # board as a shallow trapezoid strip with perspective rows
    top_y, bot_y = y + h * 0.30, y + h * 0.98
    left_t, right_t = x + w * 0.16, x + w * 0.84
    left_b, right_b = x + w * 0.03, x + w * 0.97
    rows = 3
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0 = top_y + (bot_y - top_y) * t0
        y1 = top_y + (bot_y - top_y) * t1
        lx0 = left_t + (left_b - left_t) * t0
        rx0 = right_t + (right_b - right_t) * t0
        lx1 = left_t + (left_b - left_t) * t1
        rx1 = right_t + (right_b - right_t) * t1
        for c in range(8):
            colour = CREAM if (r + c) % 2 == 0 else (70, 82, 96)
            d.polygon([(lx0 + (rx0 - lx0) * c / 8, y0),
                       (lx0 + (rx0 - lx0) * (c + 1) / 8, y0),
                       (lx1 + (rx1 - lx1) * (c + 1) / 8, y1),
                       (lx1 + (rx1 - lx1) * c / 8, y1)], fill=colour)
    d.line([(left_b, bot_y), (right_b, bot_y)], fill=WOOD, width=3)

    def piece(cx, base_y, height, colour, crown, outline=None):
        bw = height * 0.34
        d.polygon([(cx - bw, base_y), (cx + bw, base_y),
                   (cx + bw * 0.45, base_y - height * 0.55),
                   (cx - bw * 0.45, base_y - height * 0.55)], fill=colour,
                  outline=outline)
        d.rectangle([cx - bw * 1.05, base_y - height * 0.10,
                     cx + bw * 1.05, base_y], fill=colour, outline=outline)
        d.ellipse([cx - bw * 0.62, base_y - height * 0.72,
                   cx + bw * 0.62, base_y - height * 0.48], fill=colour,
                  outline=outline)
        top = base_y - height * 0.72
        if crown == "cross":  # king
            if outline:  # wider dark cross under the pale one
                d.line([(cx, top - height * 0.30), (cx, top)], fill=outline,
                       width=max(5, int(height / 8)))
                d.line([(cx - height * 0.11, top - height * 0.20),
                        (cx + height * 0.11, top - height * 0.20)],
                       fill=outline, width=max(5, int(height / 8)))
            d.line([(cx, top - height * 0.30), (cx, top)], fill=colour,
                   width=max(3, int(height / 12)))
            d.line([(cx - height * 0.11, top - height * 0.20),
                    (cx + height * 0.11, top - height * 0.20)], fill=colour,
                   width=max(3, int(height / 12)))
        else:  # queen: crown points with balls
            for k in range(5):
                px = cx + (k - 2) * bw * 0.42
                d.polygon([(px - bw * 0.20, top), (px + bw * 0.20, top),
                           (px, top - height * 0.26)], fill=colour,
                          outline=outline)
                r = height * 0.055
                d.ellipse([px - r, top - height * 0.26 - r, px + r,
                           top - height * 0.26 + r], fill=colour,
                          outline=outline)

    shadow(d, x + w * 0.30, y + h * 0.94, w * 0.13, h * 0.05, (205, 192, 165))
    shadow(d, x + w * 0.70, y + h * 0.94, w * 0.13, h * 0.05, (205, 192, 165))
    piece(x + w * 0.30, y + h * 0.95, h * 0.88, WHITE, "cross",
          outline=(110, 104, 92))
    piece(x + w * 0.70, y + h * 0.95, h * 0.88, DARK, "crown")
    # toppled pawn between them
    px, py = x + w * 0.50, y + h * 0.90
    d.ellipse([px - h * 0.10, py - h * 0.10, px + h * 0.10, py + h * 0.10],
              fill=(120, 128, 138))
    d.polygon([(px + h * 0.06, py - h * 0.06), (px + h * 0.30, py + h * 0.05),
               (px + h * 0.06, py + h * 0.10)], fill=(120, 128, 138))


def ill_woolworths(d, x, y, w, h):
    """A huge crossed-out price tag and a shopping basket."""
    grad_sky(d, x, y, w, h, (185, 215, 235), (240, 234, 214))
    for i in range(7):  # awning stripes across the top
        colour = TEAL if i % 2 == 0 else WHITE
        d.rectangle([x + i * w / 7, y, x + (i + 1) * w / 7, y + h * 0.14],
                    fill=colour)
    d.rectangle([x, y + h * 0.14, x + w, y + h * 0.18], fill=(30, 100, 98))
    # huge price tag, tilted, left
    tx, ty = x + w * 0.07, y + h * 0.24
    tw, th = w * 0.40, h * 0.62
    d.polygon([(tx, ty), (tx + tw, ty), (tx + tw, ty + th),
               (tx + tw / 2, ty + th + h * 0.10), (tx, ty + th)],
              fill=(250, 220, 90), outline=(190, 150, 40), width=2)
    d.ellipse([tx + tw * 0.42, ty + th * 0.06, tx + tw * 0.58,
               ty + th * 0.22], fill=WHITE, outline=(190, 150, 40))
    fnt = sans_bold(max(14, int(h * 0.42)))
    pct_w = text_w(d, "%", fnt)
    d.text((tx + (tw - pct_w) / 2, ty + th * 0.26), "%", font=fnt,
           fill=(150, 110, 20))
    d.line([(tx + 3, ty + 3), (tx + tw - 3, ty + th - 3)], fill=RED,
           width=max(3, int(h / 14)))
    d.line([(tx + tw - 3, ty + 3), (tx + 3, ty + th - 3)], fill=RED,
           width=max(3, int(h / 14)))
    # shopping basket with groceries, right
    bx, bw = x + w * 0.56, w * 0.40
    by = y + h * 0.46
    # groceries poking out of the top
    d.polygon([(bx + bw * 0.16, by), (bx + bw * 0.30, by - h * 0.30),
               (bx + bw * 0.42, by)], fill=(232, 190, 120))  # baguette
    d.rectangle([bx + bw * 0.52, by - h * 0.26, bx + bw * 0.64, by],
                 fill=(46, 110, 80))  # bottle
    d.rectangle([bx + bw * 0.55, by - h * 0.34, bx + bw * 0.61,
                 by - h * 0.26], fill=(46, 110, 80))
    for gx in (0.72, 0.84):  # greens
        d.ellipse([bx + bw * gx, by - h * 0.22, bx + bw * (gx + 0.16),
                   by + h * 0.02], fill=(70, 160, 80))
    # basket body with slats and a handle
    d.polygon([(bx, by), (bx + bw, by), (bx + bw * 0.88, y + h * 0.96),
               (bx + bw * 0.12, y + h * 0.96)], fill=(200, 60, 60))
    for i in range(5):
        sx = bx + bw * (0.14 + i * 0.18)
        d.line([(sx, by + 3), (sx + bw * 0.02, y + h * 0.94)],
               fill=(160, 40, 40), width=2)
    d.rectangle([bx - 2, by - 3, bx + bw + 2, by + 3], fill=(160, 40, 40))
    d.arc([bx + bw * 0.18, by - h * 0.34, bx + bw * 0.82, by + h * 0.10],
          180, 360, fill=DARK, width=2)


def ill_flu(d, x, y, w, h):
    """A huge virus particle beside a hospital."""
    grad_sky(d, x, y, w, h, (195, 218, 232), (238, 234, 218))
    # hospital block, left
    bx, bw = x + w * 0.05, w * 0.40
    by = y + h * 0.30
    d.rectangle([bx, by, bx + bw, y + h], fill=CREAM, outline=GREY)
    d.rectangle([bx, by, bx + bw, by + h * 0.10], fill=DOME_BLUE)
    cx, cy = bx + bw / 2, by + h * 0.30
    cr = h * 0.085
    d.rectangle([cx - cr, cy - cr * 2.1, cx + cr, cy + cr * 2.1], fill=RED)
    d.rectangle([cx - cr * 2.1, cy - cr, cx + cr * 2.1, cy + cr], fill=RED)
    for i in range(3):
        wx = bx + bw * (0.10 + i * 0.32)
        d.rectangle([wx, by + h * 0.52, wx + bw * 0.20, by + h * 0.68],
                    fill=(120, 155, 185))
    d.rectangle([bx + bw / 2 - w * 0.035, y + h * 0.82,
                 bx + bw / 2 + w * 0.035, y + h], fill=WOOD)
    # huge virus particle, right
    vx, vy, vr = x + w * 0.72, y + h * 0.52, h * 0.34
    shadow(d, vx, y + h * 0.96, vr * 1.1, h * 0.05, (205, 198, 175))
    for k in range(12):  # spike stalks with knob ends
        a = math.radians(k * 30 + 8)
        x1, y1 = vx + math.cos(a) * vr * 0.85, vy + math.sin(a) * vr * 0.85
        x2, y2 = vx + math.cos(a) * vr * 1.30, vy + math.sin(a) * vr * 1.30
        d.line([(x1, y1), (x2, y2)], fill=(30, 130, 110),
               width=max(2, int(h / 20)))
        kr = h * 0.055
        d.ellipse([x2 - kr, y2 - kr, x2 + kr, y2 + kr], fill=(214, 84, 84))
    d.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], fill=(46, 160, 140),
              outline=(30, 130, 110), width=2)
    d.ellipse([vx - vr * 0.60, vy - vr * 0.72, vx - vr * 0.05,
               vy - vr * 0.15], fill=(120, 205, 190))  # highlight
    for fx, fy, fr in ((0.25, 0.30, 0.16), (-0.35, 0.42, 0.13),
                       (0.45, -0.28, 0.11), (-0.10, -0.45, 0.10)):
        r = vr * fr
        d.ellipse([vx + vr * fx - r, vy + vr * fy - r, vx + vr * fx + r,
                   vy + vr * fy + r], fill=(30, 130, 110))


def ill_gaza(d, x, y, w, h):
    """Tents standing in floodwater under driving rain."""
    grad_sky(d, x, y, w, h, (150, 168, 188), (185, 195, 205))
    for i in range(11):  # rain streaks
        rx = x + w * (0.04 + i * 0.092)
        d.line([(rx, y + h * 0.04), (rx - 5, y + h * 0.34)],
               fill=(215, 228, 238), width=1)
    ground = y + h * 0.72
    tents = ((0.03, (216, 196, 156)), (0.345, (178, 172, 156)),
             (0.66, (216, 196, 156)))
    for fx, colour in tents:
        tx, tw, th = x + w * fx, w * 0.31, h * 0.52
        d.polygon([(tx, ground), (tx + tw / 2, ground - th),
                   (tx + tw, ground)], fill=colour, outline=GREY)
        # shaded right face and seam lines
        d.polygon([(tx + tw / 2, ground - th), (tx + tw, ground),
                   (tx + tw / 2, ground)], fill=_lerp(colour, DARK, 0.18))
        d.line([(tx + tw * 0.25, ground - th * 0.5), (tx + tw * 0.25, ground)],
               fill=_lerp(colour, DARK, 0.25), width=1)
        # doorway flap
        d.polygon([(tx + tw * 0.40, ground), (tx + tw / 2, ground - th * 0.55),
                   (tx + tw * 0.60, ground)], fill=(70, 62, 52))
        # guy ropes
        d.line([(tx + tw / 2, ground - th), (tx - w * 0.02, ground)],
               fill=GREY, width=1)
        d.line([(tx + tw / 2, ground - th), (tx + tw + w * 0.02, ground)],
               fill=GREY, width=1)
    # floodwater with ripples and tent reflections
    d.rectangle([x, ground, x + w, y + h], fill=(62, 104, 138))
    for fx, colour in tents:
        tx, tw = x + w * fx, w * 0.31
        d.polygon([(tx + tw * 0.15, y + h), (tx + tw / 2, ground + h * 0.06),
                   (tx + tw * 0.85, y + h)],
                  fill=_lerp(colour, (62, 104, 138), 0.55))
    for i, fy in enumerate((0.80, 0.88, 0.96)):
        for j in range(4):
            rx = x + w * (0.05 + j * 0.26 + (i % 2) * 0.08)
            d.line([(rx, y + h * fy), (rx + w * 0.13, y + h * fy)],
                   fill=(190, 218, 232), width=1)
    # sandbags at the water's edge
    for i in range(6):
        sx = x + w * (0.06 + i * 0.16)
        d.ellipse([sx, ground - h * 0.07, sx + w * 0.11, ground + h * 0.03],
                  fill=(170, 152, 118), outline=(140, 124, 94))


def ill_finland(d, x, y, w, h):
    """Border fence and watchtower, barracks and crane behind."""
    grad_sky(d, x, y, w, h, (175, 205, 232), (238, 240, 242))
    d.rectangle([x, y + h * 0.74, x + w, y + h], fill=(240, 244, 248))
    # pines
    for fx in (0.02, 0.90):
        px, pw = x + w * fx, w * 0.085
        for tier in range(3):
            ty = y + h * (0.30 + tier * 0.16)
            spread = pw * (0.55 + tier * 0.28)
            d.polygon([(px + pw / 2 - spread, ty + h * 0.22),
                       (px + pw / 2, ty), (px + pw / 2 + spread, ty + h * 0.22)],
                      fill=PINE)
        d.rectangle([px + pw / 2 - 1, y + h * 0.72, px + pw / 2 + 1,
                     y + h * 0.82], fill=WOOD)
    # barracks and crane, mid-ground
    d.rectangle([x + w * 0.30, y + h * 0.56, x + w * 0.52, y + h * 0.74],
                fill=(150, 122, 88))
    d.polygon([(x + w * 0.30, y + h * 0.56), (x + w * 0.41, y + h * 0.44),
               (x + w * 0.52, y + h * 0.56)], fill=(118, 94, 64))
    for i in range(3):
        wx = x + w * (0.335 + i * 0.065)
        d.rectangle([wx, y + h * 0.62, wx + w * 0.035, y + h * 0.70],
                    fill=(252, 232, 170))
    cx = x + w * 0.60
    d.line([(cx, y + h * 0.14), (cx, y + h * 0.74)], fill=DARK, width=2)
    d.line([(cx, y + h * 0.14), (cx + w * 0.20, y + h * 0.14)], fill=DARK,
           width=2)
    d.line([(cx, y + h * 0.14), (cx - w * 0.06, y + h * 0.24)], fill=DARK,
           width=1)
    d.line([(cx + w * 0.17, y + h * 0.14), (cx + w * 0.17, y + h * 0.36)],
           fill=DARK, width=1)
    d.rectangle([cx + w * 0.14, y + h * 0.36, cx + w * 0.20, y + h * 0.44],
                fill=(150, 122, 88))
    # watchtower, left, with a searchlight beam
    tx = x + w * 0.13
    for lx in (tx, tx + w * 0.09):
        d.line([(lx, y + h * 0.38), (lx + (w * 0.02 if lx == tx else -w * 0.02),
                 y + h * 0.80)], fill=WOOD, width=2)
    d.line([(tx, y + h * 0.62), (tx + w * 0.09, y + h * 0.50)], fill=WOOD,
           width=1)
    d.rectangle([tx - w * 0.015, y + h * 0.24, tx + w * 0.105, y + h * 0.40],
                fill=(110, 88, 60), outline=DARK)
    d.rectangle([tx, y + h * 0.27, tx + w * 0.075, y + h * 0.35],
                fill=(252, 232, 170))
    d.polygon([(tx - w * 0.03, y + h * 0.24), (tx + w * 0.12, y + h * 0.24),
               (tx + w * 0.045, y + h * 0.13)], fill=(80, 62, 42))
    d.polygon([(tx + w * 0.09, y + h * 0.30), (x + w * 0.52, y + h * 0.52),
               (x + w * 0.52, y + h * 0.74)], fill=(252, 240, 190))
    # border fence across the foreground: posts, mesh, barbed wire
    fence_top, fence_bot = y + h * 0.66, y + h * 0.98
    for i in range(9):
        px = x + w * (0.03 + i * 0.1175)
        d.line([(px, fence_top - h * 0.06), (px, fence_bot)], fill=DARK,
               width=2)
    for fy in (0.70, 0.80, 0.90):
        d.line([(x + w * 0.02, y + h * fy), (x + w * 0.98, y + h * fy)],
               fill=(120, 130, 140), width=1)
    for i in range(16):  # diagonal mesh
        mx = x + w * (0.03 + i * 0.06)
        d.line([(mx, fence_top), (mx + w * 0.05, fence_bot)],
               fill=(150, 160, 170), width=1)
    for i in range(12):  # barbed-wire coils along the top
        wx = x + w * (0.05 + i * 0.082)
        r = h * 0.045
        d.ellipse([wx - r, fence_top - h * 0.10 - r, wx + r,
                   fence_top - h * 0.10 + r], outline=DARK, width=1)


ILLUSTRATIONS = {
    1: ill_kyiv, 2: ill_hormuz, 3: ill_india, 4: ill_kim,
    5: ill_italy, 6: ill_sydney, 7: ill_jobs, 8: ill_bolton,
    9: ill_chess, 10: ill_woolworths, 11: ill_flu, 12: ill_gaza,
    13: ill_finland,
}


def status_colour(status):
    if status == "CLAIM":
        return RED
    if status == "OFFICIAL":
        return TEAL
    return BLUE


# ----------------------------------------------------------------- layout

def section_label(d, x, y, text, right_text=None):
    fnt = sans_bold(11)
    d.rectangle([x, y, x + 4, y + 13], fill=RED)
    d.text((x + 10, y), text, font=fnt, fill=BLUE)
    if right_text:
        d.text((x + CW - text_w(d, right_text, fnt), y), right_text,
               font=fnt, fill=MUTED)
    return y + 16


def draw_card(d, card, x, y, w, h, big):
    num, tag, headline, summary, why, source, status = card
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD,
                        outline=LINE, width=1)
    pad = 8
    img_h = 88 if big else 46
    d.rounded_rectangle([x + pad, y + pad, x + w - pad, y + pad + img_h],
                        radius=4, fill=(232, 226, 208))
    ILLUSTRATIONS[num](d, x + pad, y + pad, w - 2 * pad, img_h)
    # number badge, top-left over the picture
    badge_r = 11 if big else 9
    bx, by = x + pad + badge_r + 2, y + pad + badge_r + 2
    d.ellipse([bx - badge_r, by - badge_r, bx + badge_r, by + badge_r],
              fill=RED, outline=WHITE, width=2)
    num_fnt = sans_bold(13 if big else 11)
    num_w = text_w(d, str(num), num_fnt)
    d.text((bx - num_w / 2, by - (8 if big else 7)), str(num),
           font=num_fnt, fill=WHITE)
    ty = y + pad + img_h + 4
    tag_fnt = sans_bold(10 if big else 8)
    d.text((x + pad, ty), tag, font=tag_fnt, fill=RED)
    # status pill, right-aligned on the tag line
    pill_fnt = sans_bold(8)
    pill_w = text_w(d, status, pill_fnt) + 10
    d.rounded_rectangle([x + w - pad - pill_w, ty - 1, x + w - pad, ty + 11],
                        radius=5, fill=status_colour(status))
    d.text((x + w - pad - pill_w + 5, ty), status, font=pill_fnt, fill=WHITE)
    ty += 13 if big else 11
    head_fnt = serif_bold(15 if big else 11)
    head_lines = fit(d, headline, head_fnt, w - 2 * pad, 2)
    ty = draw_block(d, head_lines, x + pad, ty, head_fnt, INK, 17 if big else 12)
    ty += 2
    sum_fnt = sans(11 if big else 9)
    sum_lines = fit(d, summary, sum_fnt, w - 2 * pad, 2)
    ty = draw_block(d, sum_lines, x + pad, ty, sum_fnt, INK, 12 if big else 10)
    ty += 2
    why_fnt = sans_italic(10 if big else 8)
    why_lines = fit(d, "Why: " + why, why_fnt, w - 2 * pad, 2)
    draw_block(d, why_lines, x + pad, ty, why_fnt, MUTED, 12 if big else 9)
    src_fnt = sans(9)
    d.text((x + pad, y + h - 13), "Source: " + source, font=src_fnt,
           fill=MUTED)


def draw_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(222, 235, 242),
                        outline=LINE, width=1)

    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (84 - lat) / 150 * h)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(168, 188, 198))
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE,
                  width=2)
        fnt = sans_bold(9)
        tw = text_w(d, str(num), fnt)
        d.text((px - tw / 2, py - 6), str(num), font=fnt, fill=WHITE)
    note = "Pins match story numbers"
    fnt = sans_italic(9)
    d.text((x + w - text_w(d, note, fnt) - 8, y + h - 14), note,
           font=fnt, fill=(70, 100, 120))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x = MARGIN
    y = 18
    # masthead: title left, date block right, rule below
    d.text((x, y), TITLE, font=serif_black(44), fill=INK)
    date_fnt = serif_bold(20)
    d.text((x + CW - text_w(d, DATE_LINE, date_fnt), y + 4), DATE_LINE,
           font=date_fnt, fill=BLUE)
    d.text((x + CW - text_w(d, SUB_LINE, sans_bold(12)), y + 30), SUB_LINE,
           font=sans_bold(12), fill=MUTED)
    y += 54
    d.rectangle([x, y, x + CW, y + 3], fill=INK)
    d.rectangle([x, y + 5, x + CW, y + 6], fill=GOLD)
    y += 12
    # banner strip
    banner_fnt = sans_bold(15)
    d.rounded_rectangle([x, y, x + CW, y + 26], radius=4, fill=BLUE)
    d.text((x + (CW - text_w(d, BANNER, banner_fnt)) / 2, y + 4), BANNER,
           font=banner_fnt, fill=WHITE)
    y += 32
    # timeline + IN NUMBERS strip
    strip_h = 56
    d.rounded_rectangle([x, y, x + CW, y + strip_h], radius=6, fill=CARD,
                        outline=LINE, width=1)
    tl_w = 560
    d.text((x + 10, y + 4), "THE DAY IN FIVE MOMENTS (UTC)",
           font=sans_bold(10), fill=BLUE)
    col_w = tl_w / len(TIMELINE)
    for i, (label, time, what) in enumerate(TIMELINE):
        cx = x + 10 + i * col_w
        d.ellipse([cx, y + 18, cx + 7, y + 25], fill=RED)
        d.text((cx + 11, y + 16), label, font=sans_bold(9), fill=MUTED)
        d.text((cx, y + 27), time, font=serif_bold(15), fill=INK)
        d.text((cx, y + 44), one_line(d, what, sans(8), col_w - 6),
               font=sans(8), fill=MUTED)
    num_x = x + tl_w + 16
    d.line([(x + tl_w + 4, y + 6), (x + tl_w + 4, y + strip_h - 6)],
           fill=LINE, width=1)
    d.text((num_x, y + 4), "IN NUMBERS", font=sans_bold(10), fill=BLUE)
    num_col_w = (CW - tl_w - 26) / 3
    for i, (value, label) in enumerate(NUMBERS):
        cx = num_x + (i % 3) * num_col_w
        cy = y + 18 + (i // 3) * 20
        d.text((cx, cy), value, font=serif_bold(13), fill=RED)
        d.text((cx, cy + 14), one_line(d, label, sans(7), num_col_w - 4),
               font=sans(7), fill=MUTED)
    y += strip_h + 10
    # three big cards
    gap = 8
    big_w = (CW - 2 * gap) // 3
    big_h = 212
    for i, card in enumerate(CARDS[:3]):
        draw_card(d, card, x + i * (big_w + gap), y, big_w, big_h, big=True)
    y += big_h + 8
    # ten small cards, five per row
    small_w = (CW - 4 * gap) // 5
    small_h = 148
    for row in range(2):
        for col in range(5):
            card = CARDS[3 + row * 5 + col]
            draw_card(d, card, x + col * (small_w + gap),
                      y + row * (small_h + 6), small_w, small_h, big=False)
    y += 2 * small_h + 6 + 8
    # map
    y = section_label(d, x, y, "WHERE IT HAPPENED")
    map_h = 84
    draw_map(d, x, y, CW, map_h)
    y += map_h + 8
    # AND ALSO briefs, two columns
    y = section_label(d, x, y, "AND ALSO", "18 more stories in brief")
    col_w = (CW - 16) // 2
    per_col = (len(ALSO) + 1) // 2
    tag_fnt = sans_bold(8)
    brief_fnt = sans(9)
    for i, (tag, text) in enumerate(ALSO):
        col, row = divmod(i, per_col)
        bx = x + col * (col_w + 16)
        by = y + row * 12
        d.text((bx, by), tag, font=tag_fnt, fill=RED)
        d.text((bx + 62, by), one_line(d, text, brief_fnt, col_w - 62),
               font=brief_fnt, fill=INK)
    y += per_col * 12 + 8
    # DATE CHECK box
    check_fnt = sans(9)
    check_lines = fit(d, DATE_CHECK, check_fnt, CW - 20, 4)
    box_h = len(check_lines) * 11 + 10
    d.rounded_rectangle([x, y, x + CW, y + box_h], radius=6,
                        fill=(240, 234, 218), outline=LINE, width=1)
    draw_block(d, check_lines, x + 10, y + 5, check_fnt, MUTED, 11)
    y += box_h + 4
    # footer
    d.text((x, y), one_line(d, FOOTER, sans(9), CW), font=sans(9), fill=MUTED)
    bottom = y + 11
    print(f"layout bottom={bottom} of {H}")
    if bottom > H - 8:
        raise SystemExit(f"layout overflows: bottom {bottom} > {H - 8}")
    return img


def main():
    img = render()
    out = HERE / "entry.png"
    img.save(out, "PNG")
    data = out.read_bytes()
    print(f"wrote {out} {len(data)} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
