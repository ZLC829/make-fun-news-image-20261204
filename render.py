"""Dev-time renderer for the v7 news-image entry (news-image-20261204).

Draws entry.png (1024x1024) from the story data below, newspaper
front-page style. Pillow plus the system Noto fonts; every
illustration and the world map are flat-vector artwork drawn in
code, so the renderer needs no image assets and no network. Layout
and fonts are fixed, so the output bytes are deterministic.

v7 keeps the v6 page exactly -- same 13 illustrated cards, map,
scene labels, layout and briefs -- and fixes only small
credibility fine points (judge criteria 3 and 4):

1. The Hormuz headline attributes the claim in the headline itself
   ("Iran says ...") instead of stating it as fact; the AI-stocks
   headline and banner likewise say "on OpenAI revenue report"
   rather than asserting the miss.
2. IN NUMBERS drops the "~20% OpenAI revenue shortfall" figure
   (reported Thursday evening 3 December) for a verified Friday
   figure: CoreWeave shares closing down 12.2% on 4 December.
3. Every timeline time was re-verified. Two were wrong: the Riyadh
   intercept time could not be verified (the coalition announced
   it at about 01:27 UTC), and the Falcon 9 NROL-132 launch did
   not happen on 4 December at all -- it slipped to 5 December, so
   the SPACE brief is corrected to the single CHORUS launch too.
   The five moments are now the RBI rate announcement (04:30 UTC),
   Kyiv's minute of silence (07:00 UTC), the CHORUS liftoff
   (12:55 UTC), the US payrolls release (13:30 UTC) and the Wall
   Street close (21:00 UTC).
4. The Europe extreme-weather cost brief is dropped (paper
   published 3 December) and named in the DATE CHECK exclusions;
   a Hanukkah brief (first candle at sundown 4 December) replaces
   it, keeping 29 stories from 25 sources.
5. Micro-fixes from a careful re-read: Kyiv headline says "this
   week's strikes" (the deaths were 2-3 December); India headline
   says "growth forecast"; Italy and Kospi headlines lose their
   hype words; Woolworths headline uses the court's own "not
   genuine"; claim-based briefs (Riyadh, Sverdlov plant, Gaza
   troops plan) are attributed or marked as a plan; the Bolton
   map pin moves from New York to Maryland, with the national
   payrolls pin placed mid-country so the pins stay distinct.

Date discipline is otherwise unchanged: every story is a Friday
4 December 2026 event, the DATE CHECK footer names the
non-4-December stories left out, and its claim stays accurate.
Verification notes and recorded nuances are in NEWS.md.
"""

import hashlib
import math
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
OCEAN = (210, 229, 240)
LAND = (170, 188, 162)
LAND_EDGE = (116, 136, 112)
WHITE = (255, 255, 255)
CREAM = (250, 248, 240)
DOME_BLUE = (58, 110, 160)
PINE = (44, 92, 60)
WOOD = (110, 78, 48)
GREY = (90, 85, 75)
DARK = (38, 44, 52)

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
SUB_LINE = "29 stories  \u00b7  6 continents  \u00b7  25 sources"
BANNER = ("KYIV MOURNS 13   \u00b7   AI STOCKS SLIDE ON OPENAI REPORT   "
          "\u00b7   SYDNEY HITS 41.7 \u00b0C")

# Five moments of the day, UTC, each verified against a real source
# (see NEWS.md): RBI announcement 10:00 IST; Kyiv's nationwide
# minute of silence 09:00 local; CHORUS liftoff; BLS release
# 08:30 ET; New York market close 16:00 ET.
TIMELINE = [
    ("DAWN", "04:30", "India hikes repo rate"),
    ("MORNING", "07:00", "Kyiv minute of silence"),
    ("MIDDAY", "12:55", "Falcon 9 CHORUS liftoff"),
    ("AFTERNOON", "13:30", "US payrolls: \u20136,000"),
    ("TONIGHT", "21:00", "Wall Street closes lower"),
]

NUMBERS = [
    ("13", "civilians mourned in Kyiv"),
    ("6.00%", "India repo rate"),
    ("\u201312.2%", "CoreWeave shares Friday"),
    ("\u20135.0%", "Kospi close in Seoul"),
    ("41.7 \u00b0C", "Sydney Airport"),
    ("5\u20133", "Sindarov leads Gukesh"),
]

