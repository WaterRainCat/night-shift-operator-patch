#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.

Renders one original 1024x1024 PNG using only the Python standard library.
The image is drawn into an RGB pixel buffer with bold geometric shapes
(mid-century screen-print style) and encoded as PNG by hand with
zlib/struct. Lettering uses a small hand-made 5x7 bitmap font.

Output path: $OUTPUT_PATH, or /output/entry.png when unset.
"""

import math
import os
import struct
import zlib

W = H = 1024
CX = CY = 512

# --- palette: deep space navy, screen-print gold/orange, glowing cyan ---
BG        = (7, 10, 24)       # outside the patch
NAVY_TOP  = (24, 38, 92)      # patch field, top
NAVY_BOT  = (36, 22, 68)      # patch field, bottom
NAVY_DARK = (13, 21, 48)      # visor / lettering ink
CREAM     = (247, 232, 195)
GOLD      = (242, 177, 52)
ORANGE    = (232, 93, 63)
ORANGE_DK = (178, 62, 40)
TEAL      = (23, 140, 140)
TEAL_DK   = (16, 92, 102)
CYAN      = (55, 224, 200)
WHITE     = (255, 252, 240)

buf = bytearray(W * H * 3)


def span(y, x0, x1, c):
    """Fill one horizontal run of pixels."""
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    s = (y * W + x0) * 3
    buf[s:s + 3 * (x1 - x0 + 1)] = bytes(c) * (x1 - x0 + 1)


def fill_rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def fill_circle(cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        span(y, cx - dx, cx + dx, c)


def ring_circle(cx, cy, r, width, c):
    """Annulus (hollow circle) so the background shows through."""
    ri = r - width
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dxo = math.sqrt(r * r - dy * dy)
        if abs(dy) < ri:
            dxi = math.sqrt(ri * ri - dy * dy)
            span(y, cx - dxo, cx - dxi, c)
            span(y, cx + dxi, cx + dxo, c)
        else:
            span(y, cx - dxo, cx + dxo, c)


def fill_ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        span(y, cx - dx, cx + dx, c)


def rounded_rect(x0, y0, x1, y1, r, c):
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_circle(cx, cy, r, c)


def fill_polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def thick_line(x0, y0, x1, y1, width, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, c)


def crescent(cx, cy, r, cut_cx, cut_cy, cut_r, c):
    """Filled circle minus an offset circle, preserving the background."""
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        lo, hi = cx - dx, cx + dx
        dyc = y - cut_cy
        if abs(dyc) < cut_r:
            dxc = math.sqrt(cut_r * cut_r - dyc * dyc)
            clo, chi = cut_cx - dxc, cut_cx + dxc
            if clo > lo:
                span(y, lo, min(hi, clo), c)
            if chi < hi:
                span(y, max(lo, chi), hi, c)
        else:
            span(y, lo, hi, c)


def sparkle(cx, cy, r, c):
    """Four-point star."""
    w = r * 0.22
    fill_polygon([(cx, cy - r), (cx + w, cy - w), (cx + r, cy),
                  (cx + w, cy + w), (cx, cy + r), (cx - w, cy + w),
                  (cx - r, cy), (cx - w, cy - w)], c)


# --- hand-made 5x7 bitmap font (only the glyphs the patch needs) ---
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    " ": ["....."] * 7,
}


def draw_text(text, cx, y, scale, c, bold=False):
    """Draw text centred on cx, top edge at y. Returns text width."""
    advance = 5 * scale + scale
    width = advance * len(text) - scale
    x = cx - width // 2
    offsets = [(0, 0), (max(1, scale // 2), 0)] if bold else [(0, 0)]
    for ch in text:
        glyph = FONT[ch]
        for row, line in enumerate(glyph):
            for col, bit in enumerate(line):
                if bit == "#":
                    for ox, oy in offsets:
                        fill_rect(x + col * scale + ox, y + row * scale + oy,
                                  x + (col + 1) * scale - 1 + ox,
                                  y + (row + 1) * scale - 1 + oy, c)
        x += advance
    return width



def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def orbit_point(t):
    """Point on the tilted orbit ellipse around the operator."""
    a, b, rot = 392, 152, math.radians(-18)
    ex, ey = a * math.cos(t), b * math.sin(t)
    return (CX + ex * math.cos(rot) - ey * math.sin(rot),
            492 + ex * math.sin(rot) + ey * math.cos(rot))


def draw_orbit(t0, t1, c, width=13):
    steps = 220
    prev = orbit_point(t0)
    for i in range(1, steps + 1):
        p = orbit_point(t0 + (t1 - t0) * i / steps)
        thick_line(prev[0], prev[1], p[0], p[1], width, c)
        prev = p


def draw_scene():
    # dark backdrop with a few distant stars outside the patch
    fill_rect(0, 0, W - 1, H - 1, BG)
    seed = 20260300
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % H
        if math.hypot(x - CX, y - CY) > 492:
            fill_circle(x, y, 2, (90, 105, 150))

    # patch body: drop shadow, gold rim, orange pinstripe, gradient field
    fill_circle(CX + 10, CY + 14, 472, (3, 4, 12))
    fill_circle(CX, CY, 472, GOLD)
    fill_circle(CX, CY, 448, ORANGE)
    fill_circle(CX, CY, 436, NAVY_DARK)
    r_field = 428
    for y in range(CY - r_field, CY + r_field + 1):
        dy = y - CY
        dx = math.sqrt(r_field * r_field - dy * dy)
        t = (y - (CY - r_field)) / (2 * r_field)
        span(y, CX - dx, CX + dx, lerp(NAVY_TOP, NAVY_BOT, t))

    # stitched dashed ring, like embroidery on a sleeve patch
    for deg in range(0, 360, 3):
        if (deg // 9) % 2 == 0:
            a = math.radians(deg)
            fill_circle(CX + 404 * math.cos(a), CY + 404 * math.sin(a),
                        4.5, CREAM)

    # stars inside the field (kept clear of the head and lettering)
    for x, y, r, c in [(205, 250, 17, CREAM), (820, 215, 20, GOLD),
                       (770, 470, 14, CREAM), (185, 545, 15, GOLD),
                       (255, 660, 12, CREAM), (800, 645, 13, CREAM),
                       (655, 185, 12, CREAM), (370, 205, 11, GOLD)]:
        sparkle(x, y, r, c)
    for x, y in [(300, 470), (725, 330), (225, 395), (845, 555),
                 (690, 700), (320, 725), (585, 160), (450, 150)]:
        fill_circle(x, y, 4, CREAM)

    # big crescent moon, upper left, behind the operator
    crescent(292, 342, 138, 366, 300, 120, ORANGE)  # warm inner shade sliver
    crescent(292, 342, 138, 352, 306, 120, GOLD)

    # back half of the orbit ring (passes behind the head)
    draw_orbit(math.pi, 2 * math.pi, GOLD)

    # little ringed planet riding the orbit, upper right
    px, py = orbit_point(-0.55)
    for i in range(80):  # planet ring, back arc first
        a = math.pi + math.pi * i / 80
        fill_circle(px + 62 * math.cos(a), py + 18 * math.sin(a), 5, CREAM)
    fill_circle(px, py, 40, ORANGE)
    fill_circle(px - 13, py - 10, 9, ORANGE_DK)
    fill_circle(px + 14, py + 12, 7, ORANGE_DK)
    fill_circle(px + 6, py - 20, 5, ORANGE_DK)
    for i in range(80):  # planet ring, front arc
        a = math.pi * i / 80
        fill_circle(px + 62 * math.cos(a), py + 18 * math.sin(a), 5, CREAM)

    # --- the autonomous operator ---
    # shoulders / flight suit collar
    fill_polygon([(398, 648), (626, 648), (692, 792), (332, 792)], TEAL_DK)
    fill_polygon([(398, 648), (626, 648), (648, 706), (376, 706)], TEAL)
    fill_polygon([(472, 706), (552, 706), (566, 792), (458, 792)], ORANGE)
    fill_circle(512, 738, 17, GOLD)
    sparkle(512, 738, 11, NAVY_DARK)

    # antenna with signal ball
    thick_line(512, 345, 512, 262, 15, CREAM)
    fill_circle(512, 246, 29, ORANGE)
    fill_circle(501, 235, 9, CREAM)
    ring_circle(512, 246, 44, 6, CYAN)  # signal halo

    # ear caps
    for ex in (330, 694):
        rounded_rect(ex - 24, 452, ex + 24, 566, 22, TEAL)
        fill_circle(ex, 509, 15, ORANGE)
        fill_circle(ex, 509, 6, NAVY_DARK)

    # head: screen-print offset shadow, then cream shell
    rounded_rect(356, 346, 696, 672, 72, TEAL_DK)
    rounded_rect(342, 332, 682, 658, 72, CREAM)
    # forehead stripe + star emblem
    fill_rect(428, 356, 596, 378, ORANGE)
    sparkle(512, 367, 10, CREAM)
    # cheek bolts
    for bx in (388, 636):
        fill_circle(bx, 600, 11, GOLD)
        fill_circle(bx, 600, 4.5, NAVY_DARK)

    # visor with one big glowing eye
    rounded_rect(382, 402, 642, 548, 62, NAVY_DARK)
    rounded_rect(396, 416, 628, 534, 50, (18, 32, 72))
    fill_circle(512, 475, 74, (18, 62, 74))    # glow falloff
    fill_circle(512, 475, 56, (23, 107, 107))
    fill_circle(512, 475, 40, CYAN)            # the eye
    fill_circle(512, 475, 19, NAVY_DARK)       # pupil
    fill_circle(498, 459, 10, WHITE)           # highlight
    # small status lights in the visor corners
    fill_circle(428, 448, 8, ORANGE)
    fill_circle(596, 448, 8, GOLD)
    fill_circle(428, 508, 6, TEAL)
    fill_circle(596, 508, 6, TEAL)

    # mouth grille
    for i in range(5):
        gx = 452 + i * 30
        rounded_rect(gx, 578, gx + 15, 624, 7, NAVY_DARK)

    # front half of the orbit ring, sweeping across the collar,
    # with a small satellite bead on it
    draw_orbit(0, math.pi, GOLD)
    sx, sy = orbit_point(2.45)
    fill_circle(sx, sy, 17, CYAN)
    fill_circle(sx - 5, sy - 5, 5, WHITE)

    # --- lettering ---
    draw_text("AUTONOMOUS UNIT", CX, 138, 3, CREAM, bold=True)
    sparkle(300, 148, 10, GOLD)
    sparkle(724, 148, 10, GOLD)

    # banner ribbon across the bottom of the patch
    fill_polygon([(150, 772), (236, 772), (236, 862), (150, 884),
                  (184, 828)], ORANGE_DK)                    # left fold
    fill_polygon([(874, 772), (788, 772), (788, 862), (874, 884),
                  (840, 828)], ORANGE_DK)                    # right fold
    rounded_rect(196, 750, 828, 858, 26, NAVY_DARK)          # ink outline
    rounded_rect(208, 762, 816, 846, 20, GOLD)
    draw_text("NIGHT SHIFT OPERATOR", CX, 787, 5, NAVY_DARK, bold=True)

    draw_text("EST. 03:00", CX, 878, 3, CREAM, bold=True)
    fill_circle(388, 888, 5, GOLD)
    fill_circle(636, 888, 5, GOLD)



def encode_png():
    """Encode the RGB buffer as PNG bytes (filter 0 rows, zlib IDAT)."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def validate(path):
    """Read the file back and check the competition gate."""
    with open(path, "rb") as fh:
        data = fh.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "missing IHDR"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), f"bad size {width}x{height}"
    assert len(data) <= 1024 * 1024, f"too large: {len(data)} bytes"
    return width, height, len(data)


def main():
    out = os.environ.get("OUTPUT_PATH") or "/output/entry.png"
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    draw_scene()
    with open(out, "wb") as fh:
        fh.write(encode_png())
    width, height, size = validate(out)
    print(f"wrote {out}: {width}x{height} PNG, {size} bytes")


if __name__ == "__main__":
    main()
