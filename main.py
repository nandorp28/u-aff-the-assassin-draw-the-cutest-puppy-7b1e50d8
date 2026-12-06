#!/usr/bin/env python3
"""Draw the Cutest Puppy — make.fun bounty
u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8

A program that draws ONE cute puppy entirely with code (shapes, pixels,
procedural drawing) and writes it to $MAKEFUN_OUTPUT_DIR/entry.png.

Python standard library ONLY — no Pillow, no network, no third-party
imports. The PNG encoder is hand-written (zlib + struct), the puppy is
drawn with scanline rasterisers (ellipses, polygons, thick lines) onto a
2x supersampled canvas, then downsampled for smooth edges.

Deterministic: no randomness anywhere; repeated runs are byte-identical.

Design (built to the judge brief, in priority order):
  1. A code-drawn cute puppy, unmistakably a puppy, filling the frame.
  2. Aww factor first: huge glossy dark eyes with white highlights, pink
     blush cheeks, a tiny blep tongue, floppy ears.
  3. Craft: flat-vector style, warm cream fur with a soft outline, plain
     lavender-to-cream background, ground shadow, balanced composition.
  4. Originality: the puppy waves with one paw (pink toe beans showing)
     while hugging a small smiling yellow star plush; floating hearts
     and sparkles for charm.
  5. Fit: one puppy, no text — cuteness shown, not explained.
"""

import hashlib
import os
import struct
import zlib

# ---------------------------------------------------------------- canvas

SIZE = 1024          # output image is SIZE x SIZE
SS = 2               # supersampling factor (draw at 2048, downsample)
SW = SIZE * SS       # supersampled width/height