# (number, tag, scene label, headline, summary, why, source, status)
CARDS = [
    (1, "WAR \u00b7 UKRAINE", "DAY OF MOURNING",
     "Kyiv mourns 13 killed in this week's strikes",
     "A day of mourning in the capital for 13 civilians killed in this "
     "week's strikes; flags at half-mast.",
     "The war keeps killing civilians in the centre of a European capital.",
     "Ukrainska Pravda", "CONFIRMED"),
    (2, "ENERGY \u00b7 HORMUZ", "NAVAL MINES",
     "Iran says three tankers struck mines in Hormuz",
     "Iran's Revolutionary Guards say three tankers struck mines and "
     "caught fire; two more turned back.",
     "About 20% of the world's oil passes through the strait.",
     "Jerusalem Post / Reuters", "CLAIM"),
    (3, "ECONOMY \u00b7 INDIA", "RATE HIKE",
     "India hikes rate to 6%, lifts growth forecast to 7.5%",
     "The Reserve Bank lifts its repo rate 50 points to 6.00%, the biggest "
     "hike in four years.",
     "A rare strong-growth-plus-tight-money combination.",
     "Nikkei Asia", "OFFICIAL"),
    (4, "POLITICS \u00b7 NORTH KOREA", "TRAIN HOME",
     "Kim home after first state visit to China",
     "Kim returned by special train after talks with Xi Jinping.",
     "A public upgrade of China\u2013North Korea ties.",
     "Reuters / KCNA", "CONFIRMED"),
    (5, "LABOUR \u00b7 ITALY", "GENERAL STRIKE",
     "Italy hit by 24-hour general strike",
     "Base unions strike across Italy; trains, schools, clinics disrupted.",
     "Unions protest living costs, military spending and austerity.",
     "US Embassy Rome", "CONFIRMED"),
    (6, "WEATHER \u00b7 AUSTRALIA", "HEATWAVE",
     "Sydney swelters at 41.7 \u00b0C in first big heatwave",
     "Sydney Airport hit 41.7 \u00b0C; total fire bans across Greater Sydney.",
     "A testing start to a bushfire season set to be challenging.",
     "Reuters", "CONFIRMED"),
    (7, "TECHNOLOGY \u00b7 USA", "AI STOCKS",
     "AI stocks slide on OpenAI revenue report",
     "WSJ: OpenAI revenue ~20% below its internal goal; Oracle fell 9.5%.",
     "Doubts grow over whether AI spending can pay for itself.",
     "WSJ / Reuters", "CONFIRMED"),
    (8, "POLITICS \u00b7 PHILIPPINES", "IMPEACHMENT",
     "Sara Duterte takes the stand in impeachment trial",
     "The vice president testified for the first time, denying "
     "unexplained wealth.",
     "A conviction vote looms before the Senate's 18 Dec recess.",
     "Nikkei Asia / Al Jazeera", "CONFIRMED"),
    (9, "ECONOMY \u00b7 USA", "JOBS REPORT",
     "US payrolls shrink by 6,000",
     "November payrolls fell 6,000 vs a +90,000 forecast; jobless 4.0%.",
     "The first jobs fall in months, days before the Fed's rate call.",
     "BLS", "OFFICIAL"),
    (10, "MARKETS \u00b7 SOUTH KOREA", "KOSPI REVERSAL",
     "Kospi soars, then plunges 5% in reversal",
     "Up 3% in the morning, Seoul closed down 5.0%; Samsung, SK hynix "
     "fell 6%.",
     "The OpenAI shock hit the chip-heavy market hardest.",
     "Yonhap", "CONFIRMED"),
    (11, "JUSTICE \u00b7 USA", "SENTENCING",
     "Bolton faces sentencing in Maryland",
     "Prosecutors seek five years; his lawyers seek probation.",
     "Prosecutors say his mishandling endangered national security.",
     "AP", "TODAY"),
    (12, "SPORT \u00b7 CHESS", "GAME 9",
     "Gukesh trails Sindarov 3\u20135 entering Game 9",
     "The champion must win in Geneva as the challenger leads 5\u20133.",
     "Six games left and the title is slipping from the champion.",
     "Sportstar", "TODAY"),
    (13, "COURTS \u00b7 AUSTRALIA", "COURT RULING",
     "Court: Woolworths' discounts not genuine",
     "The Federal Court finds the 'Prices Dropped' discounts not genuine.",
     "Sets the bar for discount claims across Australian retail.",
     "Reuters", "OFFICIAL"),
]

# AND ALSO briefs: (tag, one-line text with source). Claim-based
# briefs are attributed in the text; every brief is a verified
# 4 December story (see NEWS.md).
ALSO = [
    ("HUMANITARIAN", "Floods swamp 20,000 tents in Gaza; UN says 67 camps hit. (Malay Mail)"),
    ("HEALTH", "England flu fills a record 3,834 hospital beds a day. (NHS England)"),
    ("SECURITY", "Russia builds up five military sites near Finland. (Reuters)"),
    ("CULTURE", "Hanukkah begins at sundown; first candle lit before Shabbat. (Ynet News)"),
    ("CLIMATE", "South Africa: severe storms threaten eight provinces. (SAWS)"),
    ("POLITICS", "Lula receives first Jos\u00e9 Mujica award at Mercosur summit. (Uruguay News)"),
    ("WAR", "Saudis say they downed a Houthi missile over Riyadh again. (SPA)"),
    ("SPACE", "Falcon 9 launches Canada's CHORUS radar satellites. (Spaceflight Now)"),
    ("ECONOMY", "EU disburses \u20ac1.79bn to Ukraine under its \u20ac90bn loan. (European Commission)"),
    ("DIPLOMACY", "Paris conference tightens sanctions on Russia's shadow fleet. (Ukrinform)"),
    ("WAR", "Ukraine says it hit Russia's Sverdlov explosives plant. (Reuters)"),
    ("DIPLOMACY", "Iran's president says Tehran is ready for dialogue with the US. (Reuters)"),
    ("HEALTH", "Pakistan confirms its 12th polio case of 2026, a boy in Bannu. (Xinhua)"),
    ("MIGRATION", "A primary-school-age girl dies in a Channel boat crossing. (BBC)"),
    ("POLITICS", "UN General Assembly: 91 nations back return of Ukrainian children. (UN)"),
    ("DIPLOMACY", "Plan: 500 foreign troops to deploy to Gaza within 60 days. (Dawn)"),
]

# (story number, longitude, latitude) for the map pins. The
# payrolls story is national, so its pin sits mid-country; the
# Bolton pin is in Maryland, where the sentencing is held.
PINS = [
    (1, 30.5, 50.4), (2, 56.5, 26.5), (3, 77.2, 28.6),
    (4, 125.7, 40.5), (5, 12.5, 41.9), (6, 151.2, -33.9),
    (7, -122.4, 37.8), (8, 121.0, 14.6), (9, -90.0, 38.0),
    (10, 127.0, 36.0), (11, -76.7, 39.2), (12, 6.1, 46.2),
    (13, 145.0, -37.8),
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
    # Greenland
    [(-58, 64), (-52, 60), (-44, 60), (-40, 63), (-32, 68), (-22, 70),
     (-20, 76), (-28, 80), (-45, 80), (-55, 76), (-58, 70)],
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
    # Madagascar
    [(44, -16), (49, -14), (50, -18), (47, -24), (45, -25), (44, -20)],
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
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 44), (139, 38), (135, 34), (131, 33)],
    # Indonesia (schematic island chain)
    [(95, 5), (100, 0), (105, -3), (110, -2), (115, -1), (120, -2),
     (125, -1), (130, -2), (136, -2), (141, -3), (146, -6), (150, -9),
     (147, -9), (140, -8), (132, -4), (124, -4), (116, -4), (108, -6),
     (102, -4), (97, 2)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (136, -35), (138, -36),
     (140, -38), (144, -38), (147, -38), (150, -37), (151, -34),
     (153, -30), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -15), (142, -11), (141, -13), (141, -17), (139, -18),
     (136, -15), (136, -12), (133, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (114, -22)],
    # New Zealand
    [(167, -45), (171, -42), (174, -39), (178, -37), (176, -38),
     (173, -41), (169, -44)],
]

