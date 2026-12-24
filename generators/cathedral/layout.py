"""Scene layouts for the cathedral demo (fed to the Godot project tools).

Every node that ends up in a .tscn is listed here as data.  The editor-side
project tool build_scene.gd::from_manifest reads data/scene/layout.json and
constructs the scenes inside the live Godot editor.

Conventions
  * World sprites use centred=false with offset = -(origin) so the node's
    `position` is the foot/anchor point on the ground (bottom-centre by default).
  * z_as_relative=false on world sprites so z_index is absolute in World.
  * UI Controls live in a CanvasLayer (layer 10) and are never baked into art.
"""
from __future__ import annotations

RES = "res://"
TEX = "res://assets/"


def P(rel):
    return TEX + rel


def spr(rel, x, y, z, flip=False, centered=False, offset=None, name=None, mod=None, extra=None):
    props = {"texture": P(rel), "position": [x, y], "z_index": z, "z_as_relative": False, "flip_h": flip}
    if not centered:
        props["centered"] = False
        ox, oy = offset if offset else (0, 0)
        props["offset"] = [-ox, -oy]
    if mod is not None:
        props["modulate"] = mod
    if extra:
        props.update(extra)
    d = {"type": "Sprite2D", "props": props}
    if name:
        d["name"] = name
    return d


def N(name, type_, props=None, children=None, instance=None):
    d = {"name": name, "type": type_}
    if instance:
        d["instance"] = instance
    if props:
        d["props"] = props
    if children:
        d["children"] = [c for c in children if c]
    return d


# ----------------------------------------------------------------------------
# architecture scene (static modules)
# ----------------------------------------------------------------------------
def architecture_children():
    A = "environment/architecture/"
    G = "environment/stained_glass/"
    B = "environment/banners/"
    return [
        spr(G + "stained_glass_side.png", 193, 96, -76, name="WindowSideL"),
        spr(G + "stained_glass_side.png", 1093, 96, -76, flip=True, name="WindowSideR"),
        spr(A + "gothic_arch.png", 391, 4, -75, name="GothicArch"),
        spr(G + "stained_glass_window_main.png", 499, 26, -74, name="WindowMain"),
        spr(A + "wall_panel_ornate.png", 362, 70, -72, name="WallPanelL"),
        spr(A + "wall_panel_ornate.png", 912, 70, -72, flip=True, name="WallPanelR"),
        spr(A + "balcony_railing.png", 166, 414, -70, name="GalleryRailingL"),
        spr(A + "balcony_railing.png", 1000, 414, -70, flip=True, name="GalleryRailingR"),
        spr(A + "arcade_gallery.png", 172, 486, -68, name="GalleryArcadeL"),
        spr(A + "arcade_gallery.png", 998, 486, -68, flip=True, name="GalleryArcadeR"),
        spr(A + "pilaster.png", 372, 300, -64, name="PilasterL"),
        spr(A + "pilaster.png", 950, 300, -64, flip=True, name="PilasterR"),
        spr(A + "column_alt.png", 410, 352, -62, name="SanctuaryColumnL"),
        spr(A + "column_alt.png", 896, 352, -62, flip=True, name="SanctuaryColumnR"),
        spr(A + "column_tall.png", 36, 250, -60, name="GreatPierL"),
        spr(A + "column_tall.png", 1216, 250, -60, flip=True, name="GreatPierR"),
        spr(B + "banner_ember_crown.png", 44, 204, -58, name="PierBannerL"),
        spr(B + "banner_ember_crown.png", 1222, 204, -58, flip=True, name="PierBannerR"),
        spr(B + "banner_long.png", 369, 302, -57, name="PilasterBannerL"),
        spr(B + "banner_long.png", 947, 302, -57, name="PilasterBannerR"),
    ]


