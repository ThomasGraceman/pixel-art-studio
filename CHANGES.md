# Changes in this update: style-matched, code-authored generation

This document explains the uncommitted changes in this fork of Pixel Art Studio:
what was added, why, how the new route works, and what it measured and produced.

## Summary

The fork adds a second, reference-driven production route on top of the original
skill. The original route asks the model to hand-author every pixel in a grid
source. The new route lets the model:

1. measure the style of existing reference images (`style_extract.py`),
2. write a drawing script or grid source on the target grid
   (optionally with the `pixelforge.py` toolkit for 128–256 px assets),
3. render, pixelize onto the reference palette, and run the deterministic
   checks in one command (`generate_set.py`),
4. review the result as text when the host model cannot view images
   (`ascii_preview.py`), and repeat until the checks pass.

`SKILL.md` now names this route as the fork's default for new assets made in
the style of existing reference art. The original hand-authored route is kept
and still applies when no references are given.

## New files

### Scripts (`skills/pixel-art-studio/scripts/`)

| File | Lines | What it does |
|---|---|---|
| `style_extract.py` | 315 | Reads one or more reference PNGs and writes `style.json`: per-image size, alpha bbox and footprint, detected grid pitch (1 = native pixels, N > 1 = clean N× upscale), native pixel size estimate, OKLab k-means palette (capped at `--max-colors`, default 48) with share and hue family, shade ramps grouped by hue family and lightness, outline color (darkest visible pixel) with near-black pixel share, and whether alpha is binary. Optional `--preview` writes a palette swatch PNG. It is analysis only and never edits the inputs. |
| `pixelize.py` | 254 | The "contract" stage. Takes any image and forces it onto a clean pixel grid: optional background key, optional block-majority downscale to the target grid, nearest-color palette snap in OKLab (no dithering), removal of isolated single pixels, forced binary alpha, and an optional 1-px outline. Writes `pixelized.png` plus a grid JSON (`pixelized.json`) that `pixel_art.py render` can read back, so results stay editable. |
| `pixelforge.py` | 312 | Drawing library for code-authored pixel art, integer grid only, no anti-aliasing. OKLCH color helpers (`hex_rgb`, `rgb_hex`, `mix`, `lch`, `ramp`) where ramps hue-shift cooler in shadows and warmer in lights; a `Canvas` with `rect`, `line`, `poly` (pixel-center sampling), `ellipse`, `outline`, `bounds`, `to_grid`, `save_grid`; and an `Iso` 2:1 dimetric helper with `top`, `lface`, `rface`, `line3`, `vline`, `box`, `box_edges` (visible edges only) and `ledge` (a cornice ring that never paints over walls above). |
| `generate_set.py` | 79 | Driver for the render → pixelize → inspect loop. Renders the source with `pixel_art.py`, runs `pixelize.py` with the style profile, then `pixel_art.py inspect --binary-alpha --max-colors`; writes `render/`, `pixelized/` and `run.json` (render, pixelize and inspect results). Exits 0 when inspect passes, 1 when it fails, 2 on error. It does not generate images; the model writes the source. |
| `ascii_preview.py` | 93 | Prints a grid JSON or PNG as text so a model without image input can review the asset. `--mode lum` uses a lightness ramp for silhouette and volume; `--mode hue` prints color-family letters for material placement; `--step N` samples a coarse overview; `--crop x0,y0,x1,y1` zooms into a region. |

### Reference guide (`skills/pixel-art-studio/references/code-generation.md`, 136 lines)

Documents the full route: extract a style profile → author the source → render,
pixelize, inspect → critique and refine. It covers palette size by canvas size
(12–24 colors for 48–64 px sprites, 36–56 for 192–256 px scenes), the
`pixelforge` API, how procedural detail passes raise surface density, how to
place accents after the layers that cover them, how to pin ramp tops that snap
to an out-of-family color, and the honest limits of code-composed geometry.

### Generated example assets (`skills/pixel-art-studio/assets/generated/`)

