"""CON-0203 Nocturnal urban two-shot: leaping armored hero center-right engaging gaunt skeletal adversary left-of-center."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Leaping Armored Hero vs Gaunt Adversary"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Leaping armored hero suspended center-right dodging/engaging", src="description / animation", tags=["hero"], min=0.04, where="right"),
    dict(item="Gaunt skeletal adversary lunging left-of-center", src="description / animation", tags=["adversary"], min=0.03, where="left"),
    dict(item="Narrow nocturnal urban street and flanking charcoal buildings", src="description / lighting", tags=["street"], min=0.25),
    dict(item="Warm amber streetlamp bokeh orbs in receding street", src="lighting", tags=["streetlights"], min=0.002),
    dict(item="Golden impact sparks and motion-blur smear between combatants", src="style (vfx_elements)", tags=["sparks"], min=0.006),
    dict(item="Low-angle side-3/4 tracking framing", src="camera", cam=dict(lens_max=36, z_max=1.2, pitch_min=3)),
    dict(item="Dusky violet-indigo night haze with razor warm gold/amber edge rims", src="lighting / style", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def _skeletal_adversary(k, loc, bone_m, blade_m):
    parts = [
        k.cyl("sk_legL", 0.06, 0.92, (-0.18, 0, 0), bone_m, seg=8, rot=(18, 8, 0)),
        k.cyl("sk_legR", 0.06, 0.92, (0.22, -0.25, 0), bone_m, seg=8, rot=(-25, -8, 0)),
        k.cyl("sk_spine", 0.09, 0.68, (0, -0.05, 0.88), bone_m, seg=8, rot=(28, 10, 0)),
        k.sphere("sk_ribs", 0.18, (0, 0.05, 1.38), bone_m, seg=12, scale=(1.15, 0.68, 1.2)),
        k.sphere("sk_skull", 0.13, (0.05, -0.08, 1.78), bone_m, seg=12, scale=(0.85, 1.05, 1.15)),
        k.cyl("sk_armR", 0.045, 0.72, (0.25, -0.1, 1.48), bone_m, seg=8, rot=(72, -35, 0)),
        k.cyl("sk_armL", 0.045, 0.68, (-0.25, 0.05, 1.42), bone_m, seg=8, rot=(-20, 42, 0)),
        k.sword((0.62, -0.52, 1.52), length=1.15, m=blade_m, rot=(48, -68, 15), name="sk_blade"),
    ]
    g = k.join(parts, "adversary")
    g.location = loc
    g.rotation_euler = (0, 0, math.radians(-58))
    return g


def build(k):
    import bpy
    import moves
    import _agent3
    rnd = random.Random(203)
    k.render_setup(samples=20, style="painterly", exposure=-0.15)
    k.world_sky(zenith=(0.04, 0.025, 0.09), horizon=(0.14, 0.08, 0.22), ground=(0.02, 0.015, 0.03), strength=0.55)

    # Narrow nocturnal urban street + flanking charcoal buildings
    asphalt = k.mat_noise("wet_street", (0.03, 0.03, 0.04), (0.07, 0.065, 0.085), scale=2.5, rough=0.22, bump=0.2)
    bldg = k.mat_noise("charcoal_bldg", (0.04, 0.035, 0.06), (0.09, 0.075, 0.12), scale=1.2, rough=0.82, bump=0.2)
    st_objs = [k.plane("street_floor", 30, 80, (0, 20, 0), asphalt)]
    for side in (-1, 1):
        for i in range(6):
            st_objs.append(k.box(f"bldg_{side}_{i}", (5.5, 6.2, rnd.uniform(9, 16)),
                                 (side * 6.5, i * 6.8 - 1.0, 5.5), bldg))
    for o in st_objs:
        k.tag(o, "street")

    # Distant amber streetlamp orbs
    lamp_m = k.emission("streetlamp_amber", (1.0, 0.65, 0.22), 10.0)
    for i, (lx, ly) in enumerate(((-3.4, 8), (3.4, 13), (-3.4, 19), (3.4, 25))):
        l = k.sphere(f"lamp_{i}", 0.22, (lx, ly, 3.8), lamp_m, seg=12)
        l.visible_shadow = False
        k.tag(l, "streetlights")

    # Leaping armored hero center-right dodging/engaging
    arj = k.hero("arjuna", (1.05, 0.35, 0.85), face=62, pose_name="sword_draw", tag_name="hero")
    arj.rig.rotation_euler.rotate_axis("X", math.radians(-18))
    arj.turn("chest", "Z", -16, keep=True)
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Gaunt skeletal adversary left-of-center
    bone_m = k.mat("gaunt_bone", (0.42, 0.40, 0.44), rough=0.65)
    blade_m = k.mat("dark_steel", (0.28, 0.30, 0.35), rough=0.25, metal=0.9)
    k.tag(_skeletal_adversary(k, (-1.15, 0.75, 0.0), bone_m, blade_m), "adversary")

    # Golden impact sparks & motion smear
    sm = k.smear((0.0, 0.3, 1.45), 0.95, 110, 230, width=0.14, color=(1.0, 0.78, 0.28), strength=10.0,
                 plane_rot=(82, 12, 0), name="clash_smear")
    sp = k.motes((0.0, 0.3, 1.45), (1.1, 0.5, 0.7), n=110, r=(0.008, 0.022), color=(1.0, 0.82, 0.32), strength=14.0, seed=12, name="gold_sparks")
    for o in (sm, sp):
        o.visible_shadow = False
        k.tag(o, "sparks")

    # Violet-indigo night haze + sharp amber-gold rim lights
    k.light("SPOT", (2.8, 3.2, 3.6), color=(1.0, 0.68, 0.22), energy=1800, size=0.5, target=(0.8, 0.4, 1.6), spot=45)
    k.light("SPOT", (-2.6, 3.2, 3.4), color=(0.68, 0.42, 1.0), energy=1400, size=0.6, target=(-0.9, 0.6, 1.4), spot=48)
    k.light("AREA", (0.0, -3.5, 2.2), color=(0.45, 0.35, 0.78), energy=220, size=3.5, target=(0.0, 0.5, 1.4))

    k.camera((0.0, -4.8, 0.85), (0.0, 0.6, 1.35), lens=30)
    k.post(mist=(6, 40, (0.14, 0.08, 0.24), 0.52), bloom=0.7, bloom_threshold=0.82, kuwahara=4, ink=0.6, contrast=10, vignette=0.35)
