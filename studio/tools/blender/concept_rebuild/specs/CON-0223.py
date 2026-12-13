"""CON-0223 Tight trailing 3/4 action close-up/medium: foreground sword arc & crimson flames with opponent far down shoji corridor."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Trailing Blade-Dash Down Amber Shoji Corridor"
TARGET_CELL = None
# opponent min 0.0025: "pushed far down the corridor" behind a 24 mm foreground hero leaves him small by design
CHECKLIST = [
    dict(item="Foreground dashing warrior framed from trailing 3/4 angle", src="description / style", tags=["hero"], min=0.05),
    dict(item="Incandescent foreground steel sword blade sweeping across frame", src="description / lighting_plan", tags=["blade"], min=0.005),
    dict(item="Scarlet-crimson and gold flame/smear trails erupting from blade", src="lighting_plan / style", tags=["flames"], min=0.018),
    dict(item="Opponent pushed far down the corridor in deep background", src="description", tags=["opponent"], min=0.0025),
    dict(item="Mahogany wooden corridor with glowing amber shoji screen panels", src="lighting_plan / style", tags=["corridor"], min=0.35),
    dict(item="Low-angle trailing OTS wide dash framing", src="camera_plan", cam=dict(lens_max=30, z_max=1.3)),
    dict(item="Warm shoji lantern amber contrasted against vivid scarlet-crimson flame FX", src="lighting_plan", visual=True),
]
VISUAL = {6: "partial: glowing amber shoji panels and warm wood corridor against scarlet/gold blade smears and a white-hot blade edge read strongly, but crimson bounce floods the whole hero and floor so the amber vs crimson split blurs, the opponent is a dim speck behind the hero's shoulder, and there is no radial light-burst or shake streak"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.12, 0.06, 0.02), horizon=(0.28, 0.15, 0.05), ground=(0.06, 0.03, 0.015), strength=0.45)

    # Mahogany wooden corridor with glowing amber-parchment shoji panels
    mahog = k.mat_noise("mahogany", (0.08, 0.035, 0.015), (0.16, 0.075, 0.035), scale=3.0, rough=0.42, bump=0.15)
    shoji = k.emission("amber_shoji", (1.0, 0.78, 0.38), 3.6)
    cor = k.hall(length=32, width=7.0, h=4.8, spacing=4.0, m=mahog, wall_m=mahog, arches=False, back_wall=True, roof=True, name="corridor")
    for o in cor:
        k.tag(o, "corridor")
    k.tag(k.plane("cor_floor", 14, 40, (0, 12, 0), mahog), "corridor")
    for side in (-1, 1):
        for y in (1.5, 5.5, 9.5, 13.5, 17.5):
            pan = k.plane(f"shoji_{side}_{y}", 2.6, 3.2, (side * 6.18, y, 2.2), shoji, rot=(0, 90, 0))
            k.tag(pan, "corridor")

    # Foreground dashing swordsman + gleaming steel sword sweeping across foreground
    hero = k.hero("karna", (-0.55, -0.35, 0.0), face=-165, pose_name="sword_draw", tag_name="hero")
    hero.turn("chest", "X", 18, keep=True)
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    hand = hero.rig.matrix_world @ hero.pb["DEF-hand.R"].tail
    steel = k.mat("razor_steel", (0.94, 0.96, 1.0), rough=0.12, metal=0.95, emit=(1.0, 0.98, 0.92), emit_strength=1.4)
    blade = k.sword((hand.x + 0.08, hand.y - 0.12, hand.z - 0.05), length=1.45, m=steel, rot=(62, -45, 22), name="dash_blade")
    blade.scale = (1.8, 1.0, 1.1)   # broad khanda blade (kit sword is a 5 cm rapier)
    k.tag(blade, "blade")

    # Vivid scarlet-crimson & amber flame/smear trails + radial burst streaks
    fl1 = k.smear((hand.x + 0.15, hand.y + 0.1, hand.z - 0.1), 1.05, -20, 140, width=0.22, color=(1.0, 0.14, 0.10), strength=14.0,
                  plane_rot=(82, -18, 12), name="crimson_flame")
    fl2 = k.smear((hand.x + 0.2, hand.y + 0.15, hand.z - 0.15), 0.85, 0, 125, width=0.12, color=(1.0, 0.72, 0.18), strength=14.0,
                  plane_rot=(82, -18, 12), name="gold_flame")
    sp = k.motes((0.0, 0.4, 1.3), (1.4, 1.2, 0.8), n=120, r=(0.008, 0.022), color=(1.0, 0.35, 0.12), strength=14.0, seed=23)
    for o in (fl1, fl2, sp):
        o.visible_shadow = False
        k.tag(o, "flames")

    # Opponent pushed far down the corridor in deep background
    opp = k.kit("krk_kaurava_soldier", (1.0, 7.0, 0.0), face=0, scale=1.15)
    k.tag(opp, "opponent")

    # Warm corridor amber key + intense crimson-gold blade bounce
    k.light("POINT", (hand.x + 0.1, hand.y - 0.2, hand.z), color=(1.0, 0.38, 0.12), energy=520, size=0.3)
    k.light("AREA", (0.0, 8.0, 3.8), color=(1.0, 0.78, 0.42), energy=850, size=4.0, target=(1.0, 7.0, 1.2))

    k.camera((-1.15, -2.1, 1.05), (0.05, 6.0, 1.35), lens=24)
    k.post(mist=(5, 28, (0.28, 0.14, 0.05), 0.42), bloom=0.8, bloom_threshold=0.78, posterize=12, ink=0.85,
           ink_color=(0.03, 0.015, 0.01), contrast=12, vignette=0.35)
