#!/usr/bin/env python3
"""news-image-20261203: one-day world news poster for Thursday 3 December 2026.

Draws a 1024x1024 PNG with a pure-Python renderer (stdlib only: no PIL,
no network, no clock, no randomness). The image is written to
$MAKEFUN_OUTPUT_DIR/entry.png.

Layout: masthead with date-check box, 41-story count line, a 50-hour UTC
timeline (the span over which 3 Dec 2026 exists somewhere on Earth),
3 hero panels with drawn scenes, 12 region boxes with 38 more stories
and 12 small drawn scenes, footer with sources.
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits ("1" = ink). Hand-drawn for this entry.
FONT = {
" ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
"!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
'"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
"#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
"$": ("00100", "01111", "10101", "01110", "00101", "11110", "00100"),
"%": ("11001", "11010", "00001", "00100", "00100", "01011", "10011"),
"&": ("01100", "10010", "10010", "01000", "10101", "10010", "01101"),
"'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
"(": ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
")": ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
"*": ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
"+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
",": ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
"-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
"/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
"0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
"1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
"2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
"3": ("01110", "10001", "00001", "00110", "00001", "10001", "01110"),
"4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
"5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
"6": ("01110", "10001", "10000", "11110", "10001", "10001", "01110"),
"7": ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
"8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
"9": ("01110", "10001", "10001", "01111", "00001", "10001", "01110"),
":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
";": ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
"<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
"=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
"?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
"@": ("01110", "10001", "10111", "10101", "10111", "10000", "01110"),
"A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
"B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
"C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
"D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
"E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
"F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
"G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
"H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
"I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
"J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
"K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
"L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
"M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
"N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
"O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
"P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
"Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
"R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
"S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
"T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
"U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
"V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
"W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
"X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
"Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
"Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
"[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
"\\": ("10000", "10000", "01000", "01000", "00100", "00100", "00010"),
"]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
"^": ("00100", "01010", "00000", "00000", "00000", "00000", "00000"),
"_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
"`": ("01000", "01000", "00100", "00000", "00000", "00000", "00000"),
"a": ("00000", "00000", "01111", "00001", "01111", "10001", "01111"),
"b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
"c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
"d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
"e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
"f": ("00110", "01001", "01000", "11100", "01000", "01000", "01000"),
"g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
"h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
"i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
"j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
"k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
"l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
"m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
"n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
"o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
"p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
"q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
"r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
"s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
"t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
"u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
"v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
"w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
"x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
"y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
"z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
"{": ("00011", "00100", "00100", "01100", "00100", "00100", "00011"),
"|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
"}": ("11000", "00100", "00100", "00110", "00100", "00100", "11000"),
"~": ("00000", "00000", "01101", "10101", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (20, 50, 79)
NAVY2 = (16, 40, 63)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
RED = (179, 39, 30)
GREEN = (46, 125, 50)
DGREEN = (31, 92, 36)
GREY = (120, 116, 108)
LGREY = (226, 220, 208)
CARD = (255, 253, 247)
SKY = (178, 214, 235)
SKYDK = (120, 168, 205)
SUN = (242, 183, 70)
FLAME = (232, 110, 30)
BLUE = (31, 78, 121)
LBLUE = (90, 140, 190)

REGION_COLORS = {
    "NA": (31, 78, 121),
    "CAC": (14, 124, 123),
    "SA": (46, 125, 50),
    "WE": (106, 76, 147),
    "EE": (142, 59, 70),
    "ME": (176, 125, 43),
    "NAF": (192, 86, 33),
    "SSA": (91, 124, 42),
    "SAsia": (166, 58, 80),
    "EA": (179, 39, 30),
    "SEAsia": (42, 127, 98),
    "Oceania": (46, 111, 142),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]
                i += 3

    def hline(self, x0, x1, y, c):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(max(0, x0), min(self.w, x1 + 1)):
            self.set(x, y, c)

    def vline(self, x, y0, y1, c):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                        xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) * (xx - cx)) / float(rx * rx) + ((yy - cy) * (yy - cy)) / float(ry * ry)
                if v <= 1.0:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d2 <= r * r:
                    self.set(xx, yy, c)

    def vgrad(self, x, y, w, h, c1, c2):
        """Vertical gradient, top colour c1 to bottom colour c2."""
        for yy in range(y, y + h):
            f = (yy - y) / float(max(1, h - 1))
            c = (int(c1[0] + (c2[0] - c1[0]) * f),
                 int(c1[1] + (c2[1] - c1[1]) * f),
                 int(c1[2] + (c2[2] - c1[2]) * f))
            self.rect(x, yy, w, 1, c)

# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale if s else 0

def draw_text(cv, x, y, s, scale, c):
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            raise ValueError("character not in font: %r" % ch)
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    cv.rect(x + col * scale, y + r * scale, scale, scale, c)
        x += 6 * scale
    return x

def wrap_text(s, max_w, scale):
    """Greedy word wrap. Returns list of lines, each fitting max_w."""
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# Width audit: every placed string is registered with its box.
AUDIT = []

def audit(text, scale, max_w, where):
    w = text_width(text, scale)
    AUDIT.append((where, text, w, max_w, w <= max_w))

def draw_text_audited(cv, x, y, s, scale, c, max_w, where):
    audit(s, scale, max_w, where)
    return draw_text(cv, x, y, s, scale, c)

def draw_wrapped(cv, x, y, lines, scale, c, max_w, where, leading=15):
    for ln in lines:
        audit(ln, scale, max_w, where)
        draw_text(cv, x, y, ln, scale, c)
        y += leading
    return y

# ---------------------------------------------------------------- PNG
def encode_png(w, h, px):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- scenes
def scene_capitol(cv, x, y, w, h):
    """US Capitol dome for the Epstein-bill hero."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 34, y + 12, 7, SUN)
    cx = x + w // 2
    # dome with ribs
    cv.ellipse(cx, y + 30, 34, 22, WHITE)
    cv.rect(cx - 34, y + 30, 68, 5, WHITE)
    for dx in (-18, 0, 18):
        cv.line(cx + dx, y + 12, cx + dx, y + 32, (200, 205, 210))
    cv.rect(cx - 2, y + 2, 4, 8, (120, 30, 30))
    cv.rect(cx + 2, y + 4, 14, 8, RED)
    cv.rect(cx + 2, y + 4, 14, 3, WHITE)
    # drum and columns
    cv.rect(cx - 30, y + 35, 60, 6, (225, 228, 232))
    for i in range(5):
        colx = cx - 28 + i * 14
        cv.rect(colx, y + 41, 6, h - 52, WHITE)
    cv.rect(cx - 36, y + h - 13, 72, 5, WHITE)
    cv.rect(x, y + h - 8, w, 8, (90, 90, 90))
    cv.rect(cx - 46, y + h - 6, 92, 3, (120, 120, 120))

