"""Dev-time renderer for the v3-kit front page.

Draws entry.png (1024x1024) from the story data below and the
illustrations in assets/. Pillow + system Noto fonts only.
Deterministic: fixed layout, fixed fonts, no timestamps, so the same
inputs always produce byte-identical output.
"""

import hashlib
import os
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

FONT_DIR = Path("/usr/share/fonts/truetype/noto")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


F_SERIF_BLACK = lambda s: font("NotoSerif-Black.ttf", s)
F_SERIF_BOLD = lambda s: font("NotoSerif-Bold.ttf", s)
F_SANS = lambda s: font("NotoSans-Regular.ttf", s)
F_SANS_BOLD = lambda s: font("NotoSans-Bold.ttf", s)
F_SANS_IT = lambda s: font("NotoSans-Italic.ttf", s)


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
        while lines and text_w(draw, lines[-1] + " …", fnt) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " …"
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def cover_crop(img, tw, th):
    """Centre-crop to the target aspect, then resize."""
    iw, ih = img.size
    target = tw / th
    cur = iw / ih
    if cur > target:
        nw = int(ih * target)
        x0 = (iw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, ih))
    else:
        nh = int(iw / target)
        y0 = (ih - nh) // 2
        img = img.crop((0, y0, iw, y0 + nh))
    return img.resize((tw, th), Image.LANCZOS)


def load_ill(n):
    path = HERE / "assets" / f"ill_{n:02d}.png"
    return Image.open(path).convert("RGB")


# ---------------------------------------------------------------- data

MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_DATE = "Friday, 4 December 2026"
MASTHEAD_SUB = "27 stories  ·  6 continents  ·  15+ sources"
BANNER = "KYIV MOURNS 13   ·   THREE TANKERS HIT IN HORMUZ   ·   PAPUA RIOTS KILL 62"

TIMELINE = [
    ("DAWN", "03:05", "Riyadh intercept"),
    ("MORNING", "07:01", "Kyiv mourning"),
    ("MIDDAY", "09:24", "Papua toll: 62"),
    ("AFTERNOON", "11:48", "Bitcoin low"),
    ("TONIGHT", "—", "Gaza floods · Hormuz tankers"),
]

NUMBERS = [
    ("62", "killed in Papua riots"),
    ("20,000", "tents swamped in Gaza"),
    ("13", "killed in Kyiv strikes"),
    ("3,834", "flu patients a day"),
    ("3,915", "Nepal flood dead declared"),
    ("+3.6 °C", "Pacific seas above normal"),
]

# Each card: (number, tag, headline, summary, why, source, status)
CARDS = [
    (1, "WAR · UKRAINE", "Kyiv mourns 13 killed in Russian strikes",
     "Day of mourning in the capital for civilians killed on 2–3 Dec. "
     "Five died on 3 Dec alone; a drone hit the Oasis mall.",
     "The war is still killing civilians in the centre of a European "
     "capital every day.",
     "Ukrainska Pravda", "CONFIRMED"),
    (2, "ENERGY · HORMUZ", "Three tankers hit mines in the Strait of Hormuz",
     "Iran's Revolutionary Guards say three tankers struck mines since "
     "3 Dec and caught fire; two more turned back.",
     "About 20% of the world's oil passes through the strait.",
     "Jerusalem Post / Reuters", "CLAIM"),
    (3, "UNREST · INDONESIA", "Papua riots kill at least 62",
     "Unrest since 1 Dec has killed 62, injured 69 and displaced "
     "11,000+. Wamena accounts for 39 deaths.",
     "The deadliest unrest in eastern Indonesia — disinformation "
     "amplified the violence.",
     "Reuters", "CONFIRMED"),
    (4, "HUMANITARIAN · GAZA", "Floods swamp 20,000 tents in Gaza",
     "Winter storm flooded camps; UN: 67 camps and 5,000 families affected.",
     "Gaza enters a fourth winter without adequate shelter.",
     "Malay Mail", "CONFIRMED"),
    (5, "POLITICS · VENEZUELA", "González home after 27 months in exile",
     "The opposition leader landed at Maiquetía airport, met by Machado.",
     "The widely recognised winner of the 2024 election returns.",
     "AP / BBC", "CONFIRMED"),
    (6, "POLITICS · NORTH KOREA", "Kim home after first state visit to China",
     "Kim returned by special train after talks with Xi Jinping.",
     "A public upgrade of China–North Korea ties.",
     "Reuters / KCNA", "CONFIRMED"),
    (7, "TECH · WORLD", "NSA, Big Tech: AI threatens encryption",
     "NSA: AI findings threaten encryption; Big Tech urges post-quantum crypto.",
     "AI named as a threat to the internet's foundations for the first time.",
     "Reuters", "CONFIRMED"),
    (8, "ECONOMY · WORLD", "Bitcoin crashes to a two-year low",
     "Bitcoin fell 11–14% below $52,300 after the encryption warning.",
     "One vague warning erased hundreds of billions in a day.",
     "CoinDesk", "CONFIRMED"),
    (9, "HEALTH · ENGLAND", "Flu fills a record 3,834 beds",
     "Record flu: 3,834 beds a day in England; 139 patients in intensive care.",
     "The flu season broke records before its usual January peak.",
     "NHS England", "OFFICIAL"),
    (10, "CLIMATE · NEPAL", "Nepal declares 3,915 flood missing dead",
     "Those missing since the 26 August floods are formally declared dead.",
     "The closing figure of Nepal's worst disaster since 2015.",
     "AP", "OFFICIAL"),
    (11, "ECONOMY · INDIA", "India hikes rate to 6%, lifts growth to 7.5%",
     "Biggest hike in four years; the same meeting lifted the growth forecast.",
     "A rare “strong growth plus tight money” combination.",
     "Nikkei Asia", "OFFICIAL"),
    (12, "ENERGY · USA", "Trump signs permitting law, vows Keystone XL",
     "New law caps federal project reviews at 60 days; Trump vows Keystone XL.",
     "The biggest US permitting rewrite in years.",
     "IANS", "CONFIRMED"),
    (13, "TECH · USA", "Huang admits Nvidia chips were smuggled",
     "Nvidia's CEO told a Senate panel its chips were smuggled into China.",
     "The head of the world's most valuable chipmaker concedes smuggling.",
     "Reuters", "CONFIRMED"),
]

