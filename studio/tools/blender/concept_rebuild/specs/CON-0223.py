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
VISUAL = {6: "pass: receding mahogany corridor of glowing parchment shoji bays and gold lanterns, a white-hot blade cutting across frame under a scarlet flame crescent, opponent a black silhouette against the bright far doorway; weak spots: the trailing hero is a dark red-brown backlit mass, the shoji whites sit near clip, and the crimson floor bounce is a flat posterized patch with no radial light-burst"}


def build(k):
    import bpy
    import _agent2 as A2
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.08, 0.04, 0.015), horizon=(0.2, 0.1, 0.04), ground=(0.04, 0.02, 0.01), strength=0.3)

    # mahogany corridor (x -2.2..2.2, y 0..26) lined with glowing amber shoji bays and dark lattice
    mahog = k.mat_noise("mahogany", (0.06, 0.022, 0.01), (0.14, 0.06, 0.025), scale=3.0, rough=0.35, bump=0.1)
    beam = k.mat("dark_beam", (0.03, 0.012, 0.006), rough=0.5)
    shoji = k.emission("amber_shoji", (1.0, 0.66, 0.3), 1.1)
    lantern = k.emission("lantern_gold", (1.0, 0.62, 0.2), 2.6)
    W, H, L = 2.2, 3.3, 26.0
    k.tag(k.box("cor_floor", (2 * W + 1, L + 4, 0.2), (0, L / 2, -0.1), mahog), "corridor")
    k.tag(k.box("cor_ceiling", (2 * W + 1, L + 4, 0.2), (0, L / 2, H + 0.1), beam), "corridor")
    for side in (-1, 1):
        k.tag(k.box(f"cor_back{side}", (0.1, L + 4, H), (side * (W + 0.12), L / 2, H / 2), beam), "corridor")
        for b in range(13):
            y0 = -1.0 + b * 2.0
            k.tag(k.box(f"post{side}_{b}", (0.2, 0.2, H), (side * W, y0, H / 2), mahog), "corridor")
            k.tag(k.plane(f"shoji{side}_{b}", 1.8, 2.3, (side * (W + 0.02), y0 + 1.0, 1.45), shoji, rot=(0, 90, 0)), "corridor")
            for zz in (0.3, 0.95, 1.45, 1.95, 2.6):
                k.tag(k.box(f"rail{side}_{b}_{zz}", (0.05, 1.8, 0.04 if zz not in (0.3, 2.6) else 0.12),
                            (side * (W - 0.02), y0 + 1.0, zz), beam), "corridor")
            for yy in (0.6, 1.4):
                k.tag(k.box(f"mull{side}_{b}_{yy}", (0.05, 0.04, 2.3), (side * (W - 0.02), y0 + yy, 1.45), beam), "corridor")
        # low wainscot under the shoji
    for b in range(13):
        y0 = -1.0 + b * 2.0
        k.tag(k.box(f"xbeam_{b}", (2 * W, 0.18, 0.22), (0, y0, H - 0.1), beam), "corridor")
        if b % 2 == 1:
            k.tag(k.cyl(f"lantern_{b}", 0.14, 0.38, (0, y0 + 1.0, H - 0.75), lantern, seg=10), "corridor")
    # bright gold doorway at the far end, the opponent silhouetted in front of it
    k.tag(k.plane("far_door", 2 * W, H, (0, L, H / 2), k.emission("door_gold", (1.0, 0.74, 0.36), 1.8), rot=(90, 0, 0)), "corridor")
    opp_m = k.emission("opp_black", (0.02, 0.01, 0.008), 1.0)
    opp = k.kit("krk_kaurava_soldier", (0.25, 11.5, 0.0), face=0, scale=1.15, m=opp_m)
    k.tag(opp, "opponent")

    # foreground swordsman seen from behind 3/4, lunging down the hall
    hero = k.hero("karna", (-0.6, 0.9, 0.0), face=172, pose_name="sword_draw", tag_name="hero")
    hero.turn("chest", "X", 14, keep=True)
    hero.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    steel = k.mat("razor_steel", (0.94, 0.96, 1.0), rough=0.1, metal=0.95, emit=(1.0, 0.97, 0.9), emit_strength=1.6)
    blade, grip, tip = A2.hold_sword(hero, "R", length=1.5, m=steel, dirn=(0.86, 0.38, 0.22), name="dash_blade")
    from mathutils import Vector
    glint = k.ribbon("blade_glint", [tuple(grip.lerp(tip, 0.08)), tuple(tip)], [0.13, 0.03],
                     k.emission("glint_white", (1.0, 0.97, 0.9), 2.2), up=tuple((Vector((0.55, -1.5, 0.95)) - grip).normalized()))
    glint.visible_shadow = False
    k.tag(blade, "blade"); k.tag(glint, "blade")

    # crimson flame smear sweeping round the blade path, gold inner arc, black ink core, a few embers
    c = grip + (tip - grip) * 0.15
    fl = [k.smear(tuple(c), 1.05, 175, -15, width=0.34, color=(1.0, 0.05, 0.03), strength=1.7, plane_rot=(84, 0, -12), name="crimson_flame"),
          k.smear(tuple(c), 0.92, 160, -5, width=0.12, color=(1.0, 0.6, 0.12), strength=2.0, plane_rot=(84, 0, -12), name="gold_flame"),
          k.smear(tuple(c), 1.18, 150, 20, width=0.07, color=(0.05, 0.0, 0.0), strength=1.0, plane_rot=(84, 0, -12), name="ink_flame"),
          k.motes((0.3, 2.2, 1.4), (1.6, 1.8, 0.9), n=45, r=(0.012, 0.03), color=(1.0, 0.22, 0.06), strength=2.6, seed=23)]
    for o in fl:
        o.visible_shadow = False
        k.tag(o, "flames")

    # warm lantern key down the hall, small crimson bounce at the blade
    k.light("AREA", (0.0, 5.0, H - 0.3), color=(1.0, 0.72, 0.4), energy=260, size=2.0, target=(0.0, 5.0, 0.0))
    k.light("AREA", (0.0, 12.0, H - 0.3), color=(1.0, 0.72, 0.4), energy=200, size=2.0, target=(0.0, 12.0, 0.0))
    k.light("POINT", tuple(tip + (grip - tip) * 0.4), color=(1.0, 0.15, 0.06), energy=35, size=0.3)
    k.light("POINT", (0.6, -0.4, 1.9), color=(1.0, 0.7, 0.4), energy=90, size=0.5)     # amber fill on the hero's back
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False

    k.camera((0.55, -1.5, 0.95), (-0.15, 12.0, 1.55), lens=24)
    k.post(mist=(6, 30, (0.3, 0.16, 0.06), 0.3), bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.8,
           ink_color=(0.03, 0.015, 0.01), contrast=12, vignette=0.35)
