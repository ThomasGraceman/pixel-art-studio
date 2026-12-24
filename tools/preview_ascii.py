"""Text review helper: stats + ASCII luminance view of a PNG.

Usage: python tools/preview_ascii.py <png> [cols] [--crop=x0,y0,x1,y1]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "generators" / "core"))

from PIL import Image  # noqa: E402

import artkit as ak  # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = Path(args[0])
    cols = int(args[1]) if len(args) > 1 else 72
    im = Image.open(path).convert("RGBA")
    for a in sys.argv[1:]:
        if a.startswith("--crop="):
            x0, y0, x1, y1 = [int(v) for v in a.split("=", 1)[1].split(",")]
            im = im.crop((x0, y0, x1, y1))
    print(path.name, ak.stats(im))
    print(ak.ascii_view(im, cols))


if __name__ == "__main__":
    main()