# ----------------------------------------------------------------------------
# characters
# ----------------------------------------------------------------------------
CONGREGATION_INSTANCES = [
    # instance name, design, x (base), y (base), flip_h
    ("L01_Pilgrim", "pilgrim_hooded", 470, 828, False),
    ("L02_Friar", "friar_grey", 392, 840, True),
    ("L03_Noblewoman", "noblewoman_burgundy", 536, 852, True),
    ("L04_Peasant", "peasant_brown", 316, 864, False),
    ("L05_KnightWarden", "knight_warden", 452, 880, False),
    ("L06_Widow", "widow_veiled", 370, 894, True),
    ("L07_Scholar", "scholar_olive", 510, 904, False),
    ("L08_Child", "child_offering", 494, 924, False),
    ("L09_Crone", "crone_grey", 330, 936, True),
    ("L10_Acolyte", "acolyte_candle", 428, 950, False),
    ("L11_Convert", "convert_darkhood", 492, 972, False),
    ("L12_Guardsman", "guard_blue", 352, 988, True),
    ("L13_Elder", "elder_cane", 252, 1010, False),
    ("L14_Nobleman", "nobleman_ivory", 418, 1024, False),
    ("L15_GuardFore", "guard_blue", 96, 1112, False),
    ("R01_Priestess", "priestess_ember", 866, 850, False),
    ("R02_Nobleman", "nobleman_ivory", 932, 866, True),
    ("R03_Merchant", "merchant_tall", 1002, 882, True),
    ("R04_Peasant", "peasant_brown", 896, 898, True),
    ("R05_Pilgrim", "pilgrim_hooded", 1092, 904, True),
    ("R06_Widow", "widow_veiled", 946, 936, False),
    ("R07_KnightWarden", "knight_warden", 1000, 954, True),
    ("R08_Crone", "crone_grey", 1052, 1004, False),
    ("R09_Friar", "friar_grey", 1070, 1046, True),
    ("R10_Acolyte", "acolyte_candle", 1196, 1000, True),
    ("R11_Scholar", "scholar_olive", 930, 1012, True),
    ("R12_ConvertFore", "convert_darkhood", 1312, 1112, True),
]


# ----------------------------------------------------------------------------
# UI scenes
# ----------------------------------------------------------------------------
UI_SCRIPTS = "res://scripts/"


def objective_panel_scene():
    root = N("ObjectivePanel", "PanelContainer", {"script": UI_SCRIPTS + "objective_panel.gd", "offset_right": 420, "offset_bottom": 118}, [
        N("Margin", "MarginContainer", {"theme_override_constants/margin_left": 18, "theme_override_constants/margin_top": 12, "theme_override_constants/margin_right": 18, "theme_override_constants/margin_bottom": 12}, [
            N("VBox", "VBoxContainer", {"theme_override_constants/separation": 8}, [
                N("Header", "HBoxContainer", {"theme_override_constants/separation": 10}, [
                    N("Icon", "TextureRect", {"texture": TEX + "ui/icons/icon_objective_diamond.png", "custom_minimum_size": [34, 34], "stretch_mode": 5, "size_flags_vertical": 4, "expand_mode": 1}),
                    N("TitleLabel", "Label", {"name": "TitleLabel", "text": "Acquiring Divinity", "size_flags_horizontal": 3, "vertical_alignment": 1}),
                ]),
                N("DescriptionLabel", "Label", {"text": "Raise the piety of your followers through sermons and blessings.", "autowrap_mode": 3, "size_flags_horizontal": 3}),
            ]),
        ]),
    ])
    return {"path": "res://scenes/ui/objective_panel.tscn", "root": root}


def _stat_row(name, icon, value):
    return N("Row" + name, "HBoxContainer", {"theme_override_constants/separation": 9}, [
        N("Icon" + name, "TextureRect", {"texture": TEX + f"ui/icons/{icon}", "custom_minimum_size": [30, 30], "stretch_mode": 5, "size_flags_vertical": 4, "expand_mode": 1}),
        N("Name" + name, "Label", {"text": name, "custom_minimum_size": [70, 0], "vertical_alignment": 1}),
        N("Bar" + name, "ProgressBar", {"min_value": 0, "max_value": 100, "value": value, "show_percentage": False, "custom_minimum_size": [140, 18], "size_flags_horizontal": 3, "size_flags_vertical": 4}),
        N("Value" + name, "Label", {"text": f"{value}%", "custom_minimum_size": [48, 0], "horizontal_alignment": 2, "vertical_alignment": 1}),
    ])


