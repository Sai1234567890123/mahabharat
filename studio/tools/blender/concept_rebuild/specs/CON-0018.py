"""CON-0018 Crimson Ash Ashwatthama Reveal (Kurukshetra, night after the war): low-angle reveal of the cursed warrior
stepping through glowing red embers and ground mist, gripping a burning weapon; ground-height fog and drifting ash.
3D lookdev. No Ashwatthama rig exists: the Karna rig stands in, with a primitive cloak and a burning blade."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Crimson Ash Ashwatthama Reveal"
CHECKLIST = [
    dict(item="Cursed cloaked warrior revealed, centre frame", src="description / assets", tags=["hero"], min=0.04, where="center"),
    dict(item="Burning weapon in his grip", src="description", tags=["weapon"], min=0.004),
    dict(item="Glowing red embers on the ground and drifting ash", src="description / lighting", tags=["embers"], min=0.01),
    dict(item="Ground-height mist", src="lighting", tags=["mist"], min=0.06),
    dict(item="Ruined battlefield set behind (wrecks, dead trees, ridge)", src="story / assets", tags=["set"], min=0.05),
    dict(item="Low hero angle looking up", src="camera", cam=dict(z_max=1.0, pitch_min=3, lens_max=35)),
    dict(item="Ground fog and ash under a crimson-black sky", src="lighting / palette", visual=True),
    dict(item="Ominous supernatural dark-mythic omen, clean polish", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: crimson-black sky with a red sun glow, glowing coals, rising embers and ash over a low pink-red ground haze", 7: "partial: low reveal of the warrior with a blazing blade among embers, wreck and dead trees reads as an omen; but the figure is lit too bright and pink by the haze (not a menacing dark form), the primitive cloak barely reads, and the hood reads as a bun (Karna rig stand-in; no Ashwatthama rig)"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.005, 0.008), horizon=(0.35, 0.04, 0.03), ground=(0.02, 0.01, 0.01), strength=1.0,
                sun_dir=Vector((0.1, 1.0, 0.06)).normalized(), sun_color=(1.0, 0.2, 0.1), sun_glow=2.0, glow_size=0.04)
    k.sun(azimuth=175, elevation=10, color=(1.0, 0.25, 0.12), strength=2.5)            # crimson backlight rim
    k.ground(c1=(0.03, 0.02, 0.018), c2=(0.07, 0.04, 0.03), scale=0.5, bump=0.8)
    # cursed warrior (Karna rig as stand-in), cloak shell behind him
    k.hero("karna", (0, 0, 0), face=8, pose_name="sword_draw", tag_name="hero")
    cloak_m = k.mat("cloak", (0.03, 0.015, 0.015), 0.8)
    cloak = k.cyl("cloak", 0.5, 1.45, (0, 0.18, 0.05), cloak_m, seg=16, r2=0.24)
    cloak.scale = (1.15, 0.55, 1.0)
    k.displace(cloak, 0.08, 0.6, seed=2)
    k.tag(cloak, "hero")
    hood = k.sphere("hood", 0.2, (0, 0.12, 1.68), cloak_m, seg=16, scale=(1.1, 1.0, 1.15))
    k.tag(hood, "hero")
    # burning blade held low and forward in the right hand
    steel = k.mat("blade", (0.5, 0.3, 0.25), 0.25, metal=1.0, emit=(1.0, 0.3, 0.08), emit_strength=4)
    sw = k.sword((0.42, -0.35, 0.95), length=1.1, m=steel, rot=(-30, 25, 0), name="burning_blade")
    k.tag(sw, "weapon")
    fl = a1.embers(k, (0.55, -0.5, 1.25), (0.15, 0.15, 0.35), n=40, color=(1.0, 0.35, 0.06), strength=30, seed=9,
                   name="blade_fire", length=(0.12, 0.35), width=(0.02, 0.05))
    k.tag(fl, "weapon")
    k.light("POINT", (0.55, -0.6, 1.3), color=(1.0, 0.35, 0.1), energy=120, size=0.3)
    # embers on the ground and drifting ash
    ground_em = k.emission("ground_embers", (1.0, 0.18, 0.04), 18)
    rnd = random.Random(5)
    E = [k.sphere(f"coal{i}", rnd.uniform(0.03, 0.09), (rnd.uniform(-5, 5), rnd.uniform(-2, 10), 0.02), ground_em, seg=6,
                  scale=(1, 1, 0.4)) for i in range(160)]
    coals = k.join(E, "coals"); coals.visible_shadow = False
    k.tag(coals, "embers")
    k.tag(a1.embers(k, (0, 2, 1.5), (5, 5, 1.5), n=120, color=(1.0, 0.3, 0.06), strength=20, seed=3, name="rising_embers",
                    length=(0.05, 0.18), width=(0.01, 0.025)), "embers")
    k.tag(a1.ash_splinters(k, (0, 1, 2.0), (4, 4, 1.8), n=50, seed=4, name="ash", size=(0.05, 0.15)), "embers")
    k.light("AREA", (0, -1, 0.3), color=(1.0, 0.2, 0.05), energy=400, size=6, target=(0, 0, 1.4))   # red under-glow from the coals
    # ground mist: low soft glowing banks
    for i, (x, y, sx) in enumerate(((-2.5, 1.5, 4), (2.5, 2.5, 4), (0, 5, 7), (-4, -0.5, 3), (4, 0.0, 3))):
        b = k.sphere(f"mist{i}", 1.0, (x, y, 0.15), k.glow_falloff(f"mist_m{i}", (0.6, 0.25, 0.22), 0.6, 2.2), seg=24,
                     scale=(sx, 1.6, 0.45))
        b.visible_shadow = False
        k.tag(b, "mist")
    # ruined battlefield behind: wrecked chariot, broken wheels, dead trees, ridge
    dark = k.silhouette_mat("wreck_sil", (0.02, 0.012, 0.01))
    k.tag(k.kit("krk_chariot_wreck", (-4.5, 9, 0), face=40, scale=1.1, m=dark), "set")
    k.tag(a1.broken_wheel(k, (3.6, 7.5, 0.9), r=1.0, face=70, tilt=(15, 0, 0), m=dark, seed=2), "set")
    for i, (x, y) in enumerate(((-7, 14), (6.5, 13), (9, 20))):
        t = k.cyl(f"dead_tree{i}", 0.22, 5.5, (x, y, 0), dark, seg=8, r2=0.05)
        t.rotation_euler = (math.radians(rnd.uniform(-6, 6)), math.radians(rnd.uniform(-8, 8)), 0)
        br = k.cyl(f"branch{i}", 0.08, 2.2, (x, y, 3.2), dark, seg=6, r2=0.02, rot=(0, rnd.choice((-50, 50)), 0))
        k.tag(k.join([t, br], f"tree{i}"), "set")
    k.tag(k.mountains((0, 60, 0), 160, 14, depth=20, m=dark, seed=3, name="ridge", peaks=8), "set")
    k.camera((0.4, -4.6, 0.45), (0.0, 2.0, 1.75), lens=26, roll=3)
    k.post(mist=(8, 45, (0.25, 0.05, 0.04), 0.35), bloom=0.9, bloom_threshold=0.8, vignette=0.45, contrast=12, saturation=1.1)
