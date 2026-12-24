"""Cathedral demo: asset inventory, generation, and scene layouts.

This is the generator specification for the first framework demonstration
(dark-fantasy cathedral).  The framework's pipeline calls generate() to produce
every independent PNG, inspect() to build the manifest, and uses layout() to
hand the scene plan to the Godot project tools (which assemble the .tscn scenes
inside the live editor through Godot MCP).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_GEN = _HERE.parent
for _p in (str(_GEN / "core"), str(_GEN)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import artkit as ak  # noqa: E402

SCENE_ID = "cathedral_001"
LOGICAL = [1402, 1122]


def _gen_ui(out_root):
    import gen_ui
    return [Path(p) for p in gen_ui.build(out_root)]


def _gen_fx(out_root):
    import gen_effects
    return [Path(p) for p in gen_effects.build(out_root)]


def _gf(module, func):
    def call(out_root=None, **_):
        mod = __import__(module, fromlist=[func])
        return [Path(ak.save(getattr(mod, func)(), out_root / RELPATH[(module, func)]))]
    call.rels = True
    return call


# id -> (module, function, relpath under the Godot project, category, kind, layer, description, tags)
SPRITES = [
    # ---- environment: backdrop -------------------------------------------------
    ("backdrop_cathedral", "backdrop", "build_backdrop", "assets/environments/backdrop_cathedral.png", "environment", "background", "background", "Cathedral apse wall backdrop: ashlar masonry, blind arcades, painted gallery, string courses and light shafts", ["continuous", "backdrop"]),
    # ---- architecture ----------------------------------------------------------
    ("floor_plane", "arch_floor", "floor_plane", "assets/environment/architecture/floor_plane.png", "architecture", "component", "floor", "Perspective stone floor plane 1402x380", ["floor"]),
    ("floor_tile", "arch_floor", "floor_tile", "assets/environment/architecture/floor_tile.png", "architecture", "modular", "floor", "Seamless 128x128 slate floor tile", ["tile", "modular"]),
    ("carpet_aisle", "arch_floor", "carpet_aisle", "assets/environment/architecture/carpet_aisle.png", "architecture", "modular", "floor", "Burgundy aisle carpet runner in perspective with gold lozenge motifs", ["carpet"]),
    ("altar_dais", "arch_floor", "altar_dais", "assets/environment/architecture/altar_dais.png", "architecture", "component", "platform", "Three-step stone dais with mouldings, dentils and central carpet runner", ["platform"]),
    ("column_tall", "arch_struct", "column_tall", "assets/environment/architecture/column_tall.png", "architecture", "modular", "architecture", "Massive compound pier with foliate capital and stepped plinth", ["column"]),
    ("column_alt", "arch_struct", "column_alt", "assets/environment/architecture/column_alt.png", "architecture", "modular", "architecture", "Slimmer sanctuary column with gold shaft bands", ["column"]),
    ("pilaster", "arch_struct", "pilaster", "assets/environment/architecture/pilaster.png", "architecture", "modular", "architecture", "Engaged fluted pilaster with carved Ember Crown bosses", ["pilaster"]),
    ("wall_panel_ornate", "arch_struct", "wall_panel_ornate", "assets/environment/architecture/wall_panel_ornate.png", "architecture", "modular", "architecture", "Carved wall panel: niche, trefoil tracery and Ember Crown relief", ["panel"]),
    ("arcade_gallery", "arch_struct", "arcade_gallery", "assets/environment/architecture/arcade_gallery.png", "architecture", "modular", "architecture", "Two-bay pointed gallery arcade with balustrade and candle glints", ["arcade"]),
    ("balcony_railing", "arch_struct", "balcony_railing", "assets/environment/architecture/balcony_railing.png", "architecture", "modular", "architecture", "Quatrefoil-pierced stone balcony railing", ["railing"]),
    ("gothic_arch", "arch_struct", "gothic_arch", "assets/environment/architecture/gothic_arch.png", "architecture", "modular", "architecture", "Monumental pointed framing arch with crockets and gold keystone", ["arch"]),
    ("foreground_balustrade", "arch_floor", "foreground_balustrade", "assets/environment/architecture/foreground_balustrade.png", "architecture", "component", "foreground", "Foreground dark stone balustrade with newel post and Ember Crown finial (occluder)", ["foreground"]),
    # ---- stained glass ---------------------------------------------------------
    ("stained_glass_window_main", "glass", "build_main_window", "assets/environment/stained_glass/stained_glass_window_main.png", "architecture", "component", "stained_glass", "Great pointed stained-glass window: gold rose with radial petals, three lancet bays, blue spandrels, stone tracery", ["focal", "glass"]),
    ("window_frame_gothic", "glass", "build_window_frame", "assets/environment/stained_glass/window_frame_gothic.png", "architecture", "modular", "stained_glass", "Tracery-only gothic window frame with transparent openings (replacement overlay)", ["glass", "modular"]),
    ("stained_glass_radial", "glass", "build_radial", "assets/environment/stained_glass/stained_glass_radial.png", "architecture", "modular", "stained_glass", "Standalone rose medallion with gold riveted ring", ["glass", "modular"]),
    ("stained_glass_lancet", "glass", "build_lancet", "assets/environment/stained_glass/stained_glass_lancet.png", "architecture", "modular", "stained_glass", "Standalone leaded lancet pane", ["glass", "modular"]),
    ("stained_glass_side", "glass", "build_side_window", "assets/environment/stained_glass/stained_glass_side.png", "architecture", "component", "stained_glass", "Side lancet window with stone frame, transom and gold boss", ["glass"]),
    # ---- altar & sanctuary furniture ---------------------------------------------
    ("altar_main", "altar_props", "altar_main", "assets/environment/altar/altar_main.png", "architecture", "component", "altar", "High altar: marble slab, burgundy parament with gold orphreys and Ember Crown embroidery", ["altar"]),
    ("altar_small", "altar_props", "altar_small", "assets/environment/altar/altar_small.png", "architecture", "component", "altar", "Side chapel altar with burgundy frontal and gold trim", ["altar"]),
    ("pedestal", "altar_props", "pedestal", "assets/environment/altar/pedestal.png", "architecture", "prop", "altar", "Carved stone pedestal with Ember Crown relief", ["pedestal"]),
    ("lectern", "altar_props", "lectern", "assets/environment/altar/lectern.png", "architecture", "prop", "altar", "Wooden lectern with gold rail and flame finial", ["lectern"]),
    ("standing_symbol", "altar_props", "standing_symbol", "assets/environment/altar/standing_symbol.png", "architecture", "prop", "altar", "Standing gilt Ember Crown standard with rays on a plinth", ["symbol", "glow"]),
    # ---- candles -----------------------------------------------------------------
    ("candlestick_tall", "small_props", "candlestick_tall", "assets/environment/candles/candlestick_tall.png", "prop", "prop", "candles", "Tall brass candlestick with lit candle", ["candle", "glow"]),
    ("candlestick_short", "small_props", "candlestick_short", "assets/environment/candles/candlestick_short.png", "prop", "prop", "candles", "Short brass candlestick with lit candle", ["candle", "glow"]),
    ("candelabra", "small_props", "candelabra", "assets/environment/candles/candelabra.png", "prop", "prop", "candles", "Three-arm bronze candelabra with three lit candles", ["candle", "glow"]),
    ("candle_cluster", "small_props", "candle_cluster", "assets/environment/candles/candle_cluster.png", "prop", "prop", "candles", "Cluster of seven lit votive candles on pooled wax", ["candle", "glow"]),
    ("candle_cluster_small", "small_props", "candle_cluster_small", "assets/environment/candles/candle_cluster_small.png", "prop", "prop", "candles", "Small cluster of three lit votive candles", ["candle", "glow"]),
    # ---- banners -----------------------------------------------------------------
    ("banner_ember_crown", "altar_props", "banner_ember_crown", "assets/environment/banners/banner_ember_crown.png", "prop", "prop", "banners", "Hanging burgundy banner with gold Ember Crown emblem, tassel and swallowtail", ["banner"]),
    ("banner_long", "altar_props", "banner_long", "assets/environment/banners/banner_long.png", "prop", "prop", "banners", "Long narrow burgundy banner with vesica ring, flame and gold lozenges", ["banner"]),
    # ---- decorations -------------------------------------------------------------
    ("flower_vase_tall", "altar_props", "flower_vase_tall", "assets/environment/decorations/flower_vase_tall.png", "vegetation", "prop", "decorations", "Stone urn with tall lilies, amber and burgundy roses", ["flowers"]),
    ("flower_vase_small", "altar_props", "flower_vase_small", "assets/environment/decorations/flower_vase_small.png", "vegetation", "prop", "decorations", "Small stone urn with lilies and roses", ["flowers"]),
    ("plant_potted", "altar_props", "plant_potted", "assets/environment/decorations/plant_potted.png", "vegetation", "prop", "decorations", "Glazed pot with a broad-leaved palm-like plant", ["plant"]),
    ("plant_small", "altar_props", "plant_small", "assets/environment/decorations/plant_small.png", "vegetation", "prop", "decorations", "Small potted foliage plant", ["plant"]),
    # ---- props -------------------------------------------------------------------
    ("pew_long", "small_props", "pew_long", "assets/props/pew_long.png", "prop", "prop", "props", "Carved wooden church pew with kneeler", ["furniture"]),
    ("side_table", "small_props", "side_table", "assets/props/side_table.png", "prop", "prop", "props", "Small wooden table with burgundy runner, book, chalice and candle", ["furniture"]),
    ("offering_box", "small_props", "offering_box", "assets/props/offering_box.png", "prop", "prop", "props", "Iron-banded offering chest with gold lock plate", ["furniture"]),
    ("book_tome", "small_props", "book_tome", "assets/props/book_tome.png", "prop", "prop", "props", "Closed burgundy tome with gold corners and flame emblem", ["ritual"]),
    ("book_open", "small_props", "book_open", "assets/props/book_open.png", "prop", "prop", "props", "Open illuminated service book with ribbon marker", ["ritual"]),
    ("scroll_bundle", "small_props", "scroll_bundle", "assets/props/scroll_bundle.png", "prop", "prop", "props", "Bound bundle of parchment scrolls", ["ritual"]),
    ("chalice", "small_props", "chalice", "assets/props/chalice.png", "prop", "prop", "props", "Gilt chalice with garnets and dark wine", ["ritual"]),
    ("censer", "small_props", "censer", "assets/props/censer.png", "prop", "prop", "props", "Hanging bronze thurible with glowing pierced cross vents", ["ritual", "glow"]),
    ("ritual_bowl", "small_props", "ritual_bowl", "assets/props/ritual_bowl.png", "prop", "prop", "props", "Gilt lustration bowl with still water and ember petals", ["ritual"]),
    ("reliquary", "small_props", "reliquary", "assets/props/reliquary.png", "prop", "prop", "props", "Gabled gold reliquary with jewelled base and relic window", ["ritual"]),
]

RELPATH = {(m, f): p for (_i, m, f, p, *_r) in SPRITES}
SPRITE_BY_ID = {row[0]: row for row in SPRITES}

# character designs (congregation) + priest
CHARACTER_FILES = {
    "high_priest": "assets/characters/priest/high_priest.png",
}
CONGREGATION_DIR = "assets/characters/congregation"


def generate_sprite(sprite_id, out_root, **kw):
    row = SPRITE_BY_ID[sprite_id]
    _, module, func, rel, *_ = row
    mod = __import__(module, fromlist=[func])
    fn = getattr(mod, func)
    im = fn()
    return [Path(ak.save(im, out_root / rel))]


def generate_characters(out_root, only=None):
    import designs
    import priest
    import portraits
    out = []
    if only is None or "high_priest" in only:
        im, meta = priest.build_priest()
        out.append(Path(ak.save(im, out_root / CHARACTER_FILES["high_priest"])))
    for did in designs.DESIGN_IDS:
        if only is not None and did not in only:
            continue
        im, meta = designs.build(did)
        out.append(Path(ak.save(im, out_root / CONGREGATION_DIR / f"{did}.png")))
    if only is None or "portrait_priest" in only or "portrait_priestess" in only:
        for kind in ("priest", "priestess"):
            if only is not None and f"portrait_{kind}" not in only:
                continue
            im, meta = portraits.build(kind)
            out.append(Path(ak.save(im, out_root / "assets/characters/portraits" / f"portrait_{kind}.png")))
    return out


def generate_all(out_root, only=None):
    """Generate every asset (or only the ids listed in *only*). Returns list of paths."""
    out_root = Path(out_root)
    written = []
    if only is None or any(s in only for s in ("ui_icons", "ui_all")):
        written += _gen_ui(out_root)
    if only is None or any(s in only for s in ("effects", "fx_all")):
        written += _gen_fx(out_root)
    for row in SPRITES:
        sid = row[0]
        if only is not None and sid not in only:
            continue
        written += generate_sprite(sid, out_root)
    if only is None or any(o in only for o in ("high_priest", "portrait_priest", "portrait_priestess")) or any(o in only for o in __import__("designs").DESIGN_IDS):
        written += generate_characters(out_root, [o for o in only if o in __import__("designs").DESIGN_IDS or o.startswith("portrait_") or o == "high_priest"] if only is not None else None)
    # de-duplicate, keep order
    seen, res = set(), []
    for p in written:
        p = Path(p)
        if p not in seen:
            seen.add(p)
            res.append(p)
    return res
