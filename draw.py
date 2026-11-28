#!/usr/bin/env python3
"""News front page for Friday 27 November 2026 — drawn entirely in code.

Fresh build: one 1024x1024 broadsheet. 35 stories, 9 regions, 3 hero cards,
10 illustrated secondary cards, an ALSO brief list, a world map with numbered
pins, a red DATE CHECK box and a HOW WE CHECKED footer. No photos.
"""
import textwrap
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024
MARGIN = 14
CONTENT_W = CANVAS_W - 2 * MARGIN

INK = (18, 18, 18)
PAPER = (255, 253, 247)
RED = (178, 18, 22)
DARKRED = (122, 10, 14)
GREY = (105, 105, 100)
LINE = (190, 184, 172)
BAND = (238, 234, 226)
SEA = (214, 230, 240)
LAND = (237, 228, 210)
LAND_EDGE = (150, 135, 105)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _load(path, size, fallbacks=()):
    for cand in (path,) + tuple(fallbacks):
        try:
            return ImageFont.truetype(cand, size)
        except Exception:
            continue
    return ImageFont.load_default()


def serif(size):
    return _load(SERIF, size)


def serif_b(size):
    return _load(SERIF_B, size)


def serif_i(size):
    return _load(SERIF_I, size, (SERIF,))


def sans(size):
    return _load(SANS, size)


def sans_b(size):
    return _load(SANS_B, size)


# ---------------------------------------------------------------- data
# Region order drives the stacked region bar; counts must total 35.
REGION_ORDER = [
    ("Europe", 9, "#B91C1C"),
    ("Americas", 8, "#1D4ED8"),
    ("Middle East", 3, "#B45309"),
    ("South Asia", 3, "#0F766E"),
    ("East Asia", 3, "#7C3AED"),
    ("SE Asia", 3, "#059669"),
    ("Global", 4, "#475569"),
    ("Africa", 1, "#EA580C"),
    ("Oceania", 1, "#0891B2"),
]
REGION_HEX = {name: hexv for name, _, hexv in REGION_ORDER}

UTC_SLOTS = [
    ("04:02", "Trump edits NATO statement"),
    ("07:45", "Indonesia readies 3 chip measures"),
    ("13:08", "Ukraine brief: 155 drones overnight"),
    ("17:00", "No. 13 Iowa hosts Nebraska"),
    ("20:00", "Broncos at Steelers kicks off"),
    ("22:34", "Steelers lead Broncos 27–5"),
]

BIG_NUMBERS = [
    ("155", "DRONES FIRED AT UKRAINE OVERNIGHT"),
    ("110", "DRONES DOWNED BY UKRAINE'S DEFENCES"),
    ("$97.71", "BRENT CRUDE, FIRST WEEKLY GAIN IN 4 WEEKS"),
    ("100,000", "UK RESERVISTS TOLD TO PREPARE"),
    ("12,021", "EBOLA CASES IN DR CONGO"),
    ("27–5", "STEELERS BEAT BRONCOS ON BLACK FRIDAY"),
]

HEROES = [
    {
        "num": 1, "region": "Europe", "kicker": "EU SUMMIT · BRUSSELS",
        "head": "EU SUMMIT FAILS ON €45BN UKRAINE LOAN",
        "banner": "€45BN LOAN · NO DEAL",
        "dek": "Leaders end 12+ hours of talks with no budget deal; "
               "24 states back the loan, decision pushed to December.",
        "src": "AP · Reuters", "scene": "summit",
    },
    {
        "num": 2, "region": "Americas", "kicker": "DIPLOMACY · NATO",
        "head": "TRUMP REWRITES NATO TEXT TO ADD UKRAINE",
        "banner": "1 EDIT · UKRAINE ADDED",
        "dek": "President edits the joint statement shared with chief "
               "Mark Rutte, warning both Russia and Ukraine against widening.",
        "src": "Politico · NATO", "scene": "treaty",
    },
    {
        "num": 3, "region": "Europe", "kicker": "WAR · UKRAINE",
        "head": "155 DRONES RAIN ON UKRAINE OVERNIGHT",
        "banner": "155 DRONES · 110 DOWNED",
        "dek": "Russia fires 155 drones, 83 of them jet-powered Shaheds; "
               "defences down 110, one killed in Zaporizhzhia.",
        "src": "Kyiv Post · Reuters", "scene": "drones",
    },
]

