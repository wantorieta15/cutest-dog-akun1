#!/usr/bin/env python3
"""Cutest Dog Picture Showdown -- entry for @walta-exchange (Akun 1).

Revised rendering of "Milo", a golden cartoon puppy with a red polka-dot
bandana, drawn as a 1024x1024 PNG using only the Python standard library.
No Pillow, no network, no external assets: every pixel comes from the
drawing routines in this file.

The picture is written to MAKEFUN_OUTPUT_DIR (or /output) as entry.png.
"""

import hashlib
import math
import os
import struct
import zlib

SIZE = 1024
WIDTH = HEIGHT = SIZE


def _clip(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _mix(a, b, t):
    return a + (b - a) * t


def _ease(x):
    x = _clip(x)
    return x * x * (3.0 - 2.0 * x)


PAL = {
    "cream_in": (255, 243, 226),
    "cream_out": (247, 214, 164),
    "fur": (239, 185, 111),
    "fur_dark": (201, 138, 75),
    "fur_deep": (176, 122, 62),
    "fur_light": (250, 214, 150),
    "muzzle": (255, 246, 232),
    "dark": (43, 26, 18),
    "tongue": (242, 139, 160),
    "tongue_line": (214, 96, 122),
    "blush": (245, 163, 163),
    "red": (217, 79, 61),
    "white": (255, 255, 255),
    "mouth": (122, 59, 46),
    "glow": (255, 224, 178),
    "glow_soft": (250, 205, 160),
    "heart": (244, 178, 178),
    "paw": (233, 190, 140),
    "shadow": (226, 170, 100),
}


class Surface:
    """A plain RGB pixel buffer with soft-edged shape drawing."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def dot(self, x, y, rgb, alpha):
        if alpha <= 0.0 or x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        if alpha >= 1.0:
            self.px[i] = rgb[0]
            self.px[i + 1] = rgb[1]
            self.px[i + 2] = rgb[2]
            return
        inv = 1.0 - alpha
        self.px[i] = int(self.px[i] * inv + rgb[0] * alpha + 0.5)
        self.px[i + 1] = int(self.px[i + 1] * inv + rgb[1] * alpha + 0.5)
        self.px[i + 2] = int(self.px[i + 2] * inv + rgb[2] * alpha + 0.5)

    def oval(self, cx, cy, rx, ry, rgb, alpha=1.0, rot=0.0):
        """Filled ellipse with a soft 1.5 px edge. rot in degrees."""
        ang = math.radians(rot)
        ca, sa = math.cos(ang), math.sin(ang)
        edge = 1.5
        x0 = max(0, int(cx - rx - edge - abs(sa) * ry - 2))
        x1 = min(self.w - 1, int(cx + rx + edge + abs(sa) * ry + 2))
        y0 = max(0, int(cy - ry - edge - abs(ca) * rx - 2))
        y1 = min(self.h - 1, int(cy + ry + edge + abs(ca) * rx + 2))
        soft = min(rx, ry) / edge
        for y in range(y0, y1 + 1):
            dy = y - cy
            for x in range(x0, x1 + 1):
                dx = x - cx
                qx = dx * ca + dy * sa
                qy = -dx * sa + dy * ca
                d = math.sqrt((qx / rx) ** 2 + (qy / ry) ** 2)
                cov = _clip(0.5 + (1.0 - d) * soft)
                if cov > 0.0:
                    self.dot(x, y, rgb, alpha * cov)

    def disc(self, cx, cy, r, rgb, alpha=1.0):
        self.oval(cx, cy, r, r, rgb, alpha)

    def _inside(self, x, y, pts):
        inside = False
        n = len(pts)
        j = n - 1
        for i in range(n):
            xi, yi = pts[i]
            xj, yj = pts[j]
            if (yi > y) != (yj > y):
                xin = (xj - xi) * (y - yi) / (yj - yi) + xi
                if x < xin:
                    inside = not inside
            j = i
        return inside

    def ngon(self, pts, rgb, alpha=1.0):
        """Filled polygon, 3x3 supersampled for smooth edges."""
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0 = max(0, int(min(xs)) - 1)
        x1 = min(self.w - 1, int(max(xs)) + 1)
        y0 = max(0, int(min(ys)) - 1)
        y1 = min(self.h - 1, int(max(ys)) + 1)
        offs = (-1.0 / 3.0, 0.0, 1.0 / 3.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                hits = 0
                for oy in offs:
                    for ox in offs:
                        if self._inside(x + ox, y + oy, pts):
                            hits += 1
                if hits:
                    self.dot(x, y, rgb, alpha * hits / 9.0)

    def heart_shape(self, cx, cy, s, rgb, alpha=1.0):
        self.disc(cx - s * 0.32, cy - s * 0.18, s * 0.36, rgb, alpha)
        self.disc(cx + s * 0.32, cy - s * 0.18, s * 0.36, rgb, alpha)
        self.ngon(
            [(cx - s * 0.62, cy - s * 0.05), (cx + s * 0.62, cy - s * 0.05),
             (cx, cy + s * 0.72)],
            rgb, alpha,
        )

    def paw_shape(self, cx, cy, s, rgb, alpha=1.0):
        self.oval(cx, cy + s * 0.28, s * 0.42, s * 0.34, rgb, alpha)
        self.disc(cx - s * 0.42, cy - s * 0.28, s * 0.20, rgb, alpha)
        self.disc(cx, cy - s * 0.42, s * 0.20, rgb, alpha)
        self.disc(cx + s * 0.42, cy - s * 0.28, s * 0.20, rgb, alpha)

    def sparkle(self, cx, cy, s, rgb, alpha=1.0):
        self.ngon(
            [(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
             (cx + s * 0.22, cy + s * 0.22), (cx, cy + s),
             (cx - s * 0.22, cy + s * 0.22), (cx - s, cy),
             (cx - s * 0.22, cy - s * 0.22)],
            rgb, alpha,
        )


def paint_backdrop(s):
    """Warm radial gradient, sunny corner blobs, edge decorations."""
    top = PAL["cream_in"]
    bottom = PAL["cream_out"]
    for y in range(HEIGHT):
        dy = (y - 470) / 760.0
        row = y * WIDTH * 3
        for x in range(WIDTH):
            dx = (x - 512) / 760.0
            t = _clip(math.sqrt(dx * dx + dy * dy))
            t = _ease(t)
            r = int(_mix(top[0], bottom[0], t))
            g = int(_mix(top[1], bottom[1], t))
            b = int(_mix(top[2], bottom[2], t))
            s.px[row + x * 3] = r
            s.px[row + x * 3 + 1] = g
            s.px[row + x * 3 + 2] = b

    # Soft sunny blobs in the corners, kept faint so nothing distracts.
    s.disc(120, 130, 90, PAL["glow"], 0.55)
    s.disc(905, 120, 80, PAL["glow"], 0.55)
    s.disc(80, 900, 95, PAL["glow_soft"], 0.45)
    s.disc(950, 890, 90, PAL["glow_soft"], 0.45)

    # Little hearts, paws and sparkles near the edges.
    s.heart_shape(150, 330, 34, PAL["heart"], 0.75)
    s.heart_shape(880, 300, 28, PAL["heart"], 0.75)
    s.heart_shape(905, 640, 24, PAL["heart"], 0.6)
    s.heart_shape(120, 660, 24, PAL["heart"], 0.6)
    s.paw_shape(215, 880, 34, PAL["paw"], 0.7)
    s.paw_shape(820, 885, 34, PAL["paw"], 0.7)
    s.sparkle(300, 180, 20, PAL["white"], 0.85)
    s.sparkle(740, 165, 16, PAL["white"], 0.85)
    s.sparkle(880, 470, 14, PAL["white"], 0.7)


def paint_head(s):
    """Shadow, floppy ears, head, forehead tuft, muzzle and cheeks."""
    # Soft shadow behind the head.
    s.oval(512, 580, 335, 305, PAL["shadow"], 0.35)

    # Floppy ears (behind the head), darker outside, lighter inside.
    s.oval(248, 560, 100, 215, PAL["fur_deep"], 1.0, 16)
    s.oval(776, 560, 100, 215, PAL["fur_deep"], 1.0, -16)
    s.oval(258, 565, 62, 160, PAL["fur_dark"], 1.0, 16)
    s.oval(766, 565, 62, 160, PAL["fur_dark"], 1.0, -16)

    # Head: warm outline, then golden fur, then a sunlit patch on top.
    s.oval(512, 520, 305, 275, PAL["fur_dark"], 1.0)
    s.oval(512, 520, 295, 265, PAL["fur"], 1.0)
    s.oval(512, 440, 250, 175, PAL["fur_light"], 0.35)

    # Forehead tuft: three little bumps on top of the head.
    s.disc(468, 268, 34, PAL["fur"], 1.0)
    s.disc(512, 252, 38, PAL["fur"], 1.0)
    s.disc(556, 268, 34, PAL["fur"], 1.0)

    # Cream muzzle: two cheek puffs and a chin.
    s.oval(438, 645, 98, 82, PAL["muzzle"], 1.0)
    s.oval(586, 645, 98, 82, PAL["muzzle"], 1.0)
    s.oval(512, 705, 112, 68, PAL["muzzle"], 1.0)

    # Rosy cheeks.
    s.disc(322, 600, 44, PAL["blush"], 0.55)
    s.disc(702, 600, 44, PAL["blush"], 0.55)


def _one_eye(s, ex):
    s.disc(ex, 470, 54, PAL["dark"], 1.0)
    s.disc(ex - 17, 450, 17, PAL["white"], 1.0)
    s.disc(ex + 16, 490, 7, PAL["white"], 0.9)


def paint_face(s):
    """Eyes, brows, nose, mouth with tongue out, whisker dots."""
    # Big sparkling eyes.
    for ex in (400, 624):
        _one_eye(s, ex)
    # Happy raised eyebrows.
    s.oval(400, 388, 48, 15, PAL["fur_dark"], 1.0, -12)
    s.oval(624, 388, 48, 15, PAL["fur_dark"], 1.0, 12)

    # Nose with a shiny highlight.
    s.oval(512, 622, 64, 44, PAL["dark"], 1.0)
    s.oval(488, 606, 15, 10, PAL["white"], 0.9, -20)
    # Philtrum: thin line from nose down to the mouth.
    s.ngon([(508, 660), (516, 660), (514, 700), (510, 700)], PAL["dark"], 1.0)

    # Open smiling mouth with the tongue out.
    s.oval(512, 722, 102, 58, PAL["mouth"], 1.0)
    s.oval(512, 748, 62, 44, PAL["tongue"], 1.0)
    s.ngon([(510, 724), (514, 724), (514, 782), (510, 782)], PAL["tongue_line"], 1.0)

    # Whisker dots on the muzzle.
    for wx, wy in ((372, 640), (386, 668), (372, 694),
                   (652, 640), (638, 668), (652, 694)):
        s.disc(wx, wy, 5, PAL["fur_dark"], 0.8)


def paint_bandana(s):
    """Red bandana with white polka dots and a knot."""
    s.ngon([(330, 802), (694, 802), (512, 962)], PAL["red"], 1.0)
    s.disc(512, 800, 42, PAL["red"], 1.0)
    for dx, dy, r in ((430, 850, 13), (594, 850, 13), (512, 880, 13),
                      (470, 905, 11), (554, 905, 11), (512, 800, 12),
                      (400, 812, 10), (624, 812, 10)):
        s.disc(dx, dy, r, PAL["white"], 0.9)


def render():
    s = Surface(WIDTH, HEIGHT)
    paint_backdrop(s)
    paint_head(s)
    paint_face(s)
    paint_bandana(s)
    return s


def encode_png(surface, path):
    raw = bytearray()
    stride = surface.w * 3
    for y in range(surface.h):
        raw.append(0)  # filter: none
        raw += surface.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def _block(kind, payload):
        out = struct.pack(">I", len(payload)) + kind + payload
        out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", surface.w, surface.h, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _block(b"IHDR", ihdr)
        + _block(b"IDAT", comp)
        + _block(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    png = encode_png(render(), path)
    digest = hashlib.sha256(png).hexdigest()
    print(f"wrote {path} ({WIDTH}x{HEIGHT}, {len(png)} bytes, sha256={digest})")


if __name__ == "__main__":
    main()
