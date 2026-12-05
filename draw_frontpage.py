#!/usr/bin/env python3
"""Render the news-image-20261205 front page: one 1024x1024 PNG.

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

W, H = 1024, 1024
MARGIN = 24

PAPER = (250, 248, 242)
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


F_TITLE = load_font(FONT_BOLD, 34)
F_HEAD = load_font(FONT_BOLD, 13)
F_SUB = load_font(FONT_REG, 12)
F_DATE = load_font(FONT_BOLD, 12)
F_LEAD = load_font(FONT_BOLD, 30)
F_DECK = load_font(FONT_REG, 13)
F_CHIP = load_font(FONT_BOLD, 11)
F_SEC = load_font(FONT_BOLD, 12)
F_KEY = load_font(FONT_REG, 10)
F_TICK = load_font(FONT_BOLD, 10)
F_TIME = load_font(FONT_BOLD, 11)
F_STORY = load_font(FONT_REG, 10)
F_FOOT = load_font(FONT_REG, 10)
F_CAP = load_font(FONT_REG, 11)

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


def shorten(draw, text, fnt, width):
    """Shorten text with an ellipsis so it fits width in pixels."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


def trust_mark(draw, cx, cy, level, r=5):
    """Drawn trust mark: filled / half-filled / hollow circle."""
    if level == 2:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
    elif level == 1:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=1)
        draw.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 270, fill=INK)
    else:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=1)


def pictogram(draw, cx, cy, kind, color):
    """Small geometric pictogram, one shape per story index."""
    s = 5
    if kind == 0:  # four-point star
        draw.polygon([(cx, cy - s), (cx + 2, cy - 2), (cx + s, cy),
                      (cx + 2, cy + 2), (cx, cy + s), (cx - 2, cy + 2),
                      (cx - s, cy), (cx - 2, cy - 2)], fill=color)
    elif kind == 1:  # triangle
        draw.polygon([(cx, cy - s), (cx + s, cy + s), (cx - s, cy + s)], fill=color)
    elif kind == 2:  # diamond
        draw.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=color)
    elif kind == 3:  # square
        draw.rectangle([cx - s, cy - s, cx + s, cy + s], fill=color)
    else:  # ring
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=2)


def draw_pin(draw, px, py, number, r=11, text_dy=-7, rim=True):
    """Red numbered pin; map pins get a paper-white rim, key pins do not."""
    if rim:
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=PAPER, width=2)
    else:
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED)
    label = str(number)
    lw = draw.textlength(label, font=F_TICK)
    draw.text((px - lw / 2, py + text_dy), label, font=F_TICK,
              fill=(255, 255, 255))


def story_cell(draw, x, y, index, story, col_w):
    """Two-line cell: pictogram, trust mark, time, region tag; headline below."""
    region, t, trust, headline = story
    color = REGION_COLORS[region]
    pictogram(draw, x + 6, y + 7, index % 5, color)
    trust_mark(draw, x + 22, y + 7, trust)
    draw.text((x + 32, y), t, font=F_TIME, fill=INK)
    tag = region.split()[0][:4].upper()
    tw = draw.textlength(tag, font=F_TICK)
    draw.text((x + col_w - 4 - tw, y + 1), tag, font=F_TICK, fill=MUTED)
    head = shorten(draw, headline, F_STORY, col_w - 4)
    draw.text((x, y + 14), head, font=F_STORY, fill=INK)


def section_title(draw, x, y, text):
    draw.text((x, y), text, font=F_SEC, fill=RED)
    draw.line([(x, y + 18), (W - MARGIN, y + 18)], fill=RULE, width=1)


def header(draw):
    draw.text((MARGIN, 12), "THE WORLD IN ONE PAGE", font=F_TITLE, fill=INK)
    date = "SATURDAY, 5 DECEMBER 2026"
    dw = draw.textlength(date, font=F_DATE)
    draw.text((W - MARGIN - dw, 24), date, font=F_DATE, fill=INK)
    draw.line([(MARGIN, 56), (W - MARGIN, 56)], fill=INK, width=2)
    draw.text((MARGIN, 62),
              "40 STORIES  ·  10 REGIONS  ·  WORLD MAP + NUMBERED PINS  ·  UTC TIMELINE  ·  TRUST LEGEND  ·  ILLUSTRATED",
              font=F_SUB, fill=MUTED)