SECONDARY = [
    {"num": 4, "field": "ENERGY", "region": "Middle East",
     "head": "MINES HIT 2 TANKERS OFF OMAN", "big": "2",
     "dek": "Ships catch fire near Khasab.", "src": "Reuters", "scene": "tanker"},
    {"num": 5, "field": "CYBER", "region": "Americas",
     "head": "HACKERS BREACH US AIR FORCE CLOUD", "big": "BREACH",
     "dek": "Cloud One platform compromised.", "src": "Reuters", "scene": "cloud"},
    {"num": 6, "field": "MARKETS", "region": "Global",
     "head": "BRENT HITS $97.71 ON TANKER FEARS", "big": "$97.71",
     "dek": "First weekly gain in four weeks.", "src": "Reuters", "scene": "oil"},
    {"num": 7, "field": "DEFENCE", "region": "Europe",
     "head": "UK PUTS 100,000 RESERVISTS ON ALERT", "big": "100,000",
     "dek": "First call-up warning since Cold War.", "src": "BBC", "scene": "reservist"},
    {"num": 8, "field": "HEALTH", "region": "Global",
     "head": "EBOLA PASSES 12,000 CASES IN CONGO", "big": "12,021",
     "dek": "5,904 dead; fighting drives out.", "src": "Health ministry", "scene": "virus"},
    {"num": 9, "field": "SPORT", "region": "Americas",
     "head": "STEELERS ROUT BRONCOS 27–5", "big": "27–5",
     "dek": "1,102nd unique score in NFL.", "src": "ESPN · NFL", "scene": "football"},
    {"num": 10, "field": "SECURITY", "region": "East Asia",
     "head": "KIM VOWS MORE NUCLEAR WEAPONS", "big": "MORE",
     "dek": "Rejects Trump's offer outright.", "src": "NPR", "scene": "missile"},
    {"num": 11, "field": "TECH", "region": "SE Asia",
     "head": "NVIDIA BLOCKS AI CHIPS TO 4 NATIONS", "big": "4",
     "dek": "Indonesia readies three replies.", "src": "ANTARA", "scene": "chip"},
    {"num": 12, "field": "ECONOMY", "region": "Americas",
     "head": "US GROWTH REVISED UP TO 4.3%", "big": "4.3%",
     "dek": "Trump questions the data, wants.", "src": "Reuters", "scene": "growth"},
    {"num": 13, "field": "CYBER", "region": "Global",
     "head": "FIFA CONFIRMS CYBERATTACK, 12 GB TAKEN", "big": "12 GB",
     "dek": "Hackers got in via one staffer.", "src": "Reuters", "scene": "laptop"},
]

ALSO = [
    (14, "Kyiv", "Ukraine hits Marinovka airfield, Neptune missiles", "Reuters", "Europe"),
    (15, "Berlin", "Russian sabotage in EU up 16% in a year", "Euronews", "Europe"),
    (16, "Gaza", "Israeli strikes kill 10, incl. senior Hamas official", "BBC", "Middle East"),
    (17, "London", "24-hour Tube strike begins across the capital", "BBC", "Europe"),
    (18, "Mexico City", "Hegseth kill-and-hunt splits LatAm", "Reuters", "Americas"),
    (19, "Paris", "Macron: Europe must not abandon Ukraine", "France 24", "Europe"),
    (20, "Seoul", "South Korea returns 6 North Koreans in drifting boat", "AP", "East Asia"),
    (21, "Washington", "Trump rejects Netanyahu Iran-strike push", "Reuters", "Americas"),
    (22, "Karachi", "Building collapse toll rises to 7, 14 missing", "AP", "South Asia"),
    (23, "Bogor", "Gold-mine flood kills 13, 13 still missing", "BBC", "SE Asia"),
    (24, "Islamabad", "Court delays Aleema Khan ruling, 6th time", "Reuters", "South Asia"),
    (25, "Caracas", "Venezuela may lift opposition bans", "La Nación", "Americas"),
    (26, "Quebec", "Premier attacks oath to King Charles III", "CBC", "Americas"),
    (27, "Madrid", "Spain ends election campaign, votes Sunday", "France 24", "Europe"),
    (28, "Paris", "Depardieu faces another court proceeding", "BBC", "Europe"),
    (29, "Yangon", "Myanmar rejects UN court genocide order", "Reuters", "SE Asia"),
    (30, "Nairobi", "UN names 16 hunger hotspots to watch", "UN", "Global"),
    (31, "Wellington", "NZ parliament ties 65–65", "Electoral Commission", "Oceania"),
    (32, "Delhi", "500,000 join Indian grand wedding", "Reuters", "South Asia"),
    (33, "Erbil", "Crowds rally across Kurdistan v Baghdad", "Reuters", "Middle East"),
    (34, "Accra", "Ghana plans $300M AI computing centre", "Asaase Radio", "Africa"),
    (35, "Beijing", "Baidu unveils 280B-parameter ERNIE model", "Baidu", "East Asia"),
]

LEFT_OUT = [
    ("Thanksgiving NFL: Bears, Eagles, Bills win", "Thu 26 Nov"),
    ("Houthi missile hits Saudi refinery", "Thu 26 Nov"),
    ("Tanker fire near Khasab", "Wed 25 Nov"),
    ("EU proposes 22nd Russia sanctions", "Sun 23 Nov"),
    ("Nvidia reinstates Huang as CEO", "Mon 23 Nov"),
    ("COP31 ends without a deal", "Sun 22 Nov"),
    ("Riemann proof claimed", "Fri 20 Nov"),
]
NOT_YET = "Not yet: Spain votes Sun 29 Nov · NZ government talks · US–Iran deal"

# Numbered map pins (lon, lat) for stories 1–13; nudged apart where cities crowd.
PINS = {
    1: (5.0, 52.0), 2: (-80.0, 26.0), 3: (32.0, 49.0), 4: (57.0, 25.0),
    5: (-105.0, 39.0), 6: (12.0, 63.0), 7: (-6.0, 55.0), 8: (23.0, -2.0),
    9: (-87.0, 40.0), 10: (126.0, 39.0), 11: (107.0, -6.0),
    12: (-74.0, 41.0), 13: (14.0, 45.0),
}


