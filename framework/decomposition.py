"""Scene decomposition: natural-language description (+ optional reference images)
-> structured scene plan, asset classes, production manifest stub and dependency graph.

The knowledge base is a set of scene archetypes with semantic elements. Each element
declares how it should be produced:
  independent_sprite | reusable_component | modular_piece | continuous_background |
  native_ui | effect
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ARCHETYPES = {
    "cathedral": {
        "label": "Dark-fantasy cathedral interior (worship service)",
        "keywords": ["cathedral", "church", "chapel", "abbey", "sanctuary", "sermon", "priest", "altar", "congregation", "congregation", "pews", "nave", "stained glass", "stained-glass", "worship", "cathedrale", "kathedrale", "教堂", "大教堂", "祭司", "布道"],
        "scene_type": "dark_fantasy_environment",
        "projection": "elevated_three_quarter",
        "style_profile": "dark_fantasy_environment",
        "logical_resolution": [1402, 1122],
        "demo_source": "generators/cathedral/demo.py",
        "elements": [
            # group, id, label, category, role, qty, generator, layer, sort_mode, node_type, deps, description
            ("Background", "backdrop_cathedral", "Apse wall backdrop", "environment", "continuous_background", 1, "environments.backdrop.build_backdrop", "background", "fixed", "Sprite2D", [], "Dim painted wall with masonry, blind arcades, gallery band and light shafts. No characters, props or UI baked in."),
            ("Architecture", "stained_glass_window_main", "Great stained-glass window", "architecture", "reusable_component", 1, "architecture.glass.build_main_window", "stained_glass", "fixed", "Sprite2D", [], "Focal point: gold radial rose, three leaded lancet bays, blue spandrels, stone tracery."),
            ("Architecture", "stained_glass_side", "Side lancet windows", "architecture", "reusable_component", 2, "architecture.glass.build_side_window", "stained_glass", "fixed", "Sprite2D", [], "Framed leaded lancets flanking the sanctuary."),
            ("Architecture", "gothic_arch", "Monumental framing arch", "architecture", "modular_piece", 1, "architecture.arch_struct.gothic_arch", "architecture", "fixed", "Sprite2D", [], "Pointed archivolt with crockets, embossed keystone; opening transparent so the window shows through."),
            ("Architecture", "column_tall", "Great compound pier", "architecture", "modular_piece", 2, "architecture.arch_struct.column_tall", "architecture", "fixed", "Sprite2D", [], "Massive outer pier with foliate capital and plinth."),
            ("Architecture", "column_alt", "Sanctuary column", "architecture", "modular_piece", 2, "architecture.arch_struct.column_alt", "architecture", "fixed", "Sprite2D", [], "Slimmer column with gold shaft bands."),
            ("Architecture", "pilaster", "Engaged pilaster", "architecture", "modular_piece", 2, "architecture.arch_struct.pilaster", "architecture", "fixed", "Sprite2D", [], "Fluted pilaster with Ember Crown bosses."),
            ("Architecture", "wall_panel_ornate", "Carved wall panel", "architecture", "modular_piece", 2, "architecture.arch_struct.wall_panel_ornate", "architecture", "fixed", "Sprite2D", [], "Niche with trefoil tracery and gold relief."),
            ("Architecture", "arcade_gallery", "Gallery arcade (2 bays)", "architecture", "modular_piece", 2, "architecture.arch_struct.arcade_gallery", "architecture", "fixed", "Sprite2D", [], "Pointed arcade with balustrade and candle glints."),
            ("Architecture", "balcony_railing", "Balcony railing", "architecture", "modular_piece", 2, "architecture.arch_struct.balcony_railing", "architecture", "fixed", "Sprite2D", [], "Quatrefoil-pierced stone railing."),
            ("Architecture", "floor_plane", "Perspective stone floor", "architecture", "reusable_component", 1, "architecture.arch_floor.floor_plane", "floor", "fixed", "Sprite2D", [], "1402x380 perspective slate floor with light pool near the dais."),
            ("Architecture", "carpet_aisle", "Burgundy aisle carpet", "architecture", "modular_piece", 1, "architecture.arch_floor.carpet_aisle", "floor", "fixed", "Sprite2D", [], "Perspective carpet runner with gold lozenge motifs."),
            ("Architecture", "altar_dais", "Three-step altar dais", "architecture", "reusable_component", 1, "architecture.arch_floor.altar_dais", "platform", "fixed", "Sprite2D", [], "Moulded stone steps with central runner."),
            ("Architecture", "foreground_balustrade", "Foreground balustrade", "architecture", "reusable_component", 2, "architecture.arch_floor.foreground_balustrade", "foreground", "fixed", "Sprite2D", [], "Dark foreground occluder with newel post and Ember Crown finial."),
            ("Ceremonial area", "altar_main", "High altar", "architecture", "reusable_component", 1, "props.altar_props.altar_main", "altar", "fixed", "Sprite2D", [], "Marble slab, burgundy parament, gold orphreys, Ember Crown embroidery."),
            ("Ceremonial area", "altar_small", "Side altars", "architecture", "reusable_component", 2, "props.altar_props.altar_small", "altar", "fixed", "Sprite2D", [], "Side chapel altars."),
            ("Ceremonial area", "standing_symbol", "Standing Ember Crown standard", "architecture", "modular_piece", 2, "props.altar_props.standing_symbol", "altar", "fixed", "Sprite2D", [], "Gilt standard with rays on a plinth."),
            ("Ceremonial area", "candlestick_tall", "Tall candlesticks", "prop", "independent_sprite", 4, "props.small_props.candlestick_tall", "candles", "fixed", "Sprite2D", [], "Altar candles."),
            ("Ceremonial area", "candlestick_short", "Short candlesticks", "prop", "independent_sprite", 4, "props.small_props.candlestick_short", "candles", "fixed", "Sprite2D", [], "Side altar candles."),
            ("Ceremonial area", "candelabra", "Three-arm candelabra", "prop", "independent_sprite", 2, "props.small_props.candelabra", "candles", "fixed", "Sprite2D", [], "Dais candelabra."),
            ("Ceremonial area", "candle_cluster", "Votive candle clusters", "prop", "reusable_component", 2, "props.small_props.candle_cluster", "candles", "fixed", "Node2D (candle_cluster.tscn)", [], "Candles + glow + PointLight2D packed scene."),
            ("Ceremonial area", "flower_vase_tall", "Flower urns", "vegetation", "independent_sprite", 2, "props.altar_props.flower_vase_tall", "decorations", "fixed", "Sprite2D", [], "Lilies and roses in stone urns."),
            ("Decor", "banner_ember_crown", "Ember Crown wall banners", "prop", "modular_piece", 2, "props.altar_props.banner_ember_crown", "banners", "fixed", "Sprite2D", [], "Burgundy swallowtail banners on rods."),
            ("Decor", "banner_long", "Long pilaster banners", "prop", "modular_piece", 2, "props.altar_props.banner_long", "banners", "fixed", "Sprite2D", [], "Narrow banners with vesica emblem."),
            ("Decor", "plant_potted", "Potted plants", "vegetation", "independent_sprite", 2, "props.altar_props.plant_potted", "decorations", "fixed", "Sprite2D", [], "Glazed pots with palm-like foliage."),
            ("Decor", "plant_small", "Small plants", "vegetation", "independent_sprite", 4, "props.altar_props.plant_small", "decorations", "fixed", "Sprite2D", [], "Small potted plants."),
            ("Decor", "flower_vase_small", "Small flower urns", "vegetation", "independent_sprite", 2, "props.altar_props.flower_vase_small", "decorations", "fixed", "Sprite2D", [], "Small urns beside side altars."),
            ("Decor", "reliquary", "Reliquary", "prop", "independent_sprite", 1, "props.small_props.reliquary", "props", "fixed", "Sprite2D", [], "Gabled gold reliquary on the altar."),
            ("Decor", "ritual_objects", "Ritual vessels & books", "prop", "independent_sprite", 6, "props.small_props.{chalice,book_open,book_tome,scroll_bundle,ritual_bowl,offering_box}", "props", "fixed", "Sprite2D", [], "Chalice, open book, tome, scrolls, bowl, offering chest."),
            ("Characters", "high_priest", "High Priest (hero)", "character", "independent_sprite", 1, "characters.priest.build_priest", "characters", "y_sort", "Node2D (priest.tscn)", [], "Ivory alb, burgundy cope, jewelled mitre, both arms raised in blessing."),
            ("Characters", "congregation", "Congregation designs", "character", "independent_sprite", 16, "characters.designs.build", "characters", "y_sort", "Node2D (congregation_character.tscn)", [], "16 distinct believers/clergy/guards/nobles; 27 instances placed in the nave."),
            ("Characters", "portraits", "Character portraits", "character", "independent_sprite", 2, "characters.portraits.build", "ui", "fixed", "TextureRect", [], "High Priest and Ember Priestess portraits for the HUD frame."),
            ("Effects", "effects", "Glow sprites, flame sheet, light cookies", "effect", "effect", 11, "core.gen_effects.build", "effects", "fixed", "Sprite2D / PointLight2D", [], "Dithered glows (binary alpha) + smooth PointLight2D cookies."),
            ("UI", "ui_objective", "Objective panel", "ui", "native_ui", 1, "ui.objective_panel.scene", "ui", "fixed", "PanelContainer", ["ui_icon_objective_diamond"], "Golden diamond icon, title, description."),
            ("UI", "ui_statistics", "Statistics panel", "ui", "native_ui", 1, "ui.statistics_panel.scene", "ui", "fixed", "PanelContainer", ["ui_icon_piety", "ui_icon_faith", "ui_icon_influence"], "Piety / Faith / Influence rows with icons and editable progress bars."),
            ("UI", "ui_portrait", "Character portrait in ornate frame", "ui", "native_ui", 1, "ui.character_portrait.scene", "ui", "fixed", "Control", ["ui_portrait_frame", "portrait_priest"], "Replaceable portrait inside an ornamental frame."),
            ("UI", "ui_toolbar", "Bottom toolbar", "ui", "native_ui", 1, "ui.bottom_toolbar.scene", "ui", "fixed", "PanelContainer", ["ui_icon_management", "ui_icon_journal", "ui_icon_divinity", "ui_icon_followers", "ui_icon_settings"], "Five independent icon buttons."),
            ("UI", "ui_icons", "Icon & ornament artwork", "ui", "native_ui", 12, "core.gen_ui.build", "ui", "fixed", "TextureRect / TextureButton", [], "Medallion icons, ornaments, frame."),
        ],
    },
    "town_square": {
        "label": "Fantasy town square",
        "keywords": ["town square", "market", "plaza", "village square", "marketplace", "集市", "广场"],
        "scene_type": "fantasy_environment", "projection": "elevated_three_quarter", "style_profile": "isometric_urban_architecture", "logical_resolution": [1280, 720],
        "elements": [
            ("Background", "sky_backdrop", "Sky & distant skyline backdrop", "environment", "continuous_background", 1, "environments.skyline.build_backdrop", "background", "fixed", "Sprite2D", [], "Painted sky and far silhouettes."),
            ("Architecture", "ground_tiles", "Cobblestone ground", "architecture", "modular_piece", 1, "architecture.ground.build_ground", "floor", "fixed", "Sprite2D", [], "Tileable plaza ground."),
            ("Architecture", "facade_modules", "Townhouse facades", "architecture", "modular_piece", 3, "architecture.facades.build_facade", "architecture", "fixed", "Sprite2D", [], "Modular timber/stone facades."),
            ("Props", "market_stalls", "Market stalls & awning", "prop", "independent_sprite", 2, "props.market.build_stall", "props", "y_sort", "Sprite2D", [], "Striped awnings with goods."),
            ("Props", "barrels_crates", "Barrels, crates, lamps, signs", "prop", "independent_sprite", 6, "props.urban.build_props", "props", "y_sort", "Sprite2D", [], "Street objects."),
            ("Characters", "characters", "Villagers, merchants, guards", "character", "independent_sprite", 8, "characters.villagers.build", "characters", "y_sort", "Node2D", [], "Independent character sprites."),
            ("UI", "game_hud", "HUD (objective, stats, toolbar)", "ui", "native_ui", 1, "ui.game_hud.scene", "ui", "fixed", "CanvasLayer", [], "Native Control nodes."),
        ],
    },
    "street": {
        "label": "Town street",
        "keywords": ["street", "alley", "road", "lane", "街道", "小巷"],
        "scene_type": "fantasy_environment", "projection": "elevated_three_quarter", "style_profile": "isometric_urban_architecture", "logical_resolution": [1280, 720],
        "elements": [
            ("Background", "street_backdrop", "Far street backdrop", "environment", "continuous_background", 1, "environments.skyline.build_backdrop", "background", "fixed", "Sprite2D", [], "Receding street end."),
            ("Architecture", "ground", "Cobbled road", "architecture", "modular_piece", 1, "architecture.ground.build_ground", "floor", "fixed", "Sprite2D", [], "Road surface."),
            ("Architecture", "facades", "Receding facades", "architecture", "modular_piece", 4, "architecture.facades.build_facade", "architecture", "fixed", "Sprite2D", [], "Left and right building strips."),
            ("Props", "street_props", "Lamps, barrels, signs, crates", "prop", "independent_sprite", 5, "props.urban.build_props", "props", "y_sort", "Sprite2D", [], "Street furniture."),
            ("Characters", "characters", "Pedestrians", "character", "independent_sprite", 4, "characters.villagers.build", "characters", "y_sort", "Node2D", [], "Independent characters."),
        ],
    },
    "urban_building": {
        "label": "Urban / fantasy building",
        "keywords": ["building", "house", "facade", "townhouse", "tavern", "inn", "建筑", "房屋"],
        "scene_type": "architecture_module", "projection": "isometric", "style_profile": "isometric_urban_architecture", "logical_resolution": [512, 512],
        "elements": [
            ("Architecture", "building", "Modular isometric building", "architecture", "modular_piece", 1, "architecture.isometric.build_building", "architecture", "fixed", "Sprite2D", [], "Isometric projection - never mixed with three-quarter geometry."),
            ("Props", "roof_props", "Roof props (chimney, dormers, signage)", "prop", "modular_piece", 3, "architecture.isometric.build_roof_props", "architecture", "fixed", "Sprite2D", [], "Swappable roof attachments."),
        ],
    },
    "industrial_building": {
        "label": "Industrial architecture",
        "keywords": ["industrial", "factory", "workshop", "warehouse", "mill", "smokestack", "工业", "工厂"],
        "scene_type": "architecture_module", "projection": "isometric", "style_profile": "industrial_architecture", "logical_resolution": [512, 512],
        "elements": [
            ("Architecture", "industrial_block", "Industrial block with pipes & tanks", "architecture", "modular_piece", 1, "architecture.industrial.build_block", "architecture", "fixed", "Sprite2D", [], "Brick, iron and pipework modules."),
            ("Props", "pipes_tanks", "Pipe runs & tanks", "prop", "modular_piece", 4, "architecture.industrial.build_pipes", "architecture", "fixed", "Sprite2D", [], "Attachable industrial props."),
        ],
    },
    "harbor": {
        "label": "Harbor / waterfront",
        "keywords": ["harbor", "harbour", "dock", "pier", "wharf", "port", "港口", "码头"],
        "scene_type": "fantasy_environment", "projection": "elevated_three_quarter", "style_profile": "isometric_urban_architecture", "logical_resolution": [1280, 720],
        "elements": [
            ("Background", "water_sky", "Sea & sky backdrop", "environment", "continuous_background", 1, "environments.skyline.build_backdrop", "background", "fixed", "Sprite2D", [], "Harbor horizon."),
            ("Architecture", "docks", "Docks & piers", "architecture", "modular_piece", 2, "architecture.ground.build_docks", "floor", "fixed", "Sprite2D", [], "Timber piers."),
            ("Props", "cargo", "Crates, barrels, nets, lanterns", "prop", "independent_sprite", 5, "props.urban.build_props", "props", "y_sort", "Sprite2D", [], "Dock cargo."),
            ("Characters", "dockworkers", "Dockworkers & sailors", "character", "independent_sprite", 4, "characters.villagers.build", "characters", "y_sort", "Node2D", [], "Independent characters."),
        ],
    },
    "rpg_interior": {
        "label": "Generic RPG interior",
        "keywords": ["interior", "room", "tavern", "hall", "library", "室内", "房间"],
        "scene_type": "interior_environment", "projection": "elevated_three_quarter", "style_profile": "dark_fantasy_environment", "logical_resolution": [1280, 720],
        "elements": [
            ("Background", "interior_backdrop", "Interior wall backdrop", "environment", "continuous_background", 1, "environments.backdrop.build_backdrop", "background", "fixed", "Sprite2D", [], "Wall backdrop without props or UI."),
            ("Architecture", "floor", "Floor plane", "architecture", "modular_piece", 1, "architecture.arch_floor.floor_plane", "floor", "fixed", "Sprite2D", [], "Tiled floor."),
            ("Props", "furniture", "Tables, benches, chests, candles", "prop", "independent_sprite", 5, "props.small_props.build", "props", "y_sort", "Sprite2D", [], "Modular furniture and props."),
            ("Characters", "characters", "Occupants", "character", "independent_sprite", 3, "characters.designs.build", "characters", "y_sort", "Node2D", [], "Independent characters."),
            ("UI", "game_hud", "HUD", "ui", "native_ui", 1, "ui.game_hud.scene", "ui", "fixed", "CanvasLayer", [], "Native Control nodes."),
        ],
    },
}

GROUPS_ORDER = ["Background", "Architecture", "Ceremonial area", "Decor", "Props", "Characters", "Effects", "UI"]


def _score(desc_lower: str, keywords: list) -> int:
    return sum(1 for k in keywords if k.lower() in desc_lower)


def detect_archetype(description: str) -> tuple[str, dict]:
    dl = description.lower()
    scores = {name: _score(dl, a["keywords"]) for name, a in ARCHETYPES.items()}
    best = max(scores, key=lambda k: (scores[k], -list(ARCHETYPES).index(k)))
    if scores[best] == 0:
        return "rpg_interior", scores
    return best, scores


def _reference_analysis(reference_paths, fork_root: Path) -> dict:
    """Light-weight reference breakdown: palette + luminance grid + bright focal cells."""
    out = {"references": []}
    if not reference_paths:
        return out
    import sys
    scripts = Path(fork_root) / "skills" / "pixel-art-studio" / "scripts"
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    from PIL import Image
    for rp in reference_paths:
        p = Path(rp)
        if not p.is_absolute():
            p = Path(fork_root).parent / rp
        if not p.exists():
            out["references"].append({"file": str(rp), "status": "missing"})
            continue
        im = Image.open(p).convert("RGB")
        w, h = im.size
        g = im.convert("L")
        gp = g.load()
        grid = []
        for gy in range(3):
            row = []
            for gx in range(3):
                x0, x1 = gx * w // 3, (gx + 1) * w // 3
                y0, y1 = gy * h // 3, (gy + 1) * h // 3
                s = n = 0
                for y in range(y0, y1, 4):
                    for x in range(x0, x1, 4):
                        s += gp[x, y]
                        n += 1
                row.append(round(s / max(1, n), 1))
            grid.append(row)
        flat = [(v, gy, gx) for gy, row in enumerate(grid) for gx, v in enumerate(row)]
        flat.sort(reverse=True)
        out["references"].append({
            "file": p.name, "status": "analyzed", "size": [w, h],
            "luminance_grid_3x3": grid,
            "brightest_cells": [{"row": gy, "col": gx, "mean_luma": v} for v, gy, gx in flat[:3]],
            "darkest_cells": [{"row": gy, "col": gx, "mean_luma": v} for v, gy, gx in flat[-2:]],
            "composition_hint": "bright focal region(s) at grid cells listed in brightest_cells; keep the focal asset (e.g. window/altar) there and keep corners dark",
        })
    return out


def build_dependency_graph(plan: dict) -> dict:
    groups: dict = {}
    for el in plan["elements"]:
        groups.setdefault(el["group"], []).append(el["id"])
    children = []
    for g in GROUPS_ORDER + [g for g in groups if g not in GROUPS_ORDER]:
        if g in groups:
            children.append({"id": g, "type": "group", "children": [{"id": i, "type": "element"} for i in groups[g]]})
    edges = []
    for el in plan["elements"]:
        for dep in el.get("dependencies", []):
            edges.append({"from": el["id"], "to": dep, "kind": "requires"})
    return {"root": plan["scene_id"], "tree": {"id": plan["scene_id"], "type": "scene", "children": children}, "edges": edges}


def to_mermaid(graph: dict) -> str:
    lines = ["graph TD", f"  {graph['root']}[{graph['root']}]"]
    for g in graph["tree"]["children"]:
        gid = "G_" + g["id"].replace(" ", "_")
        lines.append(f"  {graph['root']} --> {gid}[{g['id']}]")
        for c in g["children"]:
            lines.append(f"  {gid} --> {c['id']}[{c['id']}]")
    for e in graph["edges"]:
        lines.append(f"  {e['from']} -. requires .-> {e['to']}")
    return "\n".join(lines) + "\n"


def decompose(description: str, references=None, fork_root: Path | None = None, scene_id: str | None = None, archetype: str | None = None) -> dict:
    fork_root = Path(fork_root) if fork_root else HERE.parent
    references = list(references or [])
    if archetype is None or archetype == "auto":
        arch, scores = detect_archetype(description or "")
    else:
        arch, scores = archetype, {archetype: 1}
    a = ARCHETYPES[arch]
    scene_id = scene_id or f"{arch}_001"
    elements = []
    for (group, eid, label, category, role, qty, generator, layer, sort_mode, node_type, deps, desc) in a["elements"]:
        elements.append({"id": eid, "label": label, "group": group, "category": category, "asset_class": role, "quantity": qty, "generator": generator, "layer": layer, "sort_mode": sort_mode, "godot_node_type": node_type, "dependencies": deps, "description": desc})
    plan = {
        "scene_id": scene_id,
        "request": {"description": description, "references": [str(r) for r in references]},
        "archetype": arch,
        "archetype_label": a["label"],
        "archetype_scores": scores,
        "scene_type": a["scene_type"],
        "projection": a["projection"],
        "style_profile": a["style_profile"],
        "logical_resolution": a.get("logical_resolution", [1280, 720]),
        "demo_source": a.get("demo_source"),
        "reference_analysis": _reference_analysis(references, fork_root),
        "layers": ["background", "architecture", "floor", "platform", "stained_glass", "altar", "banners", "decorations", "candles", "characters (y-sorted)", "foreground", "lighting", "ui (CanvasLayer)"],
        "elements": elements,
        "ui_requirements": {"text_editable": True, "icons_independent": True, "native_nodes": ["PanelContainer", "MarginContainer", "HBoxContainer", "VBoxContainer", "TextureRect", "ProgressBar", "Label", "TextureButton"], "never_baked_into_background": True},
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    plan["dependency_graph"] = build_dependency_graph(plan)
    plan["status"] = {"decomposed": True, "planned": True, "generated": False, "inspected": False, "approved": False, "exported": False, "godot_built": False, "validated": False}
    return plan


REQUIRED_PLAN_KEYS = ["scene_id", "archetype", "scene_type", "projection", "style_profile", "logical_resolution", "elements", "dependency_graph", "status"]
ELEMENT_KEYS = ["id", "label", "group", "category", "asset_class", "generator", "layer", "sort_mode", "godot_node_type", "description"]
ASSET_CLASSES = {"independent_sprite", "reusable_component", "modular_piece", "continuous_background", "native_ui", "effect"}


def validate_plan(plan: dict) -> list:
    errors = []
    for k in REQUIRED_PLAN_KEYS:
        if k not in plan:
            errors.append(f"plan missing key: {k}")
    ids = set()
    for el in plan.get("elements", []):
        for k in ELEMENT_KEYS:
            if k not in el:
                errors.append(f"element {el.get('id', '?')} missing key: {k}")
        if el.get("id") in ids:
            errors.append(f"duplicate element id: {el.get('id')}")
        ids.add(el.get("id"))
        if el.get("asset_class") not in ASSET_CLASSES:
            errors.append(f"element {el.get('id')} has unknown asset_class {el.get('asset_class')}")
    return errors


def save_plan(plan: dict, path: Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    mpath = path.with_suffix(".mmd")
    mpath.write_text(to_mermaid(plan["dependency_graph"]), encoding="utf-8")
    return path