def scene_dove(cv, x, y, w, h):
    """Dove with two flags for the Israel-Lebanon ceasefire hero."""
    cv.rect(x, y, w, h, (214, 232, 222))
    # Lebanon banner, left
    bx = x + 26
    cv.rect(bx, y + 8, 26, 44, WHITE)
    cv.rect(bx, y + 8, 26, 8, RED)
    cv.rect(bx, y + 44, 26, 8, RED)
    cv.poly([(bx + 13, y + 20), (bx + 17, y + 30), (bx + 13, y + 40),
             (bx + 9, y + 30)], GREEN)
    # Israel banner, right
    bx = x + w - 52
    cv.rect(bx, y + 8, 26, 44, WHITE)
    cv.rect(bx, y + 12, 26, 5, BLUE)
    cv.rect(bx, y + 43, 26, 5, BLUE)
    cv.poly([(bx + 13, y + 22), (bx + 19, y + 32), (bx + 7, y + 32)], BLUE)
    cv.poly([(bx + 13, y + 36), (bx + 19, y + 26), (bx + 7, y + 26)], BLUE)
    # dove body
    cx = x + w // 2
    cy = y + h // 2 + 4
    cv.ellipse(cx, cy, 26, 13, WHITE)
    cv.circle(cx + 24, cy - 8, 8, WHITE)
    cv.poly([(cx + 30, cy - 10), (cx + 38, cy - 7), (cx + 30, cy - 5)], (242, 183, 70))
    cv.set(cx + 26, cy - 10, INK)
    cv.poly([(cx - 20, cy - 4), (cx - 44, cy - 26), (cx - 30, cy - 2)], WHITE)
    cv.poly([(cx - 22, cy + 2), (cx - 46, cy + 16), (cx - 28, cy + 8)], WHITE)
    # olive branch
    cv.line(cx - 40, cy + 18, cx + 6, cy + 26, GREEN)
    for lx in range(cx - 38, cx + 4, 10):
        cv.ellipse(lx, cy + 22, 4, 2, DGREEN)

