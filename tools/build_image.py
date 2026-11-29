#!/usr/bin/env python3
"""Build the make.fun news-image-20261128 front page (1024x1024 PNG).

Pure Python standard library only. No network, no randomness, no
timestamps. Output is deterministic: the same input always produces the
same bytes.
"""

import math
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (163, 22, 33)
GRAY = (110, 104, 90)
LIGHT = (221, 214, 196)
ORANGE = (214, 106, 34)
SMOKE = (150, 145, 132)

# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels ('#' = on).
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def rect(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=2):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = math.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
                if r - thick <= d <= r:
                    self.set(xx, yy, color)


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * char_width(scale) - scale


def draw_char(cv, x, y, ch, scale, color):
    glyph = FONT.get(ch.upper(), FONT[' '])
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits[col] == '1':
                cv.fill_rect(x + col * scale, y + row * scale, scale, scale, color)


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text:
        draw_char(cv, cx, y, ch, scale, color)
        cx += char_width(scale)
    return cx


def draw_centered(cv, y, text, scale, color, cx0=0, cx1=W):
    w = text_width(text, scale)
    draw_text(cv, cx0 + (cx1 - cx0 - w) // 2, y, text, scale, color)


def wrap(text, scale, max_w):
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, text, scale, color, max_w, line_h):
    lines = wrap(text, scale, max_w)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * line_h, line, scale, color)
    return y + len(lines) * line_h


