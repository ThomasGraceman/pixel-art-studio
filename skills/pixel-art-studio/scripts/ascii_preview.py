"""Print a grid JSON (or PNG) as text so an agent without image input can
review silhouette, proportions and material placement.

Usage:
    python ascii_preview.py SOURCE.json [--mode lum|hue] [--step N]

Modes:
    lum  (default) lightness ramp, good for silhouette and volume reading
    hue  letters per color family (r red, y yellow, g green, c cyan, b blue,
         m magenta) with a lightness ramp for neutrals, good for checking
         material placement and accents

--step N samples every Nth pixel for a smaller, coarse overview.
"""
import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixelforge as pf  # noqa: E402

LUM = " .:-=+*#%@"


def load_rgb(path):
    path = Path(path)
    if path.suffix.lower() == ".png":
        im = Image.open(path).convert("RGBA")
        w, h = im.size
        px = im.load()
        return w, h, [[None if px[x, y][3] == 0 else px[x, y][:3] for x in range(w)] for y in range(h)]
    doc = json.loads(path.read_text(encoding="utf-8"))
    palette = {k: pf.hex_rgb(v) for k, v in doc["palette"].items()}
    rows = doc["frames"][0]["rows"]
    return len(rows[0]), len(rows), [[None if ch == "." else palette[ch] for ch in row] for row in rows]


def classify(rgb):
    L, a, b = pf.rgb_to_oklab(rgb)
    chroma = math.hypot(a, b)
    if chroma < 0.035 or L < 0.18:
        return "n", L
    hue = math.degrees(math.atan2(b, a)) % 360
    if hue < 35 or hue >= 335:
        fam = "r"
    elif hue < 95:
        fam = "y"
    elif hue < 165:
        fam = "g"
    elif hue < 235:
        fam = "c"
    elif hue < 295:
        fam = "b"
    else:
        fam = "m"
    return fam, L


def main():
    global LUM
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("--mode", choices=("lum", "hue"), default="lum")
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--crop", help="x0,y0,x1,y1 pixel box to print instead of the whole image")
    args = parser.parse_args()
    w, h, px = load_rgb(args.source)
    x0, y0, x1, y1 = 0, 0, w, h
    if args.crop:
        x0, y0, x1, y1 = (int(v) for v in args.crop.split(","))
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(w, x1), min(h, y1)
    for y in range(y0, y1, args.step):
        line = []
        for x in range(x0, x1, args.step):
            rgb = px[y][x]
            if rgb is None:
                line.append(" ")
                continue
            fam, L = classify(rgb)
            if args.mode == "lum" or fam == "n":
                line.append(LUM[max(0, min(len(LUM) - 1, int(L * (len(LUM) - 1) + 0.5)))])
            else:
                line.append(fam)
        print("".join(line).rstrip())


if __name__ == "__main__":
    main()
