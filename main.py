#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entry program.

Draws one 1024x1024 PNG of an orange tabby kitten wedged into a
cardboard box, caught mid-yawn, with a ball of yarn beside it.
Everything is drawn programmatically with the Python standard
library only (hand-rolled PNG encoder: zlib + struct). No image
files, no network, no randomness — two runs give a byte-identical
PNG. Writes to /output/entry.png.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
OUT = "/output/entry.png"

# ---- palette ---------------------------------------------------------
CREAM_TOP = (253, 243, 227)
CREAM_BOT = (246, 223, 192)
FLOOR = (232, 196, 154)
FLOOR_LINE = (214, 172, 124)
HALO = (255, 248, 236)
BOX_FRONT = (201, 143, 78)
BOX_SIDE = (181, 126, 63)
BOX_FLAP = (217, 168, 102)
BOX_DARK = (138, 90, 40)
TAPE = (232, 201, 143)
ORANGE = (246, 165, 92)
ORANGE_DARK = (224, 123, 46)
ORANGE_LIGHT = (251, 217, 168)
PINK = (242, 160, 160)
PINK_DEEP = (232, 106, 122)
NOSE = (232, 106, 122)
MOUTH_DARK = (122, 46, 46)
TONGUE = (242, 139, 139)
LINE_BROWN = (90, 58, 30)
WHISKER = (255, 244, 224)
YARN = (224, 92, 96)
YARN_DARK = (178, 62, 70)
SHADOW = (120, 70, 30)