# ---------------------------------------------------------------- helpers
def wrap(d, text, font, max_w):
    """Greedy word wrap measured with the real font; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shrink_to_fit(d, text, font_fn, start, max_w, floor=7):
    size = start
    while size > floor:
        f = font_fn(size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font_fn(floor)


def para(d, x, y, text, font, max_w, fill, leading=None):
    """Draw wrapped paragraph; return y just below it."""
    lead = leading if leading is not None else int(font.size * 1.25)
    for line in wrap(d, text, font, max_w):
        d.text((x, y), line, font=font, fill=fill)
        y += lead
    return y


def banner_strip(d, box, label, size=15):
    """Dark strip with a bold white big-number label, inside an illustration."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(20, 20, 20))
    f = shrink_to_fit(d, label, sans_b, size, (x1 - x0) - 10)
    tw = d.textlength(label, font=f)
    d.text(((x0 + x1 - tw) / 2, y0 + (y1 - y0 - f.size) / 2 - 1),
           label, font=f, fill=(255, 255, 255))


def audit_counts():
    """Region bar must equal the stories actually on the page."""
    tally = Counter()
    for story in HEROES + SECONDARY:
        tally[story["region"]] += 1
    for _, _, _, region in [(n, c, h, r) for n, c, h, _, r in ALSO]:
        tally[region] += 1
    assert sum(tally.values()) == 35, f"story total {sum(tally.values())} != 35"
    for name, want, _ in REGION_ORDER:
        got = tally[name]
        assert got == want, f"region {name}: {got} != {want}"
    assert sum(w for _, w, _ in REGION_ORDER) == 35
    assert len(HEROES) == 3 and len(SECONDARY) == 10 and len(ALSO) == 22
    return tally


# ---------------------------------------------------------------- scenes
# Flat-colour coded illustrations. Each fills its box; the caller overlays
# the dark big-number banner along the bottom edge afterwards.
def _rel(box, fx0, fy0, fx1, fy1):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    return (x0 + w * fx0, y0 + h * fy0, x0 + w * fx1, y0 + h * fy1)


def scene_summit(d, box):
    d.rectangle(box, fill=(28, 52, 92))
    x0, y0, x1, y1 = box
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2 - 6, (y1 - y0) * 0.30
    import math
    for k in range(12):
        a = math.pi * 2 * k / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.regular_polygon((sx, sy, 5), 5, fill=(245, 200, 40))
    d.rectangle(_rel(box, 0.10, 0.78, 0.90, 0.92), fill=(120, 72, 32))
    d.rectangle(_rel(box, 0.16, 0.62, 0.20, 0.78), fill=(245, 200, 40))
    d.rectangle(_rel(box, 0.80, 0.62, 0.84, 0.78), fill=(178, 18, 22))


def scene_treaty(d, box):
    d.rectangle(box, fill=(232, 226, 208))
    d.rectangle(_rel(box, 0.22, 0.10, 0.78, 0.88), fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.rectangle(_rel(box, 0.22, 0.10, 0.78, 0.24), fill=(28, 52, 92))
    for i, yy in enumerate((0.32, 0.44, 0.56, 0.68)):
        d.line([_rel(box, 0.28, yy, 0.72, yy)[0:2],
                _rel(box, 0.28, yy, 0.72, yy)[2:4]], fill=(150, 150, 150), width=2)
    d.line([_rel(box, 0.60, 0.44, 0.78, 0.38)[0:2],
            _rel(box, 0.60, 0.44, 0.78, 0.38)[2:4]], fill=RED, width=4)
    d.ellipse(_rel(box, 0.62, 0.55, 0.74, 0.72), outline=RED, width=3)


def scene_drones(d, box):
    d.rectangle(box, fill=(14, 22, 46))
    x0, y0, x1, y1 = box
    d.ellipse(_rel(box, 0.78, 0.06, 0.90, 0.24), fill=(235, 230, 200))
    d.rectangle(_rel(box, 0.0, 0.86, 1.0, 1.0), fill=(40, 32, 26))
    import math
    for k in range(9):
        px = x0 + (x1 - x0) * (0.08 + 0.10 * k)
        py = y0 + (y1 - y0) * (0.18 + 0.07 * ((k * 7) % 4))
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 255, 255))
        d.line((px - 14, py + 4, px - 3, py + 1), fill=(180, 180, 180), width=2)
    for cx, cy, r, col in ((0.30, 0.62, 12, (240, 120, 30)),
                           (0.62, 0.55, 9, (250, 180, 60))):
        px, py = x0 + (x1 - x0) * cx, y0 + (y1 - y0) * cy
        rr = (y1 - y0) * 0.10
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line((px, py, px + rr * math.cos(a), py + rr * math.sin(a)),
                   fill=col, width=3)


def scene_tanker(d, box):
    d.rectangle(box, fill=(46, 110, 150))
    d.rectangle(_rel(box, 0.08, 0.58, 0.92, 0.72), fill=(30, 30, 34))
    d.rectangle(_rel(box, 0.16, 0.40, 0.46, 0.58), fill=(178, 60, 30))
    d.rectangle(_rel(box, 0.50, 0.40, 0.66, 0.58), fill=(60, 120, 60))
    x0, y0, x1, y1 = box
    for fx, fy, s in ((0.30, 0.34, 14), (0.58, 0.30, 18), (0.70, 0.38, 11)):
        px, py = x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy
        d.polygon([(px, py - s), (px - s * 0.7, py + s * 0.6),
                   (px + s * 0.7, py + s * 0.6)], fill=(250, 140, 20))
        d.ellipse((px - s * 0.5, py - s * 1.5, px + s * 0.5, py - s * 0.5),
                  fill=(120, 120, 120))


