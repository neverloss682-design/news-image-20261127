#!/usr/bin/env python3
"""Draw the front page for Friday 27 November 2026 (news-image-20261127).

Fresh build: 35 stories, every one verified as happening or first reported
on 27 November 2026 (researched from AP/Reuters/BBC/Politico and other
outlets via web search on 28 Nov 2026 WIB). Layout follows the winning
news-23 template (masthead = the date, 3 hero cards, 10 illustrated
secondary cards, 22-item also-list, world map, DATE CHECK, HOW WE CHECKED)
plus the P0 fixes from ../news-image-20261126/RECIPE-UPDATE.md: big numbers
live INSIDE the hero and secondary illustrations (banner strips),
secondary panels are tall illustration panels, the map has big numbered
pins + a region legend, the region bar is asserted to sum to 35, the UTC
strip uses only real HH:MM times, and the numbers strip holds only
checkable facts of the day.

Run: python3 draw.py  ->  writes entry.png beside this file (1024x1024,
<=1 MiB). Deterministic: no randomness, no timestamps, fixed fonts.
Local use only; the grader never runs this file (main.ts copies entry.png).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024

PAPER = (248, 242, 228)
INK = (25, 23, 19)
RED = (164, 18, 31)
DARKRED = (127, 13, 24)
FAINT = (120, 110, 95)
RULE = (180, 168, 145)
CARD = (255, 253, 247)
SEA = (198, 222, 235)
LAND = (232, 220, 196)
GREEN = (46, 125, 79)
BLUE = (31, 95, 168)
AMBER = (176, 124, 16)
PURPLE = (122, 74, 158)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

SERIF_B = lambda s: font("LiberationSerif-Bold.ttf", s)
SERIF = lambda s: font("LiberationSerif-Regular.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS_B = lambda s: font("LiberationSans-Bold.ttf", s)
SANS = lambda s: font("LiberationSans-Regular.ttf", s)

REGIONS = [
    ("AMERICAS", (31, 95, 168)),
    ("EUROPE", (46, 125, 79)),
    ("MIDDLE EAST", (179, 84, 30)),
    ("AFRICA", (138, 109, 27)),
    ("SOUTH ASIA", (122, 74, 158)),
    ("EAST ASIA", (194, 24, 91)),
    ("SE ASIA", (14, 124, 123)),
    ("OCEANIA", (91, 124, 14)),
    ("GLOBAL", (85, 85, 85)),
]
REGION = {name: col for name, col in REGIONS}
REGION_COUNT = {"AMERICAS": 8, "EUROPE": 9, "MIDDLE EAST": 3, "AFRICA": 1,
                "SOUTH ASIA": 3, "EAST ASIA": 3, "SE ASIA": 3, "OCEANIA": 1,
                "GLOBAL": 4}
assert sum(REGION_COUNT.values()) == 35, "region bar must sum to 35"

BADGE_FILL = {"CONFIRMED": (46, 125, 79), "OFFICIAL": (31, 95, 168),
              "REPORTED": (176, 124, 16), "CLAIMED": (122, 74, 158)}

# (num, region, kicker, headline, summary, source, badge, lon, lat, banner)
HEROES = [
    (1, "EUROPE", "EU SUMMIT \u00b7 BRUSSELS", "EU SUMMIT FAILS ON \u20ac45BN UKRAINE LOAN",
     "Leaders end 12+ hours of talks with no budget deal; 24 states back "
     "the loan, decision pushed to December.",
     "AP \u00b7 Reuters", "CONFIRMED", 4, 50,
     "\u20ac45BN LOAN \u00b7 NO DEAL"),
    (2, "AMERICAS", "DIPLOMACY \u00b7 NATO", "TRUMP REWRITES NATO TEXT TO ADD UKRAINE",
     "President edits the joint statement shared with chief Mark Rutte, "
     "warning both Russia and Ukraine against widening the war.",
     "Politico \u00b7 NATO", "CONFIRMED", -77, 39,
     "1 EDIT \u00b7 UKRAINE ADDED"),
    (3, "EUROPE", "WAR \u00b7 UKRAINE", "155 DRONES RAIN ON UKRAINE OVERNIGHT",
     "Russia fires 155 drones, 83 of them jet-powered Shaheds; defences "
     "down 110, one killed in Zaporizhzhia.",
     "Kyiv Post \u00b7 Reuters", "CONFIRMED", 30, 50,
     "155 DRONES \u00b7 110 DOWNED"),
]

# (num, region, kicker, headline, summary, source, badge, lon, lat,
#  icon, big_number, big_label)
SECONDARY = [
    (4, "MIDDLE EAST", "ENERGY \u00b7 OMAN", "MINES HIT 2 TANKERS OFF OMAN",
     "Ships catch fire near Khasab.",
     "Reuters", "REPORTED", 56, 26, "oil", "2", "TANKERS HIT BY MINES"),
    (5, "AMERICAS", "CYBER \u00b7 USAF", "HACKERS BREACH US AIR FORCE CLOUD",
     "Cloud One platform compromised.",
     "Reuters", "REPORTED", -77, 39, "lock", "BREACH", "USAF CLOUD ONE"),
    (6, "GLOBAL", "MARKETS \u00b7 OIL", "BRENT HITS $97.71 ON TANKER FEARS",
     "First weekly gain in four weeks.",
     "Reuters", "CONFIRMED", 0, 51, "chart", "$97.71", "A BARREL OF BRENT"),
    (7, "EUROPE", "DEFENCE \u00b7 UK", "UK PUTS 100,000 RESERVISTS ON ALERT",
     "First call-up warning since Cold War.",
     "BBC", "OFFICIAL", 0, 51, "shield", "100,000", "RESERVISTS ON ALERT"),
    (8, "AFRICA", "HEALTH \u00b7 EBOLA", "EBOLA PASSES 12,000 CASES IN CONGO",
     "5,904 dead; fighting drives out teams.",
     "Health ministry", "OFFICIAL", 15, -4, "warn", "12,021", "CASES CONFIRMED"),
    (9, "AMERICAS", "SPORT \u00b7 NFL", "STEELERS ROUT BRONCOS 27\u20135",
     "1,102nd unique score in NFL history.",
     "ESPN \u00b7 NFL", "CONFIRMED", -80, 40, "ball", "27\u20135", "BLACK FRIDAY WIN"),
    (10, "EAST ASIA", "SECURITY \u00b7 N. KOREA", "KIM VOWS MORE NUCLEAR WEAPONS",
     "Rejects Trump's offer outright.",
     "NPR", "OFFICIAL", 125, 39, "atom", "MORE", "NUCLEAR WEAPONS"),
    (11, "SE ASIA", "TECH \u00b7 CHIPS", "NVIDIA BLOCKS AI CHIPS TO 4 NATIONS",
     "Indonesia readies three replies.",
     "ANTARA", "CONFIRMED", 106, -6, "chip", "4", "NATIONS BLOCKED"),
    (12, "AMERICAS", "ECONOMY \u00b7 US", "US GROWTH REVISED UP TO 4.3%",
     "Trump questions the data, wants probe.",
     "Reuters", "CONFIRMED", -77, 39, "money", "4.3%", "GDP GROWTH"),
    (13, "GLOBAL", "CYBER \u00b7 FIFA", "FIFA CONFIRMS CYBERATTACK, 12 GB TAKEN",
     "Hackers got in via one staffer.",
     "Reuters", "CONFIRMED", 8, 47, "trophy", "12 GB", "DATA CLAIMED STOLEN"),
]

# (num, region, place, headline, source, lon, lat, claim?)
ALSO = [
    (14, "EUROPE", "Kyiv", "Ukraine hits Marinovka airfield, Neptune missiles", "Reuters", 30, 50, False),
    (15, "EUROPE", "Berlin", "Russian sabotage in EU up 16% in a year", "Euronews", 13, 52, False),
    (16, "MIDDLE EAST", "Gaza", "Israeli strikes kill 10, incl. senior Hamas official", "BBC", 34, 31, False),
    (17, "EUROPE", "London", "24-hour Tube strike begins across the capital", "BBC", 0, 51, False),
    (18, "AMERICAS", "Mexico City", "Hegseth kill-and-hunt splits LatAm", "Reuters", -99, 19, False),
    (19, "EUROPE", "Paris", "Macron: Europe must not abandon Ukraine", "France 24", 2, 49, False),
    (20, "EAST ASIA", "Seoul", "South Korea returns 6 North Koreans in drifting boat", "AP", 127, 37, False),
    (21, "AMERICAS", "Washington", "Trump rejects Netanyahu Iran-strike push", "Reuters", -77, 39, False),
    (22, "SOUTH ASIA", "Karachi", "Building collapse toll rises to 7, 14 missing", "AP", 67, 25, False),
    (23, "SE ASIA", "Bogor", "Gold-mine flood kills 13, 13 still missing", "BBC", 106, -6, False),
    (24, "SOUTH ASIA", "Islamabad", "Court delays Aleema Khan ruling, 6th time", "Reuters", 73, 33, False),
    (25, "AMERICAS", "Caracas", "Venezuela may lift opposition bans", "La Nacion", -67, 10, False),
    (26, "AMERICAS", "Quebec", "Premier attacks oath to King Charles III", "CBC", -71, 46, False),
    (27, "EUROPE", "Madrid", "Spain ends election campaign, votes Sunday", "France 24", -4, 40, False),
    (28, "EUROPE", "Paris", "Depardieu faces another court proceeding", "BBC", 2, 49, False),
    (29, "SE ASIA", "Yangon", "Myanmar rejects UN court genocide order", "Reuters", 96, 17, False),
    (30, "GLOBAL", "Nairobi", "UN names 16 hunger hotspots to watch", "UN", 36, -1, False),
    (31, "OCEANIA", "Wellington", "NZ parliament tied 65\u201365", "Electoral Commission", 174, -41, False),
    (32, "SOUTH ASIA", "Delhi", "500,000 join Indian grand wedding", "Reuters", 77, 28, False),
    (33, "MIDDLE EAST", "Erbil", "Crowds rally across Kurdistan vs Baghdad", "Reuters", 44, 36, False),
    (34, "GLOBAL", "Accra", "Ghana plans $300M AI computing centre", "Asaase Radio", 0, 6, False),
    (35, "EAST ASIA", "Beijing", "Baidu unveils 280B-parameter ERNIE model", "Baidu", 116, 40, False),
]

NUMBERS = [
    ("155", "DRONES FIRED AT UKRAINE OVERNIGHT"),
    ("110", "DRONES DOWNED BY UKRAINE'S DEFENCES"),
    ("$97.71", "BRENT CRUDE, FIRST WEEKLY GAIN IN 4 WEEKS"),
    ("100,000", "UK RESERVISTS TOLD TO PREPARE"),
    ("12,021", "EBOLA CASES IN DR CONGO"),
    ("27\u20135", "STEELERS BEAT BRONCOS ON BLACK FRIDAY"),
]

TIMELINE = [
    ("04:02", "Trump edits NATO statement"),
    ("07:45", "Indonesia readies 3 chip measures"),
    ("13:08", "Ukraine brief: 155 drones overnight"),
    ("17:00", "No. 13 Iowa hosts Nebraska"),
    ("20:00", "Broncos at Steelers kicks off"),
    ("22:34", "Steelers lead Broncos 27\u20135"),
]

LEFT_OUT = [
    ("Thanksgiving NFL: Bears, Eagles, Bills win", "Thu 26 Nov"),
    ("Houthi missile hits Saudi refinery", "Thu 26 Nov"),
    ("Cairo tanker fire kills 31", "Wed 26 Nov"),
    ("EU proposes 22nd Russia sanctions", "Sun 23 Nov"),
    ("Nvidia reinstates Huang as CEO", "Mon 23 Nov"),
    ("COP31 ends without a deal", "Sun 22 Nov"),
    ("Riemann proof claimed", "Fri 20 Nov"),
]
NOT_YET = "Not yet: Spain votes Sun 29 Nov \u00b7 NZ government talks \u00b7 US\u2013Iran deal"


def wrap(text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_badge(d, x, y, label):
    f = SANS_B(10)
    tw = f.getlength(label)
    w = int(tw) + 10
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=BADGE_FILL[label])
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def badge_w(label):
    return int(SANS_B(10).getlength(label)) + 10


def number_banner(d, x, y, w, text):
    """Big-number strip at the bottom of a hero illustration."""
    d.rectangle([x, y, x + w, y + 22], fill=DARKRED)
    f = SANS_B(15)
    d.text((x + 8, y + 3), text, font=f, fill=(255, 255, 255))

# ---------------- hero illustrations ----------------

def illo_eu_summit(d, x, y, w, h):
    """Brussels summit: EU blue, circle of gold stars, table, red NO DEAL."""
    d.rectangle([x, y, x + w, y + h], fill=(31, 95, 168))
    # circle of 12 gold stars
    cx, cy, r = x + w // 2, y + 34, 24
    for k in range(12):
        a = k * math.pi / 6 - math.pi / 2
        sx, sy = cx + int(r * math.cos(a)), cy + int(r * math.sin(a))
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 210, 60))
    # summit table + chairs
    d.rectangle([x + 40, y + 58, x + w - 40, y + 66], fill=(240, 235, 220))
    d.rectangle([x + 46, y + 66, x + w - 46, y + h - 6], fill=(200, 190, 170))
    for fx in (x + 60, x + w // 2 - 6, x + w - 72):
        d.rectangle([fx, y + 52, fx + 12, y + 58], fill=(255, 255, 255))
    # small flags on the table
    for i, c in enumerate(((164, 18, 31), (255, 210, 60), (46, 125, 79))):
        fx = x + 90 + i * 60
        d.line([fx, y + 46, fx, y + 58], fill=(255, 255, 255), width=2)
        d.rectangle([fx, y + 46, fx + 16, y + 54], fill=c)


def illo_nato_edit(d, x, y, w, h):
    """Joint statement being edited: white paper, typed lines, red pen edit."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    # paper sheet
    d.rectangle([x + 60, y + 6, x + w - 60, y + h - 4], fill=(255, 255, 255),
                outline=RULE, width=1)
    # typed lines
    for i, lw in enumerate((150, 170, 120, 160)):
        d.rectangle([x + 76, y + 18 + i * 12, x + 76 + lw, y + 22 + i * 12],
                    fill=(120, 120, 120))
    # red edit: crossed-out word + inserted word
    d.line([x + 76, y + 62, x + 150, y + 62], fill=RED, width=2)
    d.text((x + 76, y + 66), "UKRAINE", font=SANS_B(11), fill=RED)
    # red pen pointing at the inserted word
    d.line([x + 196, y + 72, x + 224, y + 52], fill=RED, width=4)
    d.polygon([(x + 224, y + 52), (x + 216, y + 54), (x + 222, y + 60)],
              fill=DARKRED)
    # NATO compass star at the bottom of the sheet
    cx, cy = x + w - 96, y + h - 18
    d.polygon([(cx, cy - 10), (cx + 3, cy - 3), (cx + 10, cy), (cx + 3, cy + 3),
               (cx, cy + 10), (cx - 3, cy + 3), (cx - 10, cy), (cx - 3, cy - 3)],
              fill=BLUE)