class Canvas:
    """A plain RGB pixel buffer with a few filled-shape helpers."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def _blend(self, i, r, g, b, a):
        if a >= 1.0:
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b
        elif a > 0.0:
            inv = 1.0 - a
            self.buf[i] = int(r * a + self.buf[i] * inv)
            self.buf[i + 1] = int(g * a + self.buf[i + 1] * inv)
            self.buf[i + 2] = int(b * a + self.buf[i + 2] * inv)

    def px(self, x, y, color, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self._blend((y * self.w + x) * 3, color[0], color[1], color[2], a)

    def rect(self, x0, y0, x1, y1, color, a=1.0):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = y * self.w * 3
            for x in range(x0, x1):
                self._blend(base + x * 3, color[0], color[1], color[2], a)

    def vgrad(self, y0, y1, top, bottom):
        span = max(1, y1 - y0)
        for y in range(y0, min(y1, self.h)):
            t = (y - y0) / span
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            base = y * self.w * 3
            for x in range(self.w):
                i = base + x * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def ellipse(self, cx, cy, rx, ry, color, a=1.0):
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            x0 = max(0, int(cx - dx))
            x1 = min(self.w, int(cx + dx) + 1)
            base = y * self.w * 3
            for x in range(x0, x1):
                self._blend(base + x * 3, color[0], color[1], color[2], a)

    def circle(self, cx, cy, r, color, a=1.0):
        self.ellipse(cx, cy, r, r, color, a)

    def poly(self, pts, color, a=1.0):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, yy0 = pts[i]
                x1, yy1 = pts[(i + 1) % n]
                if (yy0 <= y < yy1) or (yy1 <= y < yy0):
                    t = (y - yy0) / (yy1 - yy0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(xs[j]))
                xb = min(self.w, int(xs[j + 1]) + 1)
                base = y * self.w * 3
                for x in range(xa, xb):
                    self._blend(base + x * 3, color[0], color[1], color[2], a)

    def rrect(self, x0, y0, x1, y1, r, color, a=1.0):
        self.rect(x0 + r, y0, x1 - r, y1, color, a)
        self.rect(x0, y0 + r, x1, y1 - r, color, a)
        self.circle(x0 + r, y0 + r, r, color, a)
        self.circle(x1 - r, y0 + r, r, color, a)
        self.circle(x0 + r, y1 - r, r, color, a)
        self.circle(x1 - r, y1 - r, r, color, a)

    def line(self, x0, y0, x1, y1, w, color, a=1.0):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = max(1, w // 2)
        for s in range(steps + 1):
            t = s / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t)
            self.circle(x, y, r, color, a)

    def arc(self, cx, cy, r, a0, a1, w, color, a=1.0):
        steps = int(r * abs(a1 - a0)) + 8
        for s in range(steps + 1):
            t = a0 + (a1 - a0) * s / steps
            x = int(cx + r * math.cos(t))
            y = int(cy + r * math.sin(t))
            self.circle(x, y, max(1, w // 2), color, a)


def png_bytes(c):
    """Encode the canvas as a PNG (filter 0 rows, zlib level 9)."""
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", comp)
        + chunk(b"IEND", b"")
    )


def draw():
    c = Canvas(W, H)

    # --- room: warm cream wall, soft halo, wooden floor --------------
    c.vgrad(0, 760, CREAM_TOP, CREAM_BOT)
    c.rect(0, 760, W, H, FLOOR)
    c.line(0, 760, W, 760, 3, FLOOR_LINE, 0.6)
    c.line(0, 880, W, 880, 2, FLOOR_LINE, 0.35)
    # soft halo of light behind the kitten
    for r, a in ((340, 0.20), (285, 0.22), (225, 0.25)):
        c.circle(512, 470, r, HALO, a)

    # --- soft shadow under the box ------------------------------------
    c.ellipse(512, 905, 330, 34, SHADOW, 0.20)
    c.ellipse(512, 905, 270, 26, SHADOW, 0.18)

    # --- cardboard box, back flaps open -------------------------------
    c.poly([(250, 600), (330, 520), (700, 520), (780, 600)], BOX_DARK)
    c.poly([(250, 600), (330, 520), (512, 545), (512, 600)], BOX_FLAP)
    c.poly([(780, 600), (700, 520), (512, 545), (512, 600)], BOX_FLAP)
    c.line(330, 520, 512, 545, 4, BOX_SIDE, 0.7)
    c.line(700, 520, 512, 545, 4, BOX_SIDE, 0.7)

    # --- kitten tail: the old tail hid behind the box, so it now curls
    # out on the floor to the left of the box, drawn after the box front.
    # (Drawn later, below, after the box front face.) ------------------

    # --- kitten ears (behind the head) --------------------------------
    c.poly([(368, 380), (352, 252), (470, 318)], ORANGE)
    c.poly([(656, 380), (672, 252), (554, 318)], ORANGE)
    c.poly([(384, 356), (376, 286), (448, 322)], PINK)
    c.poly([(640, 356), (648, 286), (576, 322)], PINK)

    # --- kitten head ---------------------------------------------------
    c.circle(512, 470, 192, ORANGE)
    # light from the upper left: soft shading on the lower right
    c.ellipse(600, 560, 120, 90, ORANGE_DARK, 0.12)
    c.ellipse(512, 500, 150, 120, ORANGE_LIGHT, 0.25)
    # forehead stripes
    c.line(470, 300, 462, 348, 12, ORANGE_DARK)
    c.line(512, 292, 512, 344, 12, ORANGE_DARK)
    c.line(554, 300, 562, 348, 12, ORANGE_DARK)
    # cheek fur tufts
    c.poly([(330, 500), (306, 520), (332, 528)], ORANGE)
    c.poly([(694, 500), (718, 520), (692, 528)], ORANGE)

    # --- face: eyes squeezed shut in a big yawn -----------------------
    c.arc(430, 452, 34, math.pi * 1.08, math.pi * 1.92, 9, LINE_BROWN)
    c.arc(594, 452, 34, math.pi * 1.08, math.pi * 1.92, 9, LINE_BROWN)
    # blush
    c.ellipse(392, 540, 34, 20, PINK, 0.55)
    c.ellipse(632, 540, 34, 20, PINK, 0.55)
    # nose: little pink triangle, kept clear above the yawning mouth
    c.poly([(512, 498), (490, 524), (534, 524)], NOSE)
    c.circle(512, 524, 7, NOSE)
    # wide-open yawning mouth with tongue
    c.ellipse(512, 590, 56, 66, MOUTH_DARK)
    c.ellipse(512, 612, 38, 34, TONGUE)
    c.ellipse(500, 598, 12, 7, (255, 180, 180), 0.8)
    # whiskers
    for (x0, y0, x1, y1) in (
        (392, 548, 300, 528), (392, 566, 304, 566), (392, 584, 306, 604),
        (632, 548, 724, 528), (632, 566, 720, 566), (632, 584, 718, 604),
    ):
        c.line(x0, y0, x1, y1, 4, WHISKER, 0.9)

    # --- box front face (kitten's chin tucks behind it) ---------------
    c.rrect(236, 600, 788, 892, 10, BOX_FRONT)
    c.rect(236, 600, 300, 892, BOX_SIDE, 0.55)
    # tape strip down the middle
    c.rect(492, 600, 532, 892, TAPE)
    c.line(492, 600, 492, 892, 2, BOX_DARK, 0.4)
    c.line(532, 600, 532, 892, 2, BOX_DARK, 0.4)
    # little heart stamped on the front
    c.circle(392, 700, 16, PINK_DEEP)
    c.circle(424, 700, 16, PINK_DEEP)
    c.poly([(378, 708), (446, 708), (408, 748)], PINK_DEEP)
    # top rim highlight
    c.line(236, 604, 788, 604, 4, BOX_FLAP, 0.8)

    # --- front paws draped over the box edge --------------------------
    for px in (392, 632):
        c.ellipse(px, 622, 62, 44, ORANGE)
        c.ellipse(px, 640, 50, 26, ORANGE_LIGHT, 0.5)
        # toe beans
        for tx in (px - 28, px, px + 28):
            c.ellipse(tx, 652, 11, 13, PINK)
        c.ellipse(px, 668, 18, 12, PINK)
        c.line(px - 16, 636, px - 16, 656, 3, ORANGE_DARK, 0.6)
        c.line(px + 16, 636, px + 16, 656, 3, ORANGE_DARK, 0.6)

    # --- tail curling out on the floor, left of the box ---------------
    c.arc(168, 828, 62, -0.6, 2.6, 30, ORANGE)
    c.arc(168, 828, 62, 1.4, 2.2, 30, ORANGE_DARK)
    c.circle(196, 884, 18, ORANGE_LIGHT)

    # --- ball of yarn on the floor, right ------------------------------
    c.circle(836, 852, 58, YARN)
    c.arc(836, 852, 58, 0.3, 2.2, 6, YARN_DARK)
    c.arc(836, 852, 44, 2.6, 4.6, 6, YARN_DARK)
    c.arc(836, 852, 28, 4.4, 6.0, 6, YARN_DARK)
    c.line(836, 852, 920, 900, 5, YARN_DARK)
    c.ellipse(820, 832, 20, 12, (255, 150, 150), 0.7)

    # --- gentle top light ----------------------------------------------
    c.ellipse(512, 120, 420, 90, (255, 255, 255), 0.10)

    return c


def main():
    canvas = draw()
    data = png_bytes(canvas)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    print(f"wrote {OUT}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
