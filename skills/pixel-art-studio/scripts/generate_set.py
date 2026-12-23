"""Driver for the generate -> pixelize -> refine asset pipeline.

The OpenCode model writes sprite source (a grid JSON, or a small drawing
script), then this driver renders it, snaps it to the reference style palette,
and runs the deterministic checks. It keeps every candidate and its scores so
the model can compare and refine.

This script does NOT generate images. Generation is the model's job; this only
orchestrates the local render, pixelize, and inspect tools and records the run.

Usage:
    python generate_set.py assets/generated/hero-hero/source.json \
        --style measurements/style.json --out output/hero-hero --block 1

With --block > 1 the source is treated as a high-resolution proposal and
downsampled to the target grid before palette snapping.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode not in (0, 1):  # inspect returns 1 on a mismatch
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(map(str, cmd))}\n{proc.stderr}")
    return proc.stdout, proc.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Grid JSON source (or the output of a drawing script)")
    parser.add_argument("--style", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--block", type=int, default=1)
    parser.add_argument("--scale", type=int, default=6, help="Preview zoom for the contact sheet")
    parser.add_argument("--max-colors", type=int, default=64)
    args = parser.parse_args()

    scripts = Path(__file__).parent
    out = args.out
    result = {"source": str(args.source), "style": str(args.style), "block": args.block}

    try:
        # 1. Render the grid to a PNG atlas and preview.
        render_dir = out / "render"
        out_stdout, _ = run([sys.executable, str(scripts / "pixel_art.py"), "render",
                             str(args.source), "--out", str(render_dir), "--scale", str(args.scale)])
        result["render"] = json.loads(out_stdout)

        # 2. Pixelize onto the target grid and reference palette.
        atlas_png = render_dir / "atlas.png"
        pixelize_dir = out / "pixelized"
        out_stdout, _ = run([sys.executable, str(scripts / "pixelize.py"), str(atlas_png),
                             "--style", str(args.style), "--out", str(pixelize_dir),
                             "--block", str(args.block)])
        result["pixelize"] = json.loads(out_stdout)

        # 3. Inspect the result.
        png = pixelize_dir / "pixelized.png"
        out_stdout, code = run([sys.executable, str(scripts / "pixel_art.py"), "inspect", str(png),
                                "--binary-alpha", "--max-colors", str(args.max_colors)])
        result["inspect"] = json.loads(out_stdout)
        result["inspect"]["passed"] = code == 0

        # 4. Record the run for the critique step.
        out.mkdir(parents=True, exist_ok=True)
        (out / "run.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["inspect"]["passed"] else 1
    except (OSError, RuntimeError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