def scene_cloud(d, box):
    d.rectangle(box, fill=(70, 96, 130))
    d.ellipse(_rel(box, 0.18, 0.30, 0.46, 0.62), fill=(255, 255, 255))
    d.ellipse(_rel(box, 0.36, 0.22, 0.66, 0.58), fill=(255, 255, 255))
    d.ellipse(_rel(box, 0.58, 0.32, 0.84, 0.62), fill=(235, 235, 235))
    x0, y0, x1, y1 = box
    lx, ly = x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.60
    d.arc((lx - 9, ly - 14, lx + 9, ly + 2), 180, 360, fill=RED, width=4)
    d.rectangle((lx - 11, ly, lx + 11, ly + 14), fill=RED)


def scene_oil(d, box):
    d.rectangle(box, fill=(28, 28, 32))
    d.rectangle(_rel(box, 0.10, 0.42, 0.34, 0.86), fill=(120, 30, 30))
    d.ellipse(_rel(box, 0.10, 0.36, 0.34, 0.48), fill=(160, 50, 50))
    d.ellipse(_rel(box, 0.10, 0.80, 0.34, 0.92), fill=(90, 20, 20))
    pts = [(0.44, 0.78), (0.56, 0.62), (0.68, 0.66), (0.80, 0.40), (0.92, 0.24)]
    x0, y0, x1, y1 = box
    xy = [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b) for a, b in pts]
    d.line(xy, fill=(60, 200, 90), width=4, joint="curve")


def scene_reservist(d, box):
    d.rectangle(box, fill=(74, 96, 52))
    d.pieslice(_rel(box, 0.30, 0.18, 0.70, 0.62), 180, 360, fill=(52, 68, 38))
    d.rectangle(_rel(box, 0.24, 0.58, 0.76, 0.66), fill=(52, 68, 38))
    d.rectangle(_rel(box, 0.34, 0.70, 0.66, 0.92), fill=(90, 100, 60))
    x0, y0, x1, y1 = box
    cx, cy = x0 + (x1 - x0) * 0.82, y0 + (y1 - y0) * 0.28
    d.regular_polygon((cx, cy, 10), 5, fill=(245, 200, 40))


def scene_virus(d, box):
    d.rectangle(box, fill=(14, 92, 88))
    x0, y0, x1, y1 = box
    import math
    for cx, cy, r in ((0.32, 0.45, 0.20), (0.68, 0.55, 0.16)):
        px, py = x0 + (x1 - x0) * cx, y0 + (y1 - y0) * cy
        rr = (y1 - y0) * r
        for k in range(8):
            a = math.pi * 2 * k / 8
            d.line((px + rr * 0.8 * math.cos(a), py + rr * 0.8 * math.sin(a),
                    px + rr * 1.35 * math.cos(a), py + rr * 1.35 * math.sin(a)),
                   fill=(200, 240, 230), width=3)
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(16, 120, 110))
        d.ellipse((px - rr * 0.4, py - rr * 0.4, px + rr * 0.2, py + rr * 0.2),
                  fill=(200, 240, 230))


def scene_football(d, box):
    d.rectangle(box, fill=(34, 110, 58))
    for fx in (0.25, 0.50, 0.75):
        x0, y0, x1, y1 = box
        xx = x0 + (x1 - x0) * fx
        d.line((xx, y0, xx, y1), fill=(255, 255, 255), width=2)
    d.ellipse(_rel(box, 0.36, 0.32, 0.64, 0.68), fill=(120, 66, 30))
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.line((cx - 12, cy, cx + 12, cy), fill=(255, 255, 255), width=2)
    for dx in (-8, -3, 2, 7):
        d.line((cx + dx, cy - 4, cx + dx, cy + 4), fill=(255, 255, 255), width=2)


def scene_missile(d, box):
    d.rectangle(box, fill=(96, 22, 26))
    x0, y0, x1, y1 = box
    d.polygon([(x0 + (x1 - x0) * 0.52, y0 + (y1 - y0) * 0.10),
               (x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.42),
               (x0 + (x1 - x0) * 0.42, y0 + (y1 - y0) * 0.42)], fill=(220, 220, 220))
    d.rectangle(_rel(box, 0.42, 0.42, 0.62, 0.78), fill=(200, 200, 200))
    d.polygon([(x0 + (x1 - x0) * 0.42, y0 + (y1 - y0) * 0.78),
               (x0 + (x1 - x0) * 0.34, y0 + (y1 - y0) * 0.92),
               (x0 + (x1 - x0) * 0.46, y0 + (y1 - y0) * 0.86)], fill=(250, 140, 20))
    d.polygon([(x0 + (x1 - x0) * 0.62, y0 + (y1 - y0) * 0.78),
               (x0 + (x1 - x0) * 0.70, y0 + (y1 - y0) * 0.92),
               (x0 + (x1 - x0) * 0.58, y0 + (y1 - y0) * 0.86)], fill=(250, 140, 20))


def scene_chip(d, box):
    d.rectangle(box, fill=(18, 18, 22))
    x0, y0, x1, y1 = box
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) * 0.26
    for i in range(4):
        off = -s * 0.6 + i * s * 0.4
        d.rectangle((x0 + (x1 - x0) * 0.12, cy + off - 2,
                     x0 + (x1 - x0) * 0.30, cy + off + 2), fill=(180, 180, 180))
        d.rectangle((x0 + (x1 - x0) * 0.70, cy + off - 2,
                     x0 + (x1 - x0) * 0.88, cy + off + 2), fill=(180, 180, 180))
    d.rectangle((cx - s, cy - s, cx + s, cy + s), fill=(40, 90, 160),
                outline=(140, 180, 230), width=2)
    d.rectangle((cx - s * 0.45, cy - s * 0.45, cx + s * 0.45, cy + s * 0.45),
                fill=(20, 50, 100))