def illo_drones(d, x, y, w, h):
    """Night sky over a city: drone silhouettes, orange interception bursts."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 48))
    # stars
    for sx, sy in ((30, 12), (90, 22), (150, 10), (210, 18), (260, 12),
                   (60, 34), (180, 32), (240, 30)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # city skyline with lit windows
    for i, bh in enumerate((26, 40, 30, 46, 34, 42, 28)):
        bx = x + 14 + i * 40
        d.rectangle([bx, y + h - 6 - bh, bx + 32, y + h - 6], fill=(40, 44, 66))
        for wy in range(2):
            d.rectangle([bx + 6, y + h - 12 - bh + wy * 12,
                         bx + 12, y + h - 6 - bh + wy * 12],
                        fill=(255, 210, 90))
    # drone silhouettes (quadcopters) in the sky
    for dx, dy in ((70, 18), (170, 26), (250, 16)):
        px, py = x + dx, y + dy
        d.ellipse([px - 5, py - 3, px + 5, py + 3], fill=(200, 200, 210))
        for ox in (-13, 13):
            d.line([px, py, px + ox, py - 3], fill=(200, 200, 210), width=2)
            d.ellipse([px + ox - 6, py - 6, px + ox + 6, py], fill=(200, 200, 210))
    # interception bursts: orange starbursts
    for bx, by in ((120, 40), (210, 48)):
        px, py = x + bx, y + by
        for r, c in ((10, (240, 120, 30)), (6, (250, 180, 60))):
            d.ellipse([px - r, py - r, px + r, py + r], fill=c)


def draw_glyph(d, key, cx, cy, col):
    """White glyph (no background fill) for secondary panels."""
    white = (255, 255, 255)
    if key == "chart":
        d.line([(cx - 12, cy + 8), (cx - 4, cy + 1), (cx + 3, cy + 4),
                (cx + 12, cy - 9)], fill=white, width=3, joint="curve")
        d.line([(cx + 12, cy - 9), (cx + 5, cy - 9)], fill=white, width=3)
        d.line([(cx + 12, cy - 9), (cx + 12, cy - 2)], fill=white, width=3)
    elif key == "flame":
        d.polygon([(cx, cy - 12), (cx + 9, cy - 2), (cx + 7, cy + 9),
                   (cx - 7, cy + 9), (cx - 9, cy - 2)], fill=white)
        d.polygon([(cx, cy - 4), (cx + 4, cy + 2), (cx, cy + 8),
                   (cx - 4, cy + 2)], fill=col)
    elif key == "money":
        d.rectangle([cx - 13, cy - 8, cx + 13, cy + 8], outline=white, width=2)
        d.text((cx - 4, cy - 8), "$", font=SANS_B(13), fill=white)
    elif key == "warn":
        d.polygon([(cx, cy - 11), (cx + 12, cy + 9), (cx - 12, cy + 9)], fill=white)
        d.text((cx - 2, cy - 5), "!", font=SANS_B(13), fill=col)
    elif key == "shield":
        d.polygon([(cx, cy - 11), (cx + 10, cy - 6), (cx + 10, cy + 4),
                   (cx, cy + 12), (cx - 10, cy + 4), (cx - 10, cy - 6)],
                  outline=white, width=3)
    elif key == "stars":
        for k in range(8):
            a = k * math.pi / 4
            px, py = cx + int(11 * math.cos(a)), cy + int(11 * math.sin(a))
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=white)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=white)
    elif key == "satellite":
        d.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=white)
        d.rectangle([cx - 16, cy - 3, cx - 7, cy + 3], outline=white, width=2)
        d.rectangle([cx + 7, cy - 3, cx + 16, cy + 3], outline=white, width=2)
        d.line([cx + 4, cy + 4, cx + 12, cy + 12], fill=white, width=2)
    elif key == "oil":
        d.rectangle([cx - 9, cy - 11, cx + 9, cy + 11], fill=white)
        d.line([cx - 9, cy - 4, cx + 9, cy - 4], fill=col, width=2)
        d.line([cx - 9, cy + 4, cx + 9, cy + 4], fill=col, width=2)
    elif key == "lock":
        d.arc([cx - 7, cy - 12, cx + 7, cy + 2], 180, 360, fill=white, width=3)
        d.rectangle([cx - 10, cy - 2, cx + 10, cy + 11], fill=white)
        d.ellipse([cx - 2, cy + 2, cx + 2, cy + 6], fill=col)
    elif key == "ball":
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], outline=white, width=3)
        d.line([cx - 8, cy, cx + 8, cy], fill=white, width=2)
        d.line([cx, cy - 5, cx, cy + 5], fill=white, width=2)
    elif key == "atom":
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=white)
        d.ellipse([cx - 11, cy - 5, cx + 11, cy + 5], outline=white, width=2)
        d.ellipse([cx - 5, cy - 11, cx + 5, cy + 11], outline=white, width=2)
    elif key == "chip":
        d.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], outline=white, width=2)
        d.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=white)
        for px in (-5, 0, 5):
            d.line([cx + px, cy - 12, cx + px, cy - 8], fill=white, width=2)
            d.line([cx + px, cy + 8, cx + px, cy + 12], fill=white, width=2)
        for py in (-5, 0, 5):
            d.line([cx - 12, cy + py, cx - 8, cy + py], fill=white, width=2)
            d.line([cx + 8, cy + py, cx + 12, cy + py], fill=white, width=2)
    elif key == "trophy":
        d.polygon([(cx - 9, cy - 11), (cx + 9, cy - 11), (cx + 6, cy + 1),
                   (cx - 6, cy + 1)], fill=white)
        d.rectangle([cx - 2, cy + 1, cx + 2, cy + 7], fill=white)
        d.rectangle([cx - 6, cy + 7, cx + 6, cy + 10], fill=white)


# Simplified continent outlines (lon, lat), equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-76, 62),
     (-65, 60), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-84, 30),
     (-90, 21), (-97, 16), (-105, 20), (-110, 24), (-120, 34), (-125, 49),
     (-150, 60), (-165, 60)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-48, -28), (-55, -35), (-65, -45), (-70, -55), (-75, -40),
     (-75, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -30), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (10, 59), (18, 56),
     (21, 55), (24, 60), (30, 70), (40, 68), (45, 60), (40, 50), (35, 45),
     (30, 42), (28, 40), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44),
     (3, 42), (-2, 37), (-9, 37)],
    [(30, 70), (45, 68), (60, 70), (75, 73), (90, 75), (110, 76), (130, 72),
     (150, 70), (160, 62), (162, 55), (158, 50), (142, 45), (140, 40),
     (130, 35), (127, 35), (122, 30), (120, 25), (110, 20), (105, 10),
     (100, 8), (98, 15), (92, 20), (88, 22), (80, 15), (75, 8), (70, 20),
     (65, 25), (58, 26), (52, 28), (48, 30), (43, 38), (40, 42), (35, 42),
     (30, 42)],
    [(113, -22), (114, -32), (120, -34), (130, -32), (137, -35), (142, -38),
     (147, -39), (150, -37), (153, -32), (150, -22), (146, -19), (142, -11),
     (136, -12), (132, -12), (126, -14), (122, -17), (118, -20)],
]

# Manual pixel nudges for pins that would otherwise stack on one spot.
PIN_DX = {2: (0, 0), 5: (14, 0), 6: (0, 0), 7: (14, -10), 12: (-14, 12)}


def draw_map(d, x, y, w, h, pins):
    d.rectangle([x, y, x + w, y + h], fill=(214, 230, 240))
    def px(lon, lat):
        return (x + int((lon + 180) / 360 * w),
                y + int((75 - lat) / 135 * h))
    for poly in CONTINENTS:
        d.polygon([px(lo, la) for lo, la in poly], fill=(233, 224, 198),
                  outline=(150, 140, 120))
    for num, region, lon, lat, big in pins:
        px_, py_ = px(lon, lat)
        dx, dy = PIN_DX.get(num, (0, 0))
        px_, py_ = px_ + dx, py_ + dy
        col = REGION[region]
        r = 9 if big else 4
        d.ellipse([px_ - r, py_ - r, px_ + r, py_ + r], fill=col,
                  outline=(255, 255, 255), width=1)
        if big:
            f = SANS_B(11)
            tw = f.getlength(str(num))
            d.text((px_ - tw / 2, py_ - 6), str(num), font=f, fill=(255, 255, 255))

# ---------------- layout ----------------

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 12  # side margin
    CW = W - 2 * M  # content width

    # 1. Top strip
    d.rectangle([0, 0, W, 30], fill=DARKRED)
    d.text((M, 8), "THE WORLD IN ONE DAY", font=SANS_B(14), fill=(255, 255, 255))
    right = ("35 STORIES  \u00b7  9 REGIONS  \u00b7  14 FIELDS  \u00b7  "
             "ALL FROM FRIDAY 27 NOVEMBER 2026")
    f = SANS_B(12)
    d.text((W - M - f.getlength(right), 9), right, font=f, fill=(255, 235, 220))

    # 2. Masthead: the date itself
    y = 30
    mast = SERIF_B(54)
    title = "Friday 27 November 2026"
    tw = mast.getlength(title)
    d.text(((W - tw) / 2, y + 6), title, font=mast, fill=INK)
    d.line([M, y + 68, W - M, y + 68], fill=RED, width=3)
    d.line([M, y + 72, W - M, y + 72], fill=INK, width=1)
    y += 78

    # 3. Subtitle: the 3 biggest stories
    sub = ("EU summit fails on Ukraine loan  \u00b7  Trump rewrites NATO text  "
           "\u00b7  155 drones hit Ukraine")
    sf = SERIF_I(17)
    d.text(((W - sf.getlength(sub)) / 2, y + 3), sub, font=sf, fill=INK)
    y += 22

    # 4. UTC timeline strip (real HH:MM only)
    d.rectangle([M, y, W - M, y + 34], fill=(238, 230, 212))
    d.line([M, y, W - M, y], fill=RULE, width=1)
    d.line([M, y + 34, W - M, y + 34], fill=RULE, width=1)
    d.text((M + 6, y + 10), "THE DAY IN UTC", font=SANS_B(11), fill=RED)
    tx = M + 108
    cell = (W - M - tx - 4) / len(TIMELINE)
    for t, ev in TIMELINE:
        d.text((tx + 2, y + 2), t, font=SANS_B(11), fill=RED)
        for i, ln in enumerate(wrap(ev, SANS(9), cell - 6)):
            d.text((tx + 2, y + 14 + i * 11), ln, font=SANS(9), fill=INK)
        tx += cell
    y += 34

    # 5. Numbers strip: 6 big numbers, all checkable facts of the day
    y += 2
    ncell = CW / 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = M + i * ncell
        vf = SANS_B(30)
        vw = vf.getlength(val)
        d.text((cx + (ncell - vw) / 2, y), val, font=vf, fill=RED)
        for j, ln in enumerate(wrap(lab, SANS_B(10), ncell - 14)):
            lw = SANS_B(10).getlength(ln)
            d.text((cx + (ncell - lw) / 2, y + 32 + j * 11), ln,
                   font=SANS_B(10), fill=INK)
        if i:
            d.line([cx, y + 4, cx, y + 50], fill=RULE, width=1)
    y += 54

    # 6. Region colour bar (asserted to sum to 35)
    rcell = CW / len(REGIONS)
    for i, (name, col) in enumerate(REGIONS):
        cx = M + i * rcell
        d.rectangle([cx, y, cx + rcell - 2, y + 20], fill=col)
        nf = SANS_B(10)
        d.text((cx + 5, y + 1), name, font=nf, fill=(255, 255, 255))
        d.text((cx + 5, y + 10), "%d stories" % REGION_COUNT[name],
               font=SANS(9), fill=(255, 255, 255))
    y += 22

    # 7. Three hero cards (tall illustration + big-number banner inside)
    hw = (CW - 16) / 3
    hh = 200
    illos = [illo_eu_summit, illo_nato_edit, illo_drones]
    for i, hero in enumerate(HEROES):
        num, region, kicker, head, summ, src, badge, lon, lat, banner = hero
        hx = M + i * (hw + 8)
        d.rectangle([hx, y, hx + hw, y + hh], fill=CARD, outline=RULE, width=1)
        d.rectangle([hx, y, hx + hw, y + 4], fill=REGION[region])
        illos[i](d, hx + 6, y + 8, hw - 12, 80)
        number_banner(d, hx + 6, y + 66, hw - 12, banner)
        cy = y + 93
        d.text((hx + 8, cy), kicker, font=SANS_B(10), fill=REGION[region])
        draw_badge(d, hx + hw - 8 - badge_w(badge), cy - 1, badge)
        cy += 14
        hl = wrap(head, SANS_B(21), hw - 16)
        for j, ln in enumerate(hl[:2]):
            d.text((hx + 8, cy + j * 23), ln, font=SANS_B(21), fill=INK)
        cy += 23 * len(hl[:2])
        for j, ln in enumerate(wrap(summ, SANS(12), hw - 16)[:2]):
            d.text((hx + 8, cy + j * 13), ln, font=SANS(12), fill=(60, 55, 48))
        d.text((hx + 8, y + hh - 13), "Source: " + src, font=SANS(10),
               fill=FAINT)
        d.text((hx + hw - 26, y + hh - 13), "#%d" % num, font=SANS_B(11),
               fill=REGION[region])
    y += hh + 8

    # 8. Ten secondary cards, 2 rows of 5: tall illustration panel with
    #    a big number inside, then kicker / headline / summary / source
    sw = (CW - 4 * 8) / 5
    sh = 118
    for row in range(2):
        for col_i in range(5):
            s = SECONDARY[row * 5 + col_i]
            (num, region, kicker, head, summ, src, badge, lon, lat, icon,
             big_num, big_lab) = s
            sx = M + col_i * (sw + 8)
            sy = y + row * (sh + 8)
            d.rectangle([sx, sy, sx + sw, sy + sh], fill=CARD, outline=RULE, width=1)
            # illustration panel: solid region colour, big number + glyph
            d.rectangle([sx + 6, sy + 6, sx + sw - 6, sy + 48], fill=REGION[region])
            d.text((sx + 12, sy + 8), big_num, font=SANS_B(19),
                   fill=(255, 255, 255))
            d.text((sx + 12, sy + 30), big_lab, font=SANS_B(9),
                   fill=(255, 255, 255))
            draw_glyph(d, icon, sx + sw - 26, sy + 27, REGION[region])
            d.text((sx + 8, sy + 52), kicker, font=SANS_B(9), fill=REGION[region])
            draw_badge(d, sx + sw - 8 - badge_w(badge), sy + 51, badge)
            hl = wrap(head, SANS_B(14), sw - 16)
            for j, ln in enumerate(hl[:2]):
                d.text((sx + 8, sy + 63 + j * 16), ln, font=SANS_B(14), fill=INK)
            ssum = wrap(summ, SANS(11), sw - 16)
            d.text((sx + 8, sy + 63 + 16 * len(hl[:2])), ssum[0] if ssum else "",
                   font=SANS(11), fill=(60, 55, 48))
            d.text((sx + 8, sy + sh - 12), src, font=SANS(9), fill=FAINT)
            d.text((sx + sw - 22, sy + sh - 12), "#%d" % num, font=SANS_B(10),
                   fill=REGION[region])
    y += 2 * sh + 8

    # 9. Also-list: 22 more stories, 3 columns
    d.text((M, y), "ALSO ON FRIDAY 27 NOVEMBER 2026 \u2014 22 MORE STORIES",
           font=SANS_B(13), fill=INK)
    d.line([M, y + 18, W - M, y + 18], fill=RED, width=2)
    y += 24
    acol = CW / 3
    for i, a in enumerate(ALSO):
        num, region, place, head, src, lon, lat, claim = a
        col_i, row_i = divmod(i, 8)
        ax = M + col_i * acol
        ay = y + row_i * 14
        d.text((ax, ay), "%d." % num, font=SANS_B(10), fill=REGION[region])
        line = "%s \u2014 %s (%s)" % (place, head, src)
        # Guard: no ALSO line may run past its column (or the page edge).
        while SANS(10).getlength(line) > acol - 26 and " " in head:
            head = head.rsplit(" ", 1)[0] + "\u2026"
            line = "%s \u2014 %s (%s)" % (place, head, src)
        d.text((ax + 22, ay), line, font=SANS(10), fill=INK)
        if claim:
            bx = ax + 22 + SANS(10).getlength(line) + 4
            bf = SANS_B(8)
            d.rectangle([bx, ay + 1, bx + bf.getlength("CLAIM") + 6, ay + 11],
                        fill=BADGE_FILL["CLAIMED"])
            d.text((bx + 3, ay + 2), "CLAIM", font=bf, fill=(255, 255, 255))
    y += 8 * 14 + 6

    # 10. Bottom: map (left) + footers (right)
    map_w, map_h = 500, 128
    d.text((M, y), "WHERE IT HAPPENED", font=SANS_B(13), fill=INK)
    d.line([M, y + 18, M + map_w, y + 18], fill=RED, width=2)
    pins = []
    for h in HEROES:
        pins.append((h[0], h[1], h[7], h[8], True))
    for s in SECONDARY:
        pins.append((s[0], s[1], s[7], s[8], True))
    for a in ALSO:
        pins.append((a[0], a[1], a[5], a[6], False))
    draw_map(d, M, y + 22, map_w, map_h, pins)
    # region legend under the map (two lines, stays inside map width)
    lx, ly = M, y + 22 + map_h + 4
    for li, (name, col) in enumerate(REGIONS):
        if li == 5:
            lx, ly = M, ly + 11
        d.rectangle([lx, ly, lx + 8, ly + 8], fill=col)
        lx += 10
        lab = "%s %d" % (name, REGION_COUNT[name])
        d.text((lx, ly - 1), lab, font=SANS(9), fill=INK)
        lx += SANS(9).getlength(lab) + 10

    fx = M + map_w + 16
    fw = W - M - fx
    # DATE CHECK box
    d.rectangle([fx, y, fx + fw, y + 108], outline=RED, width=2)
    d.text((fx + 8, y + 5), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
           font=SANS_B(11), fill=RED)
    ly = y + 19
    for item, when in LEFT_OUT:
        d.text((fx + 8, ly), "\u00d7  %s \u2014 %s" % (item, when), font=SANS(10), fill=INK)
        ly += 11
    for j, ln in enumerate(wrap(NOT_YET, SANS(10), fw - 16)):
        d.text((fx + 8, ly + j * 11), ln, font=SANS(10), fill=(90, 80, 70))
    # HOW WE CHECKED box
    fy = y + 114
    d.rectangle([fx, fy, fx + fw, fy + 62], outline=RULE, width=1)
    d.text((fx + 8, fy + 5), "HOW WE CHECKED", font=SANS_B(11), fill=INK)
    legend = ("CONFIRMED = 2+ outlets \u00b7 OFFICIAL = on the record \u00b7 "
              "REPORTED = one outlet \u00b7 CLAIM = one side's claim.")
    for j, ln in enumerate(wrap(legend, SANS(10), fw - 16)):
        d.text((fx + 8, fy + 18 + j * 11), ln, font=SANS(10), fill=INK)
    d.text((fx + 8, fy + 41),
           "Sources: Reuters \u00b7 BBC \u00b7 AP \u00b7 Politico \u00b7 NPR \u00b7 ANTARA.",
           font=SANS(10), fill=INK)
    d.text((fx + 8, fy + 52),
           "Times UTC \u00b7 pictures and map drawn in code, not photos.",
           font=SANS(10), fill=FAINT)

    img.save(OUT, format="PNG")
    print("wrote %s %d bytes" % (OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
