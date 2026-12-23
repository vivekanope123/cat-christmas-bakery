"""A cat secretly running a Christmas bakery, caught mid-shift.

Stdlib only -- the grader's Python has no PIL, so this is a tiny
scanline painter (rects, ellipses, polygons, thick lines, a 5x7
bitmap font for one sign) plus a zlib/struct PNG encoder, drawn
at twice size and box-downsampled. The secret reads at a glance:
night window with a CLOSED sign, and the cat centre-frame behind
the counter in baker hat and apron, paws on a rolling pin, flour
paw-prints everywhere, staring straight at whoever caught it.
Oven glowing at the side, garland above, nothing else competing.
"""
import math
import os
import struct
import zlib
from pathlib import Path

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)


def paint(x0, x1, y, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0))
    x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    row = (y * CW + x0) * 3
    canvas[row:row + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(int(y * SS), int((y + h) * SS)):
        paint(x * SS, (x + w) * SS, yy, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        paint((cx - half) * SS, (cx + half) * SS, yy, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            paint(nodes[i] * SS, nodes[i + 1] * SS, yy, rgb)


def thick_line(points, width, rgb):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                    width / 2, width / 2, rgb)


def ring(cx, cy, rx, ry, width, rgb):
    steps = 90
    pts = [(cx + rx * math.cos(2 * math.pi * i / steps),
            cy + ry * math.sin(2 * math.pi * i / steps))
           for i in range(steps + 1)]
    thick_line(pts, width, rgb)


FONT = {
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
}


def text(x, y, word, scale, rgb):
    for ch in word:
        for row_i, row in enumerate(FONT[ch]):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(x + col_i * scale, y + row_i * scale,
                         scale, scale, rgb)
        x += 6 * scale


# Palette
WALL = (44, 74, 76)
WALL_DARK = (34, 58, 60)
NIGHT = (26, 38, 74)
MOON = (250, 240, 200)
WOOD = (146, 96, 58)
WOOD_DARK = (112, 70, 40)
COUNTER = (168, 116, 70)
RED = (196, 54, 48)
GREEN = (52, 112, 66)
GOLD = (232, 176, 64)
WHITE = (255, 250, 240)
CREAM = (250, 232, 200)
CAT = (232, 150, 70)
CAT_DARK = (198, 112, 46)
PINK = (244, 172, 160)
INK = (52, 36, 28)
DOUGH = (246, 222, 180)
GINGER = (170, 104, 52)
OVEN = (96, 84, 84)
OVEN_DARK = (66, 56, 56)
FIRE = (250, 160, 52)
FIRE_HOT = (255, 214, 110)


def paw_print(x, y, s, rgb):
    ellipse(x, y, 15 * s, 11 * s, rgb)
    for dx, dy in ((-17, -13), (-6, -19), (6, -19), (17, -12)):
        ellipse(x + dx * s, y + dy * s, 6 * s, 7 * s, rgb)


def gingerbread(x, y, s):
    ellipse(x, y - 26 * s, 13 * s, 13 * s, GINGER)
    thick_line([(x, y - 14 * s), (x, y + 22 * s)], 20 * s, GINGER)
    thick_line([(x - 24 * s, y - 6 * s), (x + 24 * s, y - 6 * s)],
               13 * s, GINGER)
    thick_line([(x, y + 20 * s), (x - 16 * s, y + 42 * s)], 13 * s, GINGER)
    thick_line([(x, y + 20 * s), (x + 16 * s, y + 42 * s)], 13 * s, GINGER)
    ellipse(x - 5 * s, y - 29 * s, 3 * s, 3 * s, WHITE)
    ellipse(x + 5 * s, y - 29 * s, 3 * s, 3 * s, WHITE)
    ellipse(x, y + 2 * s, 4 * s, 4 * s, RED)
    ellipse(x, y + 14 * s, 4 * s, 4 * s, GREEN)


def scene():
    # Night bakery wall and floor.
    rect(0, 0, W, 800, WALL)
    rect(0, 760, W, 44, WALL_DARK)
    rect(0, 804, W, 220, WOOD_DARK)
    for x in range(40, W, 128):
        rect(x, 804, 5, 220, (92, 58, 34))

    # Garland of lights across the top.
    pts = [(x, 46 + 34 * math.sin(x / 150.0)) for x in range(0, W + 1, 24)]
    thick_line(pts, 6, GREEN)
    for i, (x, y) in enumerate(pts[::2]):
        c = (RED, GOLD, (120, 200, 140), (120, 170, 240))[i % 4]
        ellipse(x, y + 16, 11, 14, c)
        ellipse(x - 3, y + 11, 4, 5, WHITE)

    # Window, left: moon, snow, and the CLOSED sign that sells it.
    rect(48, 120, 252, 330, WOOD_DARK)
    rect(64, 136, 220, 298, NIGHT)
    ellipse(226, 196, 36, 36, MOON)
    ellipse(212, 186, 30, 30, NIGHT)
    for x, y in ((96, 176), (140, 224), (104, 282), (248, 292),
                 (176, 168), (120, 344), (262, 356), (88, 392)):
        ellipse(x, y, 6, 6, WHITE)
    rect(64, 404, 220, 30, WHITE)                       # snow sill
    rect(166, 136, 10, 298, WOOD_DARK)
    rect(64, 276, 220, 10, WOOD_DARK)
    thick_line([(120, 286), (150, 322)], 4, INK)
    thick_line([(238, 286), (208, 322)], 4, INK)
    rect(104, 322, 150, 58, CREAM)
    rect(104, 322, 150, 58, CREAM)
    text(118, 336, "CLOSED", 3.4, RED)

    # Shelf of jars under the window.
    rect(48, 560, 252, 16, WOOD)
    for i, (x, c) in enumerate(((78, RED), (138, GOLD), (198, GREEN),
                                (256, (120, 170, 240)))):
        rect(x, 496, 42, 64, (226, 232, 228))
        rect(x + 4, 520, 34, 36, c)
        rect(x - 2, 486, 46, 14, WOOD_DARK)

    # Oven, right: glowing mouth, loaves on top, mitt hanging.
    rect(756, 330, 224, 420, OVEN)
    rect(756, 330, 224, 26, OVEN_DARK)
    rect(782, 430, 172, 190, OVEN_DARK)
    rect(796, 446, 144, 158, (60, 30, 18))
    ellipse(868, 560, 62, 44, FIRE)
    ellipse(868, 576, 40, 28, FIRE_HOT)
    rect(796, 500, 144, 8, INK)                         # oven rack
    for x in (830, 906):
        ellipse(x, 486, 26, 15, GINGER)                 # loaves inside
    ring(868, 404, 34, 12, 9, INK)
    for x in (800, 868, 936):
        ellipse(x, 316, 34, 20, GINGER)                 # loaves on top
        thick_line([(x - 16, 306), (x - 6, 314)], 5, CREAM)
        thick_line([(x + 2, 304), (x + 12, 312)], 5, CREAM)
    polygon([(972, 470), (1006, 486), (1000, 560), (962, 548)], RED)
    ellipse(984, 466, 16, 16, RED)

    # Wreath above the oven.
    ring(868, 196, 62, 62, 30, GREEN)
    for a in range(0, 360, 45):
        ellipse(868 + 62 * math.cos(math.radians(a)),
                196 + 62 * math.sin(math.radians(a)), 10, 10, RED)
    polygon([(868, 258), (836, 292), (868, 282), (900, 292)], RED)

    # THE CAT behind the counter, centre, caught in the act.
    thick_line([(664, 700), (742, 640), (736, 540)], 40, CAT)
    thick_line([(740, 586), (738, 556)], 42, CAT_DARK)  # tail stripes
    thick_line([(738, 640), (742, 614)], 42, CAT_DARK)
    ellipse(512, 700, 190, 180, CAT)                    # body
    polygon([(420, 640), (604, 640), (640, 820), (384, 820)], WHITE)
    rect(420, 612, 184, 30, WHITE)                      # apron bib
    thick_line([(448, 612), (470, 548)], 14, WHITE)     # apron straps
    thick_line([(576, 612), (554, 548)], 14, WHITE)
    ellipse(496, 714, 17, 17, RED)                      # apron heart
    ellipse(528, 714, 17, 17, RED)
    polygon([(480, 720), (544, 720), (512, 760)], RED)

    # Ears, head, tabby stripes.
    polygon([(386, 356), (356, 216), (472, 292)], CAT)
    polygon([(638, 356), (668, 216), (552, 292)], CAT)
    polygon([(392, 330), (378, 252), (446, 300)], PINK)
    polygon([(632, 330), (646, 252), (578, 300)], PINK)
    ellipse(512, 420, 168, 152, CAT)
    for x in (452, 512, 572):
        thick_line([(x, 282), (x, 322)], 13, CAT_DARK)
    thick_line([(356, 420), (396, 428)], 12, CAT_DARK)
    thick_line([(668, 420), (628, 428)], 12, CAT_DARK)

    # Baker hat, slightly too big.
    ellipse(440, 252, 72, 58, WHITE)
    ellipse(512, 226, 82, 66, WHITE)
    ellipse(584, 252, 72, 58, WHITE)
    rect(404, 272, 216, 46, WHITE)
    rect(404, 306, 216, 12, (226, 220, 208))

    # Caught face: huge eyes on the viewer, flour on the nose.
    ellipse(448, 424, 42, 48, WHITE)
    ellipse(576, 424, 42, 48, WHITE)
    ellipse(448, 430, 17, 24, INK)
    ellipse(576, 430, 17, 24, INK)
    ellipse(454, 420, 6, 8, WHITE)
    ellipse(582, 420, 6, 8, WHITE)
    thick_line([(406, 366), (448, 352), (490, 366)], 10, CAT_DARK)
    thick_line([(534, 366), (576, 352), (618, 366)], 10, CAT_DARK)
    ellipse(512, 508, 86, 58, CREAM)                    # muzzle
    polygon([(492, 486), (532, 486), (512, 508)], (216, 110, 110))
    ellipse(512, 482, 16, 9, WHITE)                     # flour dusting
    thick_line([(512, 508), (512, 524)], 6, INK)
    thick_line([(512, 524), (488, 538), (466, 530)], 6, INK)
    thick_line([(512, 524), (536, 538), (558, 530)], 6, INK)
    for sgn in (-1, 1):                                 # whiskers
        for dy in (-14, 2, 18):
            thick_line([(512 + sgn * 70, 506 + dy),
                        (512 + sgn * 168, 496 + dy * 2)], 4, WHITE)
    ellipse(398, 500, 26, 15, PINK)
    ellipse(626, 500, 26, 15, PINK)

    # Counter across the front.
    rect(0, 800, W, 224, COUNTER)
    rect(0, 800, W, 26, WOOD)
    for x in range(70, W, 170):
        rect(x, 850, 120, 130, WOOD)
        rect(x + 10, 860, 100, 110, COUNTER)

    # Dough and rolling pin under the cat's paws.
    ellipse(512, 812, 210, 34, DOUGH)
    ellipse(512, 806, 186, 27, (252, 238, 204))
    rect(380, 758, 264, 40, (226, 186, 132))
    rect(380, 758, 264, 10, (240, 208, 158))
    rect(326, 770, 58, 18, WOOD_DARK)
    rect(640, 770, 58, 18, WOOD_DARK)
    ellipse(430, 772, 44, 34, CAT)                      # paws on the pin
    ellipse(594, 772, 44, 34, CAT)
    ellipse(430, 760, 30, 18, WHITE)                    # floury paws
    ellipse(594, 760, 30, 18, WHITE)
    for x in (414, 430, 446, 578, 594, 610):
        thick_line([(x, 786), (x, 800)], 5, CAT_DARK)

    # Tray of gingerbread men, left on the counter.
    rect(70, 788, 250, 20, (176, 184, 190))
    gingerbread(122, 742, 1.0)
    gingerbread(196, 736, 1.05)
    gingerbread(270, 742, 1.0)

    # Flour sack and scattered flour, right on the counter.
    polygon([(806, 800), (820, 712), (916, 712), (930, 800)], CREAM)
    rect(818, 700, 100, 22, (226, 210, 182))
    ellipse(868, 756, 34, 24, RED)
    paw_print(868, 760, 0.8, WHITE)
    ellipse(760, 826, 66, 14, WHITE)
    paw_print(742, 824, 0.9, (226, 214, 196))
    paw_print(352, 838, 0.9, WHITE)
    paw_print(664, 846, 0.85, WHITE)
    ellipse(150, 846, 52, 12, WHITE)


def downsample():
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        top = (2 * y) * CW * 3
        bottom = (2 * y + 1) * CW * 3
        for x in range(W):
            i = 2 * x * 3
            for c in range(3):
                row[x * 3 + c] = (canvas[top + i + c] + canvas[top + i + 3 + c]
                                  + canvas[bottom + i + c]
                                  + canvas[bottom + i + 3 + c]) // 4
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    scene()
    data = png_bytes(downsample())
    assert len(data) <= 1024 * 1024, len(data)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)
    print(len(data), "bytes, 1024x1024")
