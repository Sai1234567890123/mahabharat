"""CON-0054 Shattering Pillar Whip-Pan: fast Dutch-tilted upward camera whip racing past cracking marble/sandstone
pillars spraying splintered stone chips. Photoreal AI Epic Cinema."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shattering Pillar Whip-Pan"
CHECKLIST = [
    dict(item="Cracking monumental stone pillars tilting at impact", src="description / assets", tags=["pillars"], min=0.22),
    dict(item="Spraying splintered stone chips & jagged rock shards", src="description / assets", tags=["shards"], min=0.02),
    dict(item="Warrior streaking past the shattering colonnade", src="animation", tags=["warrior"], min=0.02),
    dict(item="Stone dust clouds around the fracture zone", src="vfx", tags=["dust"], min=0.03),
    dict(item="Fast Dutch-tilted upward whip-pan camera", src="camera", cam=dict(lens_max=28, pitch_min=24)),
    dict(item="Cool overcast diffused daylight with crisp micro-specular highlights", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: cool flat overcast daylight reads, soft shadows on the pillars; micro-specular pore/cloth highlights are not visible at this scale and the frame is low-contrast pale grey",
}
# a2 fix pass (13 Dec): warrior moved onto the camera axis at (0.4, 0.2, 3.2) in front of the dust (was hidden, 0.009),
# dust puffs shrunk. Preview: auto 5/5, gate pass.


def whip_streak(h):
    """Dynamic recoiling/leaping warrior pose past shattering stone."""
    import moves
    h.turn("torso", "X", 25)
    h.turn("torso", "Y", -18, keep=True)
    moves.arm(h, "L", (0.7, -0.3, 0.2), (0.8, -0.4, 0.4), (0.85, -0.4, 0.5))
    moves.arm(h, "R", (0.4, -0.5, -0.6), (0.3, -0.7, -0.3), (0.2, -0.8, -0.2))


def build(k):
    k.POSES["whip_streak"] = whip_streak
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    import _w19_A as w
    import bpy
    k.world_sky(zenith=(0.16, 0.2, 0.26), horizon=(0.38, 0.42, 0.46), ground=(0.12, 0.12, 0.14), strength=0.75)
    k.sun(azimuth=140, elevation=36, color=(0.88, 0.92, 0.98), strength=2.6, angle=5.0)
    k.ground(c1=(0.20, 0.18, 0.16), c2=(0.30, 0.27, 0.24), scale=0.5)

    # Cracking sandstone & pale marble pillars tilting mid-fracture
    marble_m = k.mat_noise("cracked_marble", (0.3, 0.29, 0.27), (0.46, 0.44, 0.4), scale=3.5, rough=0.42, bump=0.6)
    sand_m = k.mat_noise("cracked_sand", (0.32, 0.26, 0.20), (0.46, 0.38, 0.30), scale=3.0, rough=0.78, bump=0.65)
    p1_lo = k.pillar((-2.4, 3.8, 0.0), h=4.2, r=0.55, m=marble_m, bands=3, name="shatter_p1_lo")
    p1_hi = k.pillar((-2.6, 4.1, 4.9), h=5.5, r=0.55, m=marble_m, bands=4, name="shatter_p1_hi")
    p1_hi.rotation_euler = (0.18, -0.22, 0.15)
    p2 = k.pillar((2.6, 5.2, 0.0), h=10.5, r=0.58, m=sand_m, bands=6, name="colonnade_p2")
    p3 = k.pillar((-3.8, 9.5, 0.0), h=11.0, r=0.58, m=sand_m, bands=6, name="colonnade_p3")
    p4 = k.pillar((3.8, 10.5, 0.0), h=11.0, r=0.58, m=sand_m, bands=6, name="colonnade_p4")
    lintel = k.box("broken_lintel", (8.5, 1.4, 1.1), (0.2, 5.5, 11.4), sand_m, rot=(4, -10, 6))
    for o in (p1_lo, p1_hi, p2, p3, p4, lintel):
        k.tag(o, "pillars")

    # Spraying splintered stone chips & angular marble shards
    rnd = random.Random(54)
    core_m = k.mat_noise("fracture_core", (0.22, 0.17, 0.12), (0.34, 0.27, 0.2), scale=12.0, rough=0.9, bump=0.8)
    shards = []
    for i in range(65):
        px = -1.8 + rnd.uniform(-2.2, 3.4)
        py = 3.2 + rnd.uniform(-2.2, 3.2)
        pz = 4.6 + rnd.uniform(-2.4, 3.8)
        m = marble_m if i % 2 == 0 else sand_m
        # splintered slabs and chips, every third one showing a darker fresh fracture face
        s = k.box(f"shard{i}", (rnd.uniform(0.06, 0.4), rnd.uniform(0.03, 0.14), rnd.uniform(0.1, 0.5)),
                  (px, py, pz), m if i % 3 else core_m, rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)))
        shards.append(s)
    k.tag(k.join(shards, "stone_shards"), "shards")

    # Warrior streaking past the cracking pillar
    k.hero("arjuna", (0.4, 0.2, 3.2), face=-24, pose_name="whip_streak", tag_name="warrior")

    # Fracture dust wisps
    dust_m = k.glow_falloff("fracture_dust_m", (0.45, 0.43, 0.4), 0.9, 1.6)
    for i, (dx, dy, dz, sx) in enumerate(((-1.8, 4.0, 4.6, 2.0), (1.2, 5.4, 6.2, 2.4), (-3.2, 6.5, 8.5, 2.8), (2.8, 8.0, 3.0, 2.6))):
        d = k.sphere(f"frac_dust{i}", 1.0, (dx, dy, dz), dust_m, seg=14, scale=(sx, 1.1, 1.4))
        d.visible_shadow = False
        k.tag(d, "dust")

    # brief cyan energy sparks spitting from the fracture
    spark_m = k.emission("cyan_spark", (0.3, 0.9, 1.0), 22.0)
    sp = []
    for i in range(26):
        p0 = (-2.4 + rnd.uniform(-0.3, 0.3), 3.9 + rnd.uniform(-0.3, 0.3), 4.6 + rnd.uniform(-0.2, 0.3))
        d = (rnd.uniform(-1, 1), rnd.uniform(-1, 0.3), rnd.uniform(-0.2, 1))
        L = rnd.uniform(0.3, 1.1)
        p1 = (p0[0] + d[0] * L, p0[1] + d[1] * L, p0[2] + d[2] * L)
        p0 = (p0[0] + d[0] * L * 0.6, p0[1] + d[1] * L * 0.6, p0[2] + d[2] * L * 0.6)
        sp.append(k.ribbon(f"spark{i}", [p0, p1], [0.05, 0.01], spark_m, up=(0, -1, 0)))
    k.tag(k.join(sp, "cyan_sparks"), "shards")
    k.light("AREA", (-3.5, -2.5, 6.0), color=(0.82, 0.88, 0.96), energy=900, size=4.0, target=(-0.5, 4.0, 5.2))
    cam = k.camera((1.2, -3.5, 1.5), (-0.4, 3.8, 7.2), lens=22, roll=-24)
    w.camera_shake(cam, bpy.context.scene.frame_current, amount=(0.4, 0.0, 1.6), shift=0.0, shutter=0.5)
    k.post(mist=(10, 50, (0.58, 0.62, 0.66), 0.42), bloom=0.35, vignette=0.35, contrast=10)
