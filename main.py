#!/usr/bin/env python3
"""Draws the world news of Sunday 6 December 2026 as one image.

Pure Python 3.13 standard library, no network, fully deterministic:
running it twice writes byte-identical PNGs to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png when run locally).

Everything is drawn in code: a framebuffer, a 5x7 bitmap font rendered
from data in this file, and simple vector shapes for the story icons.
No external images, no downloaded assets, no fonts read from disk.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- framebuffer

fb = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        fb[i], fb[i + 1], fb[i + 2] = c


def fill_rect(x, y, w, h, c):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        for xx in range(x0, x1):
            fb[i], fb[i + 1], fb[i + 2] = c
            i += 3


def draw_line(x0, y0, x1, y1, c, thick=1):
    """Bresenham line, thickened by stamping squares."""
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    r = thick // 2
    while True:
        fill_rect(x0 - r, y0 - r, thick, thick, c)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, c)


def fill_poly(points, c):
    """Scanline polygon fill for a list of (x, y) vertices."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                set_px(x, y, c)


# --------------------------------------------------------------------- font
# 5x7 bitmap font, one 7-row pattern per character ('1' = ink).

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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, c):
    for ch in text:
        g = FONT.get(ch.upper() if ch.isalpha() else ch)
        if g is None:
            raise ValueError("no glyph for %r" % ch)
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(x + col * scale, y + row * scale, scale, scale, c)
        x += 6 * scale


