"""Code-authored source for a 64x64 front-facing knight character.

Model-writes-source example: draw filled shapes back-to-front, then add a
one-pixel near-black outline around the silhouette boundary only. Mirrors the
warm palette and near-black outline logic of the reference set.
"""
import json
from pathlib import Path

W = H = 64
PALETTE = {
    ".": "#000000",   # transparent (sentinel, unused in rows)
    "O": "#15120f",   # outline / near-black
    "S": "#2a231c",   # dark shadow
    "M": "#40362b",   # mid brown (boots, belt)
    "B": "#6b5a45",   # brown (belt, gloves)
    "L": "#a88a66",   # light brown (tunic, cape trim)
    "G": "#8a9099",   # steel gray (helmet, sword)
    "g": "#5c626b",   # steel shadow
    "H": "#c9cdd4",   # steel highlight
    "T": "#a88a66",   # cream/tan tunic (chest, arms)
    "t": "#7a6244",   # tunic shadow
    "R": "#7d2930",   # red (cape only)
    "r": "#571722",   # red shadow
    "D": "#c0875e",   # skin (face)
    "d": "#8a5a3e",   # skin shadow
    "E": "#e6dfd3",   # eye / bright highlight
}


def new_grid():
    return [["."] * W for _ in range(H)]


def px(g, x, y, c):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c


def fill_rect(g, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(g, x, y, c)


def silhouette_outline(g, c):
    """Add `c` to any transparent pixel 4-adjacent to a visible pixel.

    Works on a copy so the outline is a single outer ring, not a growing shell.
    """
    target = []
    for y in range(H):
        for x in range(W):
            if g[y][x] == ".":
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and g[ny][nx] != ".":
                        target.append((x, y))
                        break
    for x, y in target:
        g[y][x] = c


def draw_char(g):
    # cape (behind, narrow at shoulders, wider at the hem)
    fill_rect(g, 25, 24, 38, 50, "r")
    fill_rect(g, 24, 50, 39, 56, "r")
    # dark red side shading on the cape
    fill_rect(g, 25, 30, 26, 49, "r")
    fill_rect(g, 37, 30, 38, 49, "r")
    # legs
    fill_rect(g, 28, 44, 31, 57, "M")
    fill_rect(g, 32, 44, 35, 57, "M")
    fill_rect(g, 28, 54, 31, 57, "S")
    fill_rect(g, 32, 54, 35, 57, "S")
    # torso (tan tunic, distinct from the red cape)
    fill_rect(g, 26, 26, 37, 40, "T")
    fill_rect(g, 26, 26, 27, 37, "t")
    fill_rect(g, 36, 26, 37, 37, "t")
    fill_rect(g, 30, 27, 33, 28, "L")   # chest light
    # belt + dark gaps that separate the arms from the torso
    fill_rect(g, 26, 39, 37, 40, "B")   # belt
    fill_rect(g, 25, 39, 25, 40, "O")   # left gap
    fill_rect(g, 38, 39, 38, 40, "O")   # right gap
    # arms (tan), separated from the torso by a dark gap
    fill_rect(g, 22, 28, 25, 36, "T")
    fill_rect(g, 38, 28, 41, 36, "T")
    fill_rect(g, 22, 28, 23, 36, "t")
    fill_rect(g, 40, 28, 41, 36, "t")
    # hands (tan)
    fill_rect(g, 22, 37, 25, 38, "D")
    fill_rect(g, 38, 37, 41, 38, "D")
    # head / helmet
    fill_rect(g, 27, 12, 36, 21, "G")
    fill_rect(g, 27, 12, 28, 21, "g")
    fill_rect(g, 35, 12, 36, 21, "g")
    fill_rect(g, 29, 10, 34, 11, "H")
    fill_rect(g, 29, 15, 34, 19, "D")
    fill_rect(g, 31, 16, 31, 16, "E")   # left eye
    fill_rect(g, 33, 16, 33, 16, "E")   # right eye
    fill_rect(g, 29, 19, 34, 19, "d")
    # sword (right)
    fill_rect(g, 44, 6, 45, 8, "H")
    fill_rect(g, 44, 9, 45, 24, "G")
    fill_rect(g, 44, 9, 44, 24, "g")
    fill_rect(g, 43, 25, 46, 26, "H")

    # silhouette outline last (single ring around everything visible)
    silhouette_outline(g, "O")


def build():
    g = new_grid()
    draw_char(g)
    palette = {k: v for k, v in PALETTE.items() if k != "."}
    doc = {
        "version": 1,
        "name": "knight",
        "canvas": [W, H],
        "pivot": [W // 2, H],
        "palette": palette,
        "frames": [{"name": "idle", "duration_ms": 100, "rows": ["".join(row) for row in g]}],
    }
    out = Path(__file__).parent / "source.json"
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(out), "size": [W, H], "palette": len(palette)}))


if __name__ == "__main__":
    build()