def build():
    cv = Canvas(W, H, PAPER)
    # Outer frame.
    cv.rect(16, 16, W - 32, H - 32, INK, 4)

    # Masthead.
    draw_centered(cv, 36, "THE WORLD TODAY", 7, INK)
    cv.hline(48, 96, W - 96, INK, 2)
    draw_centered(cv, 106, "SATURDAY, 28 NOVEMBER 2026", 2, INK)
    cv.hline(48, 128, W - 96, INK, 5)

    # Kicker.
    draw_text(cv, 48, 146, "AFGHANISTAN", 2, RED)

    # Lead headline.
    draw_wrapped(cv, 48, 172, "BLAST BESIDE SCHOOL KILLS AT LEAST 10 IN KUNAR",
                 5, INK, W - 96, 48)

    # Subhead.
    draw_wrapped(cv, 48, 282,
                 "ABOUT 110 INJURED, MOST OF THEM CHILDREN, AFTER AN "
                 "EXPLOSIVES DEPOT BLAST IN ASADABAD",
                 2, INK, W - 96, 20)

    cv.hline(48, 330, W - 96, INK, 2)

    # Illustration: school beside a depot, blast burst above the depot.
    bx0, by0, bx1, by1 = 48, 342, 976, 516
    cv.rect(bx0, by0, bx1 - bx0, by1 - by0, INK, 2)
    ground = by1 - 26
    cv.hline(bx0 + 2, ground, bx1 - bx0 - 4, INK, 2)
    # School building (left).
    sx0, sy0, sx1 = 110, 420, 400
    cv.fill_rect(sx0, sy0, sx1 - sx0, ground - sy0, LIGHT)
    cv.rect(sx0, sy0, sx1 - sx0, ground - sy0, INK, 2)
    # Roof.
    for i in range(0, 46):
        cv.hline(sx0 - 10 + i, sy0 - 2 - i // 3, 2, INK, 1)
    cv.line(sx0 - 10, sy0, sx0 + 145, sy0 - 32, INK)
    cv.line(sx0 + 145, sy0 - 32, sx1 + 10, sy0, INK)
    # Flag pole and flag.
    cv.vline(sx0 + 145, sy0 - 62, 32, INK, 2)
    cv.fill_rect(sx0 + 147, sy0 - 62, 26, 14, RED)
    # Door and windows.
    cv.fill_rect(230, ground - 34, 30, 34, INK)
    for wx in (140, 185, 300, 345):
        cv.rect(wx, sy0 + 22, 26, 26, INK, 2)
    draw_text(cv, sx0 + 109, sy0 + 4, "SCHOOL", 2, INK)
    # Depot building (right).
    dx0, dy0, dx1 = 640, 448, 860
    cv.fill_rect(dx0, dy0, dx1 - dx0, ground - dy0, LIGHT)
    cv.rect(dx0, dy0, dx1 - dx0, ground - dy0, INK, 2)
    cv.fill_rect(730, ground - 30, 40, 30, INK)
    draw_text(cv, dx0 + 8, dy0 + 12, "DEPOT", 2, INK)
    # Explosion burst above the depot.
    ex, ey = 750, 400
    for k in range(12):
        ang = math.pi * 2 * k / 12
        r1 = 26 if k % 2 == 0 else 16
        r2 = 66 if k % 2 == 0 else 44
        cv.line(int(ex + r1 * math.cos(ang)), int(ey + r1 * math.sin(ang)),
                int(ex + r2 * math.cos(ang)), int(ey + r2 * math.sin(ang)), ORANGE)
    cv.disc(ex, ey, 26, ORANGE)
    cv.disc(ex, ey, 16, RED)
    # Smoke.
    cv.disc(ex - 52, ey - 34, 16, SMOKE)
    cv.disc(ex - 22, ey - 52, 20, SMOKE)
    cv.disc(ex + 18, ey - 56, 18, SMOKE)
    cv.disc(ex + 52, ey - 36, 14, SMOKE)
    draw_centered(cv, by1 - 20, "ASADABAD, KUNAR PROVINCE, AFGHANISTAN", 1, GRAY,
                  bx0, bx1)

    # Body text.
    y = draw_wrapped(cv, 48, 532,
                     "AN EXPLOSION BESIDE A SCHOOL IN ASADABAD, THE CAPITAL "
                     "OF KUNAR PROVINCE, KILLED AT LEAST 10 PEOPLE AND "
                     "INJURED ABOUT 110 ON SATURDAY MORNING, AT ABOUT 10:00 "
                     "LOCAL TIME. MOST OF THE DEAD AND INJURED WERE STUDENTS.",
                     2, INK, W - 96, 20)
    y = draw_wrapped(cv, 48, y + 8,
                     "OFFICIALS SAY THE BLAST CAME FROM A MINING-COMPANY "
                     "EXPLOSIVES DEPOT BESIDE THE SCHOOL AND WAS ACCIDENTAL, "
                     "CAUSED BY NEGLIGENCE. EARLY REPORTS PUT THE TOLL AT 7 "
                     "KILLED AND 97 INJURED; THE UPDATED TOLL IS 10 KILLED "
                     "AND ABOUT 110 INJURED.",
                     2, INK, W - 96, 20)

    # Bottom strip: four secondary stories.
    cv.hline(48, 712, W - 96, INK, 4)
    draw_text(cv, 48, 726, "ALSO TODAY", 3, RED)
    col_w = 220
    gap = 16
    cols = [
        ("TAIWAN VOTES",
         "KMT HOLDS TAIPEI AS CHIANG WAN-AN IS RE-ELECTED. THE DPP FLIPS "
         "TAICHUNG AND GAINS GROUND, WINNING 10 OF 22 CITIES AND COUNTIES."),
        ("SPAIN",
         "SPAIN HEADS INTO A SNAP GENERAL ELECTION."),
        ("IRAN BLOCKADE",
         "THE US SAYS IT STOPPED A SHIP TRYING TO BREACH THE IRAN BLOCKADE."),
        ("UKRAINE",
         "UKRAINE SAYS IT SHOT DOWN A RUSSIAN DRONE WITH A LASER WEAPON FOR "
         "THE FIRST TIME."),
    ]
    top = 762
    for i, (head, body) in enumerate(cols):
        x = 48 + i * (col_w + gap)
        if i > 0:
            cv.vline(x - gap // 2, top, 190, GRAY, 1)
        draw_wrapped(cv, x, top, head, 2, INK, col_w, 20)
        head_lines = len(wrap(head, 2, col_w))
        draw_wrapped(cv, x, top + head_lines * 20 + 4, body, 2, INK, col_w, 20)

    cv.hline(48, 962, W - 96, INK, 2)
    draw_centered(cv, 974, "SOURCES: AL JAZEERA / CNN / AP", 2, GRAY)
    return cv


def encode_png(cv):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main(argv):
    if len(argv) != 2:
        print("usage: build_image.py <output-png-path>", file=sys.stderr)
        return 2
    cv = build()
    data = encode_png(cv)
    with open(argv[1], "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
