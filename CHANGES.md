# Changes in this fork

This document explains the changes in this fork of Pixel Art Studio: what was
added, why, how it works, and what it measured and produced.

- **Part 1** (below): the style-matched, code-authored generation route.
- **Part 2** ([jump](#part-2-scene-production-framework-asset-to-godot-scene)):
  the scene production framework that turns a description and references into a
  generated, inspected and assembled Godot scene.

---

# Part 1: style-matched, code-authored generation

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

---

# Part 2: scene production framework (asset to Godot scene)

Part 2 extends the asset generators into a full pipeline: a scene description
and references become a plan, every asset is generated and inspected on its
own, exported into a Godot 4.8 project, and the scenes are built, validated and
captured inside the live editor through **Godot Editor MCP** project tools.

What this part adds (about 10,100 lines of Python and GDScript, plus 11 skill files):

1. **Plan** - `framework.cli decompose` picks an archetype, reads the reference
   images (3x3 luminance grid, focal cells), writes `scene_plan.json` with an
   asset class per element (`independent_sprite`, `reusable_component`,
   `modular_piece`, `continuous_background`, `native_ui`, `effect`), and writes
   a dependency graph (`dependency_graph.json` and a Mermaid `.mmd`).
2. **Generate** - `framework.cli generate [--only id]` writes the PNG assets
   into the Godot project from `generators/*`. `--only` regenerates one asset
   and leaves the rest, and the layout, alone.
3. **Manifest** - `framework.cli manifest` inspects every asset (the skill's
   `pixel_art.py inspect` plus extended metrics and contact sheets), then writes
   `assets_manifest.json`, `data/characters/*.json`, atlases, layout data and
   `inspection_report.json`. Each record carries id, class, generator, size,
   origin, layer, node type, palette, hash, inspection, atlas rect, scene
   refs and status. `framework.manifest.validate_manifest` checks unique ids
   and textures, valid sizes and origins, hashes, passing inspection and known
   scene refs. Schema: `schema/production_manifest.schema.json`.
4. **Export** - `framework.cli export` copies the runtime scripts, the eight
   Godot MCP project tools and the MCP addon into the project, and ensures the
   pixel settings in `project.godot` (nearest filter, pixel snap, 1402x1122,
   `gl_compatibility`, `MCPRuntimeProbe` autoload, `godot_mcp` editor plugin).
5. **Assemble and check in Godot** - `godot_project_build_scene_from_manifest`
   builds the scenes in the editor from `data/scene/layout.json`, expand
   instances so every character and prop can be moved, and save them as
   `.tscn`. `validate` checks texture references and pixel settings. `capture`
   launches the game once for a runtime QA pass (`qa/running_scene.png`,
   `qa/qa_report.json`). `framework.cli refresh` folds those results back into
   the manifest, and `status` prints the stage summary.

## New files (Part 2)

| Folder | Contents | Size |
|---|---|---|
| `framework/` | `cli.py` (124 lines, 8 commands), `pipeline.py` (469, stage orchestration), `decomposition.py` (287, archetypes, reference analysis, plan, graph), `style_profiles.py` (199, independent OKLab profile per reference), `imaging.py` (196, inspection wrapper, dHash, contact sheets), `manifest.py` (112, record, validate, status, snapshot) | 6 files, about 1,400 lines |
| `generators/` | `core/` (artkit, palette, emblems, stained glass Voronoi, arch/floor, UI, effects, vendored `pixel_art.py` and `pixelforge.py`), `architecture/` (columns, walls, arcade, gothic arch), `characters/` (parametric robed figure builder, 16 congregation designs, priest, portraits), `props/` (helpers, altars, banners, urns, candlesticks, books, pews, chalice, censer), `environments/` (apse backdrop), `cathedral/` (asset index + scene layout data) | 21 files, about 7,500 lines |
| `godot_integration/project_tools/` | 7 `@tool` scripts copied to `<project>/tools/mcp/`: `import`, `build_scene`, `place`, `update`, `validate`, `capture`, plus shared `scene_lib.gd`; together they expose the 8 `godot_project_*` MCP tools | 7 files, about 500 lines |
| `godot_integration/scripts/` | Runtime GDScript copied to `<project>/scripts/`: `scene_manager.gd` (QA report + screenshot + quit), `character_controller.gd`, `character_portrait.gd`, `objective_panel.gd`, `statistics_panel.gd`, `bottom_toolbar.gd`, `ui_manager.gd` | 7 files, about 720 lines |
| `skills/` | 11 new specialised skills, one `SKILL.md` each: `scene-decomposition`, `character-production`, `architectural-generation`, `environment-composition`, `prop-generation`, `palette-and-material-design`, `pixel-art-inspection`, `godot-mcp-integration`, `godot-scene-assembly`, `godot-asset-import`, `scene-validation` | 11 files |
| `measurements/styles/` | Five independent style profiles (`dark_fantasy_environment` verified on `6.png`; `decorative_ui`, `isometric_urban_architecture`, `fantasy_character`, `industrial_architecture` assumed on `5.png`, `4.png`, `3.png`, `2.png`) plus `index.json` with sources and confidence | 6 files |
| `measurements/inspection/` | `cathedral_001_manifest.json`, a snapshot of the live production manifest of the cathedral scene (337 KB) | 1 file |
| `docs/SCENE_FRAMEWORK.md` | Pipeline diagram, folder layout, CLI table, plan/manifest/graph reference, style profile table, Godot tool list, session example, limits | 9 KB |
| `schema/production_manifest.schema.json` | JSON Schema (draft 2020-12) for the production manifest | 6 KB |
| `tools/preview_ascii.py` | Text review helper: stats and an ASCII luminance view of a PNG, with optional crop | 30 lines |

## Changed files (Part 2)

- `skills/pixel-art-studio/SKILL.md` (+16 lines): adds a "Scene production
  framework (extension)" section. It shows the pipeline, points to
  `docs/SCENE_FRAMEWORK.md` and the 11 specialised skills, and states that the
  earlier prototypes (`hero-knight`, `hero-knight-hd`, `iso-block` and their
  `output/` runs) stay unchanged. The rest of the skill is unchanged.
- `README.md` (+9 lines): adds the "Scene production framework (fork extension)"
  section at the end. This update expands it and adds a contents entry, a
  bullet in "What changed in this fork", and the summary below.
- `README.zh-CN.md`: this update mirrors the same section and bullet in Chinese.
- `CHANGES.md`: this Part 2.

## Results recorded in the snapshot

From `measurements/inspection/cathedral_001_manifest.json` (checked with
`framework.manifest.validate_manifest` and `status_summary` in this repo):

- **Validation:** no errors. All 86 assets pass inspection.
- **Assets:** 86 total, all generated, inspected, approved and exported; 86 are
  marked `godot_imported`. By category: architecture 22, character 17, effect
  11, prop 17, ui 12, vegetation 4, portrait 2, environment 1.
- **Scene:** 66 assets are placed in the scene. 27 independent character
  members (26 congregation plus the High Priest).
- **Godot:** 11 scenes saved in the editor (`cathedral`, `priest`,
  `congregation_character`, `altar`, `candle_cluster`,
  `cathedral_architecture`, `game_ui`, `objective_panel`,
  `statistics_panel`, `character_portrait`, `bottom_toolbar`).
- **Runtime QA:** reported as passed in the snapshot. The screenshot path is
  `F:/game projects/CathedralRPG/qa/running_scene.png`, which is outside this
  repository.

These numbers come from the recorded run of the sibling Godot project
`CathedralRPG`, which lives outside this repository.

## Verification done in this repository

- All 26 Python files in `framework/`, `generators/` and `tools/` compile with
  `python -m py_compile` (using `.venv`).
- `python -m framework.cli --help` runs and lists the commands.
- `tools/preview_ascii.py output/hero-knight-hd/pixelized/pixelized.png 40`
  prints the stats (160x160, 28 colors, 13,463 visible pixels) and the ASCII
  view.
- `framework.manifest.validate_manifest` on the manifest snapshot returns an
  empty error list, and `status_summary` returns the figures above.

Not run here: the full `python -m framework.cli all`, `export`, `refresh` and
the Godot steps. They need a sibling Godot 4.8 project, the Godot binary and
Godot Editor MCP, which are not in this repository.

## Known limits (Part 2)

- Only the cathedral archetype has real generators. The other archetypes in
  `framework/decomposition.py` (town square, street, urban building, harbor,
  interior) make valid plans, but their generator functions are placeholders.
- Two paths are fixed to the author's machine: the default project folder
  (`FORK.parent / "CathedralRPG"`) and the MCP addon fallback
  (`F:\game\addons\godot_mcp`). The addon and the generated Godot project are
  not in this repository.
- The reference images `2.png` to `6.png` are not in this repository, so
  `measurements/styles/*.json` are saved snapshots; only `6.png` is marked as
  a verified profile mapping, the other four are marked as assumed.
- Quality checks are numeric and text-based (inspection metrics, luminance
  statistics, ASCII previews, QA report fields). No visual review was done.
- The MCP tools `place_asset` and `update_asset_transform` are not undoable
  from the editor undo history; lasting layout changes belong in
  `generators/cathedral/layout.py` followed by a rebuild.
