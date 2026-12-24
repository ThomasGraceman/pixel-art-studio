<div align="center">
  <h1>
    <img src="site/assets/logo.png" width="420" alt="Pixel Art Studio">
  </h1>
  <p><strong>Make pixel art sprites, tilesets, scenes, and game UI with your coding agent.</strong></p>
  <h3><a href="https://mingfenghong.github.io/pixel-art-studio/">🌐 Project homepage: docs and live demo →</a></h3>
  <p>
    <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
    <a href="https://agentskills.io/specification"><img alt="Agent Skills" src="https://img.shields.io/badge/format-Agent%20Skills-8a2be2.svg"></a>
    <a href="skills/pixel-art-studio/requirements.txt"><img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab.svg"></a>
    <a href="THIRD_PARTY_NOTICES.md"><img alt="References: CC0" src="https://img.shields.io/badge/references-CC0-lightgrey.svg"></a>
    <a href="https://mingfenghong.github.io/pixel-art-studio/"><img alt="Live demo" src="https://img.shields.io/badge/demo-live-79ceb3.svg"></a>
  </p>
  <p>
    <a href="https://mingfenghong.github.io/pixel-art-studio/">Homepage</a> ·
    <a href="#installation">Install</a> ·
    <a href="#usage">Usage</a> ·
    <a href="skills/pixel-art-studio/references/few-shots.md">Examples</a> ·
    <a href="skills/pixel-art-studio/SKILL.md">SKILL.md</a> ·
    <a href="README.zh-CN.md">简体中文</a>
  </p>
</div>

---

