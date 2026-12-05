#!/usr/bin/env python3
"""Paint the news-image-20261205 front page as a single 1024x1024 PNG.

One page summing up Saturday 5 December 2026: a lead story (Kim Jong Un
ends his first state visit to China in 44 years), a schematic world map
with 10 numbered pins, a UTC timeline with eight ticks, a second picture
story (the World Chess Championship Game 9 draw), and 40 dated grid
stories across 10 regions. Deterministic: no clock reads, no network,
no randomness; the date and every story are hardcoded below.
"""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

PAGE_W, PAGE_H = 1024, 1024
EDGE = 24

PAGE_BG = (250, 248, 242)
INK = (24, 24, 24)
MUTED = (110, 108, 100)
RULE = (200, 196, 186)
RED = (178, 34, 34)
GOLD = (212, 160, 60)
NAVY = (31, 58, 95)
SKY = (214, 228, 238)
LAND = (226, 222, 210)
SEA = (238, 242, 245)
CHIP_BG = (240, 234, 222)
BOARD_LIGHT = (240, 217, 181)
BOARD_DARK = (181, 136, 99)

REGION_COLORS = {
    "Middle East": (178, 34, 34),
    "Europe": (31, 58, 95),
    "Asia": (34, 120, 90),
    "India": (200, 110, 20),
    "USA": (90, 60, 140),
    "Latin America": (20, 130, 140),
    "Africa": (160, 90, 30),
    "Oceania": (20, 110, 170),
    "Tech": (70, 70, 70),
    "Sport": (140, 30, 90),
}

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


FONT_MASTHEAD = load_font(FONT_BOLD, 34)
FONT_SECTION_TAG = load_font(FONT_BOLD, 13)
FONT_SPEC = load_font(FONT_REG, 12)
FONT_DATELINE = load_font(FONT_BOLD, 12)
FONT_LEADLINE = load_font(FONT_BOLD, 30)
FONT_DECK = load_font(FONT_REG, 13)
FONT_CHIP = load_font(FONT_BOLD, 11)
FONT_SECTION = load_font(FONT_BOLD, 12)
FONT_KEY = load_font(FONT_REG, 10)
FONT_PIN = load_font(FONT_BOLD, 10)
FONT_TIME = load_font(FONT_BOLD, 11)
FONT_STORY = load_font(FONT_REG, 10)
FONT_FOOT = load_font(FONT_REG, 10)
FONT_CAPTION = load_font(FONT_REG, 11)

# (region, hh:mm UTC, trust 2=confirmed 2+ wires / 1=one source /
#  0=unconfirmed claim, headline)
STORIES = [
    ("Middle East", "00:20", 2, "Winter rain floods Gaza camps"),
    ("Middle East", "04:15", 1, "Israel strikes suspects in S. Syria"),
    ("Middle East", "07:30", 1, "Grenade wounds 3 soldiers in Lebanon"),
    ("Middle East", "10:45", 1, "Syria won't pay Assad-era debts"),
    ("Europe", "01:15", 2, "Russian strikes kill 25, hit Kyiv embassy"),
    ("Europe", "05:00", 1, "Germany summons Russian envoy"),
    ("Europe", "08:05", 2, "Norway ousts Nobel Peace chair"),
    ("Europe", "11:20", 1, "Macron: firms must keep hiring youth"),
    ("Asia", "00:05", 2, "Kim ends first China visit in 44 years"),
    ("Asia", "02:30", 1, "Hasina plans return to Bangladesh"),
    ("Asia", "05:40", 1, "Joshua Wong appeals 10-year term"),
    ("Asia", "07:55", 2, "Abby Choi killers jailed for life"),
    ("India", "00:30", 2, "RBI lifts repo rate 50 bps to 6%"),
    ("India", "01:45", 2, "Cheetah births 4 cubs at Kuno; total 66"),
    ("India", "04:10", 1, "Narang takes over as IOA president"),
    ("India", "06:20", 1, "India Biennale '26 opens in Delhi"),
    ("USA", "02:00", 1, "Fort Hood shooter's execution set today"),
    ("USA", "05:15", 1, "Bolton sentenced to six months"),
    ("USA", "08:40", 1, "FBI arrests gangster Major Singh"),
    ("USA", "10:25", 1, "Vance meets Gulf envoys on Iran"),
    ("Latin America", "00:55", 2, "Gonzalez returns to Venezuela"),
    ("Latin America", "03:35", 1, "El Salvador troops push into Haiti"),
    ("Latin America", "06:50", 1, "Rodriguez pardons political prisoners"),
    ("Latin America", "09:15", 1, "Mercosur summit opens in Montevideo"),
    ("Africa", "01:30", 2, "UN seeks $2.8bn for Horn hunger"),
    ("Africa", "04:45", 1, "S. Africa probe finds 122 bodies"),
    ("Africa", "07:10", 1, "Hakimi keeps CAF Player of Year"),
    ("Africa", "09:40", 1, "Gambia goes to the polls"),
    ("Oceania", "00:15", 2, "Sydney bakes at 39C in heatwave"),
    ("Oceania", "03:00", 1, "Virgin crew work bans begin today"),
    ("Oceania", "06:30", 1, "Australia beat England by 33 runs"),
    ("Oceania", "08:55", 1, "ASIO warns of Bondi copycat risk"),
    ("Tech", "00:10", 2, "Bitcoin falls below $50,000"),
    ("Tech", "02:45", 1, "Huang faces House panel on Dec 10"),
    ("Tech", "05:05", 1, "Ex-NASA man stole moon rover wheel"),
    ("Tech", "07:20", 1, "AirAsia adds carbon surcharge"),
    ("Sport", "00:37", 2, "Gukesh draws Game 9; Sindarov leads"),
    ("Sport", "03:50", 2, "Andhra reach first SMAT final"),
    ("Sport", "06:15", 1, "Stokes in 282-player IPL auction"),
    ("Sport", "09:05", 1, "India lose at Mixed Team World Cup"),
]