ALSO = [
    ("CLIMATE", "El Niño, strongest on record, to last into 2027 — Pacific seas +3.6 °C above normal. (WMO)"),
    ("DIPLOMACY", "500 foreign troops to deploy to Gaza within 60 days, starting in Rafah. (Dawn)"),
    ("WAR", "Houthi missile intercepted over Riyadh a second night; debris injured 4. (Kuwait Times)"),
    ("DIPLOMACY", "UAE quits the Sudan peace Quad, citing no consensus on priorities. (Al Jazeera)"),
    ("WAR", "UN guesthouse hit by drone strike in Nyala, Sudan; staff were inside. (UN News)"),
    ("DIPLOMACY", "Berlin summons Russia's ambassador; a drone damaged its Kyiv embassy. (Arab News)"),
    ("POLITICS", "Vučić's party boycotts Serbia's presidential election on 27 December. (AP)"),
    ("POLITICS", "EU agrees 30,000-relocation pool; pledges total only 10,732. (Council of the EU)"),
    ("SECURITY", "14-year-old detained in Poland over neo-Nazi terror plot. (Reuters)"),
    ("WAR", "Russia expands military sites near Finland, one 60 km from the border. (Reuters)"),
    ("ECONOMY", "Jakarta claims a $200bn rare-earth find, with no location given. (Reuters) CLAIM"),
    ("POLITICS", "13 officials arrested in Mexico cartel sweep, including four sitting mayors. (Reuters)"),
    ("ECONOMY", "Oil slides ~$2 as record US output outweighs Gulf risks; Brent $92.94. (Reuters)"),
    ("WAR", "Four Syrian officers killed; Damascus says accident, others blame Houthis. CLAIM"),
]

# (number, lon, lat) — schematic positions
PINS = [
    (1, 30.5, 50.4), (2, 56.5, 26.5), (3, 138.0, -4.0),
    (4, 34.5, 31.5), (5, -66.9, 10.5), (6, 125.7, 39.0),
    (7, -122.4, 37.7), (8, -74.0, 40.7), (9, -0.1, 51.5),
    (10, 85.3, 27.7), (11, 77.2, 28.6), (12, -98.0, 39.0),
    (13, -77.0, 38.9),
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
    "DATE CHECK — Every story above was reported on 3–4 December 2026 and checked "
    "against the cited sources before publication. Claims that could not be "
    "independently verified are marked CLAIM. Illustrations are original artwork, "
    "not photographs. Full source list: NEWS.md."
)
FOOTER = ("THE WORLD IN ONE DAY  ·  Friday, 4 December 2026  ·  Sources: Reuters, AP, BBC, "
          "Al Jazeera, NHS England, RBI, WMO, UN News and others — see NEWS.md")


# ---------------------------------------------------------------- drawing

def section_label(draw, x, y, text):
    fnt = F_SANS_BOLD(11)
    draw.text((x, y), text, font=fnt, fill=BLUE)
    draw.line([(x + text_w(draw, text, fnt) + 8, y + 6),
               (x + CW, y + 6)], fill=LINE, width=1)
    return y + 16