def statistics_panel_scene():
    root = N("StatisticsPanel", "PanelContainer", {"script": UI_SCRIPTS + "statistics_panel.gd", "offset_right": 338, "offset_bottom": 172}, [
        N("Margin", "MarginContainer", {"theme_override_constants/margin_left": 16, "theme_override_constants/margin_top": 14, "theme_override_constants/margin_right": 14, "theme_override_constants/margin_bottom": 14}, [
            N("Rows", "VBoxContainer", {"theme_override_constants/separation": 9}, [
                N("Heading", "Label", {"text": "Standing of the Faith", "horizontal_alignment": 1}),
                _stat_row("Piety", "icon_piety.png", 74),
                _stat_row("Faith", "icon_faith.png", 58),
                _stat_row("Influence", "icon_influence.png", 41),
            ]),
        ]),
    ])
    return {"path": "res://scenes/ui/statistics_panel.tscn", "root": root}


def portrait_scene():
    root = N("CharacterPortrait", "Control", {"script": UI_SCRIPTS + "character_portrait.gd", "offset_right": 228, "offset_bottom": 258, "custom_minimum_size": [228, 258], "mouse_filter": 2}, [
        N("Frame", "TextureRect", {"texture": TEX + "ui/portraits/portrait_frame_ornate.png", "position": [0, 0], "size": [228, 258], "mouse_filter": 2}),
        N("PortraitImage", "TextureRect", {"texture": TEX + "characters/portraits/portrait_priest.png", "position": [26, 26], "size": [172, 200], "expand_mode": 1, "stretch_mode": 5, "mouse_filter": 2}),
        N("NamePlate", "Label", {"text": "High Priest", "position": [14, 233], "size": [200, 20], "horizontal_alignment": 1, "vertical_alignment": 1, "mouse_filter": 2}),
        N("PortraitButton", "TextureButton", {"position": [0, 0], "size": [228, 258], "flat": True, "focus_mode": 0, "mouse_default_cursor_shape": 2, "tooltip_text": "Inspect this character"}),
    ])
    return {"path": "res://scenes/ui/character_portrait.tscn", "root": root}


TOOLBAR_BUTTONS = [
    ("Management", "icon_management.png", "Cathedral Management"),
    ("Journal", "icon_journal.png", "Book of Rites"),
    ("Divinity", "icon_divinity.png", "Path of Divinity"),
    ("Followers", "icon_followers.png", "Followers"),
    ("Settings", "icon_settings.png", "Settings"),
]


def toolbar_scene():
    buttons = []
    for action, icon, tip in TOOLBAR_BUTTONS:
        buttons.append(N("Btn" + action, "TextureButton", {
            "texture_normal": TEX + "ui/icons/" + icon, "custom_minimum_size": [76, 76], "ignore_texture_size": True, "stretch_mode": 5,
            "tooltip_text": tip, "focus_mode": 0, "mouse_default_cursor_shape": 2,
            "action_id": action.lower(),
        }))
    root = N("BottomToolbar", "PanelContainer", {"script": UI_SCRIPTS + "bottom_toolbar.gd", "offset_right": 472, "offset_bottom": 96}, [
        N("Margin", "MarginContainer", {"theme_override_constants/margin_left": 14, "theme_override_constants/margin_top": 10, "theme_override_constants/margin_right": 14, "theme_override_constants/margin_bottom": 10}, [
            N("Buttons", "HBoxContainer", {"theme_override_constants/separation": 10, "alignment": 1}, buttons),
        ]),
    ])
    return {"path": "res://scenes/ui/bottom_toolbar.tscn", "root": root}