def scene_skyline(cv, x, y, w, h):
    """Hong Kong towers at dusk, one tower burning, searchlight."""
    cv.rect(x, y, w, h, (38, 52, 84))
    cv.circle(x + w - 40, y + 14, 9, SUN)
    towers = [(0, 46, 30), (34, 34, 26), (64, 52, 30), (98, 28, 26),
              (128, 44, 30), (162, 36, 26), (192, 50, 30), (222, 30, 26),
              (252, 42, 30), (282, 54, 30)]
    for tx, th, tw in towers:
        cv.rect(x + tx, y + h - th - 10, tw, th + 10, (18, 28, 50))
        for wy in range(y + h - th - 4, y + h - 12, 8):
            for wx in range(x + tx + 4, x + tx + tw - 4, 8):
                if (wx + wy) % 16 == 0:
                    cv.rect(wx, wy, 3, 4, (242, 200, 90))
    # burning tower
    bx = x + 128
    cv.poly([(bx + 6, y + h - 54), (bx + 12, y + h - 72), (bx + 15, y + h - 60),
             (bx + 20, y + h - 74), (bx + 24, y + h - 54)], FLAME)
    cv.poly([(bx + 10, y + h - 54), (bx + 15, y + h - 66), (bx + 20, y + h - 54)],
            (242, 200, 90))
    # searchlight beam
    cv.poly([(x + 200, y + h - 46), (x + 260, y + 6), (x + 276, y + 10),
             (x + 214, y + h - 46)], (242, 220, 150))
    cv.rect(x, y + h - 10, w, 10, (12, 18, 32))

