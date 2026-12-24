# Scene production framework

Pixel Art Studio Plus is extended from a collection of asset generators into a reusable
**asset-to-scene production pipeline**: a scene description / reference image is decomposed into a
structured plan, every asset is generated and inspected independently, exported into a real Godot
4 project, assembled inside the live editor through **Godot Editor MCP** (`hybridindie/godot-mcp`),
run, captured and iterated on.

```text
description + references
   -> framework.cli decompose      scene_plan.json + dependency_graph.json/.mmd
   -> framework.cli generate       generators/*  ->  PNG assets in the Godot project  (or --only <id>)
   -> framework.cli manifest       inspect -> assets_manifest.json, data/characters/*.json,
                                   atlases, contact sheets, layout.json (data/scene)
   -> framework.cli export         runtime scripts, Godot MCP project tools, addon, settings
   -> Godot MCP project tools      import / build scenes in the live editor / validate / capture
   -> game QA run                  qa/running_scene.png + qa/qa_report.json
   -> framework.cli refresh        stages updated in the manifest (status)
```

## Layout of the fork

```text
framework/                 Python side of the framework
  cli.py                   python -m framework.cli <profiles|decompose|generate|export|manifest|refresh|status|all>
  decomposition.py         archetype knowledge base, reference analysis, plan + dependency graph
  style_profiles.py        measurements/styles/*.json (independent OKLab profiles per reference)
  imaging.py               inspection wrapper (pixel_art.inspect + extended metrics) and contact sheets
  manifest.py              production manifest record/validation/status summary
  pipeline.py              stage orchestration + cathedral demo asset index
generators/                art generators (artistic production)
  core/                    artkit, palette, emblems, glass (stained glass), arch_floor, gen_ui, gen_effects, vendor tools
  architecture/arch_struct.py    columns, pilaster, wall panel, railing, arcade, gothic arch
  props/                   prop_helpers, altar_props, small_props
  vegetation/              (urn & plant functions live in props/altar_props.py; vegetation is a category in plans)
  characters/              charbase (parametric figure builder), designs (16 congregation specs), priest, portraits
  environments/backdrop.py cathedral apse backdrop
  cathedral/               demo.py (asset inventory + generation), layout.py (scene layout data)
godot_integration/
  project_tools/*.gd       @mcp_tool project tools copied to <project>/tools/mcp/ (import, build_scene, place, update, validate, capture)
  scripts/*.gd             runtime scripts copied to <project>/scripts/
measurements/styles/       style profiles (+ index.json)
measurements/inspection/   manifest snapshots per scene
skills/                    pixel-art-studio (extended) + 11 specialised scene-production skills
schema, docs               (this folder)
```

Existing prototypes are untouched: `skills/pixel-art-studio/assets/generated/hero-knight*`, `iso-block`,
`output/hero-knight`, `output/hero-knight-hd`, `output/iso-block`, `measurements/compare-*.png`.

## CLI reference

Run from the fork root with its venv Python (`F:\game projects\pixel-art-studio-plus\.venv\Scripts\python.exe`):

| command | purpose |
|---|---|
| `python -m framework.cli profiles [--ref profile=path1;path2] [--only name]` | extract style profiles -> `measurements/styles/` |
| `python -m framework.cli decompose --description "..." [--ref 6.png ...] [--archetype auto]` | scene plan + dependency graph -> `<project>/data/scene/` |
| `python -m framework.cli generate [--only id1,id2]` | generate assets into `<project>` (project defaults to `../CathedralRPG`) |
| `python -m framework.cli export` | copy scripts, project tools, addon; create dirs; ensure `project.godot` sections |
| `python -m framework.cli manifest` | inspect, validate, atlases, contact sheets, manifest, layout |
| `python -m framework.cli refresh` | fold Godot import/build/runtime results into the manifest |
| `python -m framework.cli status` | print stage/status summary |
| `python -m framework.cli all` | profiles if missing -> decompose -> generate -> export -> manifest |

`--only` regenerates just the named assets (`high_priest`, a design id, a sprite id, `ui_all`, `effects`, ...);
unrelated assets and the scene layout are left alone.

## Scene plan, manifest, dependency graph

