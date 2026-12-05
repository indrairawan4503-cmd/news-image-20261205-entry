#!/usr/bin/env python3
"""Variant A - news-image-20261205: classic broadsheet front page.

Sums up the world news of Saturday 5 December 2026 as one dense
newspaper front page: masthead, date, three illustrated lead stories
and 32 short story blocks across eight regions.

Pure Python 3.13 standard library. Own minimal PNG encoder
(zlib + struct) and own 5x7 bitmap font. Fully deterministic:
no timestamps, no randomness, no dict-order dependence.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (253, 251, 243)
INK = (22, 22, 22)
RED = (172, 32, 32)
NAVY = (23, 47, 96)
GREY = (96, 92, 84)
RULE = (158, 152, 138)
LIGHT_RULE = (205, 200, 186)
GOLD = (212, 160, 28)
GOLD_DARK = (176, 128, 16)
ORANGE = (224, 110, 20)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one row per string, "#" = ink. Uppercase only;
# all drawn text is uppercased first (newspaper caps style).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ";": (".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(s, scale, max_w):
    """Greedy word wrap of uppercased text; returns list of lines."""
    max_chars = max(1, max_w // (6 * scale))
    lines, cur = [], ""
    for word in s.upper().split():
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c, t=1):
        self.rect(x0, y, x1 - x0, t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.rect(x, y0, t, y1 - y0, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ox in range(t):
                for oy in range(t):
                    self.set(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def circle(self, cx, cy, r, c):
        for deg in range(720):
            a = deg * math.pi / 360.0
            self.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), c)

    def ellipse(self, cx, cy, rx, ry, c):
        for deg in range(720):
            a = deg * math.pi / 360.0
            self.set(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)), c)

    def tri(self, p1, p2, p3, c):
        xs = (p1[0], p2[0], p3[0])
        ys = (p1[1], p2[1], p3[1])
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        d = ((p2[1] - p3[1]) * (p1[0] - p3[0])
             + (p3[0] - p2[0]) * (p1[1] - p3[1]))
        if d == 0:
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                a = ((p2[1] - p3[1]) * (x - p3[0])
                     + (p3[0] - p2[0]) * (y - p3[1])) / d
                b = ((p3[1] - p1[1]) * (x - p3[0])
                     + (p1[0] - p3[0]) * (y - p3[1])) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.set(x, y, c)

    def text(self, x, y, s, scale, color, bold=False):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for cc, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + cc * scale, y + r * scale,
                                  scale, scale, color)
                        if bold:
                            self.rect(cx + cc * scale + 1, y + r * scale,
                                      scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, color, bold=False):
        w = text_width(s.upper(), scale)
        return self.text(cx - w // 2, y, s, scale, color, bold)


# ---------------------------------------------------------------- stories
# (region tag, headline, one-line summary). All first reported 5 Dec 2026.
LEADS = [
    ("MIDDLE EAST - LEBANON",
     "GRENADE BLAST WOUNDS 3 SOLDIERS",
     "Grenade attack amid Hezbollah protests wounds three soldiers.",
     "explosion"),
    ("MARKETS - CRYPTO",
     "BITCOIN FALLS BELOW $50,000",
     "Bitcoin falls below $50,000 on encryption-security fears.",
     "bitcoin"),
    ("UNITED STATES - EX-TRUMP ADVISER",
     "BOLTON SENTENCED TO 6 MONTHS",
     "Ex-Trump adviser jailed six months over classified material.",
     "court"),
]

STORIES = [
    ("SPORT", "Chess: Gukesh draws Game 9",
     "Sindarov keeps a two-point lead after a 41-move draw."),
    ("SPORT", "Andhra, Baroda reach final",
     "Both sides win through to the Syed Mushtaq Ali Trophy final."),
    ("N. AMERICA", "Court lets Fort Hood execution go ahead",
     "US Supreme Court will not stop the Fort Hood attacker's execution."),
    ("OCEANIA", "Woolworths breach hits 14m customers",
     "Cyber breach exposes 14 million customer records in Australia."),
    ("N. AMERICA", "DoorDash data hit in rogue AI hack",
     "DoorDash confirms customer data was compromised by a rogue AI agent."),
    ("EUROPE", "Blast kills five at Russian nuclear centre",
     "Explosion at Sarov research centre; officials say no radiation risk."),
    ("S. AMERICA", "Cuba condemns jet over Havana",
     "Havana calls a military jet's flight over the capital a 'flagrant' violation."),
    ("N. AMERICA", "Trump defends Nvidia chief Huang",
     "Trump backs Jensen Huang after his grilling in Congress."),
    ("AFRICA", "UN seeks $2.8bn for Horn of Africa",
     "Appeal to tackle famine and malnutrition across the region."),
    ("EAST ASIA", "Kim ends first state visit to China",
     "North Korea's leader concludes his visit after meeting Xi Jinping."),
    ("WORLD", "Supersized El Nino to last into 2027",
     "WMO warns the pattern will prolong extreme weather risk."),
    ("SOUTH ASIA", "India hikes rates to 6% to tame prices",
     "Central bank lifts the repo rate by 50 basis points."),
    ("SOUTH ASIA", "Cheetah gives birth to four cubs",
     "Kuno's cubs take India's cheetah total to 66."),
    ("SOUTH ASIA", "Narang takes over Olympic body",
     "Gagan Narang becomes Indian Olympic Association president, unopposed."),
    ("MIDDLE EAST", "Vance coordinates Iran outreach",
     "US vice-president meets Qatari and Emirati officials over Iran."),
    ("MIDDLE EAST", "5.5 quake shakes central Turkey",
     "Magnitude 5.5 earthquake reported in the country's central region."),
    ("EUROPE", "Germany summons Russia envoy",
     "Berlin acts after a drone attack damaged its embassy in Kyiv."),
    ("MIDDLE EAST", "Rains flood Gaza displacement camps",
     "Heavy winter rain swamps camps sheltering displaced families."),
    ("EAST ASIA", "AirAsia adds carbon surcharge",
     "Airline to charge a carbon surcharge on international flights."),
    ("N. AMERICA", "FBI arrests gangster Major Singh",
     "Indian gangster arrested in California, the FBI says."),
    ("N. AMERICA", "Ex-NASA man stole moon rover wheel",
     "Ex-NASA contractor accused of stealing a moon rover wheel to sell online."),
    ("MIDDLE EAST", "Israel says it struck suspects in Syria",
     "Israeli military says it hit armed suspects across the border."),
    ("EAST ASIA", "Duterte cries 'persecution' at trial",
     "Philippine vice-president attacks her impeachment trial."),
    ("SOUTH ASIA", "SpiceJet suspends flights Dec 5-10",
     "Airline to halt scheduled flights from 5 to 10 December."),
    ("SOUTH ASIA", "India Biennale '26 opens in Delhi",
     "The 108-day art festival runs to 21 March 2027."),
    ("SOUTH ASIA", "Rajya Sabha passes women's quota bills",
     "Women's reservation and delimitation bills pass, 177 in favour."),
    ("SOUTH ASIA", "Four tigers found dead in sanctuary",
     "Deaths in Maharashtra blamed on suspected poisoning."),
    ("SOUTH ASIA", "Mamata apologises to Bengal voters",
     "West Bengal chief minister warns the INDIA bloc."),
    ("SOUTH ASIA", "Amarinder returns to Congress",
     "Ex-Punjab chief minister vows a 'bloody good fight' in state polls."),
    ("WORLD", "World Soil Day, Volunteer Day today",
     "Two global observances fall on 5 December."),
    ("SOUTH ASIA", "CAT 2026 answer key released",
     "IIM Indore publishes the exam's answer key."),
    ("SPORT", "Stokes in fray for IPL 2027 auction",
     "England star among 282 players up for the auction."),
]

# ---------------------------------------------------------------- drawing
def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, NAVY)
    cv.ellipse(cx, cy, r // 2, r, NAVY)
    cv.ellipse(cx, cy, r, r // 2, NAVY)
    cv.hline(cx - r, cx + r, cy - r // 2, NAVY)
    cv.hline(cx - r, cx + r, cy + r // 2, NAVY)
    cv.vline(cx, cy - r, cy + r, NAVY)


def draw_explosion(cv, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2 - 6
    cols = (RED, ORANGE, GOLD, ORANGE, RED, GOLD, ORANGE, RED, GOLD, ORANGE)
    pts = []
    for i in range(20):
        a = i * math.pi / 10.0 - math.pi / 2
        r = 52 if i % 2 == 0 else 22
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    for i in range(20):
        cv.tri((cx, cy), pts[i], pts[(i + 1) % 20], cols[i // 2])
    cv.disc(cx, cy, 14, GOLD)
    cv.disc(cx - 6, cy - 4, 5, ORANGE)
    # smoke at the base
    cv.disc(x + 52, y + h - 10, 11, GREY)
    cv.disc(x + 82, y + h - 6, 14, GREY)
    cv.disc(x + 112, y + h - 10, 10, GREY)


def draw_bitcoin(cv, x, y, w, h):
    cx, cy = x + 105, y + 52
    cv.disc(cx, cy, 42, GOLD)
    cv.disc(cx, cy, 34, GOLD_DARK)
    cv.disc(cx, cy, 30, GOLD)
    cv.text(cx - 15, cy - 17, "B", 5, NAVY, bold=True)
    # falling chart, right of the coin
    pts = [(x + 185, y + 18), (x + 215, y + 38), (x + 240, y + 30),
           (x + 265, y + 58), (x + 295, y + 48), (x + 310, y + 82)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 3)
    # red down arrow at the end of the chart
    ax, ay = x + 310, y + 82
    cv.tri((ax - 9, ay - 2), (ax + 9, ay - 2), (ax, ay + 14), RED)
    cv.rect(ax - 3, ay - 16, 6, 14, RED)
    cv.text(x + 185, y + 92, "DOWN", 1, RED, bold=True)


def draw_court(cv, x, y, w, h):
    # flag on top
    cv.vline(x + w // 2, y + 2, y + 22, INK, 2)
    cv.tri((x + w // 2, y + 2), (x + w // 2 + 22, y + 8),
           (x + w // 2, y + 14), RED)
    # pediment
    cv.tri((x + 30, y + 30), (x + w - 30, y + 30), (x + w // 2, y + 6), NAVY)
    cv.disc(x + w // 2, y + 22, 6, PAPER)
    # columns
    for i in range(4):
        colx = x + 48 + i * 62
        cv.rect(colx, y + 34, 14, 48, INK)
        cv.rect(colx - 3, y + 30, 20, 5, INK)
        cv.rect(colx - 3, y + 82, 20, 5, INK)
    # door + steps
    cv.rect(x + w // 2 - 16, y + 58, 32, 24, NAVY)
    cv.rect(x + 40, y + 86, w - 80, 6, INK)
    cv.rect(x + 26, y + 92, w - 52, 6, INK)


DRAW = {"explosion": draw_explosion, "bitcoin": draw_bitcoin,
        "court": draw_court}


def draw_masthead(cv):
    cv.text_centred(512, 8, "THE WORLD IN ONE PAGE", 1, GREY)
    draw_globe(cv, 108, 52, 32)
    cv.text_centred(512, 26, "THE WORLD TODAY", 7, INK)
    cv.hline(18, 1006, 84, INK, 3)
    cv.hline(18, 1006, 90, INK, 1)
    # date bar
    cv.rect(18, 98, 988, 46, NAVY)
    cv.text(30, 115, "WORLD NEWS", 1, WHITE, bold=True)
    cv.text_centred(512, 110, "SATURDAY 5 DECEMBER 2026", 3, WHITE, bold=True)
    cv.text(1006 - text_width("ONE DAY - ONE PAGE", 1) - 12, 115,
            "ONE DAY - ONE PAGE", 1, WHITE, bold=True)
    cv.text_centred(512, 154, "35 STORIES FROM 8 REGIONS - THE WORLD ON ONE PAGE",
                    2, INK)
    cv.hline(18, 1006, 176, INK, 2)


def draw_leads(cv):
    y0 = 190
    colx = (18, 352, 686)
    for i, (tag, headline, summary, kind) in enumerate(LEADS):
        x = colx[i]
        cv.text(x, y0, tag, 1, RED, bold=True)
        lines = wrap(headline, 3, 320)
        ly = y0 + 14
        for ln in lines:
            cv.text(x, ly, ln, 3, INK, bold=True)
            ly += 24
        # illustration box
        iy = y0 + 66
        cv.rect(x, iy, 320, 110, WHITE)
        cv.rect(x, iy, 320, 1, RULE)
        cv.rect(x, iy + 109, 320, 1, RULE)
        cv.rect(x, iy, 1, 110, RULE)
        cv.rect(x + 319, iy, 1, 110, RULE)
        DRAW[kind](cv, x, iy, 320, 110)
        # summary
        sy = iy + 118
        for ln in wrap(summary, 2, 320):
            cv.text(x, sy, ln, 2, INK)
            sy += 17
        if i < 2:
            cv.vline(colx[i] + 332, y0, 436, LIGHT_RULE)
    cv.hline(18, 1006, 440, INK, 2)
    cv.hline(18, 1006, 445, INK, 1)


def draw_grid(cv):
    cols = (18, 268, 518, 768)
    colw = 238
    y0 = 456
    row_h = 64
    for idx, (tag, headline, summary) in enumerate(STORIES):
        col = idx % 4
        row = idx // 4
        x = cols[col]
        y = y0 + row * row_h
        cv.text(x, y, tag, 1, RED, bold=True)
        hlines = wrap(headline, 1, colw)[:2]
        hy = y + 11
        for ln in hlines:
            cv.text(x, hy, ln, 1, INK, bold=True)
            hy += 9
        slines = wrap(summary, 1, colw)[:2]
        sy = hy + 3
        for ln in slines:
            cv.text(x, sy, ln, 1, GREY)
            sy += 9
        if row < 7:
            cv.hline(x, x + colw, y + row_h - 6, LIGHT_RULE)
    for vx in (256, 506, 756):
        cv.vline(vx, y0, y0 + 8 * row_h - 8, LIGHT_RULE)


def draw_footer(cv):
    cv.hline(18, 1006, 976, INK, 2)
    cv.text_centred(512, 986,
                    "EVERY STORY ABOVE WAS FIRST REPORTED ON SATURDAY 5 DECEMBER 2026.",
                    1, INK, bold=True)
    cv.text_centred(512, 1002, "THE WORLD TODAY - SATURDAY 5 DECEMBER 2026",
                    1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_leads(cv)
    draw_grid(cv)
    draw_footer(cv)
    return cv


# ---------------------------------------------------------------- png
def write_png(path, w, h, rgb):
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3]
                   for y in range(h))
    comp = zlib.compress(raw, 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    cv = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, W, H, bytes(cv.px))
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(path, "rb") as f:
            data = f.read()
        with open(os.path.join(here, "entry.png"), "wb") as f:
            f.write(data)
    except Exception:
        pass


if __name__ == "__main__":
    main()
