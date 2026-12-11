"""Headless Blender 5.3 blockout for S1E01 sc03 (story scenes 10-15: Menaka and Viswamitra to the voice from heaven).

Usage (from anywhere; the script reads shots.json from its own folder):

    blender -b -P blockout_sc03.py -- --render
    blender -b -P blockout_sc03.py -- --save                 # also save sc03/blockout/blockout_sc03.blend
    blender -b -P blockout_sc03.py -- --render --samples 4 --res 50 --only H04,H07

What it builds (proxy geometry only, metres, same scale and naming habits as world/hermitage/build_hermitage.py):
  * one proxy set per location, each on its own X offset so sets never overlap:
    city_gate, forest_road, river_bank, hermitage (Kanwa's asylum), court_hall (Dushmanta's court),
    sky (Indra's heaven, flashback), vyasa_hermitage (sc01 layout: Vyasa -X, Ganesha +X, altar at centre)
  * grey capsule proxies for every tagged character, per set anchor, shown only during the shots that use them
  * one camera per shot (CAM_<id>_<panel>) with the shot's lens_mm, a TrackTo target, and its camera_move keyframed
    over dur*24 frames
  * the bible light rig: warm gold sun key #FFC27A, cool blue fill #3E5A86, ambient world #7F93B8
  * scene frame range = whole folder, one timeline marker per shot (named by shot id, bound to its camera)
  * with --render: one low-sample EEVEE still per shot (middle frame) to sc03/blockout/<id>_<panel>.png

Screen direction: cameras look along +Y by default, so -X is frame LEFT. Kanwa's hut and Shakuntala sit on +X (RIGHT),
Dushmanta enters from -X (LEFT); in the court Shakuntala stands at -X (LEFT) and the throne is at +X (RIGHT).
Layout v1 (2026-12-11) ran it in the `bpy` 5.3.1 wheel: it builds; its EEVEE `--render` needs a GPU, so layout_sc03.py
renders the same scene with Cycles on the CPU and moves a few marks and props (see layout.md).
"""
import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
FPS = 24

# --------------------------------------------------------------------------------------------------- arguments
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def _arg(name, default=None, cast=str):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return cast(argv[i + 1])
    return default


DO_RENDER = "--render" in argv
DO_SAVE = "--save" in argv
SAMPLES = _arg("--samples", 8, int)
RES_PCT = _arg("--res", 50, int)
ONLY = set(filter(None, (_arg("--only", "") or "").split(",")))
OUT_DIR = HERE / "blockout"

DATA = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
SHOTS = DATA["shots"]


# --------------------------------------------------------------------------------------------------- helpers
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


GOLD_KEY = hex_rgb("FFC27A")
BLUE_FILL = hex_rgb("3E5A86")
AMBIENT = hex_rgb("7F93B8")

_MATS = {}


def mat(name, hexcol, emit=0.0):
    key = (name, hexcol, emit)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(f"BLK_{name}")
    try:
        m.use_nodes = True  # always on (and deprecated) in Blender 5.x; needed on older builds
    except AttributeError:
        pass
    col = hex_rgb(hexcol) + (1.0,)
    bsdf = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
    if bsdf:
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Roughness"].default_value = 0.85
        if emit > 0:
            for nm in ("Emission Color", "Emission"):
                if nm in bsdf.inputs:
                    bsdf.inputs[nm].default_value = col
                    break
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = col
    _MATS[key] = m
    return m


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def _finish(obj, name, col, material):
    obj.name = name
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    if material is not None:
        obj.data.materials.clear()
        obj.data.materials.append(material)
    return obj


def box(name, col, loc, size, material, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=(0, 0, math.radians(rot_z)))
    o = bpy.context.active_object
    o.scale = size
    return _finish(o, name, col, material)


def cyl(name, col, loc, r, h, material, verts=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    return _finish(bpy.context.active_object, name, col, material)


def cone(name, col, loc, r, h, material, verts=4, rot_z=45.0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2),
                                    rotation=(0, 0, math.radians(rot_z)))
    return _finish(bpy.context.active_object, name, col, material)