Describe what you want, share a reference or palette, and get editable sources with crisp PNG exports. Pixel Art Studio is an [Agent Skill](https://agentskills.io) that walks your agent through silhouette, color, composition, animation frames, and export, so a whole set of assets looks like it belongs together. It works with Claude Code, Codex, Gemini CLI, GitHub Copilot, Cursor, OpenCode, and any other host that reads `SKILL.md` folders.

![Hand-drawn side-scroller scene with a full HUD](skills/pixel-art-studio/assets/examples/side-scroller/hud/screens/hud.png)

## About this fork

> I am **Taha "Bartender" Hoseinpour** ([@ThomasGraceman](https://github.com/ThomasGraceman)). I study theoretical computer science at SUT, and I serve my art the way I serve coffee: measured, repeatable, and hot. This is my fork of [MingfengHong/pixel-art-studio](https://github.com/MingfengHong/pixel-art-studio). I keep the upstream skill as it is and add two layers on top: a route that matches the style of reference art with code-authored pixels, and a scene pipeline that plans, generates, inspects and assembles a whole Godot scene.
>
> [My site](https://thomasgraceman.github.io/) · [What I changed below](#what-changed-in-this-fork) · [Full analysis](CHANGES.md)

### What changed in this fork

- **New style-matched generation route.** The agent extracts a style profile from reference images, writes the asset in code, then renders, pixelizes onto the reference palette, and inspects the result. [code-generation.md](skills/pixel-art-studio/references/code-generation.md) documents every step. [SKILL.md](skills/pixel-art-studio/SKILL.md) now names this route as the fork's default for new assets that must match reference art.
- **Five new tools.** `style_extract.py` reads the style from references. `pixelize.py` snaps any image onto a clean grid and palette. `generate_set.py` runs render, pixelize and inspect in one command. `pixelforge.py` is a drawing library with OKLCH ramps and isometric helpers. `ascii_preview.py` prints an asset as text for review without vision.
- **Three generated examples.** `hero-knight` (64×64, plain Pillow), `hero-knight-hd` (160×160, `pixelforge`, 3 critique rounds) and `iso-block` (256×256 isometric building, 3 critique rounds). All three pass `inspect`.
- **Measured style profile.** `measurements/` holds the profile from three 256×256 references, the palette preview, the comparison sheets, and the block-size test runs.
- **Scene production framework.** `python -m framework.cli` plans a scene from a description and references, generates and inspects 86 independent assets, exports them into a Godot 4.8 project, then builds and validates 11 scenes inside the live editor through Godot Editor MCP. See [below](#scene-production-framework-fork-extension) and [docs/SCENE_FRAMEWORK.md](docs/SCENE_FRAMEWORK.md).
- **Docs.** [CHANGES.md](CHANGES.md) explains the analysis and the results of both parts. This README and [the Chinese README](README.zh-CN.md) describe the new route. The other upstream files are unchanged.

## Contents

- [About this fork](#about-this-fork)
- [What you can make](#what-you-can-make)
- [Installation](#installation)
- [Usage](#usage)
- [Hand-drawn art](#hand-drawn-art)
- [Style-matched generation](#style-matched-generation)
- [Create a UI kit](#create-a-ui-kit)
- [Generate a character](#generate-a-character)
- [Maps, image editing and animation](#maps-image-editing-and-animation)
- [Examples](#examples)
- [How it works](#how-it-works)
- [Repository layout](#repository-layout)
- [Contributing](#contributing)
- [Credits and license](#credits-and-license)
- [Scene production framework](#scene-production-framework-fork-extension)

## What you can make

| Asset | Examples |
|---|---|
| Characters | Hand-drawn class figures with walk cycles and attacks, enemies, portraits, emote bubbles, 4/8-direction generator characters |
| Props and icons | Tools, food, furniture, quest items, inventory sets |
| Environments | Hand-drawn tilesets assembled on a grid with autotiling and parallax, procedural top-down terrain, isometric blocks |
| Game UI | HUDs, bars, hotbars, lists, shops, NPC dialogue boxes, day/night dials, menus, tooltips; three frame styles |
| Animation and effects | Frame imports, parented layers, keyframes, cutout poses, floating text, GIFs |
| Image editing | Recolor, palette reduction, background keying, masked patches, resize and canvas extension |
| Reference-driven work | Text, style, and concept references, semantic edits, turnarounds, and motion through your agent's own image tools (PixelLab optional) |

Bring your own reference images, palette, canvas size, and drawing style. The skill works with explicit pixel grids, existing assets, pixel editors, and whatever image tools your agent has. Everything runs locally: no account, API key, or network connection is needed.

## Installation

The skill is the folder [`skills/pixel-art-studio`](skills/pixel-art-studio). Every installation method below puts that complete folder, not just `SKILL.md`, where your agent looks for skills.

### Let your agent install it

Paste this into Claude Code, Codex, Gemini CLI, Copilot, Cursor or any other coding agent:

```text
Please read the install instructions at https://github.com/MingfengHong/pixel-art-studio/blob/main/INSTALL.md and install Pixel Art Studio for me.
```

[INSTALL.md](INSTALL.md) is a runbook written for agents: it identifies the host, copies the skill into the right folder, checks Python, runs a smoke test, and reports back. It asks before installing Python packages or overwriting an existing copy, and it never sets up PixelLab.

### Quick install (any agent)

The community [`skills` CLI](https://github.com/vercel-labs/skills) (Node.js 22.20+) detects your agents and installs into the right directory:

```bash
npx skills add MingfengHong/pixel-art-studio
```

Add `-g` to install for your user instead of the current project, and `-a <agent>` to pick a target, for example `-a claude-code`, `-a codex`, `-a gemini-cli`, `-a github-copilot`, `-a cursor`, or `-a opencode`.

### Claude Code

**Option A: plugin marketplace.** Inside Claude Code, run:

```text
/plugin marketplace add MingfengHong/pixel-art-studio
/plugin install pixel-art-studio@pixel-art-studio
```

Update later with `/plugin marketplace update pixel-art-studio`.

**Option B: copy the folder.** Use `~/.claude/skills/` for every project, or `.claude/skills/` inside one project to share it with your team:

```bash
git clone https://github.com/MingfengHong/pixel-art-studio.git
mkdir -p ~/.claude/skills
cp -R pixel-art-studio/skills/pixel-art-studio ~/.claude/skills/
```

Start a new session and ask "What skills are available?" to confirm it loaded.

### Claude.ai and Claude Desktop

1. Download `pixel-art-studio.skill` from the [latest release](https://github.com/MingfengHong/pixel-art-studio/releases/latest), or build it with `python tools/package_skill.py`. The file is a ZIP archive; rename it to `.zip` if the uploader asks for one.
2. Make sure code execution is turned on, then open **Customize → Skills** (labelled **Settings → Capabilities** in some versions) and upload the file.

Custom skills on Claude.ai are per user and need a plan with code execution.

### Codex

Codex reads `~/.agents/skills/` for your user and `.agents/skills/` inside a repository:

```bash
git clone https://github.com/MingfengHong/pixel-art-studio.git
mkdir -p ~/.agents/skills
cp -R pixel-art-studio/skills/pixel-art-studio ~/.agents/skills/
```

You can also ask Codex to install it with the built-in installer skill:

```text
$skill-installer install https://github.com/MingfengHong/pixel-art-studio/tree/main/skills/pixel-art-studio
```

Restart Codex if the skill does not show up.

### Gemini CLI

```bash
gemini skills install https://github.com/MingfengHong/pixel-art-studio.git --path skills/pixel-art-studio
```

Add `--scope workspace` to install into the current project. Gemini CLI also reads `~/.gemini/skills/` and `~/.agents/skills/`, so a copy made for Codex works here too. Check with `/skills list`.

### GitHub Copilot

Copy the folder into `~/.copilot/skills/` (or `~/.agents/skills/`) for your user, or into `.github/skills/` in a repository. Copilot CLI, VS Code agent mode, and the Copilot cloud agent all read these locations.

### Cursor, OpenCode, Windsurf, and other hosts

Copy the folder into the host's skills directory. The common locations are:

| Agent | User directory | Project directory |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/` or `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` or `.agents/skills/` |
| Windsurf | `~/.codeium/windsurf/skills/` | `.windsurf/skills/` |

Directory conventions change between releases; if a path does not work, check your agent's documentation or use `npx skills add`.

**Windows (PowerShell)** — replace the destination with your agent's directory:

```powershell
git clone https://github.com/MingfengHong/pixel-art-studio.git
$dest = Join-Path $HOME '.claude/skills'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -LiteralPath 'pixel-art-studio/skills/pixel-art-studio' -Destination $dest -Recurse -Force
```

### Python helpers (optional)

The local art tools need Python 3.10+ and [Pillow](https://python-pillow.org). Install the dependency once from the installed skill folder:

```bash
python -m pip install -r requirements.txt
```

Without Python, the agent can still design assets with its own image tools; it will tell you which checks it skipped.

### PixelLab (optional)

You do not need PixelLab. Every feature above works without it, and the skill never contacts PixelLab or asks for a token unless you request it.

If you already use [PixelLab](https://www.pixellab.ai) and want your agent to call it for generation, either connect PixelLab's MCP server in your agent, or install the bundled client's extra dependencies and set your token in the environment:

```bash
python -m pip install -r requirements-pixellab.txt
export PIXELLAB_API_KEY=...   # PowerShell: $env:PIXELLAB_API_KEY = '...'
```

Then ask for PixelLab explicitly, for example "use PixelLab to generate…". The agent confirms before making calls that spend your credits. See the [PixelLab section](skills/pixel-art-studio/references/production-workflows.md#optional-pixellab-connection) for details.

### Update or uninstall

For copied installs, delete the `pixel-art-studio` folder from your agent's skills directory and copy the latest folder in its place. With the `skills` CLI, run `npx skills add MingfengHong/pixel-art-studio` again. With the Claude Code plugin, use `/plugin marketplace update pixel-art-studio` or `/plugin uninstall pixel-art-studio@pixel-art-studio`.

## Usage

Most agents load the skill automatically when you ask for pixel art. To call it by name:

| Agent | Explicit invocation |
|---|---|
| Claude Code | `/pixel-art-studio` (folder install) or `/pixel-art-studio:pixel-art-studio` (plugin install) |
| Codex | `$pixel-art-studio` |
| Gemini CLI, Copilot, others | Mention "pixel-art-studio" in your request |

**Inventory icons**

> Create six 24×24 inventory icons with pixel-art-studio: a lantern, key, potion, bread, compass, and pouch. Use my palette and a one-pixel outline. Deliver editable sources and a PNG atlas.

**Directional character**

> Use pixel-art-studio to make a 16×16 researcher with glasses, long hair, and a pale coat. Include front, back, left, and right views, idle and walk animations, editable frames, and a PNG atlas.

**Village scene**

> Use pixel-art-studio to build a small riverside village with two houses, a bridge, and a dirt path. Include an editable layered layout and a PNG preview.

**Game UI**

> Use pixel-art-studio to make a dark fantasy HUD with health, mana, and XP bars, a minimap, and a settings menu with sliders and toggles. Include state PNGs, nine-slice skins, and an interactive preview.

**Match an existing style**

> Here is a screenshot of my game. Use pixel-art-studio to draw three new enemies that match its palette, outline, and proportions.

The agent sets the visual direction, makes one representative sample, develops the set, and refines it at native size and integer zoom. Typical deliverables are editable source files, PNGs or an atlas, a preview, and frame or layout metadata.

## Hand-drawn art

Final game art is placed pixel by pixel. The skill teaches agents to author tiles, sprites, portraits and icons as editable grid sources, then assemble and check them with its tools. Backgrounds are built from tiles on a grid, never painted as one image.

![Side-scroller scene with a full HUD](skills/pixel-art-studio/assets/examples/side-scroller/hud/screens/hud.png)

```bash
python skills/pixel-art-studio/scripts/tilemap.py skills/pixel-art-studio/assets/examples/side-scroller/scene.json --out output/meadow
```

- **[Side-scroller](skills/pixel-art-studio/assets/examples/side-scroller):** a hand-drawn terrain and background tileset, big trees, props, a hero and icons. `tilemap.py` assembles them with autotiled edges and parallax layers, and `ui.py` adds a full HUD.
- **[RPG kit](skills/pixel-art-studio/assets/examples/rpg-kit):** four 16×16 class figures (warrior, mage, summoner, archer) and a merchant with walk cycles, class attacks with fireball, arrow and wisp projectiles, a fireball skill animation, a slime, bat, goblin, mushroom, ghost and skeleton with attack or hurt frames, slash, hit and heal effects, emote bubbles, and 24 item icons. Portraits are crops of the sprites.
- **[Hand-authoring guide](skills/pixel-art-studio/references/hand-authoring.md):** the workflow, the quality bar, tile anatomy, characters, portraits, emotes and icons.

![RPG dialogue over a town](skills/pixel-art-studio/assets/examples/interface-kit/screens/dialogue.png)

## Style-matched generation

This fork adds a code-authored route for new assets that must match existing reference art. Instead of typing every pixel by hand, the agent measures the references, writes a drawing script or grid source, then renders, pixelizes and checks the result in a loop. The full route is in [code-generation.md](skills/pixel-art-studio/references/code-generation.md), and [CHANGES.md](CHANGES.md) explains the changes in this update.

```text
references → style profile → model writes grid source → pixelize → inspect → refine
```

```bash
python skills/pixel-art-studio/scripts/style_extract.py REF1.png REF2.png --out style.json --max-colors 48 --preview palette.png
python skills/pixel-art-studio/scripts/generate_set.py SOURCE.json --style style.json --out output/NAME --block 1 --scale 6
python skills/pixel-art-studio/scripts/ascii_preview.py output/NAME/pixelized/pixelized.png --mode lum --step 3
```

| New tool | What it does |
|---|---|
| `scripts/style_extract.py` | Extracts a style profile from reference PNGs: grid pitch and native pixel size, OKLab palette, shade ramps, outline color, binary alpha. |
| `scripts/pixelize.py` | Forces an image onto the target grid and reference palette: optional background key and block-majority downscale, OKLab palette snap, isolated-pixel removal, binary alpha, optional outline. Writes a PNG and an editable grid JSON. |
| `scripts/generate_set.py` | Runs render → pixelize → inspect in one command and writes `run.json` with the results. Exits 0 when inspect passes. |
| `scripts/pixelforge.py` | Library for code-authored pixel art: OKLCH hue-shifted ramps, a pixel-grid canvas, and 2:1 isometric helpers. Used from a generator script, not from the command line. |
| `scripts/ascii_preview.py` | Prints a grid JSON or PNG as text (lightness or hue mode, optional step and crop) so a model without image input can review the asset. |

### Generated examples

The [generated examples](skills/pixel-art-studio/assets/generated) are code-authored sources and the scripts that write them:

![Hero knight HD: a 160×160 pixel-art knight in steel armor with a red cape, a kite shield, and an upright sword](skills/pixel-art-studio/assets/generated/hero-knight-hd/preview.png)

*Hero knight HD (160×160, 28 colors after palette snap), drawn in code with `pixelforge.py` and saved as [source.json](skills/pixel-art-studio/assets/generated/hero-knight-hd/source.json).*

| Example | Canvas | Authored → snapped colors | Result |
|---|---|---|---|
| [hero-knight](skills/pixel-art-studio/assets/generated/hero-knight) | 64×64 | 15 → 12 | Plain Pillow script; inspect passes. First end-to-end test of the pipeline. |
| [hero-knight-hd](skills/pixel-art-studio/assets/generated/hero-knight-hd) | 160×160 | 35 → 28 | Built on `pixelforge`; inspect passes (preview above). 13,463 visible pixels (14.9× the 64 px knight); near-black share 17.8 % (was 43.9 %); top-3 flat-color share 42.4 % (was 60.5 %). |
| [iso-block](skills/pixel-art-studio/assets/generated/iso-block) | 256×256 | 63 → 47 | Isometric building built on `pixelforge`; inspect passes. Top-3 flat-color share 32.7 % (was 46.1 % in round 2). |

The [measurements](measurements) folder holds the style profile from the three 256×256 references (`style.json`: pitch 1, binary alpha, 52–58 visible colors each, 48 palette clusters each), the palette preview and the comparison sheets used to judge density and color against the references. The reference images themselves are not in the repository.

### Results and limits

- All three examples pass `inspect` (binary alpha, color cap, clean grid). They were reviewed with text previews and color histograms because the authoring model had no image input; the look was not judged by eye in that environment.
- Passing `inspect` does not prove the image looks right: palette snapping can merge two close colors. Check the preview.
- Code-composed lines are cleaner but more regular than hand-drawn art. Characters are harder than buildings. Treat output as a strong draft to review visually.
- At 128–256 px, use a generator script with `pixelforge.py`. Keep hand-typed rows for 48–64 px sprites.

## Create a UI kit

Generate an RPG interface (town HUD, dialogue, inventory and equipment, battle, shop, character select) from the repository root:

```bash
python skills/pixel-art-studio/scripts/ui.py skills/pixel-art-studio/assets/examples/interface-kit/recipe.json --out output/interface
```

Open `output/interface/preview.html` in a browser, or try the [live playground](https://mingfenghong.github.io/pixel-art-studio/#playground). The [docs site](https://mingfenghong.github.io/pixel-art-studio/docs/ui-kit.html) walks through every component. Pick belt slots and shop rows, read the typewriter dialogue and choose an answer, scroll the bag, and hover items for tooltips.

| Family | Included components |
|---|---|
| HUD | Labelled health/mana/XP/stamina bars, minimap, day/night dial, hotbar |
| Controls | Icon, stacked and round buttons, toggle/switch, slider, dropdown |
| Menus | Panel, canvas, scroll view with empty slots, list (shops, quests, stats) |
| Story | NPC dialogue box with portrait, name, typewriter frames and choices |
| Text and media | Outlined text, framed or slotted images, hand-drawn frames via `set.json#frame` |
| Feedback | Modal, tooltip, floating text |

The kit exports native state PNGs, text-free nine-slice skins, separate fill/track/thumb/content layers, a packed atlas, layout metadata, and composed screen previews. Edit the recipe's palette, corner treatment, sizes, labels, values, and placements to create another visual style. The [UI guide](skills/pixel-art-studio/references/ui.md) documents every component and the optional font path for multilingual labels.

## Generate a character

The character generator combines material colors with hair, glasses, hats, beards, coats, and aprons. From the repository root, start with the researcher recipe:

```bash
python skills/pixel-art-studio/scripts/character.py skills/pixel-art-studio/assets/examples/characters/researcher/recipe.json --out output/researcher
```

This creates **16 poses across four directions**, an editable pixel grid, a transparent PNG atlas, frame and animation metadata, a contact sheet, and idle/walk GIFs.

Set `"directions": 8` for 32 poses, or start with the [adventurer recipe](skills/pixel-art-studio/assets/examples/characters/adventurer/recipe.json). Its diagonal views use separately drawn grids. [View the eight-direction walk](skills/pixel-art-studio/assets/examples/characters/adventurer/walk.gif).

![Researcher walking in four directions](skills/pixel-art-studio/assets/examples/characters/researcher/walk.gif)

To make another character, save a recipe such as `my-character.json`:

```json
{
  "name": "shopkeeper",
  "parts": ["long-hair", "apron", "glasses"],
  "colors": {
    "hair": "#8d5138",
    "hair_shadow": "#573529",
    "top": "#708fa2",
    "top_shadow": "#465d78",
    "apron": "#e6d6a9"
  }
}
```

Pass that file to `character.py` with an output folder. The [character guide](skills/pixel-art-studio/references/sprites.md#generate-a-directional-character) covers every color role, part, timing field, and the template format. The starter template is 16×16; edit its grids and parts for other proportions.

## Maps, image editing and animation

Run these complete recipes from the repository root:

```bash
python skills/pixel-art-studio/scripts/world.py skills/pixel-art-studio/assets/examples/world-workshop/recipe.json --out output/world
python skills/pixel-art-studio/scripts/image_ops.py skills/pixel-art-studio/assets/examples/image-editing/recipe.json --out output/potion-edit
python skills/pixel-art-studio/scripts/animate.py skills/pixel-art-studio/assets/examples/layered-animation/recipe.json --out output/attack
```

- **World workshop:** a top-down town on procedural ground (grass variants, paths, farmland, a pond with banks) with hand-drawn houses, trees, props and the RPG cast.
- **Image editing:** remove a flat background, recolor, outline, extend the canvas and composite a patch. Other operations include masking, pixelation, palette matching, cropping and resizing.
- **Animation:** import an existing frame sequence or animate parented layers with position, rotation and opacity keyframes. Export native frames, timing/pivot data, atlas and GIF.

These tools run locally with Pillow. For freeform images, style and concept references, semantic inpainting, reference character rotation, outfit transfer, and generated actions, the [generation workflow](skills/pixel-art-studio/references/production-workflows.md) uses your agent's image tools or redraws on the native grid. PixelLab can be added for these tasks, but is never required.

## Examples

The [example collection](skills/pixel-art-studio/assets/examples) includes source files and rendered outputs:

- **Side-scroller**: hand-drawn tiles, props, trees and hero assembled into a parallax scene with a full mobile-style HUD.
- **RPG kit**: four hand-drawn class figures and a merchant with walk and attack frames, six enemies, projectiles and effects, emote bubbles and 24 item icons.
- **Interface kit**: an RPG town HUD, dialogue, inventory and equipment, turn-based battle, shop and character select, with an interactive preview.
- **Characters**: four-direction researcher/ranger and eight-direction adventurer, with palettes, parts and idle/walk clips.
- **World workshop**: a top-down town map with layered objects and shadows.
- **Image editing**: an enchanted potion with transparent background, recolor, outline and sparkle patch.
- **Layered animation**: an editable character-and-sword action with parented keyframes.
- **Skill cast**: a fireball skill staged from hand-drawn frames on keyframed layers.
- **Potion variants**: one silhouette in three color treatments.
- **Tile scene**: a cottage and trees assembled from modular terrain and building tiles.
- **UI components**: small controls and a panel in one visual family.
- **Beacon**: an 8×8 light with two poses and a three-color palette.

![A cottage scene built from modular pixel tiles](skills/pixel-art-studio/assets/examples/tile-scene/preview.png)

The [worked examples](skills/pixel-art-studio/references/few-shots.md) explain the brief and drawing decisions behind each one. To render an included source directly:

```bash
python skills/pixel-art-studio/scripts/pixel_art.py render skills/pixel-art-studio/assets/examples/potion-variants/source.json --out output/potions
```

This writes `atlas.png`, `atlas.json`, and `preview.png`. See [tools and file formats](skills/pixel-art-studio/references/tools-and-export.md) for every command.

## How it works

The skill follows the [progressive disclosure](https://agentskills.io/specification#progressive-disclosure) model of Agent Skills. Your agent always sees the short description; it reads [`SKILL.md`](skills/pixel-art-studio/SKILL.md) only when you ask for pixel art, and opens a topic guide (sprites, environments, UI, animation, image editing, export) only when the task needs it. The recipe tools are deterministic and run locally with Pillow and no network access. Freeform generation uses your agent's own image tools; the optional PixelLab client is used only when you set it up and ask for it.

## Repository layout

```text
pixel-art-studio/
├── INSTALL.md                        Install runbook for agents
├── CHANGES.md                        Analysis of the style-matched generation update
├── .claude-plugin/marketplace.json   Claude Code plugin marketplace entry
├── skills/pixel-art-studio/          The skill (install this folder)
│   ├── SKILL.md                      Entry point: workflow and commands
│   ├── references/                   Topic guides loaded on demand
│   ├── scripts/                      Grid, tilemap, UI, character, world, image and animation tools
│   │   └── pixellab.py               Optional PixelLab client (not needed by other tools)
│   ├── assets/examples/              Example sources and rendered outputs
│   ├── assets/generated/             Code-authored example sources and generator scripts
│   ├── assets/templates/             Character grids, browser preview, style brief
│   ├── assets/kenney/                Selected CC0 reference tiles
│   ├── agents/openai.yaml            Codex display metadata
│   ├── requirements.txt              Pillow (all local tools)
│   └── requirements-pixellab.txt     Optional PixelLab client dependencies
├── .github/workflows/pages.yml      Builds and deploys the project site
├── site/                             Docs site sources (home page text, bilingual guides, styles)
└── tools/                            Maintainer scripts (rebuild examples, package, build site)
```

## Contributing

Contributions are welcome: new examples, clearer drawing guidance, and practical tool improvements. Please open an issue first for larger changes.

- When sharing artwork, include a short description, an editable source, and a preview. Credit reference artists and include the source license.
- Keep `SKILL.md` short; put detailed guidance in `references/`.
- Rebuild the examples with `python tools/rebuild_examples.py` after changing scripts or sources.
- Build the uploadable archive with `python tools/package_skill.py`; it is written to `dist/pixel-art-studio.skill`.

## Credits and license

The bundled references include 33 tiles from [Kenney](https://kenney.nl/assets)'s Tiny Dungeon, Tiny Town, and UI Pack – Pixel Adventure collections. The examples draw on their compact silhouettes, clear color clusters, and modular construction. These assets are released under **CC0**; see [credits and sources](skills/pixel-art-studio/assets/kenney/ATTRIBUTION.md).

The skill follows the [Agent Skills specification](https://agentskills.io/specification), with inspiration from [Anthropic Skills](https://github.com/anthropics/skills), [Superpowers](https://github.com/obra/superpowers), and [pixel-art](https://github.com/wan-huiyan/pixel-art).

Code and documentation are licensed under [MIT](LICENSE). Included artwork is described in [third-party notices](THIRD_PARTY_NOTICES.md).

---

## Scene production framework (fork extension)

This fork adds a scene-production pipeline on top of the pixel-art generators: `python -m framework.cli all` turns a description/reference into a plan, generates + inspects independent assets, exports them into a Godot 4.8 project and assembles/validates the scenes inside the live editor through Godot Editor MCP project tools. See [docs/SCENE_FRAMEWORK.md](docs/SCENE_FRAMEWORK.md), the 11 specialised skills under `skills/`, and [CHANGES.md](CHANGES.md) Part 2 for the full analysis.

```text
description + references
   -> framework.cli decompose   scene_plan.json + dependency graph (.json / .mmd)
   -> framework.cli generate    generators/* -> PNG assets in the Godot project
   -> framework.cli manifest    inspect -> assets_manifest.json, atlases, layout.json
   -> framework.cli export      runtime scripts, Godot MCP project tools, addon, settings
   -> Godot MCP project tools   import / build scenes in the live editor / validate / capture
   -> framework.cli refresh     fold import, build and runtime QA results into the manifest
```

| Command | What it does |
|---|---|
| `python -m framework.cli profiles` | Extract style profiles from references into `measurements/styles/`. |
| `python -m framework.cli decompose` | Description and references to `scene_plan.json` and a dependency graph. |
| `python -m framework.cli generate [--only id]` | Generate all assets, or one asset by id. |
| `python -m framework.cli export` | Copy scripts, the eight `godot_project_*` MCP tools, the addon and pixel settings. |
| `python -m framework.cli manifest` | Inspect every asset, validate, write the manifest, atlases and layout data. |
| `python -m framework.cli refresh` / `status` | Fold Godot results into the manifest / print the stage summary. |
| `python -m framework.cli all` | Profiles if missing, then decompose, generate, export, manifest. |

What the fork adds:

- **`framework/`** (~1,400 lines): CLI, stage orchestration, archetype knowledge base and reference analysis, independent OKLab style profiles, inspection wrapper with contact sheets, manifest record/validate/status.
- **`generators/`** (about 7,500 lines): 18 generator modules plus a vendored copy of the two drawing tools. Core toolkit and palette, gothic architecture, stained glass, parametric robed characters (16 congregation designs plus the High Priest), portraits, props, UI art, effects, and the cathedral demo and layout data.
- **`godot_integration/`**: 7 `@tool` project-tool scripts (8 `godot_project_*` MCP tools: import, build scene, place, update, validate references, validate pixel settings, capture) and 7 runtime scripts (scene manager, character controller, portrait, objective panel, statistics panel, toolbar, UI manager).
- **`skills/`**: 11 specialised skills for scene decomposition, character production, architecture, environment composition, props, palette and materials, inspection, Godot MCP, scene assembly, asset import and validation.
- **`measurements/styles/`** and **`measurements/inspection/`**: five style profiles and a snapshot of the cathedral production manifest. **`schema/`** and **`docs/`**: the manifest JSON Schema and the framework guide. **`tools/preview_ascii.py`**: text preview of a PNG.

Result recorded in the manifest snapshot ([`measurements/inspection/cathedral_001_manifest.json`](measurements/inspection/cathedral_001_manifest.json)):

- 86 assets generated, inspected and exported, and all 86 pass inspection (architecture 22, character 17, prop 17, ui 12, effect 11, vegetation 4, portrait 2, environment 1).
- 66 assets placed in the scene, with 27 independently movable characters.
- 11 scenes saved inside the Godot editor and the runtime QA check passed.

Limits: only the cathedral archetype has real generators; the other archetypes make plans with placeholder generators. The default project folder (`../CathedralRPG`) and the MCP addon path are fixed to the author's machine. The reference images and the generated Godot project are not in this repository. Checks are numeric and text-based, not visual.
