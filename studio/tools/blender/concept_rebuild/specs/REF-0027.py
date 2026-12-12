"""REF-0027 rebuild (9:16): clean greyblock fight-previs playblast of a Bhima street smash. Low street angle between
matte grey blockout buildings: a glossy obsidian-black brawler (Karna rig re-skinned as a Bhima stand-in, no Bhima rig)
lands crouched after slamming the asphalt; 2D black-and-white debris spikes and radial shatter lines burst from the
impact, grey clay Kaurava soldiers are launched into the air, and yellow arrow tracers streak past (the reel's gunfire
becomes arrows). Neutral viewport sky light keeps every silhouette readable."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Greyblock previs: Bhima street smash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Glossy obsidian-black brawler crouched after the slam", src="start_beats / mahabharata_application", tags=["bhima"], min=0.03),
    dict(item="Matte grey blockout buildings lining the street", src="art_style / blender_tasks", tags=["buildings"], min=0.2),
    dict(item="Grey clay soldiers launched into the air by the impact", src="end_beats / middle_beats", tags=["soldiers"], min=0.01),
    dict(item="2D black-and-white debris spikes and radial shatter lines", src="vfx_elements / start_beats", tags=["spikes"], min=0.01),
    dict(item="Yellow tracer streaks (arrows in place of gunfire)", src="middle_beats / vfx_elements", tags=["tracers"], min=0.002),
    dict(item="Dynamic low street angle", src="camera_angle", cam=dict(z_max=2.0, pitch_min=0)),
    dict(item="Clean neutral viewport light; greys, obsidian black, white flashes, crimson and yellow accents", src="lighting / palette", visual=True),
    dict(item="Kinetic heavy-impact brawl in clean previs greyblock space", src="atmosphere / animation_style", visual=True),
]
VISUAL = {6: "pass: neutral grey sky and matte grey blocks, glossy black brawler with white eyes and crimson mouth, white flash and black ink spikes, yellow tracers; the obsidian picks up some warm yellow specular",
          7: "pass: low street angle, slam crater with radial spikes, debris and clay soldiers flung into the air read as a kinetic previs brawl; Bhima is the Karna rig re-skinned (no Bhima rig)"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(27)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.42, 0.45, 0.5), horizon=(0.7, 0.72, 0.74), ground=(0.3, 0.3, 0.3), strength=1.3)
    k.sun(azimuth=140, elevation=50, color=(1.0, 0.98, 0.95), strength=3.0)
    k.tag(k.ground(c1=(0.22, 0.22, 0.23), c2=(0.3, 0.3, 0.31), scale=0.5, bump=0.2), "street")
    grey = k.mat("clay_grey", (0.5, 0.5, 0.52), 0.85)
    grey2 = k.mat("clay_grey2", (0.38, 0.38, 0.4), 0.85)
    B = []
    for sx in (-1, 1):
        for i in range(6):
            w, d, h = rnd.uniform(7, 10), rnd.uniform(8, 12), rnd.uniform(14, 34)
            B.append(k.box(f"bld{sx}_{i}", (w, d, h), (sx * (7 + w / 2), 4 + i * 12, h / 2), grey if i % 2 else grey2))
            for f in range(int(h / 4)):
                B.append(k.box(f"ledge{sx}_{i}_{f}", (0.3, d * 0.9, 0.25), (sx * 7 - sx * 0.1, 4 + i * 12, 3 + f * 4), grey2))
    for o in B:
        k.tag(o, "buildings")

    # obsidian brawler crouched over the impact point
    obs = k.mat("obsidian", (0.012, 0.012, 0.016), 0.12, spec=0.9)
    h = k.hero("karna", (0.0, 6.0, 0), face=200, pose_name="braced", tag_name="bhima")
    h.move("torso", (0, -0.1, -0.35))
    import bpy
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.set_mat(h.rig, obs)
    hd = A.bone_pt(h, ["head", "spine_fk.006"]) or Vector((0, 5.6, 1.6))
    eye = k.emission("eyes_white", (1, 1, 1), 4.0)
    for sx in (-1, 1):
        k.tag(k.sphere(f"eye{sx}", 0.035, (hd.x + sx * 0.05, hd.y - 0.14, hd.z + 0.1), eye, seg=8, scale=(1.4, 0.6, 0.8)), "eyes")
    k.tag(k.sphere("mouth", 0.05, (hd.x, hd.y - 0.15, hd.z + 0.0), k.emission("mouth_red", (0.8, 0.02, 0.03), 2.0), seg=8,
                   scale=(1.3, 0.5, 0.6)), "eyes")

    # 2D impact: black/white spikes radiating from the slam point + radial ink shatter lines on the asphalt
    blk = k.emission("ink_black", (0.0, 0.0, 0.0), 1.0)
    wht = k.emission("flash_white", (1.0, 1.0, 1.0), 3.0)
    S = []
    for j in range(16):
        a = 2 * math.pi * j / 16 + rnd.uniform(-0.15, 0.15)
        L = rnd.uniform(1.5, 3.5) if math.sin(a) > 0.2 else rnd.uniform(0.5, 1.0)
        base = Vector((math.cos(a) * 0.8, 6.0 + math.sin(a) * 0.8, 0.05))
        tip = base + Vector((math.cos(a) * L * 0.6, math.sin(a) * L * 0.6, L * rnd.uniform(0.5, 1.1)))
        S.append(k.ribbon(f"spike{j}", [base, base.lerp(tip, 0.5), tip], [0.45, 0.28, 0.02], blk if j % 3 else wht,
                          up=(math.cos(a + 1.57), math.sin(a + 1.57), 0)))
    S.append(A.cracks(k, (0, 6.0, 0), n=14, r=6, m=blk, z=0.02, seed=3, width=0.09))
    for o in S:
        k.tag(o, "spikes")
    flash = k.sphere("impact_flash", 1.0, (0, 6.2, 0.2), k.glow_falloff("impact_flash_m", (1, 1, 1), 1.2, 2.0), seg=16,
                     scale=(2.2, 1.2, 0.6))
    flash.visible_shadow = False
    k.tag(flash, "flash")
    # debris chunks
    D = [k.box(f"chunk{j}", tuple(rnd.uniform(0.15, 0.5) for _ in range(3)),
               (rnd.uniform(-4, 4), 6 + rnd.uniform(-2, 3), rnd.uniform(0.5, 5)), grey2,
               rot=tuple(rnd.uniform(0, 90) for _ in range(3))) for j in range(30)]
    k.tag(k.join(D, "debris"), "debris")

    # clay soldiers launched skyward
    sol = k.mat("soldier_clay", (0.62, 0.62, 0.64), 0.8)
    for j, (x, y, z, rx, ry) in enumerate(((-3.2, 9, 4.5, 40, -30), (3.4, 11, 6.5, -50, 25), (-1.2, 14, 8.5, 120, 10),
                                           (2.0, 7.5, 2.6, 70, 60))):
        s = k.kit("krk_kaurava_soldier", (x, y, z), face=rnd.uniform(0, 360), m=sol)
        s.rotation_euler.x = math.radians(rx)
        s.rotation_euler.y = math.radians(ry)
        k.tag(s, "soldiers")
    # yellow arrow tracers + muzzle-style pops from archers down the street
    yel = k.emission("tracer_yellow", (1.0, 0.85, 0.1), 6.0)
    for j in range(7):
        p0 = Vector((rnd.uniform(-5, 5), rnd.uniform(16, 26), rnd.uniform(1.5, 4)))
        p1 = p0 + (Vector((rnd.uniform(-2, 2), 6.5, 1.6)) - p0).normalized() * rnd.uniform(8, 14)
        k.tag(k.ribbon(f"tracer{j}", [p0, p1], [0.3, 0.06], yel, up=(0, 0, 1)), "tracers")
    for j, x in enumerate((-4.5, 1.5, 4.0)):
        k.tag(k.sphere(f"pop{j}", 0.35, (x, 46, 1.6), k.emission(f"pop_m{j}", (1.0, 0.9, 0.2), 6.0), seg=8, scale=(1.5, 0.3, 1.0)),
              "tracers")
    k.soldier_line(-5, 5, 48, 7, kind="krk_kaurava_soldier", m=sol, face=180, tag_name="archers")

    k.camera((1.0, 2.7, 0.45), (-0.1, 9, 2.3), lens=24, roll=-6)
    k.post(bloom=0.3, bloom_threshold=1.2, ink=0.6, vignette=0.2, contrast=10)