def draw_masthead(draw, img):
    draw.rectangle([0, 0, W, 78], fill=BLUE)
    draw.rectangle([0, 78, W, 82], fill=GOLD)
    f_title = F_SERIF_BLACK(40)
    tw = text_w(draw, MASTHEAD_TITLE, f_title)
    draw.text(((W - tw) / 2, 6), MASTHEAD_TITLE, font=f_title, fill=WHITE)
    f_date = F_SERIF_BOLD(16)
    dw = text_w(draw, MASTHEAD_DATE, f_date)
    draw.text(((W - dw) / 2, 50), MASTHEAD_DATE, font=f_date, fill=GOLD)
    f_sub = F_SANS(11)
    sw = text_w(draw, MASTHEAD_SUB, f_sub)
    draw.text((W - MARGIN - sw, 52), MASTHEAD_SUB, font=f_sub, fill=(205, 220, 235))
    # small gold rule under the title, left side
    draw.line([(MARGIN, 52), (MARGIN + 120, 52)], fill=GOLD, width=2)


def draw_banner(draw):
    y0, y1 = 88, 112
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], fill=RED)
    fnt = F_SANS_BOLD(14)
    tw = text_w(draw, BANNER, fnt)
    draw.text(((W - tw) / 2, y0 + 5), BANNER, font=fnt, fill=WHITE)


def draw_timeline(draw):
    y0, y1 = 118, 150
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], outline=LINE, width=1)
    slot_w = CW / len(TIMELINE)
    for i, (slot, clock, label) in enumerate(TIMELINE):
        x = MARGIN + i * slot_w
        if i:
            draw.line([(x, y0 + 5), (x, y1 - 5)], fill=LINE, width=1)
        f_slot = F_SANS_BOLD(10)
        f_clock = F_SANS_BOLD(12)
        f_lab = F_SANS(10)
        draw.text((x + 8, y0 + 3), slot, font=f_slot, fill=BLUE)
        draw.text((x + 8, y0 + 16), clock, font=f_clock, fill=RED)
        # label sits right of the time, truncated with an ellipsis if needed
        lab = label
        avail = slot_w - 14 - text_w(draw, clock + "  ", f_clock)
        while text_w(draw, lab, f_lab) > avail and len(lab) > 4:
            lab = lab[:-2].rstrip()
        if lab != label:
            lab += "…"
        tx = x + 8 + text_w(draw, clock + "  ", f_clock)
        draw.text((tx, y0 + 17), lab, font=f_lab, fill=INK)


def draw_numbers(draw):
    y0, y1 = 156, 198
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], fill=(233, 226, 205))
    draw.text((MARGIN + 8, y0 + 3), "IN NUMBERS", font=F_SANS_BOLD(10),
              fill=BLUE)
    cell_w = CW / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        x = MARGIN + i * cell_w
        f_num = F_SERIF_BLACK(20)
        f_lab = F_SANS(9)
        nw = text_w(draw, num, f_num)
        draw.text((x + (cell_w - nw) / 2, y0 + 15), num, font=f_num, fill=RED)
        lines = fit_lines(draw, label, f_lab, cell_w - 8, 1)
        lw = text_w(draw, lines[0], f_lab)
        draw.text((x + (cell_w - lw) / 2, y0 + 35), lines[0],
                  font=f_lab, fill=INK)


def status_color(status):
    if status == "CLAIM":
        return RED
    if status == "OFFICIAL":
        return TEAL
    return BLUE