# (lon, lat, name, one-line key, dx, dy) — dx/dy nudge crowded pins apart
PINS = [
    (116.4, 39.9, "Beijing", "Kim ends China visit", 0, 0),
    (30.5, 50.5, "Kyiv", "strikes kill 25", 0, -6),
    (35.5, 33.9, "Beirut", "grenade wounds 3", 0, 10),
    (77.2, 28.6, "New Delhi", "RBI lifts rate to 6%", 0, 0),
    (-77.0, 38.9, "Washington", "Fort Hood execution day", 0, 0),
    (-66.9, 10.5, "Caracas", "Gonzalez returns", 0, 0),
    (36.8, -1.3, "Nairobi", "UN seeks $2.8bn", 0, 0),
    (151.2, -33.9, "Sydney", "39C heatwave", 0, 0),
    (6.1, 46.2, "Geneva", "chess Game 9 drawn", 8, -4),
    (114.2, 22.3, "Hong Kong", "Choi killers jailed", 14, 8),
]

# (hh:mm UTC, label) — six ticks, spread across the morning's news
TICKS = [
    ("00:05", "Kim visit"),
    ("01:15", "Kyiv hit"),
    ("04:10", "Narang IOA"),
    ("07:55", "Choi verdict"),
    ("09:40", "Gambia votes"),
    ("10:45", "Syria debts"),
]

CHIPS = ["FIRST STATE VISIT IN 44 YEARS", "MET XI IN BEIJING",
         "ARRIVED BY ARMOURED TRAIN"]


def fit_text(canvas, text, fnt, width):
    """Shorten text with an ellipsis so it fits width in pixels."""
    if canvas.textlength(text, font=fnt) <= width:
        return text
    while text and canvas.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


def draw_trust_dot(canvas, cx, cy, level, r=5):
    """Drawn trust mark: filled / half-filled / hollow circle."""
    if level == 2:
        canvas.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    elif level == 1:
        canvas.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=1)
        canvas.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 270, fill=INK)
    else:
        canvas.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=1)


def draw_story_glyph(canvas, cx, cy, kind, color):
    """Small geometric pictogram, one shape per story index."""
    s = 5
    if kind == 0:  # four-point star
        canvas.polygon([(cx, cy - s), (cx + 2, cy - 2), (cx + s, cy),
                        (cx + 2, cy + 2), (cx, cy + s), (cx - 2, cy + 2),
                        (cx - s, cy), (cx - 2, cy - 2)], fill=color)
    elif kind == 1:  # triangle
        canvas.polygon([(cx, cy - s), (cx + s, cy + s), (cx - s, cy + s)], fill=color)
    elif kind == 2:  # diamond
        canvas.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=color)
    elif kind == 3:  # square
        canvas.rectangle([cx - s, cy - s, cx + s, cy + s], fill=color)
    else:  # ring
        canvas.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=2)


