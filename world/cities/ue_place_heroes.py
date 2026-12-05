"""Dress the city levels with the detailed TRELLIS hero models already in /Game/Hastinapur/Trellis.

Run inside Unreal after ue_assemble_cities.py. Positions are Blender metres (same frame as layout.json);
yaw 0 means the model's front faces each level's check camera. Re-running replaces CITY_<world>_HERO_ actors.
"""
import json
import math
import random

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary
T = "/Game/Hastinapur/Trellis"
# re-skin some TRELLIS bakes to match each city palette (white-marble Dwaraka, gold Garuda)
SKIN = {"dwaraka": {"hst_dwaraka_tower": "Marble", "hst_chhatri": "Marble", "hst_garuda_statue": "Gold", "hst_ghat_steps": "Marble"}}


def mesh(name):
    return eal.load_asset(f"{T}/{name}/SM_{name}")


def heroes_dwaraka(r):
    h = []
    for x, y, s in ((-150, 420, 2.0), (40, 610, 2.1), (210, 700, 1.8), (-260, 560, 1.7)):
        h.append(("hst_dwaraka_tower", x, y, 3, 0, s))
    h.append(("hst_garuda_statue", 112, 214, 0.5, 0, 1.1))
    for x in (-190, -120, -40, 30):
        h.append(("hst_ghat_steps", x, 226, -1.5, 0, 1.6))
    for _ in range(7):
        h.append(("hst_river_boat", r.uniform(-230, 20), r.uniform(70, 135), -1.0, r.uniform(0, 360), r.uniform(0.8, 1.1)))
    for k, y in enumerate((70, 110)):
        h.append(("hst_royal_chariot", 70, y, 2.4, 180, 1.0))
        for j in range(4):
            h.append(("hst_white_horse", 68.6 + j * 0.95, y + 4.0, 2.4, 180, 1.0))
    for x in (-60, 60):
        h.append(("hst_chhatri", x, 222, 18.0, 0, 0.9))
    return h


def heroes_indraprastha(r):
    h = [("hst_gate_arch", 0, 620, 0, 0, 1.3), ("hst_hanuman_statue", -80, 470, 0, 20, 1.2),
         ("hst_garuda_statue", 95, 1050, 0, -15, 1.3)]
    for sx in (-1, 1):
        h.append(("hst_fountain_terrace", sx * 62, 150, 0, 0, 1.0))
        for y in (60, 230):
            h.append(("hst_garden_pavilion", sx * 44, y, 0, 0, 1.0))
        for y in (320, 820, 1320):
            h.append(("hst_victory_column", sx * 26, y, 0, 0, 1.0))
        for y in range(40, 600, 45):
            h.append(("hst_lamp_pillar", sx * 11, y, 0, 0, 0.7))
        for y in range(90, 560, 28):
            if r.random() < 0.7:
                h.append(("hst_market_stall", sx * 15, y, 0, 90 * sx, 1.0))
    for k, y in enumerate(range(140, 420, 45)):
        h.append(("hst_royal_elephant", -4 if k % 2 else 4, y, 0, 0, 1.0))
    for y in (180, 300):
        h.append(("hst_royal_chariot", 0, y, 0, 0, 1.0))
    return h


def heroes_vrindavan(r):
    return [("hst_ghat_steps", -19, 30, -1.0, 90, 0.9), ("hst_ghat_steps", 21, 62, -1.0, -90, 0.9),
            ("hst_lamp_pillar", 3, 112, 0.2, 0, 0.45), ("hst_chhatri", -27, 125, 1.5, 0, 0.8),
            ("hst_garden_pavilion", 30, 100, 1.5, -20, 0.8)]


def place(world, items):
    title = world.capitalize()
    ls.load_level(f"/Game/Cities/{title}/L_{title}")
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(f"CITY_{world}_HERO_"):
            eas.destroy_actor(a)
    n = 0
    for name, x, y, z, yaw, s in items:
        m = mesh(name)
        if m is None:
            continue
        a = eas.spawn_actor_from_object(m, unreal.Vector(x * 100, -y * 100, z * 100), unreal.Rotator(0, 0, -yaw))
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        skin = SKIN.get(world, {}).get(name)
        if skin:
            mat = eal.load_asset(f"/Game/Cities/Materials/M_City_{skin}")
            smc = a.static_mesh_component
            for i in range(smc.get_num_materials()):
                smc.set_material(i, mat)
        a.set_actor_label(f"CITY_{world}_HERO_{name}_{n:03d}")
        a.set_folder_path(f"Cities/{title}/Heroes")
        n += 1
    ls.save_current_level()
    return n


rng = random.Random(11)
res = {w: place(w, f(rng)) for w, f in (("dwaraka", heroes_dwaraka), ("indraprastha", heroes_indraprastha), ("vrindavan", heroes_vrindavan))}
print("HEROES_DONE", json.dumps(res))
