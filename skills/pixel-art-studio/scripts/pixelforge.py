"""Pixelforge: a drawing toolkit for code-authored pixel art.

Everything draws on an integer pixel grid with no anti-aliasing. Colors are
manipulated in OKLCH so shade ramps hue-shift the way hand-painted pixel art
does (cooler shadows, warmer lights). Isometric helpers project world-space
quads (x right-down, y left-down, z up) onto the canvas.

Exports the grid JSON format read by pixel_art.py render.
"""
import math

# ----------------------------------------------------------------------------
# Color helpers (OKLab / OKLCH)
# ----------------------------------------------------------------------------

def _c8(v):
    return max(0, min(255, int(round(v))))


def hex_rgb(value):
    if isinstance(value, (tuple, list)):
        return tuple(value[:3])
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def rgb_hex(rgb):
    return "#%02x%02x%02x" % tuple(_c8(c) for c in rgb[:3])


def _srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lin_to_srgb(v):
    v = max(0.0, min(1.0, v))
    s = v * 12.92 if v <= 0.0031308 else 1.055 * (v ** (1 / 2.4)) - 0.055
    return _c8(s * 255)


def rgb_to_oklab(rgb):
    r, g, b = (_srgb_to_lin(c) for c in rgb[:3])
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = l ** (1 / 3), m ** (1 / 3), s ** (1 / 3)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def oklab_to_rgb(lab):
    l, a, b = lab
    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (_lin_to_srgb(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s),
            _lin_to_srgb(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s),
            _lin_to_srgb(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s))


def rgb_to_oklch(rgb):
    l, a, b = rgb_to_oklab(rgb)
    return (l, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360.0)


def oklch_to_rgb(lch):
    l, c, h = lch
    h = math.radians(h)
    return oklab_to_rgb((l, c * math.cos(h), c * math.sin(h)))


def lch(rgb, dl=0.0, dh=0.0, dc=1.0):
    """Shift a color in OKLCH: lightness delta, hue delta (deg), chroma scale."""
    l, c, h = rgb_to_oklch(hex_rgb(rgb))
    return oklch_to_rgb((max(0.0, min(1.0, l + dl)), max(0.0, c * dc), (h + dh) % 360.0))