def scene_growth(d, box):
    d.rectangle(box, fill=(30, 70, 140))
    bars = [(0.14, 0.55), (0.32, 0.44), (0.50, 0.50), (0.68, 0.28), (0.86, 0.16)]
    for fx, fh in bars:
        d.rectangle(_rel(box, fx - 0.06, 1.0 - fh, fx + 0.06, 0.92),
                    fill=(255, 255, 255))
    x0, y0, x1, y1 = box
    d.line([(x0 + (x1 - x0) * 0.10, y0 + (y1 - y0) * 0.60),
            (x0 + (x1 - x0) * 0.90, y0 + (y1 - y0) * 0.14)],
           fill=(245, 200, 40), width=4)


def scene_laptop(d, box):
    d.rectangle(box, fill=(40, 44, 52))
    d.rectangle(_rel(box, 0.28, 0.16, 0.72, 0.70), fill=(16, 16, 20),
                outline=(150, 150, 150), width=2)
    d.polygon(_rel(box, 0.20, 0.70, 0.80, 0.70) + _rel(box, 0.24, 0.82, 0.76, 0.82),
              fill=(90, 90, 96))
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.42
    s = (y1 - y0) * 0.20
    d.polygon([(cx, cy - s), (cx - s, cy + s * 0.8), (cx + s, cy + s * 0.8)],
              fill=(250, 200, 20))
    d.text((cx - 2, cy - 4), "!", font=sans_b(14), fill=(0, 0, 0))


SCENES = {
    "summit": scene_summit, "treaty": scene_treaty, "drones": scene_drones,
    "tanker": scene_tanker, "cloud": scene_cloud, "oil": scene_oil,
    "reservist": scene_reservist, "virus": scene_virus,
    "football": scene_football, "missile": scene_missile, "chip": scene_chip,
    "growth": scene_growth, "laptop": scene_laptop,
}


def number_chip(d, cx, cy, num, r=9):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255),
              outline=RED, width=2)
    f = sans_b(11 if r >= 9 else 9)
    label = str(num)
    tw = d.textlength(label, font=f)
    d.text((cx - tw / 2, cy - f.size / 2 - 1), label, font=f, fill=RED)


# ---------------------------------------------------------------- header
def paint_top_strip(d, y):
    d.text((MARGIN, y), "THE WORLD IN ONE DAY", font=sans_b(11), fill=INK)
    right = "35 STORIES · 9 REGIONS · 14 FIELDS · ALL FROM FRIDAY 27 NOVEMBER 2026"
    f = sans(10)
    d.text((CANVAS_W - MARGIN - d.textlength(right, font=f), y + 1),
           right, font=f, fill=GREY)
    return y + 16


def paint_masthead(d, y):
    title = "Friday 27 November 2026"
    f = serif_b(44)
    d.text(((CANVAS_W - d.textlength(title, font=f)) / 2, y),
           title, font=f, fill=INK)
    y += 52
    d.line((MARGIN, y, CANVAS_W - MARGIN, y), fill=RED, width=3)
    d.line((MARGIN, y + 4, CANVAS_W - MARGIN, y + 4), fill=INK, width=1)
    teaser = ("EU summit fails on €45bn loan · Trump rewrites NATO text · "
              "155 drones rain on Ukraine")
    tf = serif_i(13)
    d.text(((CANVAS_W - d.textlength(teaser, font=tf)) / 2, y + 8),
           teaser, font=tf, fill=RED)
    return y + 28


def paint_utc(d, y):
    d.rectangle((MARGIN, y, CANVAS_W - MARGIN, y + 30), fill=BAND)
    col_w = CONTENT_W / 6
    for i, (clock, label) in enumerate(UTC_SLOTS):
        x = MARGIN + i * col_w + 6
        d.text((x, y + 3), clock, font=sans_b(10), fill=RED)
        para(d, x, y + 15, label, sans(8), col_w - 12, INK, leading=9)
        if i:
            d.line((MARGIN + i * col_w, y + 4, MARGIN + i * col_w, y + 26),
                   fill=LINE, width=1)
    return y + 30


def paint_big_numbers(d, y):
    col_w = CONTENT_W / 6
    for i, (num, label) in enumerate(BIG_NUMBERS):
        x = MARGIN + i * col_w + 6
        d.text((x, y), num, font=sans_b(17), fill=RED)
        para(d, x, y + 22, label, sans(7), col_w - 12, INK, leading=9)
        if i:
            d.line((MARGIN + i * col_w, y + 2, MARGIN + i * col_w, y + 42),
                   fill=LINE, width=1)
    return y + 44


def paint_region_bar(d, y):
    legend = "  ·  ".join(f"{n} {c}" for n, c, _ in REGION_ORDER)
    d.text((MARGIN, y), "STORIES BY REGION —", font=sans_b(9), fill=INK)
    lx = MARGIN + d.textlength("STORIES BY REGION —  ", font=sans_b(9))
    d.text((lx, y), legend, font=sans(8), fill=GREY)
    y += 13
    x = MARGIN
    short = {"Middle East": "M. East", "South Asia": "S. Asia",
             "East Asia": "E. Asia"}
    for name, count, hexv in REGION_ORDER:
        w = CONTENT_W * count / 35.0
        d.rectangle((x, y, x + w, y + 16), fill=hexv)
        tag = short.get(name, name)
        if w >= 78:
            f = sans_b(8)
            d.text((x + 5, y + 3), f"{tag} {count}", font=f, fill=(255, 255, 255))
        elif w >= 24:
            f = sans_b(8)
            d.text((x + w / 2 - 3, y + 3), str(count), font=f, fill=(255, 255, 255))
        x += w
    return y + 16