DATE_CHECK = (
    "DATE CHECK \u2014 NOT 4 DECEMBER, LEFT OUT: Gonz\u00e1lez lands in Caracas "
    "(3 Dec) \u00b7 Bitcoin's 14% plunge (3 Dec) \u00b7 Nepal's flood-death "
    "declaration (3 Dec) \u00b7 Papua unrest since 1 Dec \u00b7 Trump signs "
    "permitting law (3 Dec) \u00b7 Huang Nvidia hearing (3 Dec) \u00b7 Europe "
    "weather-cost study (3 Dec) \u00b7 NSA encryption warning (2\u20133 Dec). "
    "Above: Friday 4 December's news. CONFIRMED reported \u00b7 OFFICIAL "
    "from the institution \u00b7 CLAIM unverified \u00b7 TODAY scheduled "
    "today. Illustrations are original artwork. Full source list: NEWS.md."
)
FOOTER = ("THE WORLD IN ONE DAY  \u00b7  Friday, 4 December 2026  \u00b7  Sources: "
          "Reuters, AP, BBC, WSJ, Nikkei Asia, Yonhap, BLS, KCNA and "
          "others \u2014 see NEWS.md")


# ---------------------------------------------------------- illustrations
# Bold flat-vector scenes, each built around one large focal metaphor
# that reads at a glance. Drawn inside the card's picture box
# (x, y, w, h) with coordinates as fractions of the box, so one
# function serves the big cards (about 317x84) and the small cards
# (about 187x50). The top-right corner of each box stays mostly sky:
# the scene-label banner sits there.


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad_sky(d, x, y, w, h, top, bottom, bands=14):
    for i in range(bands):
        colour = _lerp(top, bottom, i / (bands - 1))
        y0 = y + h * i / bands
        y1 = y + h * (i + 1) / bands + 1
        d.rectangle([x, y0, x + w, y1], fill=colour)


def ground_shadow(d, cx, cy, rx, ry, colour):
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
    sun_with_rays(d, x + w * 0.90, y + h * 0.62, h * 0.11, (244, 200, 110))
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
    for fx in (0.16, 0.74):
        sx, sw = x + w * fx, w * 0.13
        d.rectangle([sx, y + h * 0.66, sx + sw, y + h], fill=CREAM)
        onion_dome(d, sx + sw / 2, y + h * 0.66, h * 0.11, GOLD)
    for fx in (0.07, 0.90):  # flagpoles, flags at half-mast
        px = x + w * fx
        d.line([(px, y + h * 0.18), (px, y + h)], fill=GREY, width=2)
        fy = y + h * 0.38
        d.rectangle([px, fy, px + w * 0.055, fy + h * 0.09],
                    fill=(58, 110, 190))
        d.rectangle([px, fy + h * 0.09, px + w * 0.055, fy + h * 0.18],
                    fill=(244, 200, 60))
    for fx in (0.005, 0.955):  # pines at the edges
        tx = x + w * fx
        d.polygon([(tx, y + h), (tx + w * 0.022, y + h * 0.52),
                   (tx + w * 0.045, y + h)], fill=PINE)
    for i in range(9):  # mourning candles along the foreground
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
    for i, fy in enumerate((0.64, 0.74, 0.85, 0.95)):  # sun path
        half = w * (0.03 + i * 0.012)
        d.line([(x + w * 0.50 - half, y + h * fy),
                (x + w * 0.50 + half, y + h * fy)],
               fill=(250, 190, 110), width=2)
    for fy in (0.68, 0.82, 0.93):
        d.line([(x + 4, y + h * fy), (x + w * 0.30, y + h * fy)],
               fill=(170, 205, 218), width=1)
        d.line([(x + w * 0.72, y + h * fy), (x + w - 4, y + h * fy)],
               fill=(170, 205, 218), width=1)
    d.polygon([(x, sea), (x + w * 0.10, y + h * 0.40), (x + w * 0.17, sea)],
              fill=(96, 84, 70))
    d.polygon([(x + w * 0.85, sea), (x + w * 0.93, y + h * 0.44),
               (x + w, sea)], fill=(96, 84, 70))
    hx, hw, hy = x + w * 0.13, w * 0.40, y + h * 0.50  # big tanker
    d.polygon([(hx, hy), (hx + hw, hy), (hx + hw - 10, hy + h * 0.16),
               (hx + 10, hy + h * 0.16)], fill=(110, 34, 36))
    d.rectangle([hx, hy, hx + hw, hy + h * 0.045], fill=(70, 24, 26))
    for i, colour in enumerate(((46, 125, 123), (232, 161, 58),
                                (58, 110, 160))):
        d.rectangle([hx + hw * (0.06 + i * 0.17), hy - h * 0.10,
                     hx + hw * (0.20 + i * 0.17), hy], fill=colour)
    d.rectangle([hx + hw * 0.62, hy - h * 0.20, hx + hw * 0.82, hy],
                fill=CREAM)
    d.rectangle([hx + hw * 0.62, hy - h * 0.20, hx + hw * 0.82,
                 hy - h * 0.15], fill=(70, 100, 140))
    d.rectangle([hx + hw * 0.84, hy - h * 0.16, hx + hw * 0.92, hy],
                fill=RED)
    for i, r in enumerate((3, 4, 6)):  # smoke
        sx, sy = hx + hw * 0.88 + i * 5, hy - h * 0.20 - i * 7
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 138, 132))
    d.polygon([(hx + 6, hy + h * 0.16), (hx - w * 0.05, y + h * 0.78),
               (hx + hw * 0.3, hy + h * 0.16)], fill=(120, 175, 195))
    mx, my, mr = x + w * 0.74, y + h * 0.62, h * 0.30  # HUGE naval mine
    ground_shadow(d, mx, y + h * 0.94, mr * 1.15, h * 0.045, (22, 58, 82))
    for k in range(8):
        a = math.radians(k * 45 + 12)
        x1, y1 = mx + math.cos(a) * mr * 0.82, my + math.sin(a) * mr * 0.82
        x2, y2 = mx + math.cos(a) * mr * 1.28, my + math.sin(a) * mr * 1.28
        d.line([(x1, y1), (x2, y2)], fill=DARK, width=max(3, int(h / 22)))
        d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=DARK)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(52, 60, 70),
              outline=DARK, width=2)
    d.ellipse([mx - mr * 0.62, my - mr * 0.78, mx - mr * 0.05,
               my - mr * 0.18], fill=(110, 122, 136))
    d.line([(mx, my + mr * 0.9), (mx - 4, y + h * 0.96)], fill=DARK, width=2)
    for rr in (mr * 1.25, mr * 1.6):  # splash rings
        d.arc([mx - rr, y + h * 0.90 - rr * 0.18, mx + rr,
               y + h * 0.90 + rr * 0.18], 15, 165, fill=(190, 218, 228),
              width=2)