| Folder | Canvas | Authored colors | What it shows |
|---|---|---|---|
| `hero-knight/` | 64×64 | 15 | Plain Pillow script (`build_character.py`) that draws filled shapes back-to-front and adds the silhouette outline last. First end-to-end example of the pipeline. |
| `hero-knight-hd/` | 160×160 | 35 | `generate_knight.py` built on `pixelforge`: OKLCH ramps, layered armor pieces (cape, legs, faulds, cuirass, arms, pauldrons, helm, shield, sword), fold and ridge lines, rivets, speculars, final outline. Critiqued over 3 rounds. |
| `iso-block/` | 256×256 | 63 | `generate_iso_building.py` built on `pixelforge`: 2:1 dimetric 256 px building with ledges, lit/unlit windows, weather speckle, drips, cables, ivy, rooftop tank and sign, puddle and street props, and seeded procedural passes. Critiqued over 3 rounds. |

Each folder holds the generator script and the `source.json` grid it writes.

### Measurements (`measurements/`)

Working evidence from the reference analysis and the pipeline tests:

- `style.json`: style profile of three 256×256 native references (`1.png`,
  `2.png`, `3.png`; the reference images themselves are not in the repo).
  All three have grid pitch 1 and binary alpha. Visible colors: 58, 55 and 52;
  palette clusters: 48 each. Near-black share: 24.0 %, 0 % (no outline in that
  reference) and 5.3 %. Darkest colors: `#060201`, `#15161a`, `#000000`.
- `palette-1.png`: 48-swatch palette preview of the first reference.
- `compare-1.png`, `compare-knight.png`, `compare-iso.png`: side-by-side
  comparison sheets used to judge density and palette against the references.
- `px1-b1/`, `px1-b2/`, `px1-b4/`, `px1-b4-render/`: pixelize test runs for
  block sizes 1, 2 and 4 and their render output, used to pick the block
  setting for `generate_set.py`.

## Changed files

- `skills/pixel-art-studio/SKILL.md` (+6 lines): adds the style-matched
  generation paragraph as this fork's default for new assets, and adds four
  rows to the helper command table (`style_extract.py`, `generate_set.py`,
  `pixelforge.py` import, `ascii_preview.py`). The original hand-authoring
  guidance is unchanged.
- `README.md`: adds the "Style-matched generation" section and a contents
  entry that describe the new route, tools, examples and results.

## Results from the pipeline runs

These are the recorded figures from the critique runs in `output/` (not
committed; `output/` is gitignored):

| Asset | Size | Authored → snapped colors | Inspect | Notes |
|---|---|---|---|---|
| `hero-knight` | 64×64 | 15 → 12 | pass (binary alpha, 0 nonuniform blocks) | Round 1. Silhouette, shading and outline pass; detail density against the references fails. Shape composition is geometric compared with hand-drawn work. |
| `hero-knight-hd` | 160×160 | 35 → 28 | pass | Round 3. Visible pixels 902 → 13,463 (14.9× the 64 px knight); near-black share 43.9 % → 17.8 %; top-3 flat-color share 60.5 % → 42.4 %. |
| `iso-block` | 256×256 | 63 → 47 | pass | Round 3. Top-3 flat-color share 46.1 % in round 2 → 32.7 %. Still more regular than the hand-drawn references. |

Both high-detail examples were reviewed with text previews (`ascii_preview.py`)
and color histograms, because the authoring model had no image input. The
visual result was therefore not judged by eye in that environment.

## Verification done in this repository

- All eight new or example Python files compile with `python -m py_compile`
  (using `.venv`).
- `generate_set.py hero-knight/source.json --style measurements/style.json
  --block 1` completes: render, pixelize and inspect all pass (12 visible
  colors, binary alpha, 0 nonuniform blocks).
- `pixelize.py` on an example atlas completes and writes the grid JSON.
- `style_extract.py` on an example atlas writes a valid `style.json`.
- `ascii_preview.py` prints the pixelized PNG as text in `--mode lum`.

## Known limits

- Palette snapping can merge two close original colors into one, so a passing
  inspect does not prove the image looks right; check the rendered preview.
- Code-composed lines stay more regular than hand-drawn work: window grids,
  ledges and outlines repeat exactly.
- Characters are harder than buildings for this route; faces, hands and cloth
  folds need organic curves that primitives handle poorly.
- A 256×256 frame is 65,536 cells; use a generator script with `pixelforge.py`
  at that size and reserve hand-typed rows for 48–64 px sprites.
- The style profile's source references (`1.png`, `2.png`, `3.png`) are not
  part of the repository, so `measurements/style.json` cannot be regenerated
  from the repo alone.