def draw_numbered_pin(canvas, px, py, number, r=11, text_dy=-7, rim=True):
    """Red numbered pin; map pins get a paper-white rim, key pins do not."""
    if rim:
        canvas.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                       outline=PAGE_BG, width=2)
    else:
        canvas.ellipse([px - r, py - r, px + r, py + r], fill=RED)
    label = str(number)
    lw = canvas.textlength(label, font=FONT_PIN)
    canvas.text((px - lw / 2, py + text_dy), label, font=FONT_PIN,
                fill=(255, 255, 255))


def draw_section_heading(canvas, x, y, text):
    canvas.text((x, y), text, font=FONT_SECTION, fill=RED)
    canvas.line([(x, y + 18), (PAGE_W - EDGE, y + 18)], fill=RULE, width=1)


def lonlat_to_xy(lon, lat, x0, y0, x1, y1):
    """Equirectangular projection into the map box."""
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 135.0 * (y1 - y0)
    return x, y


def paint_masthead(canvas):
    canvas.text((EDGE, 12), "THE WORLD IN ONE PAGE", font=FONT_MASTHEAD, fill=INK)
    date = "SATURDAY, 5 DECEMBER 2026"
    dw = canvas.textlength(date, font=FONT_DATELINE)
    canvas.text((PAGE_W - EDGE - dw, 24), date, font=FONT_DATELINE, fill=INK)
    canvas.line([(EDGE, 56), (PAGE_W - EDGE, 56)], fill=INK, width=2)
    canvas.text((EDGE, 62),
                "40 STORIES  ·  10 REGIONS  ·  WORLD MAP + NUMBERED PINS  ·  UTC TIMELINE  ·  TRUST LEGEND  ·  ILLUSTRATED",
                font=FONT_SPEC, fill=MUTED)


def paint_beijing_scene(canvas, ix0, iy0, ix1, iy1):
    """Draw the lead illustration: red sun, gate, armoured train."""
    canvas.rectangle([ix0, iy0, ix1, iy1], fill=SKY, outline=RULE)
    canvas.ellipse([ix1 - 116, iy0 + 12, ix1 - 36, iy0 + 92], fill=RED)
    # gate: base, pillars, double-eaved roof
    gx0, gx1 = ix0 + 30, ix0 + 190
    base = iy1 - 58
    canvas.rectangle([gx0, base, gx1, iy1 - 14], fill=NAVY)
    for px in (gx0 + 18, gx0 + 78, gx1 - 26):
        canvas.rectangle([px, base - 34, px + 8, base], fill=NAVY)
    canvas.polygon([(gx0 - 12, base - 30), (gx0 + 80, base - 58),
                    (gx1 + 12, base - 30)], fill=RED)
    canvas.polygon([(gx0 - 6, base - 58), (gx0 + 80, base - 78),
                    (gx1 + 6, base - 58)], fill=RED)
    for wx in range(gx0 + 12, gx1 - 8, 22):
        canvas.rectangle([wx, base + 8, wx + 10, base + 22], fill=GOLD)
    # armoured train along the bottom
    ty = iy1 - 44
    canvas.rectangle([ix0 + 8, ty, ix1 - 8, ty + 28], fill=INK)
    for wx in range(ix0 + 20, ix1 - 20, 30):
        canvas.rectangle([wx, ty + 7, wx + 16, ty + 17], fill=GOLD)
    for cx in range(ix0 + 30, ix1 - 20, 44):
        canvas.ellipse([cx - 8, ty + 28, cx + 8, ty + 40], fill=INK)