def draw_text_centered(cx, y, text, scale, c):
    draw_text(cx - text_width(text, scale) // 2, y, text, scale, c)


# ---------------------------------------------------------------------- png

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += fb[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        return out + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------------- colours

CREAM = (247, 243, 234)
NAVY = (15, 42, 74)
NAVY_LT = (28, 64, 108)
GOLD = (212, 175, 55)
WHITE = (255, 255, 255)
INK = (24, 24, 24)
GREY = (96, 96, 96)
LINE = (214, 208, 194)

# Six stories, first reported 5-6 December 2026 (see README for sources).
# (accent colour, icon, kicker, headline, detail)
STORIES = [
    ((178, 34, 34), 'scales', 'USA - JUSTICE',
     'FORT HOOD GUNMAN EXECUTED',
     'First US military execution since 1961'),
    ((31, 93, 140), 'jet', 'MIDDLE EAST - HORMUZ',
     'F-16 DOWN OVER HORMUZ',
     'Pilot rescued by drone boat; cause unclear'),
    ((196, 120, 0), 'rocket', 'GULF - RIYADH',
     'HOUTHI MISSILE SHOT DOWN',
     'Coalition stops strike, hits back in Yemen'),
    ((214, 69, 18), 'flame', 'CHINA - DISASTER',
     'TUNNEL FIRE KILLS 26',
     'Truck blaze traps drivers in tunnel'),
    ((106, 61, 143), 'pick', 'PAKISTAN - ATTACK',
     '8 HOSTAGES KILLED AT MINE',
     'Militants storm Balochistan gold-mining camp'),
    ((0, 122, 94), 'podium', 'USA - POLITICS',
     'TRUMP DEFENDS IRAN WAR',
     'Urges $1.5 trillion defence budget'),
]


# --------------------------------------------------------------------- icons
# Each icon is drawn in white inside a 100x100 box at (ox, oy).

def icon_scales(ox, oy, c):
    # scales of justice: pole, crossbar, two pans
    draw_line(ox + 50, oy + 14, ox + 50, oy + 82, c, 5)
    draw_line(ox + 16, oy + 24, ox + 84, oy + 24, c, 5)
    fill_circle(ox + 50, oy + 12, 5, c)
    for px in (ox + 22, ox + 78):
        draw_line(px, oy + 24, px, oy + 52, c, 3)
        fill_poly([(px - 16, oy + 52), (px + 16, oy + 52), (px, oy + 74)], c)
    fill_rect(ox + 32, oy + 82, 36, 6, c)


def icon_jet(ox, oy, c):
    # side-view fighter jet, nose right
    fill_poly([(ox + 4, oy + 50), (ox + 58, oy + 42), (ox + 94, oy + 50),
               (ox + 58, oy + 58), (ox + 4, oy + 56)], c)
    fill_poly([(ox + 42, oy + 46), (ox + 54, oy + 20), (ox + 64, oy + 46)], c)
    fill_poly([(ox + 40, oy + 54), (ox + 48, oy + 76), (ox + 58, oy + 54)], c)
    fill_poly([(ox + 4, oy + 50), (ox + 10, oy + 32), (ox + 18, oy + 50)], c)
    fill_poly([(ox + 60, oy + 44), (ox + 84, oy + 44), (ox + 76, oy + 52),
               (ox + 60, oy + 52)], NAVY)


def icon_rocket(ox, oy, c):
    # missile rising, nose up, flame below
    fill_poly([(ox + 50, oy + 6), (ox + 64, oy + 28), (ox + 36, oy + 28)], c)
    fill_rect(ox + 36, oy + 28, 28, 40, c)
    fill_poly([(ox + 36, oy + 52), (ox + 18, oy + 74), (ox + 36, oy + 68)], c)
    fill_poly([(ox + 64, oy + 52), (ox + 82, oy + 74), (ox + 64, oy + 68)], c)
    fill_poly([(ox + 42, oy + 68), (ox + 58, oy + 68), (ox + 50, oy + 92)], (255, 176, 32))


def icon_flame(ox, oy, c):
    fill_poly([(ox + 50, oy + 8), (ox + 66, oy + 30), (ox + 78, oy + 48),
               (ox + 82, oy + 66), (ox + 66, oy + 88), (ox + 34, oy + 88),
               (ox + 18, oy + 66), (ox + 26, oy + 44), (ox + 40, oy + 26)], c)
    fill_poly([(ox + 50, oy + 50), (ox + 58, oy + 60), (ox + 60, oy + 70),
               (ox + 40, oy + 70), (ox + 42, oy + 60)], (255, 176, 32))


def icon_pick(ox, oy, c):
    # crossed pickaxe over a mine mound
    draw_line(ox + 18, oy + 20, ox + 82, oy + 84, c, 7)
    draw_line(ox + 82, oy + 20, ox + 18, oy + 84, c, 7)
    fill_poly([(ox + 8, oy + 26), (ox + 30, oy + 10), (ox + 34, oy + 30)], c)
    fill_poly([(ox + 92, oy + 26), (ox + 70, oy + 10), (ox + 66, oy + 30)], c)
    fill_poly([(ox + 14, oy + 84), (ox + 86, oy + 84), (ox + 78, oy + 96),
               (ox + 22, oy + 96)], (60, 60, 60))


def icon_podium(ox, oy, c):
    # lectern with microphone
    fill_poly([(ox + 28, oy + 44), (ox + 72, oy + 44), (ox + 64, oy + 90),
               (ox + 36, oy + 90)], c)
    draw_line(ox + 50, oy + 44, ox + 50, oy + 22, c, 4)
    fill_circle(ox + 50, oy + 16, 8, c)
    fill_rect(ox + 30, oy + 58, 40, 5, NAVY)
    fill_rect(ox + 30, oy + 70, 40, 5, NAVY)


ICONS = {'scales': icon_scales, 'jet': icon_jet, 'rocket': icon_rocket,
         'flame': icon_flame, 'pick': icon_pick, 'podium': icon_podium}


# -------------------------------------------------------------------- layout

def draw():
    fill_rect(0, 0, W, H, CREAM)

    # ---- header band
    fill_rect(0, 0, W, 148, NAVY)
    fill_rect(0, 148, W, 4, GOLD)
    draw_text_centered(W // 2, 26, 'SUNDAY 6 DECEMBER 2026', 6, WHITE)
    draw_text_centered(W // 2, 96, "THE WORLD'S NEWS IN ONE IMAGE", 3, GOLD)

    # ---- six story rows
    y = 162
    for accent, icon, kicker, headline, detail in STORIES:
        fill_rect(24, y, 976, 128, WHITE)
        fill_rect(24, y, 976, 128, LINE)  # border via thin rects below
        fill_rect(25, y + 1, 974, 126, WHITE)
        fill_rect(24, y, 140, 128, accent)
        ICONS[icon](24 + 20, y + 14, WHITE)
        draw_text(184, y + 16, kicker, 2, accent)
        draw_text(184, y + 40, headline, 4, INK)
        draw_text(184, y + 84, detail, 3, GREY)
        y += 138

    # ---- footer
    draw_text_centered(W // 2, 994, 'SOURCES: AP, REUTERS, BBC, AFP, AL JAZEERA, CNN, WSJ', 2, GREY)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    draw()
    n = write_png(os.path.join(out_dir, 'entry.png'))
    print('wrote %s (%d bytes, %dx%d)' % (os.path.join(out_dir, 'entry.png'), n, W, H))


if __name__ == '__main__':
    main()