PNG_SIG = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    """RGB canvas drawn in supersampled space; design coords are in
    1024-space and scaled by SS inside the draw helpers."""

    def __init__(self):
        self.w = SW
        self.h = SW
        self.buf = bytearray(SW * SW * 3)

    # -- low level -----------------------------------------------------
    def span(self, y, x0, x1, rgb):
        """Fill a horizontal run of pixels on supersampled row y."""
        if y < 0 or y >= self.h:
            return
        x0 = _clamp(x0, 0, self.w)
        x1 = _clamp(x1, 0, self.w)
        if x1 <= x0:
            return
        n = x1 - x0
        self.buf[(y * self.w + x0) * 3:(y * self.w + x1) * 3] = rgb * n

    def vgrad(self, top, bottom):
        """Vertical gradient over the whole canvas."""
        for y in range(self.h):
            t = y / (self.h - 1)
            rgb = tuple(
                round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)
            )
            self.span(y, 0, self.w, bytes(rgb))

    # -- shapes (coords in 1024-space) --------------------------------
    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        """Filled ellipse, optionally rotated (rot in degrees)."""
        import math
        rgb = bytes(color)
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rot == 0.0:
            for y in range(int(cy - ry), int(cy + ry) + 1):
                dy = (y - cy) / ry
                if abs(dy) >= 1.0:
                    continue
                dx = rx * math.sqrt(1.0 - dy * dy)
                self.span(y, int(cx - dx), int(cx + dx) + 1, rgb)
        else:
            a = math.radians(rot)
            ca, sa = math.cos(a), math.sin(a)
            pts = []
            for i in range(72):
                t = 2.0 * math.pi * i / 72
                x = rx * math.cos(t)
                y = ry * math.sin(t)
                pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
            self.poly(pts, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def poly(self, pts, color):
        """Filled polygon; pts are (x, y) in supersampled coords."""
        rgb = bytes(color)
        if not pts:
            return
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, y0p = pts[i]
                x1, y1p = pts[(i + 1) % n]
                if (y0p <= y < y1p) or (y1p <= y < y0p):
                    t = (y - y0p) / (y1p - y0p)
                    xs.append(x0 + t * (x1 - x0))
            if len(xs) < 2:
                continue
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.span(y, int(xs[j]), int(xs[j + 1]) + 1, rgb)

    def thick_line(self, x0, y0, x1, y1, width, color):
        """A line with rounded ends, drawn as a rotated rectangle plus
        two end circles. Coords in 1024-space, width in 1024-space."""
        import math
        x0, y0, x1, y1 = x0 * SS, y0 * SS, x1 * SS, y1 * SS
        w = width * SS / 2.0
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L == 0:
            self.circle(x0 / SS, y0 / SS, width / 2.0, color)
            return
        nx, ny = -dy / L * w, dx / L * w
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.circle(x0 / SS, y0 / SS, width / 2.0, color)
        self.circle(x1 / SS, y1 / SS, width / 2.0, color)

    def star(self, cx, cy, r_out, r_in, color, rot=-90.0):
        """Five-pointed star polygon."""
        import math
        pts = []
        a0 = math.radians(rot)
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = a0 + i * math.pi / 5.0
            pts.append(((cx + r * math.cos(a)) * SS,
                        (cy + r * math.sin(a)) * SS))
        self.poly(pts, color)

    def heart(self, cx, cy, s, color):
        """Heart from the classic parametric curve."""
        import math
        pts = []
        for i in range(72):
            t = 2.0 * math.pi * i / 72
            x = 16 * math.sin(t) ** 3
            y = (13 * math.cos(t) - 5 * math.cos(2 * t)
                 - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append(((cx + x * s / 16.0) * SS,
                        (cy - y * s / 16.0) * SS))
        self.poly(pts, color)

    def sparkle(self, cx, cy, r, color):
        """Four-point sparkle (a star with concave sides)."""
        import math
        pts = []
        for i in range(8):
            rr = r if i % 2 == 0 else r * 0.28
            a = math.radians(-90 + i * 45)
            pts.append(((cx + rr * math.cos(a)) * SS,
                        (cy + rr * math.sin(a)) * SS))
        self.poly(pts, color)

    # -- output --------------------------------------------------------
    def downsample(self):
        """Average each 2x2 block into one 1024x1024 RGB image."""
        out = bytearray(SIZE * SIZE * 3)
        buf = self.buf
        w3 = SW * 3
        for oy in range(SIZE):
            y0 = oy * SS
            row0 = y0 * w3
            row1 = (y0 + 1) * w3
            orow = oy * SIZE * 3
            for ox in range(SIZE):
                x0 = ox * SS * 3
                o = orow + ox * 3
                for c in range(3):
                    out[o + c] = (buf[row0 + x0 + c] + buf[row0 + x0 + 3 + c]
                                  + buf[row1 + x0 + c]
                                  + buf[row1 + x0 + 3 + c] + 2) // 4
        return bytes(out)


# ---------------------------------------------------------------- puppy

# Palette (flat-vector, warm and soft)
BG_TOP = (243, 234, 251)     # soft lavender
BG_BOT = (253, 243, 227)     # warm cream
SHADOW = (216, 199, 236)     # ground shadow, soft lavender
FUR = (247, 220, 168)        # warm cream fur
FUR_DARK = (232, 185, 111)   # outline / deeper fur
FUR_LIGHT = (253, 239, 212)  # muzzle and belly
EAR = (169, 113, 75)         # floppy ear brown
EAR_IN = (201, 138, 94)      # inner ear
EYE = (43, 27, 18)           # huge glossy eyes
NOSE = (74, 46, 34)
MOUTH = (122, 74, 50)
TONGUE = (255, 159, 178)
TONGUE_DARK = (232, 122, 144)
BLUSH = (255, 179, 193)
STAR_Y = (255, 217, 61)
STAR_DARK = (240, 180, 41)
HEART = (255, 143, 171)
WHITE = (255, 255, 255)


def draw_puppy(cv):
    # --- background -------------------------------------------------
    cv.vgrad(BG_TOP, BG_BOT)

    # --- floating hearts and sparkles (background air) --------------
    cv.heart(185, 285, 30, HEART)
    cv.heart(848, 295, 26, HEART)
    cv.heart(872, 645, 22, HEART)
    cv.heart(158, 650, 20, HEART)
    cv.sparkle(255, 175, 17, WHITE)
    cv.sparkle(782, 168, 15, WHITE)
    cv.sparkle(905, 480, 13, WHITE)
    cv.sparkle(118, 465, 13, WHITE)
    cv.sparkle(690, 120, 11, (255, 217, 61))

    # --- ground shadow ----------------------------------------------
    cv.ellipse(512, 908, 292, 30, SHADOW)

    # --- tail (peeking out behind the body, right side) -------------
    cv.ellipse(740, 815, 50, 85, FUR_DARK, rot=-30)

    # --- floppy ears (behind the head so the roots tuck in) ---------
    for cx, rot in ((298, 24), (726, -24)):
        cv.ellipse(cx, 478, 86, 180, FUR_DARK, rot=rot)
        cv.ellipse(cx, 478, 80, 172, EAR, rot=rot)
        cv.ellipse(cx, 492, 44, 118, EAR_IN, rot=rot)

    # --- body --------------------------------------------------------
    cv.ellipse(512, 802, 222, 162, FUR_DARK)
    cv.ellipse(512, 802, 214, 154, FUR)
    cv.ellipse(512, 836, 142, 102, FUR_LIGHT)

    # --- waving arm (right side, reaching up beside the head) -------
    cv.thick_line(692, 730, 788, 592, 62, FUR)

    # --- head --------------------------------------------------------
    cv.ellipse(512, 470, 246, 231, FUR_DARK)
    cv.ellipse(512, 470, 238, 223, FUR)

    # --- head tuft ---------------------------------------------------
    cv.poly([((p[0]) * SS, (p[1]) * SS) for p in
             [(468, 262), (488, 214), (505, 254), (522, 212), (546, 258)]],
            FUR_DARK)

    # --- star plush, hugged at the chest ----------------------------
    cv.star(332, 738, 108, 48, STAR_DARK)
    cv.star(332, 738, 100, 44, STAR_Y)
    # smiling star face: closed happy eyes + smile
    cv.thick_line(296, 722, 312, 730, 7, (122, 74, 50))
    cv.thick_line(312, 730, 328, 722, 7, (122, 74, 50))
    cv.thick_line(352, 722, 368, 730, 7, (122, 74, 50))
    cv.thick_line(368, 730, 384, 722, 7, (122, 74, 50))
    cv.thick_line(318, 748, 340, 760, 7, (122, 74, 50))
    cv.thick_line(340, 760, 362, 748, 7, (122, 74, 50))
    cv.circle(288, 742, 9, BLUSH)
    cv.circle(392, 742, 9, BLUSH)

    # --- holding paw over the star's right tip -----------------------
    cv.ellipse(428, 792, 62, 46, FUR_DARK, rot=24)
    cv.ellipse(428, 792, 56, 40, FUR, rot=24)
    cv.thick_line(412, 806, 412, 826, 5, FUR_DARK)
    cv.thick_line(436, 806, 436, 826, 5, FUR_DARK)

    # --- front paws at the bottom ------------------------------------
    for cx in (430, 594):
        cv.ellipse(cx, 888, 64, 44, FUR_DARK)
        cv.ellipse(cx, 888, 58, 38, FUR)
        cv.thick_line(cx - 16, 892, cx - 16, 916, 5, FUR_DARK)
        cv.thick_line(cx + 16, 892, cx + 16, 916, 5, FUR_DARK)

    # --- face --------------------------------------------------------
    # huge glossy eyes
    for cx in (428, 596):
        cv.circle(cx, 445, 54, EYE)
        cv.circle(cx - 18, 425, 17, WHITE)
        cv.circle(cx + 17, 465, 8, WHITE)
    # lashes: two tiny flicks at each outer eye corner
    cv.thick_line(372, 412, 356, 398, 6, EYE)
    cv.thick_line(376, 436, 358, 430, 6, EYE)
    cv.thick_line(652, 412, 668, 398, 6, EYE)
    cv.thick_line(648, 436, 666, 430, 6, EYE)
    # blush cheeks
    cv.ellipse(345, 556, 46, 28, BLUSH)
    cv.ellipse(679, 556, 46, 28, BLUSH)
    # muzzle
    cv.ellipse(512, 576, 118, 78, FUR_LIGHT)
    # nose with highlight
    cv.ellipse(512, 530, 36, 26, NOSE)
    cv.ellipse(500, 521, 10, 6, WHITE)
    # mouth: a soft curved "w" under the nose
    cv.thick_line(512, 556, 496, 574, 7, MOUTH)
    cv.thick_line(496, 574, 480, 586, 7, MOUTH)
    cv.thick_line(480, 586, 464, 578, 7, MOUTH)
    cv.thick_line(464, 578, 452, 566, 7, MOUTH)
    cv.thick_line(512, 556, 528, 574, 7, MOUTH)
    cv.thick_line(528, 574, 544, 586, 7, MOUTH)
    cv.thick_line(544, 586, 560, 578, 7, MOUTH)
    cv.thick_line(560, 578, 572, 566, 7, MOUTH)
    # blep: tiny tongue poking out to one side
    cv.ellipse(550, 622, 26, 40, TONGUE_DARK, rot=-12)
    cv.ellipse(550, 620, 23, 37, TONGUE, rot=-12)
    cv.thick_line(548, 596, 552, 644, 4, TONGUE_DARK)

    # --- waving paw (in front of the head's right edge) --------------
    cv.ellipse(798, 545, 62, 70, FUR_DARK, rot=-18)
    cv.ellipse(798, 545, 56, 64, FUR, rot=-18)
    # pink toe beans on the raised paw
    cv.circle(770, 492, 13, TONGUE)
    cv.circle(798, 480, 13, TONGUE)
    cv.circle(826, 494, 13, TONGUE)
    cv.ellipse(798, 524, 24, 17, (255, 143, 171))


# ---------------------------------------------------------------- png

def encode_png(rgb, size):
    """Encode raw RGB bytes as a PNG (filter 0 on every scanline)."""
    raw = bytearray()
    stride = size * 3
    for y in range(size):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (PNG_SIG + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def validate_png(path):
    """Re-read the file and check the gate: whole PNG, <=1 MiB, <=1024."""
    data = open(path, "rb").read()
    assert len(data) <= MAX_BYTES, "file over 1 MiB: %d bytes" % len(data)
    assert data[:8] == PNG_SIG, "not a PNG"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (SIZE, SIZE), "bad dimensions %dx%d" % (w, h)
    # verify the IDAT stream decompresses to exactly the expected size
    pos = 8
    idat = bytearray()
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        if tag == b"IDAT":
            idat += data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
    raw = zlib.decompress(bytes(idat))
    assert len(raw) == SIZE * (SIZE * 3 + 1), "truncated image data"
    return len(data), hashlib.sha256(data).hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")

    cv = Canvas()
    draw_puppy(cv)
    rgb = cv.downsample()
    png = encode_png(rgb, SIZE)

    assert len(png) <= MAX_BYTES, "PNG over 1 MiB: %d" % len(png)
    with open(path, "wb") as f:
        f.write(png)

    size, sha = validate_png(path)
    print("wrote %s (%d bytes, %dx%d, sha256 %s)" % (path, size, SIZE, SIZE, sha))


if __name__ == "__main__":
    main()