# ---------------------------------------------------------------- cards
def paint_hero(d, x, y, w, h, story):
    illo_h = 118
    box = (x, y, x + w, y + illo_h)
    SCENES[story["scene"]](d, box)
    d.rectangle((x, y, x + w, y + illo_h), outline=INK, width=1)
    banner_strip(d, (x, y + illo_h - 22, x + w, y + illo_h),
                 story["banner"], size=15)
    number_chip(d, x + 14, y + 14, story["num"], r=10)
    cy = y + illo_h + 6
    d.text((x, cy), story["kicker"], font=sans_b(9), fill=RED)
    cy += 12
    f = serif_b(15)
    lines = wrap(d, story["head"], f, w)
    if len(lines) > 2:
        f = serif_b(14)
        lines = wrap(d, story["head"], f, w)
    for line in lines[:3]:
        d.text((x, cy), line, font=f, fill=INK)
        cy += 18
    room = (y + h - 12) - cy
    max_dek = max(2, room // 12)
    dlines = wrap(d, story["dek"], sans(10), w)[:max_dek]
    for line in dlines:
        d.text((x, cy), line, font=sans(10), fill=(60, 60, 60))
        cy += 12
    d.text((x, y + h - 11), story["src"], font=sans(8), fill=GREY)


def paint_secondary(d, x, y, w, h, story):
    illo_h = 40
    box = (x, y, x + w, y + illo_h)
    SCENES[story["scene"]](d, box)
    d.rectangle((x, y, x + w, y + illo_h), outline=INK, width=1)
    banner_strip(d, (x, y + illo_h - 15, x + w, y + illo_h),
                 story["big"], size=12)
    number_chip(d, x + 11, y + 11, story["num"], r=8)
    cy = y + illo_h + 3
    lines = wrap(d, story["head"], sans_b(10), w)[:2]
    for line in lines:
        d.text((x, cy), line, font=sans_b(10), fill=INK)
        cy += 12
    d.text((x, cy + 1), story["dek"], font=sans(8), fill=(60, 60, 60))
    cy += 11
    d.text((x, cy + 1), f"{story['field']} · {story['src']}",
           font=sans(7), fill=GREY)


# ---------------------------------------------------------------- also list
def paint_also(d, x, y, w, h):
    d.text((x, y), "ALSO — IN BRIEF", font=sans_b(10), fill=INK)
    right = "22 MORE STORIES · NOS. 14–35"
    f = sans(8)
    d.text((x + w - d.textlength(right, font=f), y + 1), right, font=f, fill=GREY)
    d.line((x, y + 14, x + w, y + 14), fill=INK, width=1)
    col_w = (w - 16) / 2
    row_h = (h - 16) / 11
    for col in range(2):
        cx = x + col * (col_w + 16)
        for row in range(11):
            num, city, head, src, region = ALSO[col * 11 + row]
            ry = y + 16 + row * row_h
            fx = cx
            nf = sans_b(9)
            d.text((fx, ry), str(num), font=nf, fill=REGION_HEX[region])
            fx += d.textlength(str(num) + " ", font=nf)
            cf = sans_b(9)
            d.text((fx, ry), city, font=cf, fill=INK)
            fx += d.textlength(city + " — ", font=cf)
            suffix = f" ({src})"
            avail = cx + col_w - fx - d.textlength(suffix, font=sans(8))
            words, shown = head.split(), ""
            for word in words:
                trial = (shown + " " + word).strip()
                if d.textlength(trial, font=sans(9)) <= avail or not shown:
                    shown = trial
                else:
                    break
            if len(shown) < len(head):
                shown = shown.rsplit(" ", 1)[0] + " …" if " " in shown else shown + "…"
            d.text((fx, ry), shown, font=sans(9), fill=(60, 60, 60))
            fx += d.textlength(shown, font=sans(9))
            d.text((fx, ry), suffix, font=sans(8), fill=GREY)


# ---------------------------------------------------------------- world map
NORTH_AMERICA = [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
    (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
    (-105, 20), (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9), (-77, 7),
    (-72, 10), (-64, 11), (-60, 8), (-55, 5), (-52, 4), (-54, 2), (-58, 6),
    (-60, 10), (-62, 12), (-65, 18), (-68, 22), (-70, 22), (-74, 20),
    (-76, 25), (-80, 26), (-81, 31), (-76, 35), (-74, 39), (-70, 42),
    (-66, 45), (-60, 47), (-55, 52), (-60, 55), (-65, 60), (-68, 58),
    (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68),
    (-125, 70), (-140, 70), (-155, 71), (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68), (-25, 70),
    (-20, 74), (-25, 78), (-35, 80), (-50, 78), (-58, 74), (-60, 70)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
    (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -52),
    (-66, -55), (-68, -50), (-65, -45), (-60, -38), (-57, -34), (-52, -32),
    (-48, -27), (-41, -22), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
    (-44, -2), (-50, 0), (-52, 4), (-55, 6), (-60, 8), (-65, 10), (-72, 12),
    (-77, 8)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
    (-2, 50), (1, 51), (3, 53), (5, 53), (8, 55), (8, 57), (10, 59),
    (6, 60), (5, 62), (10, 64), (14, 67), (18, 69), (25, 71), (30, 70),
    (35, 68), (40, 67), (42, 66), (40, 62), (35, 60), (30, 60), (27, 59),
    (24, 58), (21, 56), (21, 54), (18, 54), (15, 54), (12, 54), (8, 54),
    (6, 52), (3, 51), (0, 50), (-2, 49), (-5, 48), (-2, 46), (-1, 44),
    (-3, 43), (-9, 43), (-9, 38)]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-4, 58), (-2, 58), (0, 53),
    (1, 51), (-3, 50)]
