"""CON-0191 Stylized Cinema 4D indie-game look: monumental slate-teal tower & grand stairs ascending to glowing amber portal."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Monumental Tower Stairs & Glowing Amber Portal"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental dark slate-teal tower blocks and threshold arch", src="description / style", tags=["tower"], min=0.20),
    dict(item="Wide stepped stone staircase ascending toward the portal", src="description / story_purpose", tags=["stairs"], min=0.08, where="bottom"),
    dict(item="Radiant glowing amber-gold portal doorway at top of stairs", src="style (lighting/vfx)", tags=["portal"], min=0.05, where="center"),
    dict(item="Small stylized climber silhouette ascending the stair threshold", src="description / camera", tags=["climber"], min=0.012),
    dict(item="Low architectural upward angle", src="camera", cam=dict(lens_max=32, pitch_min=8)),
    dict(item="Harsh portal amber backlight casting crisp floor shadows vs low-key teal stone", src="lighting", visual=True),
    dict(item="Handmade Cinema 4D tactile geometric look with glowing portal runes/motes", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.025, 0.065, 0.095), horizon=(0.07, 0.16, 0.20), ground=(0.02, 0.04, 0.055), strength=0.6)

    # Tactile C4D slate-teal & charcoal stone blocks
    teal_stone = k.mat("slate_teal", (0.06, 0.14, 0.17), rough=0.62, spec=0.4)
    dark_stone = k.mat("charcoal_stone", (0.04, 0.06, 0.08), rough=0.72, spec=0.35)
    trim_gold = k.mat("portal_trim", (0.55, 0.36, 0.10), rough=0.35, metal=0.8)

    # Grand ground plinth & monumental stepped stairs ascending from y=-2 to y=6
    k.tag(k.plane("plinth_ground", 80, 80, (0, 10, 0), dark_stone), "stairs")
    stairs = []
    n_steps = 12
    for i in range(n_steps):
        y = -1.5 + i * 0.65
        h = (i + 1) * 0.22
        w = 7.5 - i * 0.18
        stairs.append(k.box(f"step_{i}", (w, 0.7, h), (0.0, y, h / 2), teal_stone if i % 2 == 0 else dark_stone))
    for side in (-1, 1):
        stairs.append(k.box(f"balustrade_{side}", (0.7, 8.2, 2.2), (side * 3.9, 2.2, 1.1), teal_stone))
    for o in stairs:
        k.tag(o, "stairs")

    # Monumental tower jambs, lintels, tiered monolith blocks
    tower_parts = [
        k.box("jamb_L", (3.2, 4.0, 14.0), (-3.1, 7.2, 7.0), teal_stone),
        k.box("jamb_R", (3.2, 4.0, 14.0), (3.1, 7.2, 7.0), teal_stone),
        k.box("lintel_1", (9.8, 4.2, 2.4), (0.0, 7.2, 8.6), dark_stone),
        k.box("tower_tier2", (7.8, 3.6, 4.5), (0.0, 7.4, 12.0), teal_stone),
        k.box("tower_crown", (5.4, 3.0, 3.5), (0.0, 7.6, 15.8), dark_stone),
        k.box("wing_L", (5.0, 3.0, 8.0), (-6.8, 8.5, 4.0), dark_stone),
        k.box("wing_R", (5.0, 3.0, 8.0), (6.8, 8.5, 4.0), dark_stone),
        k.box("portal_frame_L", (0.35, 0.5, 5.2), (-1.55, 5.6, 5.0), trim_gold),
        k.box("portal_frame_R", (0.35, 0.5, 5.2), (1.55, 5.6, 5.0), trim_gold),
        k.box("portal_frame_T", (3.5, 0.5, 0.35), (0.0, 5.6, 7.55), trim_gold),
    ]
    for o in tower_parts:
        k.tag(o, "tower")

    # Radiant amber-gold portal doorway + golden energy rune ring + floating motes
    portal_m = k.emission("amber_portal", (1.0, 0.68, 0.18), 11.0)
    portal_door = k.plane("portal_door", 2.9, 5.0, (0.0, 6.2, 5.0), portal_m, rot=(90, 0, 0))
    rune_ring = k.halo((0.0, 5.8, 5.0), 1.9, (1.0, 0.78, 0.25), strength=14.0, face_to=(0.0, -5.5, 1.2), rings=2, rays=8, name="portal_halo")
    motes = k.motes((0.0, 4.5, 4.2), (2.2, 2.0, 2.2), n=120, r=(0.012, 0.03), color=(1.0, 0.75, 0.22), strength=10.0, seed=11, name="portal_motes")
    for o in (portal_door, rune_ring, motes):
        o.visible_shadow = False
        k.tag(o, "portal")

    # Small stylized climber ascending the threshold toward the portal
    climber = k.hero("arjuna", (-0.25, 3.1, 1.76), face=172, pose_name="stand", scale=0.95, tag_name="climber")
    climber.turn("head", "X", -15)
    climber.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Strong warm amber portal backlight pouring down the steps + cool slate-teal ambient fill
    k.light("AREA", (0.0, 5.5, 4.8), color=(1.0, 0.66, 0.18), energy=2800, size=2.8, target=(0.0, 0.5, 1.0))
    k.light("SPOT", (0.0, 5.8, 5.2), color=(1.0, 0.72, 0.25), energy=2200, size=0.6, target=(-0.25, 3.1, 2.4), spot=50)
    k.light("AREA", (-5.0, -4.0, 7.0), color=(0.25, 0.58, 0.72), energy=500, size=5.0, target=(0.0, 6.0, 6.0))

    k.camera((0.0, -5.5, 1.2), (0.0, 5.5, 4.4), lens=26)
    k.post(mist=(8, 45, (0.05, 0.12, 0.15), 0.45), bloom=0.75, bloom_threshold=0.8, contrast=10, saturation=1.15, vignette=0.35)
