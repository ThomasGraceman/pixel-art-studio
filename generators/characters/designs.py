"""Sixteen distinct congregation designs for the cathedral scene.

Each entry is a full character specification for charbase.build_figure; the
visual identity (clothing layers, silhouette, headwear, prop, palette, facing)
differs per design - not just swapped colours.
"""
from __future__ import annotations

import sys
from collections import OrderedDict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CORE = _HERE.parent / "core"
for _p in (str(_CORE), str(_HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import artkit as ak  # noqa: E402
import charbase as cb  # noqa: E402

# id -> dict(label, spec, role, description)
CONGREGATION = OrderedDict([
    ("pilgrim_hooded", dict(
        label="Hooded Pilgrim", role="believer", description="Wandering pilgrim in a brown hooded cloak, seen from behind, leaning on a tall staff crowned with the Ember Crown.",
        spec=dict(h=184, facing="back", style="robe", cloak="WOOD", headwear="hood", arms="staff", sleeve=1.05, flare=1.05, seed=11))),
    ("noblewoman_burgundy", dict(
        label="Burgundy Noblewoman", role="wealthy", description="Wealthy matron in a floor-length burgundy gown with a fur collar, gold circlet and auburn braid.",
        spec=dict(h=176, style="gown", robe="BURG", trim="GOLD", detail="fur", fur_ramp="BONE", hair="HAIR_AUBURN", hair_style="braid", headwear="circlet", arms="clasped", female=True, turn=-1, facing="threeq", shoulder=0.90, body_w=0.92, flare=1.10, sleeve=0.95, seed=12))),
    ("friar_grey", dict(
        label="Grey Friar", role="clergy", description="Stout, balding friar in a grey habit with a rope belt, hands folded in prayer.",
        spec=dict(h=172, style="robe", robe="CHAR", trim="LEATHER", detail="rope", belt_kind="rope", hair="HAIR_GREY", hair_style="bald", beard="short", arms="clasped", body_w=1.16, flare=1.06, face_round=True, blush=True, sleeve=1.08, seed=13))),
    ("knight_warden", dict(
        label="Knight Warden", role="guard", description="Tower guard in full plate with a burgundy surcoat bearing the flame, closed helm and a commanding stance.",
        spec=dict(h=202, style="armor", robe="STEEL", trim="GOLD", detail="surcoat", surcoat="BURG", headwear="helm", arms="sides", shoulder=1.10, seed=14, expression="stern"))),
    ("elder_cane", dict(
        label="Elder Scholar", role="believer", description="Aged scholar in a blue-grey robe, white hair and long beard, bent over a wooden cane.",
        spec=dict(h=170, style="robe", robe="BLUE", trim="IVORY", detail="belt", hair="HAIR_WHITE", hair_style="bald", beard="long", arms="cane", headwear=None, expression="weary", seed=15))),
    ("child_offering", dict(
        label="Child of the Lamp", role="child", description="Small child in a knee-length ivory tunic and olive hose carrying a lit lantern.",
        spec=dict(h=122, style="tunic", robe="IVORY", trim="BURG", detail="belt", trouser="OLIVE", hair="HAIR_BROWN", hair_style="short", arms="lantern", sleeve=0.95, flare=1.05, face_round=True, seed=16))),
    ("merchant_tall", dict(
        label="Tall Merchant", role="wealthy", description="Tall, prosperous merchant in an olive doublet with a leather belt, wide plumed hat and a rolled contract.",
        spec=dict(h=200, style="robe", robe="OLIVE", trim="GOLD", detail="doublet", headwear="hat", hat_colour="WOOD_DARK", plume=True, plume_colour="BURG", arms="scroll", hair="HAIR_BROWN", facing="threeq", turn=1, body_w=0.96, shoulder=1.06, seed=17))),
    ("widow_veiled", dict(
        label="Veiled Widow", role="believer", description="Widow in a charcoal-blue mourning gown, ivory wimple and long veil, eyes lowered.",
        spec=dict(h=174, style="gown", robe="CHAR", trim="STEEL", detail="belt", headwear="wimple", head_colour="LINEN", hair_style="long", arms="clasped", female=True, expression="sad", body_w=0.9, shoulder=0.90, flare=1.06, seed=18))),
    ("scholar_olive", dict(
        label="Olive Scholar", role="clergy", description="Young cleric in an olive habit and flat cap, absorbed in an open book.",
        spec=dict(h=182, style="robe", robe="OLIVE", trim="IVORY", detail="stole", headwear="flatcap", hat_colour="CHAR", arms="book", book_colour="BURG", hair="HAIR_BROWN", hair_style="short", expression="calm", seed=19))),
    ("guard_blue", dict(
        label="Blue Halberdier", role="guard", description="City guard in a steel kettle helm and blue tabard, gripping a tall halberd-staff.",
        spec=dict(h=194, style="armor", robe="STEEL", trim="GOLD", detail="surcoat", surcoat="BLUE", headwear="helm", arms="staff", seed=20, expression="stern"))),
    ("peasant_brown", dict(
        label="Brown Peasant", role="believer", description="Working man in a brown knee tunic and hose with a simple leather belt and short cap.",
        spec=dict(h=176, style="tunic", robe="LEATHER", trim="LEATHER", detail="belt", trouser="CHAR", headwear="cap", hat_colour="WOOD_DARK", arms="sides", hair="HAIR_BROWN", hair_style="short", beard="short", expression="calm", seed=21))),
    ("acolyte_candle", dict(
        label="Candle Acolyte", role="attendant", description="Young acolyte in an ivory alb with a burgundy stole, tending the altar candles.",
        spec=dict(h=160, style="robe", robe="IVORY", trim="BURG", detail="stole", robe_tone=0.58, hair="HAIR_AUBURN", hair_style="short", arms="clasped", sleeve=0.95, seed=22, expression="kind"))),
    ("priestess_ember", dict(
        label="Ember Priestess", role="clergy", description="Priestess in burgundy vestments with a gold stole and ivory wimple, raising her arms in benediction.",
        spec=dict(h=180, style="robe", robe="BURG", trim="GOLD", detail="stole", headwear="wimple", head_colour="LINEN", hair_style="long", arms="raised", female=True, expression="kind", sleeve=1.0, seed=23))),
    ("convert_darkhood", dict(
        label="Dark-Robed Convert", role="believer", description="Convert wrapped in a midnight-blue hooded cloak, seen from behind, hands clasped.",
        spec=dict(h=186, facing="back", style="robe", cloak="BLUE", headwear="hood", arms="clasped", trim="STEEL", seed=24))),
    ("nobleman_ivory", dict(
        label="Ivory Nobleman", role="wealthy", description="Silver-haired nobleman in an ivory doublet under a burgundy cloak, crowned with a circlet.",
        spec=dict(h=190, style="robe", robe="IVORY", trim="GOLD", detail="doublet", cloak="BURG", cloak_len="long", headwear="crown", hair="HAIR_GREY", hair_style="short", beard="short", arms="sides", facing="threeq", turn=-1, robe_tone=0.58, expression="proud", shoulder=1.04, seed=25))),
    ("crone_grey", dict(
        label="Grey Crone", role="believer", description="Hunched old woman in a grey-olive headscarf and dark shawl, holding up a lantern.",
        spec=dict(h=156, style="gown", robe="CHAR", trim="LEATHER", detail="fur", fur_ramp="HAIR_GREY", headwear="scarf", head_colour="OLIVE", hair="HAIR_GREY", hair_style="long", arms="lantern", female=True, expression="weary", body_w=0.94, flare=1.04, seed=26))),
])

DESIGN_IDS = list(CONGREGATION.keys())


def build(design_id):
    d = CONGREGATION[design_id]
    im = cb.build_figure(d["spec"])
    crop, meta = cb.finish(im, design_id, {"label": d["label"], "role": d["role"], "description": d["description"]})
    return crop, meta