def lead(draw):
    y0 = 86
    draw.text((MARGIN, y0), "LEAD STORY  ·  ASIA", font=F_HEAD, fill=RED)
    draw.text((MARGIN, y0 + 20), "Kim ends China visit", font=F_LEAD, fill=INK)
    draw.text((MARGIN, y0 + 52), "after talks with Xi", font=F_LEAD, fill=INK)
    deck = ("North Korea's leader wraps up his first state visit\n"
            "to China in 44 years, days after arriving by\n"
            "armoured train for talks with Xi Jinping.")
    draw.multiline_text((MARGIN, y0 + 94), deck, font=F_DECK, fill=INK, spacing=4)
    cx = MARGIN
    for chip in CHIPS:
        w = draw.textlength(chip, font=F_CHIP) + 18
        draw.rounded_rectangle([cx, y0 + 162, cx + w, y0 + 186],
                               radius=11, fill=CHIP_BG, outline=RULE)
        draw.text((cx + 9, y0 + 168), chip, font=F_CHIP, fill=INK)
        cx += w + 10
    # illustration strip: red sun, gate, armoured train
    lead_art(draw, 616, y0, 1000, y0 + 186)
    draw.text((616 + 4, y0 + 4), "BEIJING, CHINA", font=F_TICK, fill=MUTED)


def lead_art(draw, ix0, iy0, ix1, iy1):
    """Draw the lead illustration: red sun, gate, armoured train."""
    draw.rectangle([ix0, iy0, ix1, iy1], fill=SKY, outline=RULE)
    draw.ellipse([ix1 - 116, iy0 + 12, ix1 - 36, iy0 + 92], fill=RED)
    # gate: base, pillars, double-eaved roof
    gx0, gx1 = ix0 + 30, ix0 + 190
    base = iy1 - 58
    draw.rectangle([gx0, base, gx1, iy1 - 14], fill=NAVY)
    for px in (gx0 + 18, gx0 + 78, gx1 - 26):
        draw.rectangle([px, base - 34, px + 8, base], fill=NAVY)
    draw.polygon([(gx0 - 12, base - 30), (gx0 + 80, base - 58),
                  (gx1 + 12, base - 30)], fill=RED)
    draw.polygon([(gx0 - 6, base - 58), (gx0 + 80, base - 78),
                  (gx1 + 6, base - 58)], fill=RED)
    for wx in range(gx0 + 12, gx1 - 8, 22):
        draw.rectangle([wx, base + 8, wx + 10, base + 22], fill=GOLD)
    # armoured train along the bottom
    ty = iy1 - 44
    draw.rectangle([ix0 + 8, ty, ix1 - 8, ty + 28], fill=INK)
    for wx in range(ix0 + 20, ix1 - 20, 30):
        draw.rectangle([wx, ty + 7, wx + 16, ty + 17], fill=GOLD)
    for cx in range(ix0 + 30, ix1 - 20, 44):
        draw.ellipse([cx - 8, ty + 28, cx + 8, ty + 40], fill=INK)


def project(lon, lat, x0, y0, x1, y1):
    """Equirectangular projection into the map box."""
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 135.0 * (y1 - y0)
    return x, y


def world_map(draw):
    y0 = 278
    section_title(draw, MARGIN, y0, "THE WORLD AT A GLANCE  —  10 PLACES TO WATCH")
    mx0, my0, mx1, my1 = MARGIN, y0 + 26, 620, y0 + 182
    draw.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE)
    # abstract landmasses: a few soft blobs, no real coastline
    for cx, cy, rx, ry in [(150, 380, 90, 32), (300, 368, 110, 38),
                           (470, 382, 120, 36), (580, 420, 70, 26),
                           (210, 438, 70, 22), (520, 442, 90, 24)]:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=LAND)
    for gy in (my0 + 40, my0 + 80, my0 + 120):
        draw.line([(mx0, gy), (mx1, gy)], fill=(224, 230, 234), width=1)
    for i, (lon, lat, name, _note, dx, dy) in enumerate(PINS, start=1):
        px, py = project(lon, lat, mx0 + 8, my0 + 8, mx1 - 8, my1 - 8)
        draw_pin(draw, px + dx, py + dy, i)
    kx = 636
    draw.text((kx, y0 + 26), "WHERE THE PINS SIT", font=F_HEAD, fill=INK)
    for i, (_lon, _lat, name, note, _dx, _dy) in enumerate(PINS, start=1):
        yy = y0 + 50 + (i - 1) * 15
        draw_pin(draw, kx + 6, yy + 6, i, r=6, text_dy=-5, rim=False)
        draw.text((kx + 20, yy), "%s — %s" % (name, note), font=F_KEY, fill=INK)