def game_ui_scene():
    root = N("GameUI", "CanvasLayer", {"script": UI_SCRIPTS + "ui_manager.gd", "layer": 10}, [
        N("ObjectivePanel", "Control", {"instance": "res://scenes/ui/objective_panel.tscn", "position": [22, 18], "size": [420, 118]}),
        N("StatisticsPanel", "Control", {"instance": "res://scenes/ui/statistics_panel.tscn", "anchor_left": 1.0, "anchor_right": 1.0, "offset_left": -360.0, "offset_right": -22.0, "offset_top": 18.0, "offset_bottom": 190.0, "grow_horizontal": 0}),
        N("CharacterPortrait", "Control", {"instance": "res://scenes/ui/character_portrait.tscn", "position": [20, 840], "size": [228, 258]}),
        N("BottomToolbar", "Control", {"instance": "res://scenes/ui/bottom_toolbar.tscn", "anchor_left": 0.5, "anchor_right": 0.5, "anchor_top": 1.0, "anchor_bottom": 1.0, "offset_left": -248.0, "offset_right": 248.0, "offset_top": -116.0, "offset_bottom": -18.0, "grow_horizontal": 2, "grow_vertical": 0}),
        N("InfoDialog", "PanelContainer", {"visible": False, "anchor_left": 0.5, "anchor_right": 0.5, "anchor_top": 0.5, "anchor_bottom": 0.5, "offset_left": -270.0, "offset_right": 270.0, "offset_top": -150.0, "offset_bottom": 150.0}, [
            N("DialogMargin", "MarginContainer", {"theme_override_constants/margin_left": 22, "theme_override_constants/margin_top": 18, "theme_override_constants/margin_right": 22, "theme_override_constants/margin_bottom": 18}, [
                N("DialogVBox", "VBoxContainer", {"theme_override_constants/separation": 12}, [
                    N("DialogTitle", "Label", {"text": "Title", "horizontal_alignment": 1}),
                    N("DialogBody", "Label", {"text": "Body", "autowrap_mode": 3, "size_flags_horizontal": 3, "size_flags_vertical": 3}),
                    N("DialogClose", "Button", {"text": "Close", "custom_minimum_size": [120, 36], "size_flags_horizontal": 4}),
                ]),
            ]),
        ]),
    ])
    return {"path": "res://scenes/ui/game_ui.tscn", "root": root}


# ----------------------------------------------------------------------------
# character / prop packed scenes
# ----------------------------------------------------------------------------
def congregation_scene(default_meta):
    m = default_meta
    root = N("CongregationCharacter", "Node2D", {
        "script": UI_SCRIPTS + "character_controller.gd",
        "character_id": "pilgrim_hooded", "display_name": m.get("label", "Pilgrim"), "role": m.get("role", "believer"),
        "description": m.get("description", ""), "texture": ("res://" + m["texture_rel"]), "origin": m["origin"],
        "idle_amplitude": 1.2, "idle_speed": 1.6, "idle_phase": 0.0,
    }, [
        N("Sprite", "Sprite2D", {"centered": False, "texture": ("res://" + m["texture_rel"]), "offset": [-m["origin"][0], -m["origin"][1]], "position": [0, 0]}),
        N("Body", "StaticBody2D", {"collision_layer": 2, "collision_mask": 0}, [
            N("Shape", "CollisionShape2D", {"shape_type": "RectangleShape2D", "size": [max(24, m["size"][0] - 14), 26], "position": [0, -13]}),
        ]),
    ])
    return {"path": "res://scenes/characters/congregation_character.tscn", "root": root}


def priest_scene(meta):
    root = N("HighPriest", "Node2D", {
        "script": UI_SCRIPTS + "character_controller.gd",
        "character_id": "high_priest", "display_name": "High Priest", "role": "main_priest",
        "description": meta.get("description", ""), "texture": ("res://" + meta["texture_rel"]), "origin": meta["origin"],
        "idle_amplitude": 1.6, "idle_speed": 1.25, "idle_phase": 0.4, "z_index": -30,
    }, [
        N("Sprite", "Sprite2D", {"centered": False, "texture": ("res://" + meta["texture_rel"]), "offset": [-meta["origin"][0], -meta["origin"][1]], "position": [0, 0]}),
        N("Body", "StaticBody2D", {"collision_layer": 2, "collision_mask": 0}, [
            N("Shape", "CollisionShape2D", {"shape_type": "RectangleShape2D", "size": [80, 30], "position": [0, -15]}),
        ]),
    ])
    return {"path": "res://scenes/characters/priest.tscn", "root": root}