AFRICA = [(-6, 35), (-1, 36), (5, 37), (10, 37), (11, 34), (15, 32),
    (20, 32), (25, 32), (30, 31), (32, 31), (34, 28), (35, 24), (37, 20),
    (38, 18), (40, 15), (43, 12), (46, 11), (51, 12), (51, 10), (48, 6),
    (44, 2), (41, -2), (40, -6), (39, -10), (37, -14), (35, -18),
    (33, -22), (32, -26), (30, -30), (28, -33), (24, -34), (20, -35),
    (17, -33), (15, -28), (13, -22), (12, -16), (12, -10), (10, -4),
    (9, 4), (8, 5), (4, 6), (-3, 5), (-8, 5), (-12, 8), (-16, 12),
    (-17, 15), (-16, 20), (-15, 25), (-12, 28), (-9, 31)]
ASIA = [(30, 71), (35, 69), (40, 68), (45, 68), (50, 69), (55, 69),
    (60, 70), (65, 71), (70, 72), (75, 73), (80, 73), (85, 74), (90, 75),
    (95, 76), (100, 76), (105, 77), (110, 76), (115, 73), (120, 73),
    (125, 72), (130, 72), (135, 71), (140, 72), (145, 72), (150, 70),
    (155, 69), (160, 69), (165, 66), (170, 67), (175, 65), (178, 65),
    (178, 62), (170, 60), (165, 60), (162, 56), (158, 52), (156, 50),
    (150, 59), (145, 59), (142, 54), (141, 50), (140, 44), (138, 42),
    (135, 42), (132, 43), (130, 42), (128, 40), (127, 38), (126, 36),
    (124, 34), (122, 32), (121, 28), (119, 25), (116, 23), (112, 22),
    (110, 20), (108, 18), (107, 12), (105, 9), (103, 7), (101, 6),
    (99, 8), (98, 10), (96, 14), (94, 16), (92, 21), (90, 22), (88, 22),
    (86, 20), (84, 18), (82, 16), (80, 14), (78, 8), (76, 10), (74, 14),
    (73, 18), (71, 22), (68, 23), (66, 25), (63, 25), (60, 25), (58, 26),
    (56, 27), (54, 27), (52, 28), (50, 29), (48, 30), (46, 30), (44, 30),
    (42, 32), (40, 34), (38, 36), (36, 36), (34, 36), (32, 37), (30, 38),
    (28, 40), (26, 40), (24, 39), (23, 37), (25, 36), (28, 36)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
    (141, 41), (143, 43), (145, 44), (142, 45), (140, 42), (139, 39),
    (137, 37), (135, 35), (132, 33)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (143, -39),
    (146, -39), (149, -37), (150, -34), (153, -32), (153, -27), (151, -24),
    (148, -20), (146, -19), (143, -15), (142, -11), (141, -13), (139, -15),
    (136, -15), (135, -12), (132, -12), (130, -13), (127, -14), (124, -15),
    (122, -17), (120, -20), (117, -21)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
    (176, -40), (174, -42), (171, -44), (168, -46)]
INDONESIA = [(95, 5), (100, 0), (105, -3), (110, -6), (115, -7), (120, -8),
    (125, -8), (130, -4), (135, -3), (140, -4)]
LANDMASSES = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, EUROPE, BRITAIN,
              AFRICA, ASIA, JAPAN, AUSTRALIA, NEW_ZEALAND]
MAP_LABELS = [(-100, 50, "NORTH AMERICA"), (-60, -16, "SOUTH AMERICA"),
              (12, 58, "EUROPE"), (20, 6, "AFRICA"), (92, 52, "ASIA"),
              (134, -25, "AUSTRALIA")]


