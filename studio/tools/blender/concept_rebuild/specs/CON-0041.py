"""CON-0041 Divyastra Ground Shockwave Pulse: dusk clearing under dark twilight trees. Arjuna stands waist-deep in
tall grass with both arms raised, invoking an astra (a small blazing orb over his hands); expanding luminous horizontal
shockwave rings skim the grass tops outward from him and rim-light the blades and the near tree trunks. Wide, low
horizon camera. Rings in moonlight cyan-white with a saffron inner pulse (the REF-0014 note shifts the reel's neon
magenta toward Vedic colours); crimson only as a faint fog tint."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Divyastra Ground Shockwave Pulse"
TARGET_CELL = None
# hero min lowered to 0.008: he stands waist-deep in the grass, so only the upper body shows
CHECKLIST = [
    dict(item="Hero invoking an Astra, centred", src="description", tags=["arjuna"], min=0.008, where="center"),
    dict(item="Expanding luminous horizontal shockwave rings skimming the grass", src="description / animation / assets (shockwave material)", tags=["shock"], min=0.02),
    dict(item="Tall grass field filling the foreground", src="description / assets (grass scatter)", tags=["grass"], min=0.12, where="bottom"),
    dict(item="Dark twilight trees overhead and behind", src="description", tags=["trees"], min=0.05),
    dict(item="Blazing astra glow over the raised hands", src="description / vfx_requirements", tags=["astra"], min=0.001),
    dict(item="Wide low-horizon camera", src="camera_plan", cam=dict(lens_max=28, z_max=1.8, pitch_min=-6, pitch_max=8)),
    dict(item="Near-black twilight lit by the rings with rim bounce on grass and trunks", src="lighting_plan / style lighting", visual=True),
    dict(item="Midnight indigo, cyan-white and saffron glow, olive grass and bark brown", src="style palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: near-black indigo twilight under dark trunks with the rings as the main light, but the soft glow tori read as broad milky bands that wash over the grass instead of crisp rings with rim bounce on the blades", 7: "partial: midnight indigo sky, cyan-white rings and a saffron inner pulse and astra sun; the olive grass and bark brown are mostly lost under the ring glow"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.012, 0.04), horizon=(0.09, 0.07, 0.16), ground=(0.01, 0.01, 0.02), strength=1.0)
    k.ground(c1=(0.025, 0.03, 0.02), c2=(0.05, 0.05, 0.035), scale=0.5)
    gm = k.mat_noise("grass_m", (0.05, 0.08, 0.03), (0.16, 0.2, 0.08), scale=2, rough=0.7, bump=0.1)
    k.tag(k.grass((0, 7.5), (22, 10.5), n=24000, h=(0.35, 0.85), m=gm, seed=2, lean=0.3), "grass")

    bark = k.mat_noise("bark", (0.03, 0.025, 0.02), (0.1, 0.07, 0.05), scale=6, rough=0.9, bump=0.7)
    leaf = k.mat_noise("leaf", (0.015, 0.025, 0.02), (0.05, 0.07, 0.05), scale=6, rough=0.85, bump=0.3)
    for i, (x, y, hh, cr) in enumerate(((-11, 6, 13, 7), (11, 7, 14, 7.5), (-4, 18, 15, 8), (5, 17, 14, 8), (-18, 14, 16, 8),
                                        (18, 15, 15, 8), (-8, 30, 18, 10), (10, 30, 18, 10))):
        w, c = k.tree((x, y, 0), h=hh, trunk_r=0.6 + 0.04 * hh, canopy_r=cr, bark=bark, leaf=leaf, seed=10 + i, canopy_blobs=10)
        k.tag(w, "trees"); k.tag(c, "trees")

    hp = Vector((0, 2.0, 0))
    h = k.hero("arjuna", tuple(hp), face=0, pose_name="arms_raised")
    bpy.context.view_layer.update()
    head = A.bone_pt(h, ["head"]) or Vector((0, 2.0, 1.6))
    orb_p = head + Vector((0, -0.1, 0.75))
    k.tag(k.sphere("astra_orb", 0.14, tuple(orb_p), k.emission("astra_m", (1.0, 0.85, 0.55), 12), seg=16), "astra")
    k.tag(k.halo(tuple(orb_p + Vector((0, 0.05, 0))), 0.45, color=(1.0, 0.65, 0.25), strength=1.4, face_to=(0.4, -4.0, 1.5),
                 rings=1, rays=12, name="astra_halo"), "astra")
    k.light("POINT", tuple(orb_p), color=(1.0, 0.7, 0.35), energy=250, size=0.2)

    cam = Vector((0.4, -4.0, 1.5))
    # expanding horizontal shockwave rings skimming the grass tops (cyan-white outer, saffron inner pulse)
    S = k.shock_rings((hp.x, hp.y, 0.8), [2.0, 3.4, 4.9], color=(0.55, 0.9, 1.0), strength=4.0, thick=0.05)
    S += k.shock_rings((hp.x, hp.y, 0.75), [1.0], color=(1.0, 0.55, 0.15), strength=4.0, thick=0.05, name="shock_in")
    for o in S:
        k.tag(o, "shock")
    # ring light bouncing on grass and trunks: points along the rings
    for R, col, e in ((2.0, (0.55, 0.9, 1.0), 120), (3.4, (0.55, 0.9, 1.0), 160), (4.9, (0.55, 0.9, 1.0), 200),
                      (1.0, (1.0, 0.55, 0.15), 120)):
        for j in range(8):
            a = 2 * math.pi * j / 8 + R
            k.light("POINT", (hp.x + math.cos(a) * R, hp.y + math.sin(a) * R, 1.2), color=col, energy=e, size=0.4)
    k.light("SPOT", (0, 12, 6), color=(0.6, 0.5, 0.9), energy=1500, size=0.3, target=tuple(head), spot=30)   # cool rim on the hero
    k.motes((hp.x, hp.y, 1.6), (6, 4, 1.2), n=90, r=(0.01, 0.025), color=(0.6, 0.9, 1.0), strength=6, name="spark_motes")

    k.camera(tuple(cam), (0, 2.0, 1.5), lens=26)
    k.post(bloom=0.5, bloom_threshold=0.9, vignette=0.3, mist=(10, 40, (0.08, 0.05, 0.12), 0.3), saturation=1.05, contrast=6)