def altar_scene():
    C = "environment/candles/"
    A = "environment/altar/"
    P_ = "props/"
    root = N("Altar", "Node2D", {}, [
        N("AltarMain", "Sprite2D", {"texture": P("environment/altar/altar_main.png"), "position": [0, 0], "centered": False, "z_index": -20, "z_as_relative": False}),
        N("AltarItems", "Node2D", {"z_index": -18, "z_as_relative": False}, [
            spr(C + "candlestick_tall.png", 39, -126, -18, name="CandlestickTallL"),
            spr(P_ + "chalice.png", 106, -8, -17, name="Chalice"),
            spr(P_ + "book_open.png", 158, -6, -17, name="ServiceBook"),
            spr(P_ + "reliquary.png", 260, -8, -17, name="Reliquary"),
            spr(C + "candlestick_tall.png", 348, -126, -18, name="CandlestickTallR"),
        ]),
    ])
    return {"path": "res://scenes/environment/altar.tscn", "root": root}


def candle_cluster_scene():
    root = N("CandleCluster", "Node2D", {"z_index": -10, "z_as_relative": False}, [
        N("Glow", "Sprite2D", {"texture": P("effects/glow_warm_128.png"), "position": [52, 40], "centered": True, "modulate": [1.0, 1.0, 1.0, 0.55], "z_index": -10, "z_as_relative": False}),
        N("Candles", "Sprite2D", {"texture": P("environment/candles/candle_cluster.png"), "position": [0, 0], "centered": False, "z_index": -10, "z_as_relative": False}),
        N("Light", "PointLight2D", {"texture": P("effects/lights/light_warm_256.png"), "position": [52, 44], "energy": 0.45, "texture_scale": 1.5, "color": [1.0, 0.76, 0.46, 1.0], "height": 40.0}),
    ])
    return {"path": "res://scenes/environment/candle_cluster.tscn", "root": root}


