"""Cutest Cat Photo Contest — make.fun entry.

Draws one adorable kitten with pure Python (standard library only) and
writes it as a 1024x1024 PNG to /output/entry.png. The program is fully
deterministic: no network, no clock, no unseeded randomness, so two runs
produce byte-identical output.
"""

import math
import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

# Warm, soft palette (RGB tuples).
BG_TOP = (255, 238, 214)
BG_BOTTOM = (255, 205, 160)
SUNBEAM = (255, 246, 220)
SHADOW = (236, 192, 152)
ORANGE = (233, 152, 72)
ORANGE_DARK = (198, 108, 38)
CREAM = (251, 212, 162)
INNER_EAR = (245, 172, 172)
NOSE_PINK = (231, 122, 132)
EYE_GREEN = (96, 162, 96)
PUPIL = (32, 32, 32)
WHISKER = (120, 84, 60)
BLUSH = (246, 182, 172)
YARN = (221, 72, 82)
YARN_DARK = (178, 44, 54)
WHITE = (255, 255, 255)


def _png_chunk(chunk_type, data):
    """Build one PNG chunk: length, type, data, CRC."""
    chunk = struct.pack(">I", len(data)) + chunk_type + data
    chunk += struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    return chunk


def write_png(path, rows):
    """Write a list of RGB bytearray rows as a PNG file.

    rows: list of bytearray, each WIDTH * 3 bytes. Filter type 0 (none)
    on every scanline, so the output is fully deterministic.
    """
    raw = bytearray()
    for row in rows:
        raw.append(0)
        raw += row
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", ihdr)
    png += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _png_chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