def paint_lead_story(canvas):
    y0 = 86
    canvas.text((EDGE, y0), "LEAD STORY  ·  ASIA", font=FONT_SECTION_TAG, fill=RED)
    canvas.text((EDGE, y0 + 20), "Kim ends China visit", font=FONT_LEADLINE, fill=INK)
    canvas.text((EDGE, y0 + 52), "after talks with Xi", font=FONT_LEADLINE, fill=INK)
    deck = ("North Korea's leader wraps up his first state visit\n"
            "to China in 44 years, days after arriving by\n"
            "armoured train for talks with Xi Jinping.")
    canvas.multiline_text((EDGE, y0 + 94), deck, font=FONT_DECK, fill=INK, spacing=4)
    cx = EDGE
    for chip in CHIPS:
        w = canvas.textlength(chip, font=FONT_CHIP) + 18
        canvas.rounded_rectangle([cx, y0 + 162, cx + w, y0 + 186],
                                 radius=11, fill=CHIP_BG, outline=RULE)
        canvas.text((cx + 9, y0 + 168), chip, font=FONT_CHIP, fill=INK)
        cx += w + 10
    # illustration strip: red sun, gate, armoured train
    paint_beijing_scene(canvas, 616, y0, 1000, y0 + 186)
    canvas.text((616 + 4, y0 + 4), "BEIJING, CHINA", font=FONT_PIN, fill=MUTED)


def paint_world_panel(canvas):
    y0 = 278
    draw_section_heading(canvas, EDGE, y0, "THE WORLD AT A GLANCE  —  10 PLACES TO WATCH")
    mx0, my0, mx1, my1 = EDGE, y0 + 26, 620, y0 + 182
    canvas.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE)
    # abstract landmasses: a few soft blobs, no real coastline
    for cx, cy, rx, ry in [(150, 380, 90, 32), (300, 368, 110, 38),
                           (470, 382, 120, 36), (580, 420, 70, 26),
                           (210, 438, 70, 22), (520, 442, 90, 24)]:
        canvas.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=LAND)
    for gy in (my0 + 40, my0 + 80, my0 + 120):
        canvas.line([(mx0, gy), (mx1, gy)], fill=(224, 230, 234), width=1)
    for i, (lon, lat, name, _note, dx, dy) in enumerate(PINS, start=1):
        px, py = lonlat_to_xy(lon, lat, mx0 + 8, my0 + 8, mx1 - 8, my1 - 8)
        draw_numbered_pin(canvas, px + dx, py + dy, i)
    kx = 636
    canvas.text((kx, y0 + 26), "WHERE THE PINS SIT", font=FONT_SECTION_TAG, fill=INK)
    for i, (_lon, _lat, name, note, _dx, _dy) in enumerate(PINS, start=1):
        yy = y0 + 50 + (i - 1) * 15
        draw_numbered_pin(canvas, kx + 6, yy + 6, i, r=6, text_dy=-5, rim=False)
        canvas.text((kx + 20, yy), "%s — %s" % (name, note), font=FONT_KEY, fill=INK)


def paint_utc_timeline(canvas):
    y0 = 466
    draw_section_heading(canvas, EDGE, y0, "5 DECEMBER 2026  —  UTC TIMELINE")
    x0, x1, yline = EDGE + 16, PAGE_W - EDGE - 16, y0 + 56
    canvas.line([(x0, yline), (x1, yline)], fill=INK, width=2)
    for hour in range(0, 25, 3):
        x = x0 + hour / 24.0 * (x1 - x0)
        canvas.line([(x, yline - 5), (x, yline + 5)], fill=INK, width=1)
        lab = "%02d:00" % hour
        lw = canvas.textlength(lab, font=FONT_PIN)
        canvas.text((x - lw / 2, yline + 10), lab, font=FONT_PIN, fill=MUTED)
    # Greedy two-row label placement: a label goes on the upper row only
    # when it would not overlap the previous label on that row.
    rows = [[], []]
    placed = []
    for t, lab in TICKS:
        hh, mm = t.split(":")
        frac = (int(hh) + int(mm) / 60.0) / 24.0
        x = x0 + frac * (x1 - x0)
        lw = canvas.textlength(lab, font=FONT_PIN)
        lx = max(EDGE, min(x - lw / 2, PAGE_W - EDGE - lw))
        row = 1
        for candidate in (0, 1):
            if not rows[candidate] or lx >= rows[candidate][-1] + 4:
                row = candidate
                break
        rows[row].append(lx + lw)
        placed.append((x, lx, lab, row))
    for x, lx, lab, row in placed:
        canvas.ellipse([x - 5, yline - 5, x + 5, yline + 5], fill=RED)
        ly = yline - 40 if row == 0 else yline - 24
        canvas.text((lx, ly), lab, font=FONT_PIN, fill=INK)