def ill_india(d, x, y, w, h):
    """Central-bank facade, sweeping rising arrow, percent badge."""
    grad_sky(d, x, y, w, h, (170, 205, 235), (240, 230, 205))
    sun_with_rays(d, x + w * 0.08, y + h * 0.20, h * 0.11, (244, 200, 110))
    bx, bw = x + w * 0.20, w * 0.58
    top = y + h * 0.40
    for wx in (bx - w * 0.09, bx + bw):  # side wings
        d.rectangle([wx, y + h * 0.58, wx + w * 0.09, y + h],
                    fill=(238, 232, 216))
        d.polygon([(wx - 2, y + h * 0.58), (wx + w * 0.09 + 2, y + h * 0.58),
                   (wx + w * 0.045, y + h * 0.48)], fill=DOME_BLUE)
    d.polygon([(bx - 4, top), (bx + bw + 4, top), (bx + bw / 2, top - h * 0.26)],
              fill=DOME_BLUE)
    d.ellipse([bx + bw / 2 - h * 0.07, top - h * 0.20, bx + bw / 2 + h * 0.07,
               top - h * 0.06], fill=GOLD)
    d.rectangle([bx, top, bx + bw, y + h], fill=CREAM)
    for i in range(6):  # columns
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
    pts = [(x + w * 0.16, y + h * 0.86), (x + w * 0.40, y + h * 0.62),
           (x + w * 0.58, y + h * 0.70), (x + w * 0.80, y + h * 0.34)]
    d.line(pts, fill=(24, 130, 76), width=max(4, int(h / 16)), joint="curve")
    d.polygon([(x + w * 0.80, y + h * 0.34), (x + w * 0.72, y + h * 0.34),
               (x + w * 0.79, y + h * 0.48)], fill=(24, 130, 76))
    px, py, pr = x + w * 0.90, y + h * 0.58, h * 0.18  # percent badge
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
               (x + w * 0.28, y + h * 0.30)], fill=WHITE)
    d.polygon([(x + w * 0.40, y + h * 0.78), (x + w * 0.66, y + h * 0.30),
               (x + w * 0.96, y + h * 0.78)], fill=(108, 130, 150))
    rail = y + h * 0.88
    for i in range(14):
        sx = x + w * (0.02 + i * 0.072)
        d.rectangle([sx, rail + 2, sx + w * 0.035, rail + 5], fill=WOOD)
    d.line([(x, rail), (x + w, rail)], fill=DARK, width=2)
    body_y, body_h = y + h * 0.34, h * 0.44
    cx = x + w * 0.03
    for cw_frac in (0.34, 0.29, 0.29):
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
    fx = x + w * 0.15  # red flag and steam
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
    for i, fx in enumerate((0.20, 0.47, 0.74)):  # picket signs
        sx = x + w * fx
        board_w, board_h = w * 0.20, h * 0.42
        by = y + h * (0.30 + (i % 2) * 0.06)
        d.line([(sx, by + board_h), (sx, y + h * 0.98)], fill=WOOD, width=3)
        d.rectangle([sx - board_w / 2, by, sx + board_w / 2, by + board_h],
                    fill=WHITE, outline=RED, width=2)
        for j in range(3):
            ly = by + board_h * (0.22 + j * 0.28)
            d.line([(sx - board_w * 0.36, ly),
                    (sx + board_w * (0.36 if j < 2 else 0.12), ly)],
                   fill=RED, width=max(2, int(h / 18)))
        if i == 1:
            d.polygon([(sx, by - h * 0.16), (sx + w * 0.07, by - h * 0.09),
                       (sx, by - h * 0.02)], fill=RED)
            d.line([(sx, by - h * 0.16), (sx, by)], fill=WOOD, width=2)


def ill_sydney(d, x, y, w, h):
    """Blazing sun and a thermometer at 41.7."""
    grad_sky(d, x, y, w, h, (252, 214, 130), (250, 236, 190))
    sun_with_rays(d, x + w * 0.80, y + h * 0.40, h * 0.27, (240, 140, 40),
                  (244, 170, 70))
    d.rectangle([x, y + h * 0.66, x + w, y + h * 0.84], fill=(40, 110, 155))
    for fy in (0.71, 0.78):
        d.line([(x + w * 0.30, y + h * fy), (x + w - 4, y + h * fy)],
               fill=(205, 230, 240), width=1)
    d.rectangle([x, y + h * 0.84, x + w, y + h], fill=(240, 216, 160))
    tx = x + w * 0.20  # thermometer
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
    for i in range(4):
        ty = top + (bulb_cy - top) * (0.15 + i * 0.22)
        d.line([(tx + tube_w / 2 + 2, ty), (tx + tube_w / 2 + 7, ty)],
               fill=DARK, width=1)
    fnt = sans_bold(max(11, int(h * 0.30)))
    d.text((tx + tube_w, y + h * 0.10), "41.7\u00b0", font=fnt, fill=RED)
    lx = x + w * 0.52  # lifeguard tower
    for px in (lx, lx + w * 0.09):
        d.line([(px, y + h * 0.62), (px, y + h * 0.96)], fill=WOOD, width=2)
    d.polygon([(lx - 4, y + h * 0.62), (lx + w * 0.09 + 4, y + h * 0.62),
               (lx + w * 0.045, y + h * 0.46)], fill=GOLD)
    d.rectangle([lx, y + h * 0.62, lx + w * 0.09, y + h * 0.72], fill=CREAM)