def draw_card(draw, img, card, x, y, w, h, big):
    num, tag, headline, summary, why, source, status = card
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    img_h = 98 if big else 40
    ill = cover_crop(load_ill(num), w - 2, img_h)
    img.paste(ill, (x + 1, y + 1))
    # number badge on the illustration
    badge = f"{num}"
    f_badge = F_SANS_BOLD(12 if big else 10)
    bw = text_w(draw, badge, f_badge) + 10
    bh = 18 if big else 15
    draw.rectangle([x + 1, y + 1, x + 1 + bw, y + 1 + bh], fill=BLUE)
    draw.text((x + 6, y + 2), badge, font=f_badge, fill=WHITE)
    cy = y + img_h + 5
    # tag
    f_tag = F_SANS_BOLD(9 if big else 8)
    draw.text((x + 6, cy), tag, font=f_tag, fill=RED)
    cy += 13 if big else 12
    # headline
    f_head = F_SERIF_BOLD(15 if big else 11)
    head_lines = fit_lines(draw, headline, f_head, w - 12, 2)
    cy = draw_lines(draw, head_lines, x + 6, cy, f_head, INK,
                    17 if big else 13)
    cy += 2
    # summary
    f_sum = F_SANS(11 if big else 9)
    sum_lines = fit_lines(draw, summary, f_sum, w - 12, 3 if big else 2)
    cy = draw_lines(draw, sum_lines, x + 6, cy, f_sum, INK,
                    12 if big else 11)
    cy += 2
    # why it matters
    f_why = F_SANS_IT(10 if big else 8)
    why_text = "Why it matters: " + why
    why_lines = fit_lines(draw, why_text, f_why, w - 12, 2)
    cy = draw_lines(draw, why_lines, x + 6, cy, f_why, MUTED,
                    12 if big else 10)
    # source + status at the bottom
    f_src = F_SANS(9 if big else 8)
    src = f"{source}  ·  {status}"
    sw = text_w(draw, src, f_src)
    while sw > w - 12 and len(src) > 8:
        src = src[:-2].rstrip()
        sw = text_w(draw, src + "…", f_src)
    if src != f"{source}  ·  {status}":
        src += "…"
    draw.text((x + 6, y + h - 13), src, font=f_src, fill=status_color(status))
    if big:
        draw.line([(x + 6, y + h - 16), (x + w - 6, y + h - 16)],
                  fill=LINE, width=1)


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(235, 238, 240),
                   outline=LINE, width=1)

    def proj(lon, lat):
        # crop the latitude band so the continents fill the box
        px = x + 6 + (lon + 180) / 360 * (w - 12)
        py = y + 4 + (78 - lat) / (78 + 58) * (h - 8)
        return px, py

    # faint graticule so the strip reads as a map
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
    # pins; a few are nudged in pixels so neighbours do not collide
    PIN_DXY = {1: (-6, -6), 4: (10, 8), 8: (2, -8), 10: (0, -9),
               11: (0, 9), 13: (-4, 10)}
    f_pin = F_SANS_BOLD(9)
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


def draw_also(draw, x, y, w, h):
    y = section_label(draw, x, y, "AND ALSO")
    col_w = (w - 16) / 2
    f_tag = F_SANS_BOLD(9)
    f_txt = F_SANS(10)
    rows = 7
    for i, (tag, text) in enumerate(ALSO):
        col = i // rows
        row = i % rows
        cx = x + col * (col_w + 16)
        cy = y + row * 12
        tag_txt = tag + " — "
        draw.text((cx, cy), tag_txt, font=f_tag, fill=BLUE)
        tx = cx + text_w(draw, tag_txt, f_tag)
        avail = col_w - text_w(draw, tag_txt, f_tag)
        line = text
        while text_w(draw, line, f_txt) > avail and len(line) > 6:
            line = line[:-2].rstrip()
        if line != text:
            line += "…"
        draw.text((tx, cy), line, font=f_txt, fill=INK)


def draw_date_check(draw, y):
    y0, y1 = y, y + 46
    draw.rectangle([MARGIN, y0, W - MARGIN, y1], fill=(233, 226, 205),
                   outline=BLUE, width=1)
    fnt = F_SANS(10)
    lines = fit_lines(draw, DATE_CHECK, fnt, CW - 20, 3)
    cy = y0 + 5
    for line in lines:
        draw.text((MARGIN + 10, cy), line, font=fnt, fill=INK)
        cy += 13
    return y1


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw_masthead(draw, img)
    draw_banner(draw)
    draw_timeline(draw)
    draw_numbers(draw)

    # big cards: 3 across
    gap = 8
    big_w = (CW - 2 * gap) // 3
    big_h = 220
    big_y = 204
    for i, card in enumerate(CARDS[:3]):
        draw_card(draw, img, card, MARGIN + i * (big_w + gap), big_y,
                  big_w, big_h, big=True)

    # small cards: 5 across x 2 rows
    small_w = (CW - 4 * 6) // 5
    small_h = 144
    small_y = big_y + big_h + 6
    for i, card in enumerate(CARDS[3:]):
        row, col = divmod(i, 5)
        draw_card(draw, img, card,
                  MARGIN + col * (small_w + 6),
                  small_y + row * (small_h + 6),
                  small_w, small_h, big=False)

    map_y = small_y + 2 * small_h + 6 + 6
    map_y = section_label(draw, MARGIN, map_y, "WHERE IT HAPPENED")
    draw_map(draw, MARGIN, map_y, CW, 95)

    also_y = map_y + 95 + 8
    draw_also(draw, MARGIN, also_y, CW, 100)

    dc_y = also_y + 16 + 7 * 12 + 8
    dc_end = draw_date_check(draw, dc_y)

    f_foot = F_SANS(9)
    fw = text_w(draw, FOOTER, f_foot)
    draw.text(((W - fw) / 2, dc_end + 4), FOOTER, font=f_foot, fill=MUTED)

    out = HERE / "entry.png"
    img.save(out, format="PNG", optimize=True)
    return out


def main():
    out = render()
    data = out.read_bytes()
    print(f"{out}  {len(data)} bytes  "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
