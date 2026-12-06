"""news-image-20261206: "The World on Sunday" -- one 1024x1024 image summing
up Sunday 6 December 2026's world news, drawn entirely in code.

Pure Python 3.13 standard library, no network, no randomness, no clock:
two runs write byte-identical PNG files.

Hero: Bitcoin's crash deepens on 6 December -- about $43,000, down 60%
from its record high, on track for a ninth straight weekly loss.
Also in the picture: the Reko Diq mine siege in Pakistan ends with
8 hostages dead; a tunnel fire in Fujian, China kills 26; and Game 10
of the World Chess Championship is played today, with Gukesh -- who
trails 3.5-5.5 -- needing a win with White.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 pixel font, drawn from scratch for the characters this image uses.
# Each glyph is 7 rows of 5 cells; '#' is on, '.' is off.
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
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ",": (".....", ".....", ".....", ".....", "..##.", "..##.", ".#..."),
}
BLANK = (".....",) * 7


def text_width(s, scale):
    """Pixel width of s at the given scale (6 cells per char, no trailing gap)."""
    return len(s) * 6 * scale - scale


# ------------------------------------------------------------ PNG writer
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def png_bytes(rgb, w, h):
    """Encode raw RGB bytes (filter 0 per scanline) as a PNG."""
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgb[y * w * 3:(y + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# -------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, rw, rh, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + rw, self.w), min(y + rh, self.h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x0, x1, y, c):
        self.rect(min(x0, x1), y, abs(x1 - x0) + 1, 1, c)

    def line(self, x0, y0, x1, y1, c):
        """Bresenham line, 1px wide."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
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

    def thick_line(self, x0, y0, x1, y1, t, c):
        """A line drawn t px thick (square brush around each step)."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = t // 2
        while True:
            self.rect(x0 - r, y0 - r, t, t, c)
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
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def ring(self, cx, cy, r, t, c):
        for dy in range(-r - t, r + t + 1):
            outer = (r + t) ** 2 - dy * dy
            inner = r * r - dy * dy
            if outer < 0:
                continue
            ox = int(outer ** 0.5)
            if inner <= 0:
                self.hline(cx - ox, cx + ox, cy + dy, c)
            else:
                ix = int(inner ** 0.5)
                self.hline(cx - ox, cx - ix - 1, cy + dy, c)
                self.hline(cx + ix + 1, cx + ox, cy + dy, c)

    def text(self, s, x, y, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale

    def text_centered(self, s, y, scale, c):
        self.text(s, (self.w - text_width(s, scale)) // 2, y, scale, c)


# ---------------------------------------------------------------- colors
BG = (10, 17, 34)        # deep navy
PANEL = (16, 26, 48)     # slightly lighter navy
GRID = (24, 38, 64)      # faint grid
GOLD = (245, 179, 1)
GOLD_DARK = (198, 138, 0)
RED = (229, 72, 77)
RED_SOFT = (255, 107, 107)
RED_DARK = (178, 42, 48)
WHITE = (245, 247, 250)
MUTED = (138, 148, 166)
ORANGE = (247, 107, 21)
BLUE = (62, 155, 255)


def draw_header(cv):
    cv.text_centered("THE WORLD ON SUNDAY", 30, 4, GOLD)
    cv.text_centered("6 DECEMBER 2026", 72, 10, WHITE)
    cv.rect(0, 152, W, 5, GOLD)


def draw_hero(cv):
    # Panel + faint grid.
    cv.rect(28, 164, W - 56, 474, PANEL)
    for gy in range(200, 641, 60):
        cv.hline(36, 988, gy, GRID)
    # Plunging chart line with candlesticks: the crash.
    pts = [(48, 205), (170, 255), (300, 245), (430, 325),
           (560, 315), (690, 415), (820, 450), (955, 495)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cv.thick_line(x0, y0, x1, y1, 7, RED)
    for cx, top, bottom in [(140, 235, 275), (320, 300, 355),
                            (500, 345, 410), (680, 415, 480),
                            (850, 430, 490)]:
        cv.rect(cx - 1, top - 12, 3, bottom - top + 24, RED_SOFT)
        cv.rect(cx - 8, top, 17, bottom - top, RED_DARK)
    # Gold coin with a B: the falling asset.
    cv.disc(205, 395, 112, GOLD)
    cv.ring(205, 395, 112, 6, GOLD_DARK)
    cv.text("B", 205 - text_width("B", 13) // 2, 350, 13, BG)
    # Price + labels.
    cv.text("BITCOIN", 455, 170, 5, GOLD)
    cv.text("$43,000", 455, 210, 13, WHITE)
    cv.text_centered("BITCOIN CRASH DEEPENS", 512, 6, RED_SOFT)
    cv.text_centered("DOWN 60% FROM ITS RECORD HIGH", 568, 4, WHITE)
    cv.text_centered("ON TRACK FOR 9TH STRAIGHT WEEKLY LOSS", 604, 4, MUTED)
    cv.rect(0, 646, W, 5, GOLD)


def draw_supporters(cv):
    rows = [
        (RED, "PAKISTAN: MINE SIEGE ENDS - 8 DEAD",
         "COPPER-GOLD MINE, BALOCHISTAN - BLF CLAIMS IT"),
        (ORANGE, "CHINA: TUNNEL FIRE KILLS 26",
         "TRUCK FIRE IN CHINA TUNNEL"),
        (BLUE, "CHESS: GAME 10 TODAY - GUKESH MUST WIN",
         "GUKESH MUST WIN WITH WHITE TODAY"),
    ]
    for i, (tag, head, detail) in enumerate(rows):
        y = 668 + i * 118
        cv.rect(36, y, 14, 86, tag)
        cv.text(head, 68, y + 8, 4, WHITE)
        cv.text(detail, 68, y + 48, 3, MUTED)
        if i < 2:
            cv.hline(36, 988, y + 108, GRID)
    cv.text_centered("SOURCES: FINNHUB, CNN, BBC, CHESS.COM", 992, 3, MUTED)


def draw():
    cv = Canvas(W, H, BG)
    draw_header(cv)
    draw_hero(cv)
    draw_supporters(cv)
    return cv.px


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(draw(), W, H)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