def paint_map(d, x, y, w, h):
    d.text((x, y), "WORLD MAP — WHERE THE NEWS HAPPENED",
           font=sans_b(9), fill=INK)
    mx0, my0 = x, y + 16
    mw, mh = w, h - 40
    d.rectangle((mx0, my0, mx0 + mw, my0 + mh), fill=SEA, outline=LINE)
    lon0, lon1, lat_top, lat_bot = -180.0, 180.0, 78.0, -58.0

    def px(lon):
        return mx0 + (lon - lon0) / (lon1 - lon0) * mw

    def py(lat):
        return my0 + (lat_top - lat) / (lat_top - lat_bot) * mh

    for lon in range(-150, 181, 30):
        d.line((px(lon), my0, px(lon), my0 + mh), fill=(196, 210, 220), width=1)
    for lat in (60, 30, 0, -30):
        d.line((mx0, py(lat), mx0 + mw, py(lat)), fill=(196, 210, 220), width=1)
    for land in LANDMASSES:
        pts = [(px(lon), py(lat)) for lon, lat in land]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for lon, lat in INDONESIA:
        d.ellipse((px(lon) - 3, py(lat) - 2, px(lon) + 3, py(lat) + 2),
                  fill=LAND, outline=LAND_EDGE)
    for lon, lat, name in MAP_LABELS:
        d.text((px(lon), py(lat)), name, font=sans_b(7), fill=(110, 105, 90))
    for num, (lon, lat) in PINS.items():
        cx, cy, r = px(lon), py(lat), 9
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED,
                  outline=(255, 255, 255), width=2)
        f = sans_b(10)
        label = str(num)
        tw = d.textlength(label, font=f)
        d.text((cx - tw / 2, cy - f.size / 2 - 1), label, font=f,
               fill=(255, 255, 255))
    ly = my0 + mh + 5
    lx = x
    for row in (REGION_ORDER[:5], REGION_ORDER[5:]):
        for name, count, hexv in row:
            d.ellipse((lx, ly + 2, lx + 7, ly + 9), fill=hexv)
            lx += 10
            tag = f"{name} {count}"
            d.text((lx, ly), tag, font=sans(8), fill=INK)
            lx += d.textlength(tag, font=sans(8)) + 12
        lx = x
        ly += 11
    return y + h


# ---------------------------------------------------------------- date check
def paint_datecheck(d, x, y, w, h):
    d.rectangle((x, y, x + w, y + h), outline=RED, width=2)
    ix, iy = x + 10, y + 8
    d.text((ix, iy), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=sans_b(10), fill=RED)
    iy += 16
    for head, when in LEFT_OUT:
        d.text((ix, iy), "•", font=sans_b(9), fill=RED)
        d.text((ix + 10, iy), head, font=sans(9), fill=INK)
        rw = d.textlength(when, font=sans_b(8))
        d.text((x + w - 10 - rw, iy), when, font=sans_b(8), fill=RED)
        iy += 12
    d.line((ix, iy + 3, x + w - 10, iy + 3), fill=LINE, width=1)
    iy += 8
    iy = para(d, ix, iy, NOT_YET, sans_b(9), w - 20, RED, leading=11)
    iy += 4
    para(d, ix, iy, "Checked against publication dates; none of these ran on 27 Nov.",
         sans(8), w - 20, GREY, leading=10)
    return y + h


# ---------------------------------------------------------------- footer
def paint_footer(d, y):
    d.line((MARGIN, y, CANVAS_W - MARGIN, y), fill=INK, width=1)
    y += 5
    y = para(d, MARGIN, y,
             "HOW WE CHECKED — CONFIRMED = 2+ outlets · OFFICIAL = on the record · "
             "REPORTED = one outlet · CLAIM = one side's claim",
             sans_b(9), CONTENT_W, INK, leading=11)
    y = para(d, MARGIN, y + 2,
             "Sources: Reuters · BBC · AP · Politico · NPR · ANTARA · Kyiv Post · "
             "Euronews · France 24 · CBC · ESPN · NFL · La Nación · UN · Asaase Radio · "
             "Baidu · Electoral Commission · Health ministry.",
             sans(8), CONTENT_W, (60, 60, 60), leading=10)
    y = para(d, MARGIN, y + 2,
             "Times UTC · pictures and map drawn in code, not photos · "
             "Compiled after Friday ended in UTC · 35 stories · 9 regions · 14 fields",
             sans(8), CONTENT_W, GREY, leading=10)
    return y


# ---------------------------------------------------------------- assemble
def build():
    audit_counts()
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    d = ImageDraw.Draw(img)
    y = 8
    y = paint_top_strip(d, y)
    y = paint_masthead(d, y + 2)
    y = paint_utc(d, y + 2)
    y = paint_big_numbers(d, y + 2)
    y = paint_region_bar(d, y + 2)
    heroes_y = y + 2
    hero_h = 236
    hero_w = 324
    for i, story in enumerate(HEROES):
        paint_hero(d, MARGIN + i * (hero_w + 12), heroes_y, hero_w, hero_h, story)
    sec_y = heroes_y + hero_h + 4
    sec_w, sec_h, sec_gap = 191, 87, 10
    for row in range(2):
        for col in range(5):
            story = SECONDARY[row * 5 + col]
            paint_secondary(d, MARGIN + col * (sec_w + sec_gap),
                            sec_y + row * (sec_h + 4), sec_w, sec_h, story)
    also_y = sec_y + 2 * sec_h + 4 + 4
    paint_also(d, MARGIN, also_y, CONTENT_W, 126)
    bottom_y = also_y + 126 + 4
    bottom_h = 176
    paint_map(d, MARGIN, bottom_y, 626, bottom_h)
    paint_datecheck(d, MARGIN + 626 + 12, bottom_y, CONTENT_W - 626 - 12, bottom_h)
    footer_y = bottom_y + bottom_h + 5
    end_y = paint_footer(d, footer_y)
    assert end_y <= CANVAS_H - 4, f"page overflow: footer ends at {end_y}"
    assert img.size == (1024, 1024)
    return img


if __name__ == "__main__":
    import hashlib
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    page = build()
    page.save(out, format="PNG")
    raw = open(out, "rb").read()
    print(f"entry.png {len(raw)} bytes sha256={hashlib.sha256(raw).hexdigest()}")
    print("regions: " + " + ".join(f"{n} {c}" for n, c, _ in REGION_ORDER) +
          f" = {sum(c for _, c, _ in REGION_ORDER)}")
    print("stories: 3 heroes + 10 secondary + 22 also = 35")