# ----------------------------------------------------------------------------
# main scene
# ----------------------------------------------------------------------------
def main_scene(char_meta, default_design="pilgrim_hooded"):
    A = "environment/architecture/"
    D = "environment/decorations/"
    C = "environment/candles/"
    P_ = "props/"
    E = "environment/altar/"

    def char_node(inst, design, x, y, flip, z=0):
        m = char_meta[design]
        return N(inst, "Node2D", {
            "instance": "res://scenes/characters/congregation_character.tscn",
            "position": [x, y], "flip_h": flip, "z_index": z, "z_as_relative": False,
            "character_id": design, "display_name": m["label"], "role": m["role"], "description": m["description"],
            "texture": ("res://" + m["texture_rel"]), "origin": m["origin"], "idle_phase": (x * 0.013 + y * 0.007) % 6.28,
        })

    architecture = N("Architecture", "Node2D", {"instance": "res://scenes/environment/cathedral_architecture.tscn", "script": None, "z_index": -70, "z_as_relative": False})
    # the architecture packed scene root has no z offset semantics for children (z_as_relative=false), so z here is harmless

    floor = N("Floor", "Node2D", {"z_index": -80, "z_as_relative": False}, [
        spr(A + "floor_plane.png", 0, 742, -80, name="FloorPlane"),
        spr(A + "carpet_aisle.png", 441, 800, -79, name="CarpetAisle"),
    ])
    platforms = N("Platforms", "Node2D", {"z_index": -50, "z_as_relative": False}, [
        spr(A + "altar_dais.png", 311, 548, -50, name="AltarDais"),
    ])
    altar = N("Altar", "Node2D", {"instance": "res://scenes/environment/altar.tscn", "position": [491, 500], "z_index": -20, "z_as_relative": False})

    decorations = N("Decorations", "Node2D", {"z_index": -10, "z_as_relative": False}, [
        # sanctuary ornaments on the dais (behind the altar table)
        spr(E + "standing_symbol.png", 350, 448, -26, name="SymbolL"),
        spr(E + "standing_symbol.png", 948, 448, -26, flip=True, name="SymbolR"),
        spr(D + "flower_vase_tall.png", 560, 480, -25, name="FlowerUrnL"),
        spr(D + "flower_vase_tall.png", 738, 480, -25, flip=True, name="FlowerUrnR"),
        spr(C + "candelabra.png", 462, 482, -22, name="CandelabraL"),
        spr(C + "candelabra.png", 816, 482, -22, flip=True, name="CandelabraR"),
        # votive candle clusters at the dais corners (packed scene with glow + light)
        N("VotiveCornerL", "Node2D", {"instance": "res://scenes/environment/candle_cluster.tscn", "position": [326, 700], "z_index": -8, "z_as_relative": False}),
        N("VotiveCornerR", "Node2D", {"instance": "res://scenes/environment/candle_cluster.tscn", "position": [972, 700], "flip_h": True, "z_index": -8, "z_as_relative": False}),
        # side chapels
        spr(E + "altar_small.png", 196, 626, -14, name="SideAltarL"),
        spr(E + "altar_small.png", 1026, 626, -14, flip=True, name="SideAltarR"),
        spr(C + "candlestick_short.png", 232, 544, -13, name="SideCandleL1"),
        spr(C + "candlestick_short.png", 286, 544, -13, name="SideCandleL2"),
        spr(C + "candlestick_short.png", 1072, 544, -13, name="SideCandleR1"),
        spr(C + "candlestick_short.png", 1126, 544, -13, name="SideCandleR2"),
        spr(D + "flower_vase_small.png", 142, 632, -12, name="SideFlowersL"),
        spr(D + "flower_vase_small.png", 1188, 632, -12, flip=True, name="SideFlowersR"),
        spr(D + "plant_small.png", 384, 654, -12, name="SmallPlantL"),
        spr(D + "plant_small.png", 954, 654, -12, flip=True, name="SmallPlantR"),
        spr(D + "plant_potted.png", 38, 606, -11, name="PotPlantL"),
        spr(D + "plant_potted.png", 1264, 606, -11, flip=True, name="PotPlantR"),
        spr(P_ + "ritual_bowl.png", 610, 672, -11, name="RitualBowlStep"),
        spr(P_ + "book_tome.png", 786, 690, -11, name="TomeOnStep"),
        spr(P_ + "offering_box.png", 1140, 660, -9, name="OfferingChest"),
        spr(P_ + "scroll_bundle.png", 1156, 700, -9, name="Scrolls"),
        spr(D + "plant_small.png", 640, 690, -9, flip=True, name="SmallPlantStepL"),
        spr(D + "plant_small.png", 706, 690, -9, name="SmallPlantStepR"),
    ])

    chars = [N("HighPriest", "Node2D", {"instance": "res://scenes/characters/priest.tscn", "position": [701, 664], "z_index": -30, "z_as_relative": False})]
    for inst, design, x, y, flip in CONGREGATION_INSTANCES:
        chars.append(char_node(inst, design, x, y, flip))
    characters = N("Characters", "Node2D", {"y_sort_enabled": True, "z_index": 0, "z_as_relative": False}, chars)

    lighting = N("Lighting", "Node2D", {"z_index": 0, "z_as_relative": False}, [
        N("CanvasModulate", "CanvasModulate", {"color": [0.86, 0.84, 0.92, 1.0]}),
        N("WindowLight", "PointLight2D", {"texture": P("effects/lights/light_gold_256.png"), "position": [701, 320], "color": [1.0, 0.86, 0.62, 1.0], "energy": 0.55, "texture_scale": 6.4, "height": 80.0}),
        N("AltarCandleLight", "PointLight2D", {"texture": P("effects/lights/light_warm_256.png"), "position": [701, 560], "color": [1.0, 0.72, 0.42, 1.0], "energy": 0.60, "texture_scale": 3.6, "height": 60.0}),
        N("VotiveLightL", "PointLight2D", {"texture": P("effects/lights/light_ember_128.png"), "position": [378, 720], "color": [1.0, 0.60, 0.32, 1.0], "energy": 0.50, "texture_scale": 3.0, "height": 40.0}),
        N("VotiveLightR", "PointLight2D", {"texture": P("effects/lights/light_ember_128.png"), "position": [1024, 720], "color": [1.0, 0.60, 0.32, 1.0], "energy": 0.50, "texture_scale": 3.0, "height": 40.0}),
        N("NaveGlow", "PointLight2D", {"texture": P("effects/lights/light_warm_256.png"), "position": [701, 880], "color": [1.0, 0.74, 0.48, 1.0], "energy": 0.30, "texture_scale": 5.0, "height": 60.0}),
    ])

    foreground = N("Foreground", "Node2D", {"z_index": 40, "z_as_relative": False}, [
        spr(A + "foreground_balustrade.png", -28, 932, 40, name="BalustradeL"),
        spr(A + "foreground_balustrade.png", 1100, 932, 40, flip=True, name="BalustradeR"),
    ])

    world = N("World", "Node2D", {}, [
        N("Background", "Node2D", {"z_index": -100, "z_as_relative": False}, [
            spr("environments/backdrop_cathedral.png", 0, 0, -100, name="Backdrop"),
        ]),
        architecture, floor, platforms, altar, decorations, characters, lighting, foreground,
    ])
    root = N("Cathedral", "Node2D", {"script": "res://scripts/scene_manager.gd"}, [
        world,
        N("Camera2D", "Camera2D", {"position": [701, 561], "anchor_mode": 1, "zoom": [1.0, 1.0], "position_smoothing_enabled": False}),
        N("GameUI", "CanvasLayer", {"instance": "res://scenes/ui/game_ui.tscn", "layer": 10}),
    ])
    return {"path": "res://scenes/main/cathedral.tscn", "root": root}