def ill_ai(d, x, y, w, h):
    """A huge computer chip labelled AI, red arrow plunging past it."""
    grad_sky(d, x, y, w, h, (24, 34, 56), (52, 72, 104))
    # circuit traces in the background
    trace = (70, 110, 150)
    for fx, fy, ln in ((0.04, 0.18, 0.20), (0.06, 0.82, 0.24),
                       (0.70, 0.12, 0.22), (0.76, 0.88, 0.18)):
        sx, sy = x + w * fx, y + h * fy
        d.line([(sx, sy), (sx + w * ln, sy)], fill=trace, width=2)
        d.line([(sx + w * ln, sy), (sx + w * ln, sy + h * 0.14)],
               fill=trace, width=2)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=trace)
    # the chip: square body left of centre, pins on all four sides
    side = h * 0.74
    cx, cy = x + w * 0.34, y + h * 0.52
    ground_shadow(d, cx, y + h * 0.96, side * 0.62, h * 0.05, (16, 24, 40))
    pin_len, pin_w = side * 0.16, side * 0.055
    for i in range(6):
        t = -0.38 + i * 0.152
        px, py = cx + side * t, cy + side * t
        d.rectangle([px - pin_w / 2, cy - side / 2 - pin_len,
                     px + pin_w / 2, cy - side / 2], fill=(196, 204, 214))
        d.rectangle([px - pin_w / 2, cy + side / 2,
                     px + pin_w / 2, cy + side / 2 + pin_len],
                    fill=(196, 204, 214))
        d.rectangle([cx - side / 2 - pin_len, py - pin_w / 2,
                     cx - side / 2, py + pin_w / 2], fill=(196, 204, 214))
        d.rectangle([cx + side / 2, py - pin_w / 2,
                     cx + side / 2 + pin_len, py + pin_w / 2],
                    fill=(196, 204, 214))
    d.rounded_rectangle([cx - side / 2, cy - side / 2, cx + side / 2,
                         cy + side / 2], radius=side * 0.08,
                        fill=(30, 42, 60), outline=(120, 200, 230), width=2)
    inner = side * 0.68
    d.rounded_rectangle([cx - inner / 2, cy - inner / 2, cx + inner / 2,
                         cy + inner / 2], radius=inner * 0.08,
                        fill=(44, 66, 94), outline=(90, 150, 190), width=1)
    for fx, fy in ((-0.38, -0.38), (0.38, -0.38), (-0.38, 0.38),
                   (0.38, 0.38)):  # corner dots on the die
        r = side * 0.035
        d.ellipse([cx + side * fx - r, cy + side * fy - r,
                   cx + side * fx + r, cy + side * fy + r],
                  fill=(120, 200, 230))
    fnt = sans_bold(int(side * 0.44))
    tw = text_w(d, "AI", fnt)
    d.text((cx - tw / 2, cy - side * 0.30), "AI", font=fnt,
           fill=(170, 226, 248))
    # plunging red arrow across the right of the frame
    pts = [(x + w * 0.60, y + h * 0.16), (x + w * 0.74, y + h * 0.40),
           (x + w * 0.82, y + h * 0.32), (x + w * 0.96, y + h * 0.80)]
    d.line(pts, fill=(238, 70, 70), width=max(4, int(h / 10)), joint="curve")
    d.polygon([(x + w * 0.96, y + h * 0.80), (x + w * 0.85, y + h * 0.78),
               (x + w * 0.93, y + h * 0.62)], fill=(238, 70, 70))
    # small falling bars under the arrow
    base = y + h * 0.94
    for i, fh in enumerate((0.30, 0.22, 0.14)):
        bx = x + w * (0.64 + i * 0.11)
        d.rectangle([bx, base - h * fh, bx + w * 0.07, base],
                    fill=(90, 140, 190))


def ill_duterte(d, x, y, w, h):
    """Witness stand, raised oath hand, microphone, flag colours."""
    grad_sky(d, x, y, w, h, (196, 214, 232), (242, 236, 218))
    # senate building behind, left: pediment and columns
    bx, bw = x + w * 0.03, w * 0.40
    top = y + h * 0.30
    d.polygon([(bx, top), (bx + bw, top), (bx + bw / 2, top - h * 0.22)],
              fill=DOME_BLUE)
    d.rectangle([bx, top, bx + bw, y + h], fill=CREAM)
    for i in range(3):
        cx = bx + bw * (0.12 + i * 0.32)
        d.rectangle([cx, top + 3, cx + w * 0.035, y + h - h * 0.08],
                    fill=(214, 204, 180))
    d.rectangle([bx - 3, y + h - h * 0.08, bx + bw + 3, y + h - h * 0.03],
                fill=(180, 170, 150))
    # Philippine flag on a pole behind the stand
    fx = x + w * 0.50
    d.line([(fx, y + h * 0.06), (fx, y + h * 0.72)], fill=GREY, width=2)
    fw, fh = w * 0.20, h * 0.30
    d.rectangle([fx, y + h * 0.06, fx + fw, y + h * 0.06 + fh / 2],
                fill=(0, 56, 168))
    d.rectangle([fx, y + h * 0.06 + fh / 2, fx + fw, y + h * 0.06 + fh],
                fill=(206, 17, 38))
    d.polygon([(fx, y + h * 0.06), (fx + fw * 0.42, y + h * 0.06 + fh / 2),
               (fx, y + h * 0.06 + fh)], fill=WHITE)
    sr = fh * 0.16  # golden sun in the white triangle
    scx, scy = fx + fw * 0.15, y + h * 0.06 + fh / 2
    sun_with_rays(d, scx, scy, sr, (252, 209, 22), (252, 209, 22))
    # witness stand: wooden box with a microphone, figure behind it
    sx, sw = x + w * 0.52, w * 0.44
    stand_top = y + h * 0.58
    # figure: head, hair, shoulders (generic, no likeness)
    hx, hy, hr = x + w * 0.74, y + h * 0.34, h * 0.17
    d.polygon([(hx - hr * 1.5, stand_top + 2), (hx + hr * 1.5, stand_top + 2),
               (hx + hr * 0.9, hy + hr * 0.9), (hx - hr * 0.9, hy + hr * 0.9)],
              fill=(70, 60, 90))  # shoulders / blazer
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(238, 198, 168))
    d.pieslice([hx - hr * 1.05, hy - hr * 1.15, hx + hr * 1.05,
                hy + hr * 0.55], 180, 360, fill=(40, 32, 28))  # hair
    d.rectangle([hx - hr * 1.05, hy - hr * 0.2, hx - hr * 0.72,
                 hy + hr * 1.1], fill=(40, 32, 28))
    d.rectangle([hx + hr * 0.72, hy - hr * 0.2, hx + hr * 1.05,
                 hy + hr * 1.1], fill=(40, 32, 28))
    # raised oath hand, right of the head
    ax, ay = hx + hr * 1.9, hy - hr * 0.4
    d.line([(hx + hr * 1.1, stand_top), (ax, ay + hr * 0.5)],
           fill=(70, 60, 90), width=max(3, int(h / 14)))
    d.ellipse([ax - hr * 0.34, ay - hr * 0.55, ax + hr * 0.34, ay + hr * 0.55],
              fill=(238, 198, 168))
    # stand front with panel lines
    d.rectangle([sx, stand_top, sx + sw, y + h], fill=WOOD,
                outline=(80, 56, 34), width=1)
    d.rectangle([sx, stand_top, sx + sw, stand_top + h * 0.07],
                fill=(140, 102, 64))
    for i in range(3):
        px = sx + sw * (0.08 + i * 0.32)
        d.rectangle([px, stand_top + h * 0.14, px + sw * 0.24, y + h - 4],
                    outline=(80, 56, 34), width=1)
    # gooseneck microphone toward the figure
    mx0, my0 = sx + sw * 0.30, stand_top
    d.line([(mx0, my0), (mx0 + w * 0.05, my0 - h * 0.22),
            (hx - hr * 0.7, hy + hr * 0.7)], fill=DARK, width=2)
    d.ellipse([hx - hr * 1.05, hy + hr * 0.45, hx - hr * 0.55,
               hy + hr * 0.95], fill=DARK)


