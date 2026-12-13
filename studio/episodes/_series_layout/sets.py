"""Proxy set definitions for the S1E02-S1E04 scene layouts (pure Python, no bpy).

One entry per world code used by the scene shot cards (blockout.set). Each set gives:
  * zones: named staging points in set space (metres). The set cameras look along +Y, so -X is frame LEFT and +X is
    frame RIGHT, the way S1E01's hermitage set works. "z" is the floor height at that point.
  * level: the UE 5.8 level the real world will be (from the episode shots.json, matched_ue5_world).
  * blend: a built Blender set to open read-only, if one exists in world/ (only the hermitage does today).
  * look: colours for the grey-box proxy (sRGB hex) and the sun.

The zones are the same names the shot cards use in blockout.at and blockout.stage:
left | centre | right | two_shot | background | water | sky | throne | gate | ground.
"""

COMMON_ZONES = {
    "left": (-1.6, 0.0, 0.0),
    "centre": (0.0, 0.4, 0.0),
    "right": (1.6, 0.0, 0.0),
    "two_shot": (0.0, 0.0, 0.0),
    "background": (0.0, 6.0, 0.0),
    "ground": (0.0, -0.6, 0.0),
    "gate": (0.0, -7.0, 0.0),
    "sky": (0.0, 9.0, 5.5),
    "throne": (0.0, 4.0, 0.0),
    "water": (0.0, 4.5, -0.25),
}

SETS = {
    "GNG": {
        "name": "Ganga riverbank (Yamuna landing is a re-dress)",
        "level": "/Game/Unbuilt/L_Ganga",
        "zones": {"water": (0.8, 4.2, -0.3), "throne": (0.0, 3.0, 0.0)},
        "look": {"ground": "D8CBA8", "water": "6F93A8", "sky": "9FB6C8", "sun": "FFD9A0"},
    },
    "HIM": {
        "name": "Himalaya: Ganga's source pool, Shatasringa forest, Meru slope",
        "level": "/Game/Unbuilt/L_Himalaya",
        "zones": {"water": (0.0, 4.0, -0.3), "throne": (0.0, 3.0, 0.4)},
        "look": {"ground": "7D7A6E", "water": "8FB4C2", "sky": "B9CCDA", "sun": "FFF1DC"},
    },
    "CSM": {
        "name": "Cosmic: Brahma's court and the sky road (painted cloud terraces)",
        "level": "/Game/Unbuilt/L_Vishvarupa",
        "zones": {"centre": (0.0, 1.2, 0.6), "sky": (0.0, 6.0, 3.0), "throne": (0.0, 4.0, 1.2)},
        "look": {"ground": "F2E4CC", "water": "C9D8E6", "sky": "F3D9C4", "sun": "FFE7B8"},
    },
    "HST": {
        "name": "Hastinapura palace in white marble",
        "level": "/Game/Hastinapur/L_Hastinapur",
        "zones": {"throne": (0.0, 4.0, 0.6), "water": (0.0, 5.0, -0.2)},
        "look": {"ground": "E9E4DA", "water": "7E9FB0", "sky": "C7D3DC", "sun": "FFF0D8"},
    },
    "KSH": {
        "name": "Kashi self-choice court (re-dress of the Panchala kit)",
        "level": "/Game/Unbuilt/L_Panchala",
        "zones": {"throne": (0.0, 4.5, 0.6)},
        "look": {"ground": "C9A77C", "water": "7E9FB0", "sky": "D7C9B0", "sun": "FFE2B0"},
    },
    "HRM": {
        "name": "Vedic hermitage (built set)",
        "level": "/Game/Unbuilt/L_Hermitage",
        "blend": "world/hermitage/hermitage_set.blend",
        "zones": {"left": (-1.45, 0.08, 0.03), "right": (1.45, 0.08, 0.03), "centre": (0.0, 0.35, 0.0),
                  "water": (0.0, 6.0, -0.2)},
        "look": {"ground": "8A6E4E", "water": "6F8FA8", "sky": "B9A890", "sun": "FFC27A"},
    },
    "MTH": {
        "name": "Mathura / Kuntibhoja's house: courtyard, roof terrace",
        "level": "/Game/Unbuilt/L_Mathura",
        "zones": {"throne": (0.0, 4.0, 0.5)},
        "look": {"ground": "B98E66", "water": "7E9FB0", "sky": "C9D2DC", "sun": "FFE6C0"},
    },
    "HIL": {
        "name": "Hill kingdoms: Gandhara hill court",
        "level": "/Game/Unbuilt/L_HillKingdoms",
        "zones": {"throne": (0.0, 4.0, 0.5)},
        "look": {"ground": "8E8A6A", "water": "7E9FB0", "sky": "BCC8D2", "sun": "FFEBD0"},
    },
}


def zone(set_code, name):
    """(x, y, z) of a zone in a set; unknown names fall back to centre."""
    s = SETS.get(set_code, {})
    z = dict(COMMON_ZONES)
    z.update(s.get("zones", {}))
    return z.get(name, z["centre"])