* `data/scene/scene_plan.json` - archetype, projection, style profile, elements with **asset class**
  (`independent_sprite`, `reusable_component`, `modular_piece`, `continuous_background`, `native_ui`, `effect`),
  generator, layer, sort mode, dependencies, reference analysis (luminance grid, focal cells).
* `data/scene/dependency_graph.json` / `.mmd` - group -> element tree plus `requires` edges.
* `data/assets_manifest.json` - one record per asset: id, category, type, asset class, generator, texture,
  size, origin, layer, sort mode, Godot node type, collision, palette, transparent bbox, inspection
  (raw + extended metrics + flags), sha256 hash, atlas rect, scene_refs (scene/node/position/z/flip),
  status (generated / inspected / approved / exported / godot import status). Validated by
  `framework.manifest.validate_manifest` (unique ids/textures, valid sizes/origins, hashes, passed inspection,
  known scene refs). Schema: `schema/production_manifest.schema.json`.

## Style profiles (independent, never merged)

| profile | default reference | confidence |
|---|---|---|
| dark_fantasy_environment | 6.png (cathedral) | verified |
| decorative_ui | 5.png | assumed |
| isometric_urban_architecture | 4.png | assumed |
| fantasy_character | 3.png | assumed |
| industrial_architecture | 2.png | assumed |

Override the mapping with `--ref profile=path[;path]`. Each profile stores palette clusters, hue-family
shares, ramps, outline statistics, 3x3 luminance grid, contrast, saturation and grid pitch. Large references
are nearest-neighbour subsampled to 288 px for clustering (top 3500 colours, k=24, 2 restarts); luminance stats
use the full-resolution image.

## Godot integration

The exported project receives the upstream **Godot Editor MCP addon** (`addons/godot_mcp`, version 2026.12.11)
and the `MCPRuntimeProbe` autoload. Eight project-defined tools (`@tool` scripts in `tools/mcp/`, registered
by `godot_project_scan_tools` as `godot_project_<script stem>_<function>`):

`godot_project_import_sprite`, `godot_project_import_asset_collection`, `godot_project_build_scene_from_manifest`,
`godot_project_place_asset`, `godot_project_update_asset_transform`, `godot_project_validate_asset_references`,
`godot_project_validate_pixel_settings`, `godot_project_capture_scene_preview`.

Typical live-editor session:

```text
godot_enable_toolset("author,playtest,ship")
godot_project_scan_tools()
godot_project_validate_pixel_settings()
godot_project_import_asset_collection()
godot_project_build_scene_from_manifest(manifest_path="res://data/scene/layout.json", dry_run=false)
godot_project_validate_asset_references()
godot_project_capture_scene_preview(out_dir="res://qa")   # game writes qa/running_scene.png + qa/qa_report.json
python -m framework.cli refresh
```

`build_scene.gd` builds every scene listed in `layout.json` in the editor and saves it with
`ResourceSaver.save`; the main scene is reopened/reloaded in the editor. Instance nodes are expanded
(see `generators/cathedral/layout.py::inline_all`) so the main scene is self-contained and every
character/prop/UI node can be selected and moved directly; the reusable packed scenes (priest,
congregation_character, altar, architecture, candle_cluster and the five UI scenes) are still written
as standalone `.tscn` files.

## First demonstration: CathedralRPG

`../CathedralRPG` is generated by this pipeline (86 assets, 11 scenes, 28 independently movable
characters, native Godot HUD). See `../CathedralRPG/README.md` and `../CathedralRPG/docs/QA.md`.

## Known limitations / honest notes

* Generator coverage in `generators/` is complete for the cathedral archetype; the other archetypes in
  `decomposition.ARCHETYPES` (town square, street, urban/industrial building, harbor, generic interior)
  produce valid plans, but their generator functions are placeholders to be implemented in `generators/`.
* `godot_project_build_scene_from_manifest(dry_run=true)` returns planned entries without node counts;
  the real run reports per-scene `saved`/`error`.
* Project-tool edits (`place_asset`, `update_asset_transform`) are not wrapped in the editor UndoRedo
  stack (documented upstream); they report `undoable=false` and a `reversible_by` hint. Make lasting
  layout changes in `generators/cathedral/layout.py` and rebuild.
* The host had no vision: quality checks are numeric/ASCII (inspection metrics, luminance statistics of
  the captured frame) and status reports, not visual review.