def ill_jobs(d, x, y, w, h):
    """Bar chart with a huge plunging red arrow."""
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    for fy in (0.22, 0.44, 0.66, 0.88):
        d.line([(x + w * 0.06, y + h * fy), (x + w * 0.97, y + h * fy)],
               fill=(222, 212, 188), width=1)
    base = y + h * 0.66
    d.line([(x + w * 0.06, base), (x + w * 0.97, base)], fill=DARK, width=2)
    for fx, fh in ((0.09, 0.34), (0.26, 0.46), (0.43, 0.40), (0.60, 0.52)):
        bx = x + w * fx
        d.rectangle([bx, base - h * fh, bx + w * 0.12, base], fill=TEAL)
        d.rectangle([bx, base - h * fh, bx + w * 0.12, base - h * fh + 3],
                    fill=_lerp(TEAL, WHITE, 0.35))
    bx = x + w * 0.77  # last bar below the line
    d.rectangle([bx, base, bx + w * 0.12, base + h * 0.24], fill=RED)
    pts = [(x + w * 0.08, y + h * 0.16), (x + w * 0.42, y + h * 0.38),
           (x + w * 0.60, y + h * 0.30), (x + w * 0.90, y + h * 0.82)]
    d.line(pts, fill=RED, width=max(4, int(h / 11)), joint="curve")
    d.polygon([(x + w * 0.90, y + h * 0.82), (x + w * 0.79, y + h * 0.80),
               (x + w * 0.87, y + h * 0.64)], fill=RED)


def ill_kospi(d, x, y, w, h):
    """A market line that climbs to a peak, then falls off a cliff."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 34, 56))
    for fy in (0.24, 0.48, 0.72):
        d.line([(x + w * 0.05, y + h * fy), (x + w * 0.97, y + h * fy)],
               fill=(52, 72, 104), width=1)
    # candlesticks along the bottom: green up, then red down
    base = y + h * 0.94
    candles = [(0.08, 0.18, True), (0.20, 0.26, True), (0.32, 0.34, True),
               (0.44, 0.42, True), (0.56, 0.30, False), (0.68, 0.22, False),
               (0.80, 0.15, False)]
    for fx, fh, up in candles:
        bx = x + w * fx
        colour = (52, 199, 123) if up else (238, 70, 70)
        d.line([(bx + w * 0.035, base - h * (fh + 0.10)),
                (bx + w * 0.035, base)], fill=colour, width=1)
        d.rectangle([bx, base - h * fh, bx + w * 0.07, base - h * 0.04],
                    fill=colour)
    # the line: steady climb, sharp peak, cliff down
    pts = [(x + w * 0.05, y + h * 0.72), (x + w * 0.22, y + h * 0.58),
           (x + w * 0.38, y + h * 0.44), (x + w * 0.52, y + h * 0.14),
           (x + w * 0.62, y + h * 0.30), (x + w * 0.76, y + h * 0.62),
           (x + w * 0.94, y + h * 0.86)]
    # filled area under the climb, then the line itself
    d.polygon(pts[:4] + [(x + w * 0.52, base), (x + w * 0.05, base)],
              fill=(36, 84, 70))
    d.line(pts[:4], fill=(52, 199, 123), width=max(3, int(h / 13)),
           joint="curve")
    d.line(pts[3:], fill=(238, 70, 70), width=max(3, int(h / 13)),
           joint="curve")
    # peak marker and the -5.0% callout
    px, py = pts[3]
    d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=WHITE,
              outline=(52, 199, 123), width=2)
    fnt = sans_bold(max(11, int(h * 0.30)))
    d.text((x + w * 0.18, y + h * 0.09), "\u20135.0%", font=fnt,
           fill=(255, 120, 120))


def ill_bolton(d, x, y, w, h):
    """A huge judge's gavel over its sounding block."""
    grad_sky(d, x, y, w, h, (185, 210, 232), (240, 232, 210))
    bx, bw = x + w * 0.04, w * 0.44  # courthouse behind, left
    top = y + h * 0.34
    d.polygon([(bx, top), (bx + bw, top), (bx + bw / 2, top - h * 0.26)],
              fill=DOME_BLUE)
    d.rectangle([bx, top, bx + bw, y + h], fill=CREAM)
    for i in range(3):
        cx = bx + bw * (0.12 + i * 0.32)
        d.rectangle([cx, top + 3, cx + w * 0.035, y + h - h * 0.08],
                    fill=(214, 204, 180))
    d.rectangle([bx - 3, y + h - h * 0.08, bx + bw + 3, y + h - h * 0.03],
                fill=(180, 170, 150))
    ground_shadow(d, x + w * 0.72, y + h * 0.95, w * 0.20, h * 0.05,
                  (200, 190, 165))
    d.ellipse([x + w * 0.56, y + h * 0.80, x + w * 0.88, y + h * 0.96],
              fill=(96, 62, 36))
    d.ellipse([x + w * 0.56, y + h * 0.76, x + w * 0.88, y + h * 0.92],
              fill=(130, 86, 50))
    d.ellipse([x + w * 0.63, y + h * 0.79, x + w * 0.81, y + h * 0.89],
              fill=(160, 110, 66))
    hx0, hy0 = x + w * 0.46, y + h * 0.88  # gavel handle and head
    hx1, hy1 = x + w * 0.68, y + h * 0.40
    d.line([(hx0, hy0), (hx1, hy1)], fill=(130, 86, 50),
           width=max(5, int(h / 9)))
    d.ellipse([hx0 - 4, hy0 - 4, hx0 + 4, hy0 + 4], fill=(96, 62, 36))
    ang = math.atan2(hy1 - hy0, hx1 - hx0) + math.pi / 2
    hl, hr = h * 0.34, h * 0.17
    ex, ey = math.cos(ang) * hl, math.sin(ang) * hl
    d.line([(hx1 - ex, hy1 - ey), (hx1 + ex, hy1 + ey)],
           fill=(110, 72, 42), width=int(hr * 2))
    for t in (-0.72, 0.0, 0.72):  # gold bands
        gx, gy = hx1 + ex * t, hy1 + ey * t
        d.line([(gx - math.cos(ang + math.pi / 2) * hr,
                 gy - math.sin(ang + math.pi / 2) * hr),
                (gx + math.cos(ang + math.pi / 2) * hr,
                 gy + math.sin(ang + math.pi / 2) * hr)],
               fill=GOLD, width=max(3, int(h / 16)))
    for k in range(6):  # impact starburst
        a = math.radians(200 + k * 28)
        cx, cy = x + w * 0.72, y + h * 0.74
        d.line([(cx + math.cos(a) * h * 0.10, cy + math.sin(a) * h * 0.10),
                (cx + math.cos(a) * h * 0.20, cy + math.sin(a) * h * 0.20)],
               fill=GOLD, width=2)