def build_layout(char_meta):
    sc = {
        "main": main_scene(char_meta),
        "priest": priest_scene(char_meta["high_priest"]),
        "congregation_character": congregation_scene(char_meta["pilgrim_hooded"]),
        "altar": altar_scene(),
        "architecture": {"path": "res://scenes/environment/cathedral_architecture.tscn", "root": N("CathedralArchitecture", "Node2D", {}, architecture_children())},
        "candle_cluster": candle_cluster_scene(),
        "objective_panel": objective_panel_scene(),
        "statistics_panel": statistics_panel_scene(),
        "character_portrait": portrait_scene(),
        "bottom_toolbar": toolbar_scene(),
        "game_ui": game_ui_scene(),
    }
    placements = []
    for inst, design, x, y, flip in CONGREGATION_INSTANCES:
        m = char_meta[design]
        placements.append({"instance": inst, "asset_id": design, "scene": "res://scenes/main/cathedral.tscn", "node_path": "World/Characters/" + inst, "position": [x, y], "flip_h": flip, "layer": "characters", "sort_mode": "y_sort"})
    placements.append({"instance": "HighPriest", "asset_id": "high_priest", "scene": "res://scenes/main/cathedral.tscn", "node_path": "World/Characters/HighPriest", "position": [701, 664], "flip_h": False, "layer": "characters", "sort_mode": "y_sort"})
    return {"scene_id": "cathedral_001", "logical_resolution": [1402, 1122], "scenes": sc, "placements": placements}


def inline_all(lay):
    """Expand every `instance` node with its source scene definition.

    The separate packed scenes (priest.tscn, game_ui.tscn, ...) are still written as
    reusable standalone scenes; the inlined copy makes the main scene self-contained so
    every prop/character/UI node is directly selectable and editable in one tree, and
    avoids relying on nested-instance packing when PackedScenes are saved by the tool.
    """
    by_path = {sc["path"]: sc for sc in lay["scenes"].values()}

    def conv(node):
        props = dict(node.get("props", {}))
        inst = node.get("instance") or props.pop("instance", None)
        props.pop("instance", None)
        if inst:
            ref = by_path[inst]["root"]
            merged = dict(ref.get("props", {}))
            merged.update(props)
            out = {"name": node.get("name", ref.get("name")), "type": ref.get("type"), "props": merged}
            kids = [conv(c) for c in ref.get("children", [])]
            kids += [conv(c) for c in node.get("children", [])]
            if kids:
                out["children"] = kids
            return out
        out = {"name": node.get("name"), "type": node.get("type")}
        if props:
            out["props"] = props
        kids = [conv(c) for c in node.get("children", [])]
        if kids:
            out["children"] = kids
        return out

    res = dict(lay)
    res["scenes"] = {k: {"path": sc["path"], "root": conv(sc["root"])} for k, sc in lay["scenes"].items()}
    res["inlined"] = True
    return res