def ball(name, col, loc, r, material, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    return _finish(bpy.context.active_object, name, col, material)


def plane(name, col, loc, sx, sy, material):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.scale = (sx, sy, 1.0)
    return _finish(o, name, col, material)


def tree(name, col, loc, h=6.0, crown=2.4, leaf="3F6B3A"):
    cyl(f"{name}_Trunk", col, loc, 0.3, h * 0.65, mat("bark", "5A4632"))
    ball(f"{name}_Crown", col, (loc[0], loc[1], loc[2] + h * 0.75), crown, mat(f"leaf_{leaf}", leaf), sub=1)


def hut(name, col, loc, rot=0.0):
    box(f"{name}_Walls", col, (loc[0], loc[1], 1.1), (3.0, 3.0, 2.2), mat("mud_wall", "9C7A55"), rot)
    cone(f"{name}_KusaRoof", col, (loc[0], loc[1], 2.2), 2.6, 1.7, mat("kusa_thatch", "B89A5A"), 4, 45 + rot)
    box(f"{name}_Doorway", col, (loc[0], loc[1] - 1.51, 0.85), (0.9, 0.05, 1.7), mat("doorway_dark", "1E1812"), rot)


def fire_altar(name, col, loc):
    for i, (w, h) in enumerate(((1.2, 0.15), (0.9, 0.15), (0.6, 0.15))):
        box(f"{name}_Step{i + 1}", col, (loc[0], loc[1], 0.075 + i * 0.15), (w, w, h), mat("earth_altar", "8A5A3A"))
    ball(f"{name}_Flame", col, (loc[0], loc[1], 0.6), 0.18, mat("flame", "FFB347", emit=6.0), sub=1)


def person(name, col, loc, height=1.75, facing=-90.0, hexcol="9A9A9A"):
    """Capsule proxy: body cylinder, head sphere, nose box showing which way it faces (degrees; 0 = +X, -90 = camera)."""
    head_r = height * 0.065
    body_h = height - head_r * 2
    body = cyl(name, col, loc, height * 0.13, body_h, mat(f"proxy_{hexcol}", hexcol))
    head = ball(f"{name}_Head", col, (loc[0], loc[1], loc[2] + body_h + head_r), head_r, mat(f"proxy_{hexcol}", hexcol))
    a = math.radians(facing)
    nose = box(f"{name}_Nose", col, (loc[0] + math.cos(a) * head_r, loc[1] + math.sin(a) * head_r,
                                     loc[2] + body_h + head_r), (head_r * 0.6, head_r * 0.6, head_r * 0.4),
               mat("proxy_nose", "C04A2A"), facing)
    bpy.context.view_layer.update()
    head.parent = body
    head.matrix_parent_inverse = body.matrix_world.inverted()
    nose.parent = body
    nose.matrix_parent_inverse = body.matrix_world.inverted()
    return body


def animal(name, col, loc, length=1.8, height=1.0, facing=0.0, hexcol="A8884A"):
    body = box(name, col, (loc[0], loc[1], loc[2] + height * 0.6), (length, length * 0.35, height * 0.55),
               mat(f"animal_{hexcol}", hexcol), facing)
    a = math.radians(facing)
    head = ball(f"{name}_Head", col, (loc[0] + math.cos(a) * length * 0.6, loc[1] + math.sin(a) * length * 0.6,
                                      loc[2] + height * 0.9), height * 0.22, mat(f"animal_{hexcol}", hexcol), sub=1)
    bpy.context.view_layer.update()
    head.parent = body
    head.matrix_parent_inverse = body.matrix_world.inverted()
    return body


CHAR_LOOK = {  # height (m) and proxy colour per tag; heights are blockout guesses, see each passport's Rig spec
    "@dushmanta": (1.85, "B0503C"), "@shakuntala": (1.65, "D8C49A"), "@kanwa": (1.70, "E2DED2"),
    "@bharata_boy": (1.15, "C89A5A"), "@menaka": (1.70, "F2F0EA"), "@viswamitra": (1.78, "A87A4A"),
    "@vyasa": (1.75, "C8B89A"), "@ganesha": (1.60, "D88A3A"),
}

# --------------------------------------------------------------------------------------------------- sets
# Each set: X offset, builder, anchors. Anchor = camera target (local), default azimuth (degrees from target to
# camera, -90 = camera on -Y looking +Y), character marks {tag: (x, y, facing_deg)} and extras [(x, y, facing, h)].
SETS = {
    "city_gate": {"origin": (0.0, 0.0, 0.0), "anchors": {
        "column": {"target": (0.0, 6.0, 2.5), "az": -90,
                   "chars": {"@dushmanta": (0.0, 6.0, 0.0)},
                   "extras": [(x, y, 0.0, 1.75) for x in (-12, -8, -4, 4, 8, 12) for y in (4.0, 8.0)]},
    }},
    "forest_road": {"origin": (300.0, 0.0, 0.0), "anchors": {
        "chariot": {"target": (0.0, 0.0, 1.8), "az": -90, "chars": {"@dushmanta": (0.0, 0.0, 0.0)}, "extras": []},
        "far_road": {"target": (0.0, 30.0, 1.0), "az": -90,
                     "chars": {"@shakuntala": (0.6, 30.0, 0.0), "@bharata_boy": (1.2, 30.0, 0.0)},
                     "extras": [(-1.0, 30.0, 0.0, 1.72), (-0.2, 30.0, 0.0, 1.70)]},
        "hunt": {"target": (4.0, 6.0, 1.6), "az": -90, "chars": {"@dushmanta": (-4.0, 2.0, 0.0)}, "extras": []},
    }},
    "river_bank": {"origin": (600.0, 0.0, 0.0), "anchors": {
        "malini": {"target": (0.0, 8.0, 0.5), "az": -90, "chars": {}, "extras": []},
        "tapas_rock": {"target": (0.0, 2.0, 1.4), "az": -90,
                       "chars": {"@viswamitra": (0.0, 2.0, -90.0), "@menaka": (-2.2, 0.4, 20.0)}, "extras": []},
        "valley": {"target": (0.0, 40.0, 4.0), "az": -90,
                   "chars": {"@menaka": (-0.8, 40.0, -90.0), "@viswamitra": (0.8, 40.0, -90.0)}, "extras": []},
        "baby_spot": {"target": (0.0, 0.0, 0.35), "az": -90,
                      "chars": {"@menaka": (-0.7, 0.3, 0.0), "@kanwa": (0.6, 0.9, -120.0)}, "extras": []},
    }},
    "hermitage": {"origin": (900.0, 0.0, 0.0), "anchors": {
        "forest_edge": {"target": (0.0, 12.0, 2.0), "az": -90, "chars": {}, "extras": [(-0.8, 0.0, 90.0, 1.75)]},
        "forest_gate": {"target": (-14.0, -6.0, 1.6), "az": -90, "chars": {"@dushmanta": (-14.0, -6.0, -90.0)},
                        "extras": [(-12.8, -5.6, 180.0, 1.72)]},
        "asylum_path": {"target": (-6.0, -2.0, 1.5), "az": -150,
                        "chars": {"@dushmanta": (-6.0, -2.0, 0.0), "@shakuntala": (2.4, -0.4, 180.0)},
                        "extras": [(-7.2, -2.6, 0.0, 1.72), (-7.2, -1.4, 0.0, 1.70), (-3.0, 1.5, -90.0, 1.2),
                                   (-2.0, 1.8, -90.0, 1.2)]},
        "kanwa_hut": {"target": (0.6, 0.0, 1.3), "az": -90,
                      # layout v1: Dushmanta 0.9 m closer to her (was -0.9); Kanwa out of the hut wall (was 2.2, 0.6)
                      "chars": {"@dushmanta": (0.0, 0.0, 0.0), "@shakuntala": (1.0, 0.0, 180.0),
                                "@kanwa": (2.2, -0.5, 180.0),
                                "@bharata_boy": (1.6, -0.9, 180.0)}, "extras": []},
        # layout v1 anchors: V15 (Kanwa at the hut door, Shakuntala in the doorway), V19 (Kanwa LEFT, Shakuntala
        # RIGHT as the card asks, the boy at the right edge, two disciples behind), V17 (the boy rides the lion)
        "hut_door": {"target": (2.8, -0.4, 1.3), "az": -100,
                     "chars": {"@kanwa": (2.3, -0.9, 30.0), "@shakuntala": (3.4, -0.15, -110.0)}, "extras": []},
        "hut_yard": {"target": (0.9, -0.6, 1.3), "az": -90,
                     "chars": {"@kanwa": (0.2, -0.6, 0.0), "@shakuntala": (1.4, -0.6, 180.0),
                               "@bharata_boy": (2.0, -0.9, 180.0)},
                     "extras": [(0.4, 1.0, -90.0, 1.72), (1.2, 1.2, -90.0, 1.70)]},
        "lion_ride": {"target": (-4.0, 4.0, 1.2), "az": -90, "chars": {"@bharata_boy": (-4.0, 4.0, 0.0)}, "extras": []},
        "clearing": {"target": (-4.0, 4.0, 1.0), "az": -90,
                     "chars": {"@bharata_boy": (-4.0, 4.0, 0.0), "@kanwa": (-1.6, 3.4, 180.0)},
                     "extras": [(-6.0, 6.0, -60.0, 1.70), (-2.4, 6.2, -120.0, 1.70)]},
    }},
    "court_hall": {"origin": (1200.0, 0.0, 0.0), "anchors": {
        "aisle": {"target": (-3.0, 0.0, 1.5), "az": -60,
                  "chars": {"@shakuntala": (-3.0, 0.0, 0.0), "@bharata_boy": (-2.6, -0.5, 0.0),
                            "@dushmanta": (8.0, 0.0, 180.0)}, "extras": []},  # layout v1: seated on the throne
        "throne": {"target": (8.0, 0.0, 1.6), "az": -120,
                   "chars": {"@dushmanta": (8.0, 0.0, 180.0), "@bharata_boy": (6.4, 0.0, 180.0)}, "extras": []},
        "doors": {"target": (-6.0, 0.0, 1.4), "az": -90,
                  "chars": {"@shakuntala": (-6.6, 0.0, 0.0), "@bharata_boy": (-6.0, -0.2, 180.0),
                            "@dushmanta": (-5.2, 0.0, 180.0)}, "extras": []},
    }},
    "sky": {"origin": (1500.0, 0.0, 0.0), "anchors": {
        "heaven": {"target": (0.0, 40.0, 30.0), "az": -90, "chars": {}, "extras": []},
    }},
    "vyasa_hermitage": {"origin": (1800.0, 0.0, 0.0), "anchors": {
        "scribe": {"target": (0.0, 0.2, 0.6), "az": -90,
                   "chars": {"@vyasa": (-1.45, 0.08, -60.0), "@ganesha": (1.45, 0.08, -120.0)}, "extras": []},
    }},
}

# Seated figures (sc01 scribes, Viswamitra in tapas) are shortened so the head sits at about 0.9-1.0 m.
SEATED = {("vyasa_hermitage", "@vyasa"), ("vyasa_hermitage", "@ganesha"), ("river_bank", "@viswamitra"),
          ("court_hall", "@dushmanta")}
# Layout v1: seat height (m) under a seated figure, per (set, anchor, tag). Viswamitra sits on the tapas rock;
# Dushmanta sits on the throne (dais 0.6 m) in the court shots that put him on it. Others stand on the ground.
SEAT_Z = {("river_bank", "tapas_rock", "@viswamitra"): 0.6, ("court_hall", "aisle", "@dushmanta"): 0.6,
          ("court_hall", "throne", "@dushmanta"): 0.6, ("hermitage", "lion_ride", "@bharata_boy"): 0.75}
# Layout v1: in the doors anchor Dushmanta has come down from the throne and stands.
STANDING = {("court_hall", "doors", "@dushmanta")}


def seated(bset, at, tag):
    return (bset, tag) in SEATED and (bset, at, tag) not in STANDING

# Story props and animals that must appear only in some shots (object-name prefix -> shot panels).
SHOW_ONLY = {
    "Vulture_": {"ring_of_birds", "kanwa_finds_her"},
    "Tiger_InShadow": {"ring_of_birds"},
    "Lioness_InShadow": {"ring_of_birds"},
    "Baby_Bundle": {"left_on_the_bank", "ring_of_birds", "kanwa_finds_her"},
    "Tapas_HeatRing": {"blazing_tapas", "the_wind_takes_the_veil", "the_sage_opens_his_eyes"},
    "Lion_Ridden": {"subduer_of_all"},  # layout v1: in V18 the boy stands where the lion was
    "Tiger_Tethered": {"subduer_of_all", "named_sarvadamana"},
    "Buffalo_Tethered": {"subduer_of_all"},
    "YoungElephant_Tethered": {"subduer_of_all"},
    "Herd_Deer_": {"the_hunt"},
    "Lion_Fleeing": {"the_hunt"},
    "WildElephant_Fleeing": {"the_hunt"},
    "Elephant_Proxy": {"city_sends_off_king"},
}

# Court-wide symmetric frames (V21, V30, V34 look down the aisle at the throne).
SYMMETRIC_AISLE = {"court_of_the_king", "voice_from_the_sky", "bharata_installed"}


def build_city_gate(col, o):
    plane("City_Road", col, (o[0], o[1] + 6, 0), 60, 20, mat("road_dust", "B89A6A"))
    for sx in (-1, 1):
        box(f"Gate_Tower_{'L' if sx < 0 else 'R'}", col, (o[0] + sx * 5, o[1] + 14, 5), (3, 3, 10), mat("lime_wall", "D8CDB4"))
        for i in range(4):
            box(f"Mansion_{sx}_{i}", col, (o[0] + sx * (10 + i * 6), o[1] + 16 + i * 2, 4), (5, 5, 8), mat("lime_wall", "D8CDB4"))
            box(f"Terrace_{sx}_{i}", col, (o[0] + sx * (10 + i * 6), o[1] + 13.2, 8.2), (5, 1, 0.3), mat("timber", "6E4B2E"))
    box("Gate_Lintel", col, (o[0], o[1] + 14, 10.5), (13, 3, 1.2), mat("timber", "6E4B2E"))
    box("Elephant_Proxy", col, (o[0], o[1] + 6, 1.6), (3.0, 1.4, 2.6), mat("elephant", "7A7470"))


def build_forest_road(col, o):
    plane("Forest_Ground", col, (o[0], o[1] + 20, 0), 120, 120, mat("dry_earth", "A27E52"))
    plane("Hunt_Road", col, (o[0], o[1] + 20, 0.01), 5, 90, mat("road_dust", "C2A174"))
    for i, (x, y) in enumerate(((-9, 6), (8, 10), (-14, 22), (12, 30), (-6, 40), (16, 48), (-18, 12), (20, 16))):
        tree(f"Vilwa_{i}", col, (o[0] + x, o[1] + y, 0), h=7.0, crown=2.6, leaf="6B7A3A")
    for i, (x, y, r) in enumerate(((-5, 14, 0.8), (6, 20, 1.1), (-10, 32, 1.4), (4, 4, 0.6))):
        ball(f"StoneBlock_{i}", col, (o[0] + x, o[1] + y, r * 0.5), r, mat("stone", "8C8272"), sub=1)
    box("Cliff_Far", col, (o[0], o[1] + 70, 10), (100, 8, 20), mat("cliff", "8A6E52"))
    box("Chariot_Proxy", col, (o[0], o[1], 0.7), (1.4, 1.2, 1.2), mat("chariot_wood", "7A5230"))
    for i, (x, y, h) in enumerate(((10, 8, 1.0), (12, 9, 1.0), (14, 7, 1.0))):
        animal(f"Herd_Deer_{i}", col, (o[0] + x, o[1] + y, 0), 1.4, 1.0, 20.0, "B08850")
    animal("Lion_Fleeing", col, (o[0] + 8, o[1] + 12, 0), 2.0, 1.1, 30.0, "C8A050")
    animal("WildElephant_Fleeing", col, (o[0] + 16, o[1] + 14, 0), 3.4, 3.0, 20.0, "7A7470")


def build_river_bank(col, o):
    plane("Bank_Grass", col, (o[0], o[1] - 5, 0), 80, 30, mat("grass", "5E7A3E"))
    plane("Malini_Water", col, (o[0], o[1] + 12, -0.05), 80, 14, mat("river_water", "5C8AA8"))
    plane("Valley_Floor", col, (o[0], o[1] + 40, 0), 80, 30, mat("grass", "5E7A3E"))
    box("Himavat_Ridge_L", col, (o[0] - 40, o[1] + 60, 20), (30, 20, 40), mat("mountain", "6A6E7A"))
    box("Himavat_Ridge_R", col, (o[0] + 40, o[1] + 60, 24), (30, 20, 48), mat("mountain", "6A6E7A"))
    box("Tapas_Rock", col, (o[0], o[1] + 2.0, 0.3), (2.0, 1.6, 0.6), mat("stone", "8C8272"))
    # layout v1: a ring of heat round the sage (was a solid 1.1 m ball that hid him in V02 and filled V04's frame)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=0.05, location=(o[0], o[1] + 2.0, 0.75))
    _finish(bpy.context.active_object, "Tapas_HeatRing", col, mat("tapas_fire", "FFB02E", emit=3.0))
    box("Baby_Bundle", col, (o[0], o[1], 0.08), (0.45, 0.25, 0.16), mat("white_cloth", "F2F0EA"))
    for i in range(7):
        a = math.radians(i * 360 / 7)
        animal(f"Vulture_{i}", col, (o[0] + math.cos(a) * 1.6, o[1] + math.sin(a) * 1.6, 0), 0.7, 0.9,
               math.degrees(a) + 180, "3A3430")
    animal("Tiger_InShadow", col, (o[0] - 9, o[1] + 4, 0), 2.2, 1.1, 0.0, "C8782A")
    animal("Lioness_InShadow", col, (o[0] + 9, o[1] + 3, 0), 2.0, 1.1, 180.0, "C8A050")
    for i, (x, y) in enumerate(((-6, 2), (6, 1), (-12, -2), (11, -3))):
        tree(f"Bank_Tree_{i}", col, (o[0] + x, o[1] + y, 0), h=8.0, crown=3.0)


def build_hermitage(col, o):
    plane("Asylum_Ground", col, (o[0], o[1], 0), 70, 50, mat("grass", "5E7A3E"))
    plane("Flower_Carpet", col, (o[0] - 4, o[1] - 1, 0.01), 14, 4, mat("petals", "E8B4B8"))
    plane("Malini_Water", col, (o[0], o[1] + 16, -0.05), 70, 10, mat("river_water", "5C8AA8"))
    plane("Bare_Plain", col, (o[0] - 30, o[1] - 10, 0.005), 20, 20, mat("dry_earth", "C2A174"))
    hut("Kanwa_Hut", col, (o[0] + 3.4, o[1] + 1.6, 0))
    hut("Hut_West", col, (o[0] - 9.0, o[1] + 4.0, 0), 15)
    hut("Hut_FireChamber", col, (o[0] - 3.0, o[1] + 7.0, 0), -10)
    fire_altar("Kanwa_HomaAltar", col, (o[0] + 3.2, o[1] - 2.4, 0))  # layout v1: was (1.6, -1.2), on the boy's mark
    fire_altar("Asylum_HomaAltar", col, (o[0] - 8.0, o[1] + 0.5, 0))  # layout v1: was (-3.4, 1.2), in V17's sightline
    box("Grass_Seat", col, (o[0] - 0.9, o[1] + 0.3, 0.03), (0.8, 0.6, 0.06), mat("kusa_mat", "C8B074"))
    box("Low_Stool", col, (o[0] + 1.0, o[1] + 0.3, 0.2), (0.5, 0.4, 0.4), mat("timber", "6E4B2E"))
    for i, (x, y) in enumerate(((-12, -6), (-16, -2), (-12, 10), (8, 8), (12, -4), (-20, 6), (6, -9), (16, 6))):
        tree(f"Flowering_Tree_{i}", col, (o[0] + x, o[1] + y, 0), h=9.0, crown=3.2, leaf="4E7A44")
    for i, (x, y) in enumerate(((-14.5, -3.0), (-15.5, -2.2))):
        box(f"Forest_Gate_Post_{i}", col, (o[0] + x, o[1] + y, 1.2), (0.25, 0.25, 2.4), mat("timber", "6E4B2E"))
    animal("Chital_Deer", col, (o[0] + 6, o[1] + 10, 0), 1.3, 1.0, 200.0, "B08850")
    # Scene 13 beasts, tethered near trees in the clearing
    animal("Lion_Ridden", col, (o[0] - 4.0, o[1] + 4.0, 0), 2.0, 1.1, 0.0, "C8A050")
    animal("Tiger_Tethered", col, (o[0] - 7.0, o[1] + 6.4, 0), 2.2, 1.1, 90.0, "C8782A")
    animal("Buffalo_Tethered", col, (o[0] - 9.0, o[1] + 7.0, 0), 2.4, 1.5, 60.0, "3A3632")
    animal("YoungElephant_Tethered", col, (o[0] - 1.0, o[1] + 8.0, 0), 2.6, 2.2, 120.0, "7A7470")


def build_court_hall(col, o):
    plane("Court_Floor", col, (o[0] + 1, o[1], 0), 30, 16, mat("timber_floor", "6E4B2E"))
    plane("Court_Aisle_Rug", col, (o[0] + 1, o[1], 0.01), 22, 2.2, mat("red_cotton", "8E2E22"))
    for i in range(6):
        x = o[0] - 8 + i * 3.4
        for sy in (-1, 1):
            cyl(f"Pillar_{i}_{'S' if sy < 0 else 'N'}", col, (x, o[1] + sy * 4.2, 0), 0.32, 6.0, mat("timber", "6E4B2E"))
            box(f"PillarFooting_{i}_{sy}", col, (x, o[1] + sy * 4.2, 0.2), (0.9, 0.9, 0.4), mat("stone", "8C8272"))
            cyl(f"LampPillar_{i}_{sy}", col, (x + 1.7, o[1] + sy * 3.4, 0), 0.06, 1.6, mat("copper", "B06A3A"))
            ball(f"LampFlame_{i}_{sy}", col, (x + 1.7, o[1] + sy * 3.4, 1.68), 0.06, mat("flame", "FFB347", emit=8.0), 1)
            for k in range(3):
                person(f"Courtier_{i}_{sy}_{k}", col, (x + 0.8, o[1] + sy * (5.2 + k * 0.9), 0), 1.0, -sy * 90.0, "7A7A82")
    for i in range(8):
        box(f"RoofBeam_{i}", col, (o[0] + 1, o[1] - 5.6 + i * 1.6, 6.3), (22, 0.3, 0.3), mat("timber", "6E4B2E"))
    box("Throne_Dais", col, (o[0] + 8.4, o[1], 0.3), (3.4, 4.0, 0.6), mat("timber", "6E4B2E"))
    box("Throne_Seat", col, (o[0] + 8.6, o[1], 1.0), (1.2, 1.4, 0.8), mat("throne_wood", "5A3A22"))
    box("Throne_Back", col, (o[0] + 9.2, o[1], 1.8), (0.2, 1.4, 1.6), mat("throne_wood", "5A3A22"))
    box("Great_Door_L", col, (o[0] - 10.2, o[1] - 1.1, 2.0), (0.2, 2.0, 4.0), mat("timber", "6E4B2E"))
    box("Great_Door_R", col, (o[0] - 10.2, o[1] + 1.1, 2.0), (0.2, 2.0, 4.0), mat("timber", "6E4B2E"))
    box("Wall_Back", col, (o[0] + 11.5, o[1], 3.0), (0.4, 16, 6), mat("lime_wall", "D8CDB4"))


def build_sky(col, o):
    plane("Valley_Below", col, (o[0], o[1] + 40, 0), 200, 200, mat("grass", "5E7A3E"))
    cyl("Tapas_Column", col, (o[0], o[1] + 40, 0), 1.2, 60, mat("tapas_fire", "FFB02E", emit=4.0))
    for i, (x, y, z, r) in enumerate(((-14, 60, 55, 9), (10, 62, 58, 11), (0, 70, 62, 14), (22, 66, 52, 8))):
        ball(f"Cloud_{i}", col, (o[0] + x, o[1] + y, z), r, mat("cloud", "F4E6C8"), sub=2)
    box("CloudPalace_Indra", col, (o[0], o[1] + 66, 70), (16, 10, 8), mat("cloud_gold", "D9A21B"))


def build_vyasa_hermitage(col, o):
    plane("Hermitage_Bank", col, (o[0], o[1], 0), 30, 20, mat("grass", "5E7A3E"))
    plane("Malini_Water", col, (o[0], o[1] + 8, -0.05), 30, 6, mat("river_water", "5C8AA8"))
    hut("Ashram_KusaHut", col, (o[0] - 4.9, o[1] - 2.0, 0), -35)
    fire_altar("Homa_Kunda", col, (o[0], o[1] + 0.35, 0))
    for side, x in (("Vyasa", -1.45), ("Ganesha", 1.45)):
        box(f"Mat_Kusa_{side}", col, (o[0] + x, o[1] + 0.08, 0.015), (1.0, 0.8, 0.03), mat("kusa_mat", "C8B074"))
    box("Ganesha_ScribeBoard", col, (o[0] + 0.96, o[1] - 0.24, 0.06), (0.6, 0.35, 0.05), mat("timber", "6E4B2E"))
    ball("Open_Diya_Flame", col, (o[0] + 0.48, o[1] - 0.68, 0.1), 0.04, mat("flame", "FFB347", emit=10.0), 1)
    tree("Ancient_Banyan", col, (o[0] - 5.2, o[1] + 5.2, 0), h=10.0, crown=5.0)


BUILDERS = {"city_gate": build_city_gate, "forest_road": build_forest_road, "river_bank": build_river_bank,
            "hermitage": build_hermitage, "court_hall": build_court_hall, "sky": build_sky,
            "vyasa_hermitage": build_vyasa_hermitage}

# Framing: visible frame height (m) at the subject for each shot_type, and camera elevation (degrees).
FRAME_H = {"hero_closeup": 0.5, "insert": 0.35, "medium": 1.4, "two_shot": 1.8, "over_shoulder": 1.3, "action": 4.5,
           "wide_action": 5.5, "wide": 6.5, "sacred": 6.0, "crowd": 14.0, "establishing_wide": 34.0, "water": 9.0,
           "sky": 70.0}
ELEV = {"hero_closeup": 2, "insert": 35, "medium": 3, "two_shot": 4, "over_shoulder": 6, "action": 4, "wide_action": 5,
        "wide": 9, "sacred": 3, "crowd": 14, "establishing_wide": 16, "water": 5, "sky": -20}
SENSOR_H = 24.0  # 36x24 full-frame back, matching build_hermitage.py (sensor_width 36)


# --------------------------------------------------------------------------------------------------- scene setup
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"S1E01_sc03_blockout"
    scene.render.fps = FPS
    return scene


def setup_engine(scene):
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    try:
        scene.eevee.taa_render_samples = SAMPLES
    except AttributeError:
        pass
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = RES_PCT
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        pass


def setup_lights(col):
    """studio/bible.md web-series look: warm gold key #FFC27A, cool blue fill #3E5A86, ambient #7F93B8."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("S1E01_sc03_BlockoutWorld")
    scene.world = world
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = world.node_tree.nodes.get("Background") if world.node_tree else None
    if bg:
        bg.inputs["Color"].default_value = AMBIENT + (1.0,)
        bg.inputs["Strength"].default_value = 0.35
    world.color = AMBIENT

    key_d = bpy.data.lights.new("Sun_GoldKey", type="SUN")
    key_d.color = GOLD_KEY
    key_d.energy = 3.2
    key_d.angle = math.radians(3.0)
    key = bpy.data.objects.new("Sun_GoldKey", key_d)
    key.rotation_euler = (math.radians(58), 0.0, math.radians(135))  # low-ish sun from frame right, behind camera side
    col.objects.link(key)

    fill_d = bpy.data.lights.new("Sun_BlueFill", type="SUN")
    fill_d.color = BLUE_FILL
    fill_d.energy = 0.9
    try:
        fill_d.use_shadow = False
    except AttributeError:
        pass
    fill = bpy.data.objects.new("Sun_BlueFill", fill_d)
    fill.rotation_euler = (math.radians(50), 0.0, math.radians(-60))  # opposite side: shadows lean blue
    col.objects.link(fill)


# --------------------------------------------------------------------------------------------------- cameras
def set_visibility(obj, ranges, total_frames):
    """Key hide_render/hide_viewport so obj shows only inside the given (start, end) frame ranges."""
    ranges = sorted(ranges)
    merged = []
    for a, b in ranges:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    objs = [obj] + list(obj.children)
    for o in objs:
        o.hide_render = True
        o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=0)
        o.keyframe_insert("hide_viewport", frame=0)
        for a, b in merged:
            o.hide_render = False
            o.hide_viewport = False
            o.keyframe_insert("hide_render", frame=a)
            o.keyframe_insert("hide_viewport", frame=a)
            if b + 1 <= total_frames:
                o.hide_render = True
                o.hide_viewport = True
                o.keyframe_insert("hide_render", frame=b + 1)
                o.keyframe_insert("hide_viewport", frame=b + 1)


def camera_path(shot, target, az_deg):
    """Return (cam_start, cam_end, tgt_start, tgt_end) world vectors for the shot's camera_move."""
    st = shot.get("shot_type", "medium")
    lens = float(shot.get("lens_mm", 35))
    dist = lens * FRAME_H.get(st, 3.0) / SENSOR_H
    elev = math.radians(ELEV.get(st, 5))
    az = math.radians(az_deg)
    t = Vector(target)

    def place(d, a, e, tgt):
        return tgt + Vector((math.cos(a) * math.cos(e) * d, math.sin(a) * math.cos(e) * d, math.sin(e) * d))

    move = (shot.get("camera_move") or "locked").lower()
    c0 = place(dist, az, elev, t)
    c1, t0, t1 = c0.copy(), t.copy(), t.copy()
    side = Vector((-math.sin(az), math.cos(az), 0.0))  # screen-right direction for this azimuth
    if "push" in move:
        c1 = place(dist * 0.82, az, elev, t)
    elif "pull" in move:
        c0 = place(dist * 0.8, az, elev, t)
        c1 = place(dist * 1.2, az, elev, t)
    elif "crane down" in move:
        c0 = place(dist, az, elev, t) + Vector((0, 0, dist * 0.45))
        t0 = t + Vector((0, 0, dist * 0.2))
    elif "crane up" in move:
        t1 = t + Vector((0, 0, 4.0))
        c1 = c0 + Vector((0, 0, 1.2))
    elif "tilt up" in move:
        t1 = t + Vector((0, 0, dist * 0.6))
    elif "whip" in move:
        t0 = t - side * dist * 0.5
        t1 = t + side * dist * 0.5
    elif "arc" in move:
        c0 = place(dist, az - math.radians(25), elev, t)
        c1 = place(dist, az + math.radians(25), elev, t)
    elif "track" in move or "steadicam" in move or "follow" in move:
        c1 = c0 + side * dist * 0.35
        t1 = t + side * dist * 0.35
    return c0, c1, t0, t1


def add_shot_camera(col, shot, frame_start, frame_end):
    bset = shot["blockout"]["set"]
    anchor = SETS[bset]["anchors"][shot["blockout"]["at"]]
    o = Vector(SETS[bset]["origin"])
    target = Vector(anchor["target"]) + o
    az = anchor["az"]
    st = shot.get("shot_type")
    chars = shot.get("chars", [])
    focus = chars[0] if chars and chars[0] in anchor["chars"] else None
    if focus and st in ("hero_closeup", "medium", "over_shoulder", "insert"):
        x, y, facing = anchor["chars"][focus]
        h = CHAR_LOOK.get(focus, (1.75, ""))[0] * (0.55 if seated(bset, shot["blockout"]["at"], focus) else 1.0)
        z0 = SEAT_Z.get((bset, shot["blockout"]["at"], focus), 0.0)
        target = o + Vector((x, y, z0 + h * (0.93 if st == "hero_closeup" else 0.75)))
        az = -60 if math.cos(math.radians(facing)) > 0.3 else (-120 if math.cos(math.radians(facing)) < -0.3 else -90)
    elif len([c for c in chars if c in anchor["chars"]]) >= 2 and st in ("two_shot",):
        pts = [Vector(anchor["chars"][c][:2]) for c in chars if c in anchor["chars"]][:2]
        mid = (pts[0] + pts[1]) / 2
        target = o + Vector((mid.x, mid.y, 1.35))
    if bset == "court_hall" and shot.get("panel") in SYMMETRIC_AISLE:
        target = o + Vector((7.5, 0.0, 2.0))
        az = 180  # camera down the aisle from the doors, throne centred
    c0, c1, t0, t1 = camera_path(shot, target, az)
    if bset == "court_hall" and shot.get("panel") in SYMMETRIC_AISLE:
        dz = c1.z - c0.z  # keep a crane move, lower the start to eye height
        c0.z = min(c0.z, 1.6)
        c1.z = c0.z + dz
        if shot.get("shot_type") == "crowd":
            c0.x = c1.x = o.x - 9.5  # inside the great doors
    if bset == "sky":
        c0.z = max(c0.z, 4.0)
        c1.z = max(c1.z, 4.0)

    name = f"CAM_{shot['id']}_{shot.get('panel', '')}"
    cam_d = bpy.data.cameras.new(name)
    cam_d.lens = float(shot.get("lens_mm", 35))
    cam_d.sensor_width = 36.0
    cam_d.clip_end = 2000.0
    cam = bpy.data.objects.new(name, cam_d)
    col.objects.link(cam)
    tgt = bpy.data.objects.new(f"{name}_Target", None)
    col.objects.link(tgt)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"

    for obj, a, b in ((cam, c0, c1), (tgt, t0, t1)):
        obj.location = a
        obj.keyframe_insert("location", frame=frame_start)
        obj.location = b
        obj.keyframe_insert("location", frame=frame_end)
    cam["shot_id"] = shot["id"]
    cam["camera_move"] = shot.get("camera_move", "")
    cam["route"] = shot.get("route", "")
    return cam


# --------------------------------------------------------------------------------------------------- main
def main():
    scene = reset_scene()
    setup_engine(scene)
    c_sets = collection("01_Sets_Proxy")
    c_cast = collection("02_Cast_Proxies")
    c_rig = collection("03_BibleLighting_Cameras")
    setup_lights(c_rig)

    # shot timing
    timing = []
    f = 1
    for s in SHOTS:
        n = int(round(s["dur"] * FPS))
        timing.append((s, f, f + n - 1))
        f += n
    total = f - 1
    scene.frame_start = 1
    scene.frame_end = total

    # sets used by this folder
    used = sorted({s["blockout"]["set"] for s in SHOTS})
    for name in used:
        sc = collection(f"SET_{name}", c_sets)
        BUILDERS[name](sc, SETS[name]["origin"])

    # character proxies per (set, anchor, tag), visible only in the shots that use them
    vis = {}
    extras_vis = {}
    for s, a, b in timing:
        bset, at = s["blockout"]["set"], s["blockout"]["at"]
        anchor = SETS[bset]["anchors"][at]
        for tag in s.get("chars", []):
            if tag in anchor["chars"]:
                vis.setdefault((bset, at, tag), []).append((a, b))
        extras_vis.setdefault((bset, at), []).append((a, b))
    for (bset, at, tag), ranges in vis.items():
        x, y, facing = SETS[bset]["anchors"][at]["chars"][tag]
        o = SETS[bset]["origin"]
        h, colr = CHAR_LOOK.get(tag, (1.75, "9A9A9A"))
        if seated(bset, at, tag):
            h *= 0.55
        body = person(f"PROXY_{bset}_{at}_{tag.lstrip('@')}", c_cast, (o[0] + x, o[1] + y, SEAT_Z.get((bset, at, tag), 0.0)), h,
                      facing, colr)
        set_visibility(body, ranges, total)
    for (bset, at), ranges in extras_vis.items():
        o = SETS[bset]["origin"]
        for i, (x, y, facing, h) in enumerate(SETS[bset]["anchors"][at].get("extras", [])):
            body = person(f"EXTRA_{bset}_{at}_{i}", c_cast, (o[0] + x, o[1] + y, 0.0), h, facing, "7A7A82")
            set_visibility(body, ranges, total)

    # props and animals that belong to particular shots only
    for obj in list(c_sets.all_objects):
        for prefix, panels in SHOW_ONLY.items():
            if obj.name.startswith(prefix) and obj.parent is None:
                ranges = [(a, b) for s, a, b in timing if s.get("panel") in panels]
                set_visibility(obj, ranges or [(total + 1, total + 1)], total)

    # cameras and markers
    cams = []
    for s, a, b in timing:
        cam = add_shot_camera(c_rig, s, a, b)
        m = scene.timeline_markers.new(s["id"], frame=a)
        m.camera = cam
        cams.append((s, a, b, cam))
    scene.camera = cams[0][3]
    print(f"BLOCKOUT {DATA.get('episode')}: {len(cams)} shots, {total} frames ({total / FPS:.1f} s), sets={used}")

    if DO_SAVE or DO_RENDER:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
    if DO_SAVE:
        out_blend = OUT_DIR / "blockout_sc03.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)
        print(f"SAVED_BLEND:{out_blend}")
    if DO_RENDER:
        for s, a, b, cam in cams:
            if ONLY and s["id"] not in ONLY:
                continue
            mid = (a + b) // 2
            scene.frame_set(mid)
            scene.camera = cam
            out = OUT_DIR / f"{s['id']}_{s.get('panel', 'shot')}.png"
            scene.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED:{out}")


if __name__ == "__main__":
    main()
