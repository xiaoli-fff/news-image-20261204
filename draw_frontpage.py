#!/usr/bin/env python3
"""Render the news-image-20261204 front page: one 1024x1024 PNG.

One page summing up Friday 4 December 2026: a lead story (Kim Jong Un
arrives in Beijing for a state visit), a schematic world map with 10
numbered pins, a UTC timeline with eight ticks, and 40 dated grid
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


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


F_TITLE = font(FONT_BOLD, 34)
F_HEAD = font(FONT_BOLD, 13)
F_SUB = font(FONT_REG, 12)
F_DATE = font(FONT_BOLD, 12)
F_LEAD = font(FONT_BOLD, 30)
F_DECK = font(FONT_REG, 13)
F_CHIP = font(FONT_BOLD, 11)
F_SEC = font(FONT_BOLD, 12)
F_KEY = font(FONT_REG, 10)
F_TICK = font(FONT_BOLD, 10)
F_TIME = font(FONT_BOLD, 11)
F_STORY = font(FONT_REG, 10)
F_FOOT = font(FONT_REG, 10)

# (region, hh:mm UTC, trust 2=confirmed 1=one source 0=unconfirmed, headline)
STORIES = [
    ("Middle East", "00:40", 2, "UAE quits Sudan mediation Quad"),
    ("Middle East", "06:15", 1, "Rubio warns NATO of war spillover risk"),
    ("Middle East", "10:30", 2, "UN report faults Israel over Lebanon war"),
    ("Middle East", "16:20", 1, "Eisenkot in coalition talks after veto bid"),
    ("Europe", "01:05", 2, "Russian strike on Kyiv mall kills four"),
    ("Europe", "05:30", 1, "Poland intercepts Russian spy plane again"),
    ("Europe", "09:45", 2, "Russia summons French, British envoys"),
    ("Europe", "14:10", 1, "Norway party moves to axe Nobel chief"),
    ("Asia", "02:00", 2, "Kim Jong Un arrives in Beijing for state visit"),
    ("Asia", "03:20", 2, "South Korea ex-first lady's jail term upheld"),
    ("Asia", "08:20", 2, "ADB approves $350m education package"),
    ("Asia", "12:40", 1, "Nepal flood toll jumps to 5,366"),
    ("India", "04:15", 2, "Parliament passes women's reservation bills"),
    ("India", "07:30", 1, "CAT 2026 provisional answer key released"),
    ("India", "11:00", 1, "Sweden signals deeper India partnership"),
    ("India", "15:45", 1, "Two held over graffiti at DMK MP's home"),
    ("USA", "13:00", 2, "Senate unanimously passes Epstein bill"),
    ("USA", "15:30", 2, "Senators grill Nvidia CEO Huang over China"),
    ("USA", "18:00", 1, "Trump to speak at TSMC Arizona opening"),
    ("USA", "20:15", 2, "US jobless claims hit 57-year low"),
    ("Latin America", "03:30", 1, "Paraguay ex-first lady in laundering case"),
    ("Latin America", "10:05", 2, "Ecuador journalist murder condemned"),
    ("Latin America", "17:45", 1, "Venezuela's Gonzalez returns from exile"),
    ("Latin America", "21:30", 1, "Haitian forces retake ground from gangs"),
    ("Africa", "06:00", 2, "UN seeks $2.8bn for Horn of Africa hunger"),
    ("Africa", "09:15", 1, "Gambia's Barrow pledges two-term limit"),
    ("Africa", "12:05", 1, "Ethiopia's Abiy to become president"),
    ("Africa", "17:45", 1, "Migrant boat capsizes off Mauritania"),
    ("Oceania", "00:15", 2, "Strongest El Nino on record set to peak"),
    ("Oceania", "04:45", 1, "Albanese denied Costa Rica entry: UN brief"),
    ("Oceania", "08:00", 2, "WBBL: Perth win Super Over, reach final"),
    ("Oceania", "13:30", 1, "Gardner captains WBBL Team of Tournament"),
    ("Tech", "02:20", 2, "Big Tech sounds encryption alarm on AI"),
    ("Tech", "07:10", 2, "Crypto market value falls below $2 trillion"),
    ("Tech", "11:40", 1, "Musk pledges SpaceX shares for US children"),
    ("Tech", "19:30", 1, "Cloudflare warning triggers bitcoin slide"),
    ("Sport", "10:50", 2, "Gukesh draws Game 7, trails 4.5-2.5"),
    ("Sport", "14:00", 1, "Haaland hits milestone as Man City win"),
    ("Sport", "17:20", 1, "Tanvi Sharma advances at Guwahati Masters"),
    ("Sport", "21:00", 2, "Indian women boxers reach World Cup finals"),
]

# (lon, lat, name, one-line key)
PINS = [
    (116.4, 39.9, "Beijing", "Kim arrives by train"),
    (30.5, 50.5, "Kyiv", "mall strike kills four"),
    (35.5, 33.9, "Beirut", "UN report on Lebanon"),
    (77.2, 28.6, "New Delhi", "bills pass parliament"),
    (-77.0, 38.9, "Washington", "Senate passes Epstein bill"),
    (-79.5, -0.2, "Guayaquil", "journalist murder condemned"),
    (36.8, -1.3, "Nairobi", "UN seeks $2.8bn for hunger"),
    (115.9, -31.9, "Perth", "WBBL Super Over win"),
    (90.4, 23.8, "Dhaka", "ADB approves $350m package"),
    (127.0, 37.5, "Seoul", "ex-first lady jailed"),
]

# (hh:mm UTC, label) — eight ticks across the day
TICKS = [
    ("00:15", "El Nino peak"),
    ("02:00", "Kim in Beijing"),
    ("04:15", "India bills pass"),
    ("06:00", "UN hunger appeal"),
    ("10:50", "Gukesh draw"),
    ("13:00", "Epstein bill"),
    ("15:30", "Huang grilled"),
    ("18:00", "Trump at TSMC"),
]

CHIPS = ["FIRST STATE VISIT SINCE 1982", "ARRIVED BY ARMOURED TRAIN",
         "XI PLEDGES SUPPORT"]


def fit(draw, text, fnt, width):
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
    head = fit(draw, headline, F_STORY, col_w - 4)
    draw.text((x, y + 14), head, font=F_STORY, fill=INK)


def section_title(draw, x, y, text):
    draw.text((x, y), text, font=F_SEC, fill=RED)
    draw.line([(x, y + 18), (W - MARGIN, y + 18)], fill=RULE, width=1)


def header(draw):
    draw.text((MARGIN, 14), "THE WORLD IN ONE PAGE", font=F_TITLE, fill=INK)
    date = "FRIDAY, 4 DECEMBER 2026"
    dw = draw.textlength(date, font=F_DATE)
    draw.text((W - MARGIN - dw, 26), date, font=F_DATE, fill=INK)
    draw.line([(MARGIN, 58), (W - MARGIN, 58)], fill=INK, width=2)
    draw.text((MARGIN, 64),
              "40 STORIES  ·  10 REGIONS  ·  WORLD MAP + NUMBERED PINS  ·  UTC TIMELINE  ·  TRUST LEGEND  ·  ILLUSTRATED",
              font=F_SUB, fill=MUTED)


def lead(draw):
    y0 = 92
    draw.text((MARGIN, y0), "LEAD STORY  ·  ASIA", font=F_HEAD, fill=RED)
    draw.text((MARGIN, y0 + 20), "Kim in Beijing", font=F_LEAD, fill=INK)
    draw.text((MARGIN, y0 + 52), "first state visit in 44 years", font=F_LEAD, fill=INK)
    deck = ("North Korea's leader arrives by armoured train for\n"
            "talks with Xi Jinping, his first state visit to China\n"
            "since 1982, days before a Trump-Xi meeting at the G20.")
    draw.multiline_text((MARGIN, y0 + 96), deck, font=F_DECK, fill=INK, spacing=4)
    cx = MARGIN
    for chip in CHIPS:
        w = draw.textlength(chip, font=F_CHIP) + 18
        draw.rounded_rectangle([cx, y0 + 168, cx + w, y0 + 192],
                               radius=11, fill=CHIP_BG, outline=RULE)
        draw.text((cx + 9, y0 + 174), chip, font=F_CHIP, fill=INK)
        cx += w + 10
    # illustration strip: red sun, gate, armoured train
    lead_art(draw, 616, y0, 1000, y0 + 200)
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
    y0 = 296
    section_title(draw, MARGIN, y0, "THE WORLD AT A GLANCE  —  10 PLACES TO WATCH")
    mx0, my0, mx1, my1 = MARGIN, y0 + 26, 620, y0 + 204
    draw.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE)
    # abstract landmasses: a few soft blobs, no real coastline
    for cx, cy, rx, ry in [(150, 400, 90, 34), (300, 385, 110, 42),
                           (470, 400, 120, 40), (580, 440, 70, 28),
                           (210, 460, 70, 24), (520, 465, 90, 26)]:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=LAND)
    for gy in (my0 + 44, my0 + 88, my0 + 132):
        draw.line([(mx0, gy), (mx1, gy)], fill=(224, 230, 234), width=1)
    for i, (lon, lat, name, _note) in enumerate(PINS, start=1):
        px, py = project(lon, lat, mx0 + 8, my0 + 8, mx1 - 8, my1 - 8)
        draw_pin(draw, px, py, i)
    kx = 636
    draw.text((kx, y0 + 26), "WHERE THE PINS SIT", font=F_HEAD, fill=INK)
    for i, (_lon, _lat, name, note) in enumerate(PINS, start=1):
        yy = y0 + 50 + (i - 1) * 17
        draw_pin(draw, kx + 6, yy + 6, i, r=6, text_dy=-5, rim=False)
        draw.text((kx + 20, yy), "%s — %s" % (name, note), font=F_KEY, fill=INK)


def timeline(draw):
    y0 = 508
    section_title(draw, MARGIN, y0, "4 DECEMBER 2026  —  UTC TIMELINE")
    x0, x1, yline = MARGIN + 16, W - MARGIN - 16, y0 + 52
    draw.line([(x0, yline), (x1, yline)], fill=INK, width=2)
    for hour in range(0, 25, 3):
        x = x0 + hour / 24.0 * (x1 - x0)
        draw.line([(x, yline - 5), (x, yline + 5)], fill=INK, width=1)
        lab = "%02d:00" % hour
        lw = draw.textlength(lab, font=F_TICK)
        draw.text((x - lw / 2, yline + 10), lab, font=F_TICK, fill=MUTED)
    for k, (t, lab) in enumerate(TICKS):
        hh, mm = t.split(":")
        frac = (int(hh) + int(mm) / 60.0) / 24.0
        x = x0 + frac * (x1 - x0)
        draw.ellipse([x - 5, yline - 5, x + 5, yline + 5], fill=RED)
        lw = draw.textlength(lab, font=F_TICK)
        # alternate label height so neighbouring ticks never collide
        dy = -24 if k % 2 == 0 else -40
        draw.text((x - lw / 2, yline + dy), lab, font=F_TICK, fill=INK)


def grid(draw):
    y0 = 588
    section_title(draw, MARGIN, y0, "40 STORIES  —  10 REGIONS, EVERY ONE DATED  ·  4 DEC 2026")
    cols = [MARGIN, 268, 512, 756]
    col_w = 232
    row_h = 34
    for i, story in enumerate(STORIES):
        col = i % 4
        row = i // 4
        x = cols[col]
        y = y0 + 28 + row * row_h
        story_cell(draw, x, y, i, story, col_w)


def footer(draw):
    y0 = 962
    draw.line([(MARGIN, y0), (W - MARGIN, y0)], fill=INK, width=2)
    y = y0 + 10
    draw.text((MARGIN, y), "HOW TO READ THE MARKS:", font=F_HEAD, fill=INK)
    lx = MARGIN + 212
    for level, label in [(2, "confirmed by 2+ wires"),
                         (1, "one source"),
                         (0, "unconfirmed claim")]:
        trust_mark(draw, lx + 6, y + 7, level)
        draw.text((lx + 16, y), label, font=F_FOOT, fill=INK)
        lx += 16 + draw.textlength(label, font=F_FOOT) + 22
    draw.text((MARGIN, y + 22),
              "Sources: Reuters · AP · AFP · Bloomberg · AAP · Cricket Australia  —  The World in One Page · 4 Dec 2026",
              font=F_FOOT, fill=MUTED)
    draw.text((MARGIN, y + 40),
              "Lead illustration drawn for this page. All 40 stories dated 4 December 2026 (UTC).",
              font=F_FOOT, fill=MUTED)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    header(draw)
    lead(draw)
    world_map(draw)
    timeline(draw)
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