def mix(a, b, t):
    a, b = hex_rgb(a), hex_rgb(b)
    return tuple(_c8(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ramp(base, n, span=0.30, low_hue=-16.0, high_hue=12.0, low_chroma=0.95, high_chroma=1.05):
    """n shades from dark to light. Shadows rotate hue cooler, lights warmer."""
    l0, c0, h0 = rgb_to_oklch(hex_rgb(base))
    out = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0.5
        dl = (t - 0.5) * span
        k = abs(t - 0.5) * 2.0
        hh = h0 + (low_hue if t < 0.5 else high_hue) * k
        cc = c0 * (low_chroma + (high_chroma - low_chroma) * t)
        out.append(oklch_to_rgb((max(0.0, min(1.0, l0 + dl)), max(0.0, cc), hh % 360.0)))
    return out


# ----------------------------------------------------------------------------
# Canvas
# ----------------------------------------------------------------------------

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    def inb(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def set(self, x, y, color):
        if color is not None and self.inb(x, y):
            self.px[y][x] = hex_rgb(color) if isinstance(color, str) else tuple(color)

    def get(self, x, y):
        return self.px[y][x] if self.inb(x, y) else None

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = sorted((int(round(x0)), int(round(x1))))
        y0, y1 = sorted((int(round(y0)), int(round(y1))))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            if width <= 1:
                self.set(x0, y0, color)
            else:
                self.rect(x0 - width // 2, y0 - width // 2, x0 + (width - 1) // 2, y0 + (width - 1) // 2, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def poly(self, pts, color):
        """Even-odd scanline fill; sample points are pixel centers (x+0.5, y+0.5)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 > py) != (y2 > py):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa, xb = xs[i], xs[i + 1]
                lo = int(math.ceil(xa - 0.5))
                hi = int(math.ceil(xb - 0.5)) - 1
                for x in range(lo, hi + 1):
                    self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def outline(self, color, diagonals=False):
        """Add a one-pixel ring of `color` around the silhouette (transparent
        pixels 4-adjacent to visible ones). Existing pixels are untouched."""
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if diagonals:
            dirs += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        ring = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    continue
                for dx, dy in dirs:
                    if self.inb(x + dx, y + dy) and self.px[y + dy][x + dx] is not None:
                        ring.append((x, y))
                        break
        c = hex_rgb(color)
        for x, y in ring:
            self.px[y][x] = c

    def bounds(self):
        xs = [x for y in range(self.h) for x in range(self.w) if self.px[y][x] is not None]
        if not xs:
            return None
        ys = [y for y in range(self.h) for x in range(self.w) if self.px[y][x] is not None]
        return (min(xs), min(ys), max(xs), max(ys))

    def to_grid(self, name, pivot=None):
        """Build a grid JSON document for pixel_art.py render."""
        keys = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-/:;<=>?@[]^_{|}~"
        counts = {}
        for row in self.px:
            for c in row:
                if c is not None:
                    counts[c] = counts.get(c, 0) + 1
        ordered = sorted(counts, key=lambda c: (-counts[c], c))
        if len(ordered) > len(keys):
            raise ValueError(f"Too many colors for grid format: {len(ordered)} > {len(keys)}")
        mapping = {c: keys[i] for i, c in enumerate(ordered)}
        rows = ["".join("." if c is None else mapping[c] for c in row) for row in self.px]
        return {
            "version": 1,
            "name": name,
            "canvas": [self.w, self.h],
            "pivot": pivot or [self.w // 2, self.h],
            "palette": {k: rgb_hex(c) for c, k in mapping.items()},
            "frames": [{"name": "default", "duration_ms": 100, "rows": rows}],
        }

    def save_grid(self, path, name, pivot=None):
        import json
        from pathlib import Path
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_grid(name, pivot), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return path


# ----------------------------------------------------------------------------
# Isometric helpers
# ----------------------------------------------------------------------------

class Iso:
    """2:1 dimetric projection.

    Screen position of world point (x, y, z):
        sx = ox + (x - y) * tw / 2
        sy = oy + (x + y) * th / 2 - z * hz
    x runs down-right, y runs down-left, z runs up. Use tw = 2 * th.

    Visible faces of a box:
      - left face  (y = const): spans x, faces down-left on screen
      - right face (x = const): spans y, faces down-right on screen
      - top face   (z = const)
    """

    def __init__(self, canvas, ox, oy, tw=16.0, th=8.0, hz=10.0):
        self.c, self.ox, self.oy, self.tw, self.th, self.hz = canvas, ox, oy, tw, th, hz

    def pt(self, x, y, z=0.0):
        return (self.ox + (x - y) * self.tw / 2.0,
                self.oy + (x + y) * self.th / 2.0 - z * self.hz)

    def poly(self, pts3, color):
        self.c.poly([self.pt(*p) for p in pts3], color)

    def line3(self, a, b, color, width=1):
        p, q = self.pt(*a), self.pt(*b)
        self.c.line(p[0], p[1], q[0], q[1], color, width)

    # -- quads on faces -------------------------------------------------
    def top(self, x0, y0, x1, y1, z, color):
        self.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], color)

    def lface(self, y, x0, x1, z0, z1, color):
        """Left (down-left facing) face at y = const."""
        self.poly([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], color)

    def rface(self, x, y0, y1, z0, z1, color):
        """Right (down-right facing) face at x = const."""
        self.poly([(x, y0, z1), (x, y1, z1), (x, y1, z0), (x, y0, z0)], color)

    def vline(self, x, y, z0, z1, color, width=1):
        self.line3((x, y, z0), (x, y, z1), color, width)

    # -- solids ---------------------------------------------------------
    def box(self, x0, y0, z0, x1, y1, z1, top, left, right, ink=None, edges=False):
        """Draw a box: left face, right face, top. `edges` adds ink edges."""
        self.lface(y1, x0, x1, z0, z1, left)
        self.rface(x1, y0, y1, z0, z1, right)
        self.top(x0, y0, x1, y1, z1, top)
        if edges and ink is not None:
            self.box_edges(x0, y0, z0, x1, y1, z1, ink)

    def box_edges(self, x0, y0, z0, x1, y1, z1, ink):
        """Ink the six visible silhouette edges of a box (no hidden edges)."""
        for a, b in [
            ((x0, y1, z0), (x1, y1, z0)),      # bottom of left face
            ((x1, y1, z0), (x1, y0, z0)),      # bottom of right face
            ((x0, y1, z0), (x0, y1, z1)),      # far-left vertical
            ((x1, y1, z0), (x1, y1, z1)),      # center-front vertical
            ((x1, y0, z0), (x1, y0, z1)),      # far-right vertical
            ((x0, y1, z1), (x1, y1, z1)),      # top ridge of left face
            ((x1, y1, z1), (x1, y0, z1)),      # top ridge of right face
        ]:
            self.line3(a, b, ink)

    def ledge(self, x0, y0, x1, y1, z, thick=0.1, over=0.07, top=None, left=None, right=None, ink=None):
        """Protruding cornice/floor band around a box: draws only the visible
        overhang ring (never a full slab top that would cover walls above)."""
        self.lface(y1 + over, x0 - over, x1 + over, z - thick, z, left)
        self.rface(x1 + over, y0 - over, y1 + over, z - thick, z, right)
        self.poly([(x0 - over, y1, z), (x1 + over, y1, z), (x1 + over, y1 + over, z), (x0 - over, y1 + over, z)], top)
        self.poly([(x1, y0 - over, z), (x1, y1 + over, z), (x1 + over, y1 + over, z), (x1 + over, y0 - over, z)], top)
        if ink is not None:
            self.line3((x0 - over, y1 + over, z - thick), (x1 + over, y1 + over, z - thick), ink)
            self.line3((x1 + over, y1 + over, z - thick), (x1 + over, y0 - over, z - thick), ink)