def vignette(cv, x, y, kind):
    """One small 34x34 drawn scene per region, drawn inside a 34x34 box."""
    w = h = 34
    if kind == "torch":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 26, w, 8, (90, 110, 90))
        cv.rect(x + 15, y + 16, 4, 12, (120, 90, 60))
        cv.poly([(x + 17, y + 2), (x + 22, y + 12), (x + 17, y + 18),
                 (x + 12, y + 12)], FLAME)
        cv.circle(x + 27, y + 6, 3, SUN)
    elif kind == "palm":
        cv.rect(x, y, w, h, SKY)
        cv.circle(x + 26, y + 7, 4, SUN)
        cv.rect(x, y + 26, w, 8, (232, 210, 150))
        cv.line(x + 15, y + 27, x + 18, y + 10, (120, 90, 60))
        for dx, dy in [(-8, -4), (8, -4), (-6, 2), (6, 2)]:
            cv.line(x + 18, y + 10, x + 18 + dx, y + 10 + dy, DGREEN)
    elif kind == "football":
        # Andes peaks for South America
        cv.rect(x, y, w, h, SKY)
        cv.circle(x + 26, y + 7, 4, SUN)
        cv.poly([(x + 2, y + 27), (x + 12, y + 10), (x + 22, y + 27)], (110, 130, 140))
        cv.poly([(x + 12, y + 10), (x + 15, y + 15), (x + 9, y + 15)], WHITE)
        cv.poly([(x + 14, y + 27), (x + 24, y + 14), (x + 32, y + 27)], (80, 100, 115))
        cv.poly([(x + 24, y + 14), (x + 26, y + 18), (x + 22, y + 18)], WHITE)
        cv.rect(x, y + 27, w, 7, (90, 140, 90))
    elif kind == "tower":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 28, w, 6, (110, 110, 110))
        cv.rect(x + 13, y + 10, 8, 20, (140, 110, 70))
        cv.poly([(x + 13, y + 10), (x + 17, y + 2), (x + 21, y + 10)], (90, 70, 40))
        cv.circle(x + 17, y + 16, 4, WHITE)
        cv.set(x + 17, y + 16, INK)
    elif kind == "dome":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 26, w, 8, (200, 200, 200))
        cv.ellipse(x + 17, y + 18, 11, 9, (200, 160, 60))
        cv.rect(x + 16, y + 6, 2, 4, (200, 160, 60))
        cv.rect(x + 6, y + 20, 6, 8, (230, 230, 230))
        cv.rect(x + 22, y + 20, 6, 8, (230, 230, 230))
    elif kind == "mosque":
        cv.rect(x, y, w, h, (240, 200, 140))
        cv.rect(x, y + 26, w, 8, (180, 140, 90))
        cv.ellipse(x + 12, y + 20, 8, 7, (250, 250, 250))
        cv.rect(x + 24, y + 8, 3, 20, (250, 250, 250))
        cv.ellipse(x + 25, y + 8, 3, 3, (250, 250, 250))
        cv.circle(x + 28, y + 6, 3, SUN)
    elif kind == "pyramid":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 26, w, 8, (232, 210, 150))
        cv.poly([(x + 4, y + 27), (x + 17, y + 6), (x + 30, y + 27)], (210, 170, 100))
        cv.poly([(x + 17, y + 6), (x + 30, y + 27), (x + 22, y + 27)], (190, 150, 85))
        cv.circle(x + 27, y + 6, 3, SUN)
    elif kind == "tree":
        cv.rect(x, y, w, h, (240, 190, 120))
        cv.rect(x, y + 26, w, 8, (190, 150, 90))
        cv.line(x + 17, y + 27, x + 17, y + 14, (120, 90, 60))
        cv.ellipse(x + 17, y + 12, 13, 4, DGREEN)
        cv.circle(x + 27, y + 6, 3, SUN)
    elif kind == "temple":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 26, w, 8, (200, 200, 200))
        cv.ellipse(x + 17, y + 20, 8, 7, WHITE)
        cv.rect(x + 4, y + 10, 2, 18, WHITE)
        cv.rect(x + 28, y + 10, 2, 18, WHITE)
        cv.rect(x + 9, y + 20, 16, 8, WHITE)
    elif kind == "pagoda":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 28, w, 6, (110, 110, 110))
        for i, rw in enumerate([22, 18, 14]):
            yy = y + 8 + i * 7
            cv.poly([(x + 17 - rw // 2, yy + 3), (x + 17 + rw // 2, yy + 3),
                     (x + 17 + rw // 2 - 3, yy), (x + 17 - rw // 2 + 3, yy)],
                    (178, 40, 40))
            cv.rect(x + 14, yy + 3, 6, 4, (140, 40, 40))
    elif kind == "spire":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 26, w, 8, (200, 200, 200))
        cv.poly([(x + 17, y + 2), (x + 24, y + 26), (x + 10, y + 26)], (200, 160, 60))
        cv.rect(x + 6, y + 22, 22, 6, (230, 230, 230))
    elif kind == "opera":
        cv.rect(x, y, w, h, SKY)
        cv.rect(x, y + 26, w, 8, (60, 120, 180))
        cv.poly([(x + 6, y + 26), (x + 14, y + 8), (x + 16, y + 26)], WHITE)
        cv.poly([(x + 16, y + 26), (x + 24, y + 4), (x + 28, y + 26)], WHITE)
        cv.circle(x + 27, y + 6, 3, SUN)

# ---------------------------------------------------------------- content
# All 41 stories happened, or were first reported, on Thursday 3 December
# 2026 in some timezone. Date checks are recorded in worker-report.md.
HEROES = [
    ("capitol", "SENATE PASSES EPSTEIN FILES BILL",
     "Unanimous; now to Trump"),
    ("dove", "TRUMP ANNOUNCES ISRAEL-LEBANON CEASEFIRE",
     "10-day truce, two days after first direct talks"),
    ("skyline", "HONG KONG FIRE TOLL: 159",
     "Towers searched; deadliest blaze in decades"),
]

# (region key, region name, vignette kind, [headlines])
REGIONS = [
    ("NA", "NORTH AMERICA", "torch", [
        "Trump clears Syria for US military aid",
        "Supreme Court split on assault-weapons ban",
        "Nvidia chief grilled over China chips",
        "Nasdaq 100 -0.6%; yen past 160; gold $3,660",
        "Storm slams Southern California with floods",
    ]),
    ("WE", "WESTERN EUROPE", "tower", [
        "UK to scrap jury trials for some crimes",
        "Germany plans EUR 6.7bn space defence package",
        "UK arrests two over suspected Iranian spying",
        "Nobel Peace Prize chief to lose his post",
    ]),
    ("EE", "EASTERN EUROPE", "dome", [
        "Russia: gains strengthen its hand",
        "Ukraine seeks Patriots; 60 await Pentagon OK",
        "Russian strike kills five in Kyiv",
        "Zelenskyy meets US forces chief in Europe",
    ]),
    ("CAC", "CENTRAL AMERICA", "palm", [
        "Jamaica stun USA 1-0, reach first W final",
        "Haiti opens new public hospital over gangs",
        "Shooting in Guatemala City kills seven",
    ]),
    ("SA", "SOUTH AMERICA", "football", [
        "Neymar passes 500 career goals in Santos win",
        "Colombia family takes US to rights body",
        "Venezuela protests disputed court picks",
    ]),
    ("ME", "MIDDLE EAST", "mosque", [
        "Israel demolishes six settler outposts",
        "Hezbollah backers protest in Beirut again",
        "UN body accuses Israel of war crimes in Lebanon",
        "Syria embassy in Ankara reopens after 14 years",
    ]),
    ("NAF", "NORTH AFRICA", "pyramid", [
        "UAE quits US-led Sudan peace group",
        "Russia: Ukraine hit its ships off Libya",
    ]),
    ("SSA", "SUB-SAHARAN AFRICA", "tree", [
        "224 dead as migrant boat capsizes off Mauritania",
        "Senegal asks TikTok to curb migrant-boat posts",
        "Ugandan music icon Jose Chameleone dies",
    ]),
    ("SAsia", "SOUTH ASIA", "temple", [
        "Modi urges parties to pass women's quota bills",
        "India to build new nuclear submarines",
        "India, US wrap up three days of trade talks",
        "Four Indian boxers reach World Cup finals",
    ]),
    ("EA", "EAST ASIA", "pagoda", [
        "Pentagon: China recently tested a space weapon",
        "EU force boards ship in shadow-fleet crackdown",
    ]),
    ("SEAsia", "SOUTHEAST ASIA", "spire", [
        "Thaksin lese-majeste acquittal upheld",
        "Malaysia drug bust nets 22, incl. officers",
    ]),
    ("Oceania", "OCEANIA", "opera", [
        "PNG rejects Bougainville independence bid",
        "YouTube challenges Australia's under-16 ban",
    ]),
]

COLUMNS = [
    ["NA", "WE", "EE"],
    ["CAC", "SA", "ME", "NAF"],
    ["SSA", "SAsia", "EA", "SEAsia", "Oceania"],
]

# UTC timeline: 3 Dec 2026 exists somewhere on Earth from 10:00 UTC 2 Dec
# to 12:00 UTC 4 Dec (50 hours). Dots are key events, placed by UTC time.
TIMELINE_DOTS = [0.10, 0.184, 0.22, 0.32, 0.457, 0.52, 0.60]

def render():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    cv.vgrad(0, 0, W, 100, NAVY, (30, 72, 110))
    cv.rect(0, 100, W, 2, GOLD)
    draw_text_audited(cv, 16, 12, "THE WORLD IN ONE DAY", 2, GOLD, 300, "masthead-kicker")
    draw_text_audited(cv, 16, 36, "THURSDAY 3 DECEMBER 2026", 4, WHITE, 620, "masthead-title")
    cv.rect(16, 78, 220, 3, GOLD)
    # date-check box
    cv.rect(640, 18, 368, 64, WHITE)
    cv.rect(640, 18, 368, 64, NAVY2)  # placeholder overwritten below
    cv.rect(642, 20, 364, 60, WHITE)
    cv.circle(660, 50, 12, GREEN)
    cv.line(652, 50, 658, 56, WHITE)
    cv.line(658, 56, 670, 42, WHITE)
    draw_text_audited(cv, 684, 28, "DATE CHECKED", 2, DGREEN, 320, "datecheck-1")
    draw_text_audited(cv, 684, 50, "41 stories, 3 Dec 2026", 2, INK, 320, "datecheck-2")
    # ---- subtitle strip
    s1 = "41 DATED STORIES | 12 REGIONS | 15 DRAWN SCENES"
    draw_text_audited(cv, (W - text_width(s1, 2)) // 2, 106, s1, 2, RED, 1000, "subtitle-1")
    s2 = "All events happened, or were first reported, on 3 Dec 2026 somewhere on Earth."
    draw_text_audited(cv, (W - text_width(s2, 2)) // 2, 122, s2, 2, INK, 1000, "subtitle-2")
    # ---- UTC timeline
    t = "3 DECEMBER 2026, EVERYWHERE ON EARTH - 50-HOUR WINDOW"
    draw_text_audited(cv, (W - text_width(t, 2)) // 2, 140, t, 2, NAVY, 1000, "timeline-title")
    bx0, bx1, by = 40, 984, 162
    cv.rect(bx0, by, bx1 - bx0, 6, LGREY)
    cv.rect(bx0, by, bx1 - bx0, 2, NAVY)
    for f in TIMELINE_DOTS:
        dx = bx0 + int(f * (bx1 - bx0))
        cv.circle(dx, by + 3, 5, RED)
        cv.circle(dx, by + 3, 2, WHITE)
    for lx, lab in [(40, "2 DEC 10:00 UTC"), (416, "3 DEC 11:00 UTC"),
                    (792, "4 DEC 12:00 UTC")]:
        draw_text_audited(cv, lx, 174, lab, 2, GREY, 220, "timeline-tick")
    # ---- heroes
    for i, (kind, head, sub) in enumerate(HEROES):
        hx = 16 + i * 337
        hy, hw, hh = 190, 329, 140
        cv.rect(hx, hy, hw, hh, CARD)
        cv.rect(hx, hy, hw, hh, LGREY)  # border placeholder
        cv.rect(hx + 1, hy + 1, hw - 2, hh - 2, CARD)
        cv.rect(hx, hy, hw, 4, RED)
        if kind == "capitol":
            scene_capitol(cv, hx + 8, hy + 10, hw - 16, 62)
        elif kind == "dove":
            scene_dove(cv, hx + 8, hy + 10, hw - 16, 62)
        else:
            scene_skyline(cv, hx + 8, hy + 10, hw - 16, 62)
        hl = wrap_text(head, hw - 16, 2)
        y = draw_wrapped(cv, hx + 8, hy + 78, hl, 2, INK, hw - 16,
                         "hero-head-%d" % i)
        sl = wrap_text(sub, hw - 16, 2)
        draw_wrapped(cv, hx + 8, y + 3, sl, 2, GREY, hw - 16, "hero-sub-%d" % i)
    # ---- region grid
    by_region = {r[0]: r for r in REGIONS}
    grid_top, grid_bottom = 330, 1000
    col_xs = [16, 353, 690]
    col_w = 329
    for ci, col in enumerate(COLUMNS):
        cx = col_xs[ci]
        boxes = []
        total = 0
        for key in col:
            _, name, kind, stories = by_region[key]
            lines = []
            for st in stories:
                lines.append(wrap_text(st, col_w - 34, 2))
            bh = 36 + 6 + sum(len(ls) * 15 + 4 for ls in lines)
            boxes.append((key, name, kind, stories, lines, bh))
            total += bh
        avail = grid_bottom - grid_top
        if len(boxes) > 1:
            gap = (avail - total) // (len(boxes) - 1)
        else:
            gap = 0
        y = grid_top
        for key, name, kind, stories, lines, bh in boxes:
            color = REGION_COLORS[key]
            cv.rect(cx, y, col_w, bh, CARD)
            cv.rect(cx, y, col_w, bh, LGREY)
            cv.rect(cx + 1, y + 1, col_w - 2, bh - 2, CARD)
            dark = (max(0, color[0] - 28), max(0, color[1] - 28),
                    max(0, color[2] - 28))
            cv.vgrad(cx, y, col_w, 36, color, dark)
            label = "%s (%d)" % (name, len(stories))
            draw_text_audited(cv, cx + 10, y + 11, label, 2, WHITE, col_w - 52,
                              "region-%s" % key)
            vignette(cv, cx + col_w - 36, y + 2, kind)
            sy = y + 42
            for ls in lines:
                cv.rect(cx + 10, sy + 3, 8, 8, color)
                sy = draw_wrapped(cv, cx + 24, sy, ls, 2, INK, col_w - 34,
                                  "story-%s" % key)
                sy += 4
            y += bh + gap
    # ---- footer
    f = "SOURCES: AP, REUTERS, AFP, BLOOMBERG | ALL 41 STORIES DATED 3 DEC 2026"
    draw_text_audited(cv, (W - text_width(f, 2)) // 2, 1006, f, 2, GREY, 1000, "footer")
    return cv

def grain(cv, amp=2):
    """Deterministic paper grain (fixed-seed LCG) on the two flat background
    colours only, so text and drawings stay crisp. Gives the poster a
    newsprint feel and keeps the file from being almost empty."""
    state = 123456789
    px = cv.px
    for i in range(0, len(px), 3):
        if (px[i] == PAPER[0] and px[i + 1] == PAPER[1] and px[i + 2] == PAPER[2]) or \
           (px[i] == CARD[0] and px[i + 1] == CARD[1] and px[i + 2] == CARD[2]):
            state = (1103515245 * state + 12345) & 0x7FFFFFFF
            d = (state % (2 * amp + 1)) - amp
            base = PAPER if px[i] == PAPER[0] else CARD
            px[i] = max(0, min(255, base[0] + d))
            px[i + 1] = max(0, min(255, base[1] + d))
            px[i + 2] = max(0, min(255, base[2] + d))
        else:
            state = (1103515245 * state + 12345) & 0x7FFFFFFF

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    cv = render()
    bad = [a for a in AUDIT if not a[4]]
    if bad:
        raise RuntimeError("width audit violations: %r" % (bad,))
    grain(cv)
    data = encode_png(W, H, cv.px)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)

if __name__ == "__main__":
    main()