class Canvas:
    """An RGB canvas backed by a list of bytearray rows."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.rows = [bytearray(width * 3) for _ in range(height)]

    def gradient(self, top, bottom):
        """Fill the canvas with a vertical gradient."""
        for y in range(self.height):
            t = y / (self.height - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t)
            g = int(top[1] + (bottom[1] - top[1]) * t)
            b = int(top[2] + (bottom[2] - top[2]) * t)
            self.rows[y] = bytearray([r, g, b]) * self.width

    def _fill_span(self, y, x0, x1, color):
        if y < 0 or y >= self.height:
            return
        x0 = max(0, int(x0))
        x1 = min(self.width - 1, int(x1))
        if x1 < x0:
            return
        row = self.rows[y]
        r, g, b = color
        for x in range(x0, x1 + 1):
            i = x * 3
            row[i] = r
            row[i + 1] = g
            row[i + 2] = b

    def ellipse(self, cx, cy, rx, ry, color):
        """Fill an axis-aligned ellipse."""
        for y in range(int(cy - ry), int(cy + ry) + 1):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            dx = rx * math.sqrt(1.0 - dy * dy)
            self._fill_span(y, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        """Fill a polygon with a scanline algorithm."""
        n = len(points)
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._fill_span(y, nodes[i], nodes[i + 1], color)

    def thick_line(self, x1, y1, x2, y2, radius, color):
        """Draw a thick line by stamping circles along the segment."""
        length = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(length / max(1, radius // 2)))
        for i in range(steps + 1):
            t = i / steps
            x = x1 + (x2 - x1) * t
            y = y1 + (y2 - y1) * t
            self.circle(int(x), int(y), radius, color)

    def arc(self, cx, cy, r, start_deg, end_deg, radius, color):
        """Draw a thick arc (angles in degrees, 0 = east, clockwise down)."""
        steps = max(2, int(abs(end_deg - start_deg) / 4))
        prev = None
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            if prev is not None:
                self.thick_line(prev[0], prev[1], x, y, radius, color)
            prev = (x, y)


def draw_cat(canvas):
    """Draw one adorable orange kitten, sitting and facing the viewer."""
    # Warm gradient sky, a soft sunbeam, and the floor shadow.
    canvas.gradient(BG_TOP, BG_BOTTOM)
    canvas.ellipse(700, 300, 330, 210, SUNBEAM)
    canvas.ellipse(512, 884, 285, 52, SHADOW)

    # Tail: a thick curve wrapping around the body's right side,
    # drawn first so the body overlaps its base.
    canvas.thick_line(690, 830, 800, 850, 32, ORANGE)
    canvas.thick_line(800, 850, 872, 800, 32, ORANGE)
    canvas.thick_line(872, 800, 888, 730, 30, ORANGE)
    canvas.circle(888, 716, 30, ORANGE_DARK)

    # Body and cream belly patch.
    canvas.ellipse(512, 780, 212, 182, ORANGE)
    canvas.ellipse(512, 802, 132, 128, CREAM)

    # Front paws tucked at the body's base, with tiny toe lines.
    canvas.ellipse(432, 902, 56, 40, CREAM)
    canvas.ellipse(592, 902, 56, 40, CREAM)
    canvas.thick_line(432, 884, 432, 918, 3, ORANGE_DARK)
    canvas.thick_line(592, 884, 592, 918, 3, ORANGE_DARK)

    # Ears (drawn before the head so the head covers their bases).
    canvas.polygon([(330, 336), (402, 168), (472, 332)], ORANGE)
    canvas.polygon([(552, 332), (622, 168), (694, 336)], ORANGE)
    canvas.polygon([(368, 316), (404, 216), (440, 312)], INNER_EAR)
    canvas.polygon([(584, 312), (620, 216), (656, 316)], INNER_EAR)

    # Big round head and fluffy cheeks.
    canvas.circle(512, 480, 210, ORANGE)
    canvas.circle(308, 522, 42, ORANGE)
    canvas.circle(716, 522, 42, ORANGE)

    # Forehead stripes.
    canvas.ellipse(470, 302, 16, 34, ORANGE_DARK)
    canvas.ellipse(512, 292, 16, 38, ORANGE_DARK)
    canvas.ellipse(554, 302, 16, 34, ORANGE_DARK)


def draw_face(canvas):
    """Big green eyes, tiny pink nose, whiskers and blush."""
    # Eyes: white, green iris, dark pupil, bright highlight.
    for cx in (430, 594):
        canvas.circle(cx, 470, 48, WHITE)
        canvas.circle(cx, 474, 27, EYE_GREEN)
        canvas.circle(cx, 474, 13, PUPIL)
        canvas.circle(cx - 11, 460, 7, WHITE)
    # Tiny pink triangle nose.
    canvas.polygon([(492, 546), (532, 546), (512, 572)], NOSE_PINK)
    # Little mouth curves under the nose.
    canvas.arc(496, 586, 18, 20, 160, 4, WHISKER)
    canvas.arc(528, 586, 18, 20, 160, 4, WHISKER)
    # Whiskers fanning out from the cheeks.
    for y0, y1 in ((540, 522), (560, 566), (580, 606)):
        canvas.thick_line(330, y0, 222, y1, 2, WHISKER)
        canvas.thick_line(694, y0, 802, y1, 2, WHISKER)
    # Soft blush spots.
    canvas.circle(382, 562, 22, BLUSH)
    canvas.circle(642, 562, 22, BLUSH)


def draw_yarn(canvas):
    """A red yarn ball by the kitten's paw, with a loose strand."""
    canvas.circle(800, 884, 56, YARN)
    canvas.arc(800, 884, 40, 200, 340, 4, YARN_DARK)
    canvas.arc(800, 884, 22, 20, 160, 4, YARN_DARK)
    canvas.arc(800, 884, 52, 110, 250, 4, YARN_DARK)
    canvas.thick_line(760, 920, 700, 940, 4, YARN_DARK)
    canvas.thick_line(700, 940, 660, 918, 4, YARN_DARK)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    canvas = Canvas(WIDTH, HEIGHT)
    draw_cat(canvas)
    draw_face(canvas)
    draw_yarn(canvas)
    path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    write_png(path, canvas.rows)
    size = os.path.getsize(path)
    print("Cutest cat drawn: 1024x1024 PNG, %d bytes -> %s" % (size, path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