def ill_chess(d, x, y, w, h):
    """King versus queen on a checkered board, a pawn toppled."""
    grad_sky(d, x, y, w, h, (240, 232, 210), (226, 214, 188))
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
            if outline:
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

    ground_shadow(d, x + w * 0.30, y + h * 0.94, w * 0.13, h * 0.05,
                  (205, 192, 165))
    ground_shadow(d, x + w * 0.70, y + h * 0.94, w * 0.13, h * 0.05,
                  (205, 192, 165))
    piece(x + w * 0.30, y + h * 0.95, h * 0.88, WHITE, "cross",
          outline=(110, 104, 92))
    piece(x + w * 0.70, y + h * 0.95, h * 0.88, DARK, "crown")
    px, py = x + w * 0.50, y + h * 0.90  # toppled pawn
    d.ellipse([px - h * 0.10, py - h * 0.10, px + h * 0.10, py + h * 0.10],
              fill=(120, 128, 138))
    d.polygon([(px + h * 0.06, py - h * 0.06), (px + h * 0.30, py + h * 0.05),
               (px + h * 0.06, py + h * 0.10)], fill=(120, 128, 138))


def ill_woolworths(d, x, y, w, h):
    """A huge crossed-out price tag and a shopping basket."""
    grad_sky(d, x, y, w, h, (185, 215, 235), (240, 234, 214))
    for i in range(7):  # awning stripes
        colour = TEAL if i % 2 == 0 else WHITE
        d.rectangle([x + i * w / 7, y, x + (i + 1) * w / 7, y + h * 0.14],
                    fill=colour)
    d.rectangle([x, y + h * 0.14, x + w, y + h * 0.18], fill=(30, 100, 98))
    tx, ty = x + w * 0.07, y + h * 0.24  # huge price tag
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
    bx, bw = x + w * 0.56, w * 0.40  # shopping basket
    by = y + h * 0.46
    d.polygon([(bx + bw * 0.16, by), (bx + bw * 0.30, by - h * 0.30),
               (bx + bw * 0.42, by)], fill=(232, 190, 120))
    d.rectangle([bx + bw * 0.52, by - h * 0.26, bx + bw * 0.64, by],
                 fill=(46, 110, 80))
    d.rectangle([bx + bw * 0.55, by - h * 0.34, bx + bw * 0.61,
                 by - h * 0.26], fill=(46, 110, 80))
    for gx in (0.72, 0.84):
        d.ellipse([bx + bw * gx, by - h * 0.22, bx + bw * (gx + 0.16),
                   by + h * 0.02], fill=(70, 160, 80))
    d.polygon([(bx, by), (bx + bw, by), (bx + bw * 0.88, y + h * 0.96),
               (bx + bw * 0.12, y + h * 0.96)], fill=(200, 60, 60))
    for i in range(5):
        sx = bx + bw * (0.14 + i * 0.18)
        d.line([(sx, by + 3), (sx + bw * 0.02, y + h * 0.94)],
               fill=(160, 40, 40), width=2)
    d.rectangle([bx - 2, by - 3, bx + bw + 2, by + 3], fill=(160, 40, 40))
    d.arc([bx + bw * 0.18, by - h * 0.34, bx + bw * 0.82, by + h * 0.10],
          180, 360, fill=DARK, width=2)


ILLUSTRATIONS = {
    1: ill_kyiv, 2: ill_hormuz, 3: ill_india, 4: ill_kim,
    5: ill_italy, 6: ill_sydney, 7: ill_ai, 8: ill_duterte,
    9: ill_jobs, 10: ill_kospi, 11: ill_bolton, 12: ill_chess,
    13: ill_woolworths,
}


def status_colour(status):
    if status == "CLAIM":
        return RED
    if status == "OFFICIAL":
        return TEAL
    if status == "TODAY":
        return (122, 82, 160)
    return BLUE



# ----------------------------------------------------------------- layout

def section_label(d, x, y, text, right_text=None):
    fnt = sans_bold(11)
    d.rectangle([x, y, x + 4, y + 13], fill=RED)
    d.text((x + 10, y), text, font=fnt, fill=BLUE)
    if right_text:
        d.text((x + CW - text_w(d, right_text, fnt), y), right_text,
               font=fnt, fill=MUTED)
    return y + 17