def draw_story_cell(canvas, x, y, index, story, col_w):
    """Two-line cell: pictogram, trust mark, time, region tag; headline below."""
    region, t, trust, headline = story
    color = REGION_COLORS[region]
    draw_story_glyph(canvas, x + 6, y + 7, index % 5, color)
    draw_trust_dot(canvas, x + 22, y + 7, trust)
    canvas.text((x + 32, y), t, font=FONT_TIME, fill=INK)
    tag = region.split()[0][:4].upper()
    tw = canvas.textlength(tag, font=FONT_PIN)
    canvas.text((x + col_w - 4 - tw, y + 1), tag, font=FONT_PIN, fill=MUTED)
    head = fit_text(canvas, headline, FONT_STORY, col_w - 4)
    canvas.text((x, y + 14), head, font=FONT_STORY, fill=INK)


def paint_chess_panel(canvas):
    """Second illustration: the World Chess Championship Game 9 draw."""
    y0 = 546
    canvas.text((EDGE, y0), "SECOND PICTURE  ·  SPORT", font=FONT_SECTION_TAG, fill=RED)
    # small drawn chess board, 8x8
    bx, by, cell = EDGE, y0 + 20, 6
    for r in range(8):
        for c in range(8):
            col = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
            canvas.rectangle([bx + c * cell, by + r * cell,
                              bx + (c + 1) * cell, by + (r + 1) * cell],
                             fill=col)
    canvas.rectangle([bx, by, bx + 8 * cell, by + 8 * cell], outline=INK, width=1)
    # two kings facing off: white king e1, black king e8
    canvas.ellipse([bx + 4 * cell + 1, by + 7 * cell + 1,
                    bx + 5 * cell - 1, by + 8 * cell - 1], fill=(255, 255, 255),
                   outline=INK, width=1)
    canvas.ellipse([bx + 4 * cell + 1, by + 1,
                    bx + 5 * cell - 1, by + cell - 1], fill=INK)
    tx = bx + 8 * cell + 14
    canvas.text((tx, y0 + 20),
                "Game 9: Gukesh goes all-in with the Modern Defence, Sindarov lets a win slip —",
                font=FONT_CAPTION, fill=INK)
    canvas.text((tx, y0 + 38),
                "draw in 41 moves. Sindarov still leads 5.5–3.5 with five games to play.",
                font=FONT_CAPTION, fill=INK)


def paint_story_grid(canvas):
    y0 = 622
    draw_section_heading(canvas, EDGE, y0, "40 STORIES  —  10 REGIONS, EVERY ONE DATED  ·  5 DEC 2026")
    cols = [EDGE, 268, 512, 756]
    col_w = 232
    row_h = 30
    for i, story in enumerate(STORIES):
        col = i % 4
        row = i // 4
        x = cols[col]
        y = y0 + 26 + row * row_h
        draw_story_cell(canvas, x, y, i, story, col_w)


def paint_footer_notes(canvas):
    y0 = 946
    canvas.line([(EDGE, y0), (PAGE_W - EDGE, y0)], fill=INK, width=2)
    y = y0 + 8
    canvas.text((EDGE, y), "HOW TO READ THE MARKS:", font=FONT_SECTION_TAG, fill=INK)
    lx = EDGE + 212
    for level, label in [(2, "confirmed by 2+ wires"),
                         (1, "one source"),
                         (0, "unconfirmed claim")]:
        draw_trust_dot(canvas, lx + 6, y + 7, level)
        canvas.text((lx + 16, y), label, font=FONT_FOOT, fill=INK)
        lx += 16 + canvas.textlength(label, font=FONT_FOOT) + 22
    canvas.text((EDGE, y + 20),
                "Sources: Reuters · AP · AFP · BBC · Al Jazeera · Chess.com · BCCI  —  The World in One Page · 5 Dec 2026",
                font=FONT_FOOT, fill=MUTED)
    canvas.text((EDGE, y + 36),
                "Lead illustration drawn for this page. All 40 stories dated 5 December 2026 (UTC).",
                font=FONT_FOOT, fill=MUTED)


def compose_front_page():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAGE_BG)
    canvas = ImageDraw.Draw(img)
    paint_masthead(canvas)
    paint_lead_story(canvas)
    paint_world_panel(canvas)
    paint_utc_timeline(canvas)
    paint_chess_panel(canvas)
    paint_story_grid(canvas)
    paint_footer_notes(canvas)
    return img


def main():
    img = compose_front_page()
    img.save(OUT, format="PNG")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (OUT, OUT.stat().st_size, digest))


if __name__ == "__main__":
    main()