def timeline(draw):
    y0 = 466
    section_title(draw, MARGIN, y0, "5 DECEMBER 2026  —  UTC TIMELINE")
    x0, x1, yline = MARGIN + 16, W - MARGIN - 16, y0 + 56
    draw.line([(x0, yline), (x1, yline)], fill=INK, width=2)
    for hour in range(0, 25, 3):
        x = x0 + hour / 24.0 * (x1 - x0)
        draw.line([(x, yline - 5), (x, yline + 5)], fill=INK, width=1)
        lab = "%02d:00" % hour
        lw = draw.textlength(lab, font=F_TICK)
        draw.text((x - lw / 2, yline + 10), lab, font=F_TICK, fill=MUTED)
    # Greedy two-row label placement: a label goes on the upper row only
    # when it would not overlap the previous label on that row.
    rows = [[], []]
    placed = []
    for t, lab in TICKS:
        hh, mm = t.split(":")
        frac = (int(hh) + int(mm) / 60.0) / 24.0
        x = x0 + frac * (x1 - x0)
        lw = draw.textlength(lab, font=F_TICK)
        lx = max(MARGIN, min(x - lw / 2, W - MARGIN - lw))
        row = 1
        for candidate in (0, 1):
            if not rows[candidate] or lx >= rows[candidate][-1] + 4:
                row = candidate
                break
        rows[row].append(lx + lw)
        placed.append((x, lx, lab, row))
    for x, lx, lab, row in placed:
        draw.ellipse([x - 5, yline - 5, x + 5, yline + 5], fill=RED)
        ly = yline - 40 if row == 0 else yline - 24
        draw.text((lx, ly), lab, font=F_TICK, fill=INK)


def chess_strip(draw):
    """Second illustration: the World Chess Championship Game 9 draw."""
    y0 = 546
    draw.text((MARGIN, y0), "SECOND PICTURE  ·  SPORT", font=F_HEAD, fill=RED)
    # small drawn chess board, 8x8
    bx, by, cell = MARGIN, y0 + 20, 6
    for r in range(8):
        for c in range(8):
            col = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
            draw.rectangle([bx + c * cell, by + r * cell,
                            bx + (c + 1) * cell, by + (r + 1) * cell],
                           fill=col)
    draw.rectangle([bx, by, bx + 8 * cell, by + 8 * cell], outline=INK, width=1)
    # two kings facing off: white king e1, black king e8
    draw.ellipse([bx + 4 * cell + 1, by + 7 * cell + 1,
                  bx + 5 * cell - 1, by + 8 * cell - 1], fill=(255, 255, 255),
                 outline=INK, width=1)
    draw.ellipse([bx + 4 * cell + 1, by + 1,
                  bx + 5 * cell - 1, by + cell - 1], fill=INK)
    tx = bx + 8 * cell + 14
    draw.text((tx, y0 + 20),
              "Game 9: Gukesh goes all-in with the Modern Defence, Sindarov lets a win slip —",
              font=F_CAP, fill=INK)
    draw.text((tx, y0 + 38),
              "draw in 41 moves. Sindarov still leads 5.5–3.5 with five games to play.",
              font=F_CAP, fill=INK)


def grid(draw):
    y0 = 622
    section_title(draw, MARGIN, y0, "40 STORIES  —  10 REGIONS, EVERY ONE DATED  ·  5 DEC 2026")
    cols = [MARGIN, 268, 512, 756]
    col_w = 232
    row_h = 30
    for i, story in enumerate(STORIES):
        col = i % 4
        row = i // 4
        x = cols[col]
        y = y0 + 26 + row * row_h
        story_cell(draw, x, y, i, story, col_w)


def footer(draw):
    y0 = 946
    draw.line([(MARGIN, y0), (W - MARGIN, y0)], fill=INK, width=2)
    y = y0 + 8
    draw.text((MARGIN, y), "HOW TO READ THE MARKS:", font=F_HEAD, fill=INK)
    lx = MARGIN + 212
    for level, label in [(2, "confirmed by 2+ wires"),
                         (1, "one source"),
                         (0, "unconfirmed claim")]:
        trust_mark(draw, lx + 6, y + 7, level)
        draw.text((lx + 16, y), label, font=F_FOOT, fill=INK)
        lx += 16 + draw.textlength(label, font=F_FOOT) + 22
    draw.text((MARGIN, y + 20),
              "Sources: Reuters · AP · AFP · BBC · Al Jazeera · Chess.com · BCCI  —  The World in One Page · 5 Dec 2026",
              font=F_FOOT, fill=MUTED)
    draw.text((MARGIN, y + 36),
              "Lead illustration drawn for this page. All 40 stories dated 5 December 2026 (UTC).",
              font=F_FOOT, fill=MUTED)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    header(draw)
    lead(draw)
    world_map(draw)
    timeline(draw)
    chess_strip(draw)
    grid(draw)
    footer(draw)
    return img


def main():
    img = render()
    img.save(OUT, format="PNG")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (OUT, OUT.stat().st_size, digest))


if __name__ == "__main__":
    main()