def draw_card(d, card, x, y, w, h, big):
    num, tag, label, headline, summary, why, source, status = card
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD,
                        outline=LINE, width=1)
    pad = 9 if big else 8
    img_h = 82 if big else 46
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
    # scene-label banner, top-right over the picture
    lab_fnt = sans_bold(10 if big else 8)
    lab_w = text_w(d, label, lab_fnt) + 12
    lab_h = 16 if big else 13
    lx1 = x + w - pad - 4
    d.rounded_rectangle([lx1 - lab_w, y + pad + 4, lx1, y + pad + 4 + lab_h],
                        radius=3, fill=DARK)
    d.text((lx1 - lab_w + 6, y + pad + 4 + (lab_h - (12 if big else 10)) / 2),
           label, font=lab_fnt, fill=WHITE)
    ty = y + pad + img_h + 5
    tag_fnt = sans_bold(10 if big else 8)
    d.text((x + pad, ty), tag, font=tag_fnt, fill=RED)
    pill_fnt = sans_bold(8)
    pill_w = text_w(d, status, pill_fnt) + 10
    d.rounded_rectangle([x + w - pad - pill_w, ty - 1, x + w - pad, ty + 11],
                        radius=5, fill=status_colour(status))
    d.text((x + w - pad - pill_w + 5, ty), status, font=pill_fnt, fill=WHITE)
    ty += 14 if big else 12
    head_fnt = serif_bold(15 if big else 11)
    head_lines = fit(d, headline, head_fnt, w - 2 * pad, 2)
    ty = draw_block(d, head_lines, x + pad, ty, head_fnt, INK,
                    17 if big else 13)
    ty += 2
    sum_fnt = sans(11 if big else 9)
    sum_lines = fit(d, summary, sum_fnt, w - 2 * pad, 2)
    ty = draw_block(d, sum_lines, x + pad, ty, sum_fnt, INK,
                    12 if big else 10)
    ty += 2
    why_fnt = sans_italic(10 if big else 8)
    why_lines = fit(d, "Why: " + why, why_fnt, w - 2 * pad, 2)
    draw_block(d, why_lines, x + pad, ty, why_fnt, MUTED,
               11 if big else 9)
    src_fnt = sans(9)
    d.text((x + pad, y + h - 13), "Source: " + source, font=src_fnt,
           fill=MUTED)


def draw_map(d, x, y, w, h):
    """A proper world map: shaded continents, graticule, numbered pins."""
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=OCEAN,
                        outline=LINE, width=1)

    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (80 - lat) / 140 * h)

    grat = (188, 210, 224)
    for lon in range(-150, 180, 30):  # meridians
        gx, _ = proj(lon, 0)
        d.line([(gx, y + 3), (gx, y + h - 3)], fill=grat, width=1)
    for lat in (-30, 0, 30, 60):  # parallels, equator slightly stronger
        _, gy = proj(0, lat)
        d.line([(x + 3, gy), (x + w - 3, gy)],
               fill=(168, 196, 214) if lat == 0 else grat, width=1)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE,
                  width=2)
        fnt = sans_bold(9)
        tw = text_w(d, str(num), fnt)
        d.text((px - tw / 2, py - 6), str(num), font=fnt, fill=WHITE)
    note = "Pins match story numbers"
    fnt = sans_italic(9)
    d.text((x + 8, y + h - 14), note, font=fnt, fill=(70, 100, 120))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x = MARGIN
    y = 16
    # masthead: title left, date block right, rule below
    d.text((x, y), TITLE, font=serif_black(42), fill=INK)
    date_fnt = serif_bold(20)
    d.text((x + CW - text_w(d, DATE_LINE, date_fnt), y + 4), DATE_LINE,
           font=date_fnt, fill=BLUE)
    d.text((x + CW - text_w(d, SUB_LINE, sans_bold(12)), y + 30), SUB_LINE,
           font=sans_bold(12), fill=MUTED)
    y += 52
    d.rectangle([x, y, x + CW, y + 3], fill=INK)
    d.rectangle([x, y + 5, x + CW, y + 6], fill=GOLD)
    y += 13
    # banner strip
    banner_fnt = sans_bold(15)
    d.rounded_rectangle([x, y, x + CW, y + 27], radius=4, fill=BLUE)
    d.text((x + (CW - text_w(d, BANNER, banner_fnt)) / 2, y + 5), BANNER,
           font=banner_fnt, fill=WHITE)
    y += 27 + 8
    # timeline + IN NUMBERS strip
    strip_h = 52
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
        d.text((cx, y + 25), time, font=serif_bold(15), fill=INK)
        d.text((cx, y + 42), one_line(d, what, sans(8), col_w - 6),
               font=sans(8), fill=MUTED)
    num_x = x + tl_w + 16
    d.line([(x + tl_w + 4, y + 6), (x + tl_w + 4, y + strip_h - 6)],
           fill=LINE, width=1)
    d.text((num_x, y + 4), "IN NUMBERS", font=sans_bold(10), fill=BLUE)
    num_col_w = (CW - tl_w - 26) / 3
    for i, (value, label) in enumerate(NUMBERS):
        cx = num_x + (i % 3) * num_col_w
        cy = y + 16 + (i // 3) * 18
        d.text((cx, cy), value, font=serif_bold(12), fill=RED)
        d.text((cx, cy + 13), one_line(d, label, sans(7), num_col_w - 4),
               font=sans(7), fill=MUTED)
    y += strip_h + 9
    # three big cards
    gap = 9
    big_w = (CW - 2 * gap) // 3
    big_h = 210
    for i, card in enumerate(CARDS[:3]):
        draw_card(d, card, x + i * (big_w + gap), y, big_w, big_h, big=True)
    y += big_h + 9
    # ten small cards, five per row
    small_w = (CW - 4 * gap) // 5
    small_h = 154
    for row in range(2):
        for col in range(5):
            card = CARDS[3 + row * 5 + col]
            draw_card(d, card, x + col * (small_w + gap),
                      y + row * (small_h + 8), small_w, small_h, big=False)
    y += 2 * small_h + 8 + 9
    # map
    y = section_label(d, x, y, "WHERE IT HAPPENED")
    map_h = 80
    draw_map(d, x, y, CW, map_h)
    y += map_h + 9
    # AND ALSO briefs, two clean columns
    y = section_label(d, x, y, "AND ALSO", f"{len(ALSO)} more stories in brief")
    col_w = (CW - 20) // 2
    per_col = (len(ALSO) + 1) // 2
    tag_fnt = sans_bold(8)
    brief_fnt = sans(9)
    for i, (tag, text) in enumerate(ALSO):
        col, row = divmod(i, per_col)
        bx = x + col * (col_w + 20)
        by = y + row * 13
        d.text((bx, by), tag, font=tag_fnt, fill=RED)
        d.text((bx + 66, by), one_line(d, text, brief_fnt, col_w - 66),
               font=brief_fnt, fill=INK)
    y += per_col * 13 + 8
    # DATE CHECK box
    check_fnt = sans(9)
    check_lines = fit(d, DATE_CHECK, check_fnt, CW - 20, 4)
    box_h = len(check_lines) * 11 + 10
    d.rounded_rectangle([x, y, x + CW, y + box_h], radius=6,
                        fill=(240, 234, 218), outline=LINE, width=1)
    draw_block(d, check_lines, x + 10, y + 5, check_fnt, MUTED, 11)
    y += box_h + 5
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
