# Style-matched generation (code-authored route)

This fork's default route for new assets when the user wants art in the style of
existing references. It replaces "hand-author every pixel first" with:

    references → style profile → model writes grid source → pixelize → inspect → refine

## 1. Extract the style profile

```sh
python scripts/style_extract.py REF1.png REF2.png --out style.json --max-colors 48 --preview palette.png
```

`style.json` records, per reference: canvas size, alpha bbox and footprint,
detected grid pitch (1 means already native 1:1 pixels; N > 1 means the image
is a clean N×N upscale), native pixel size, the k-means palette in OKLab, shade
ramps by hue family, and the outline color / near-black share.

Inspect the numbers before choosing a target canvas size. A 256 px native
reference is far more detailed than a 64 px sprite; decide the target with the
user and state it in the brief.

## 2. Model writes sprite source

The model authors a `source.json` grid (the format `pixel_art.py render` reads),
either directly as rows or through a small drawing script that writes the grid.
Pick a single light direction and outline rule from the style profile. Palette
size scales with canvas size: 12–24 colors for 48–64 px sprites, 36–56 colors
for 192–256 px scenes, in hue-shifted ramps (shadows cooler, lights warmer).

Starting points:

- `assets/examples/` — hand-authored grids for format and palette style.
- `assets/generated/hero-knight/build_character.py` — plain Pillow 64×64
  example: filled shapes back-to-front, silhouette outline last.
- `assets/generated/iso-block/generate_iso_building.py` — 256×256 isometric
  building built with `pixelforge.py` (see below).
- `assets/generated/hero-knight-hd/generate_knight.py` — 160×160 character
  with `pixelforge.py`: OKLCH ramps, back-to-front `poly(..., ink=True)` pieces,
  fold/ridge lines, rivets, specular lines and a final `outline(INK)`. Shows
  the layering order for an armored figure (cape → legs → faulds → cuirass →
  arms → pauldrons → helm → shield → sword → belt → accents → sparkles).

### Drawing toolkit: `scripts/pixelforge.py`

Import it from a generator script (`sys.path.insert(0, str(HERE.parents[2] / "scripts"))`)
to draw on the integer pixel grid with no anti-aliasing:

- **Color:** `hex_rgb`, `rgb_hex`, `mix`, `lch(rgb, dl, dh, dc)`, and
  `ramp(base, n, span, low_hue, high_hue)` — an OKLCH ramp whose shadows rotate
  hue cooler and lights warmer, the way hand-painted pixel ramps do.
- **`Canvas(w, h)`:** `set/get/rect/line/poly/ellipse/outline/bounds`,
  `to_grid(name)` and `save_grid(path, name)`. `poly` fills pixel centers
  (x+0.5, y+0.5) so slanted edges stay crisp 1-px steps. `outline(color)` adds
  the 1-px silhouette ring on transparent pixels only.
- **`Iso(canvas, ox, oy, tw, th, hz)`:** 2:1 dimetric projection
  `pt(x,y,z) = (ox + (x-y)*tw/2, oy + (x+y)*th/2 - z*hz)` with `top`, `lface`,
  `rface`, `line3`, `vline`, `box(..., ink, edges)`, `box_edges` (visible edges
  only) and `ledge` (protruding cornice ring that never paints over walls
  above). Draw volumes back-to-front (far to near), then details, then
  `canvas.outline(INK)` last.

### Detail without hand-placing every pixel

For 192–256 px scenes, dense surface detail comes from small procedural passes
rather than 65,000 hand-typed cells. The iso-block generator shows the pattern:
area-uniform speckle scatter and soft grime blobs over each projected face,
1-px drip streaks under sills and ledges, window lintels/sills, glass
reflection bars and warm glow bands, gravel roofs, cables, ivy/foliage
ellipses, puddles and street props. Keep each pass on its own seed so reruns
are reproducible. Let `pixelize.py` snap the many close tones to the reference
palette afterwards (iso-block: 63 authored colors → 47 after snapping).

Characters need the same treatment at a smaller scale: cloth fold lines and
ridge/glint passes on cape and shield, plate speculars, scratches, rivets and
hue-shifted accent tones (hero-knight-hd: 35 authored colors → 28 after
snapping). Because layers overdraw each other, place a pass *after* the pieces
that cover it (or verify in the pixelized dump) — rim accents drawn early on
the cape were hidden by the shield until moved to the exposed wing. Also check
where bright ramp top steps land: a raw OKLCH ramp top can snap to an
out-of-family cluster (the skin top hit a pale khaki), so pin the top step to a
palette-aligned warm highlight such as `#f3b06a` or warm white `#e6dfd3`.

## 3. Render, pixelize, inspect

```sh
python scripts/generate_set.py SOURCE.json --style style.json --out output/NAME --block 1 --scale 6
```

- `--block 1` snaps an already native source to the reference palette.
- `--block N` treats the source as an N× upscaled proposal and block-majority
  downsamples it to the target grid before snapping.
- Writes `render/` (atlas, preview, atlas.json), `pixelized/` (PNG + grid JSON)
  and `run.json` with the render, pixelize and inspect results.

`inspect` must pass (binary alpha, color cap, clean grid) before an asset is
delivered.

## 4. Critique and refine

Record a `critique.json` next to the output: the inspect result, a short rubric
(silhouette readability at 1x, shading direction, outline consistency, detail
density against the references, artifacts) and notes on each fix. If the host
model cannot accept images, review the grid rows as text and say so.

`scripts/ascii_preview.py` prints a grid JSON or PNG as text for that review:

```sh
python scripts/ascii_preview.py output/NAME/pixelized/pixelized.png --mode lum --step 3
python scripts/ascii_preview.py output/NAME/pixelized/pixelized.png --mode hue --step 2 --crop 36,150,224,240
```

`--mode lum` shows volume and silhouette (lightness ramp); `--mode hue` shows
color families (r/y/g/c/b/m letters, neutrals as a ramp) for checking accents,
windows, foliage and signage. `--step N` samples every Nth pixel for an
overview; `--crop x0,y0,x1,y1` zooms into one region at full detail. Print the
pixelized PNG, not `render/preview.png` (its checkerboard backdrop shows as
noise). Compare the measured density (visible color count, near-black share,
largest flat-color shares) against `measurements/style.json` before calling an
asset done.

## Honest limits

- Code-composed geometry is clean and consistent, but its lines stay more
  regular than hand-drawn work: window grids, ledges and outlines repeat
  exactly. Texture passes raise surface density, yet a text-only model cannot
  judge aesthetics the way a sighted artist does — treat output as a strong
  draft to review visually, not a guaranteed match.
- A 256×256 frame is 65,536 cells; authoring it as grid rows is slow and
  error-prone. Use a generator script plus `pixelforge.py` at that size;
  reserve hand-typed rows for 48–64 px sprites.
- Palette snapping can collapse two close original colors into one; check the
  rendered preview, not just the inspect pass.
- Characters are harder than buildings for this route: faces, hands and cloth
  folds need organic curves and asymmetric, intentional pixel clusters that
  primitives handle poorly. Review character drafts carefully.
