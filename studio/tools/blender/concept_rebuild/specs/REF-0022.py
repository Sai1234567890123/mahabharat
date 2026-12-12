"""REF-0022 rebuild (Sudarshana Chakra beat): golden-hour shoreline in 2D-anime cel look. Low camera on the wet sand
looks through the carved golden Sudarshana Chakra as it rises out of the sand, dripping water; Krishna stands on the
mirror-wet shore framed inside the ring, backlit by a sunset sun on the horizon of a dark slate sea. Spent arrows with
crimson fletching stand in the sand in the foreground. The Krishna rig's own blue-violet skin stands in for the teal-blue skin. Matches
the reel's framing, light and palette only: no character, weapon design or shot of the reel is copied."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sudarshana Rises on the Sunset Shore"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna on the wet shore, framed in the centre of the ring", src="middle_beats / mahabharata_application", tags=["krishna"], min=0.008, where="center"),
    dict(item="Carved golden chakra rising from the sand, framing him", src="middle_beats / blender_tasks", tags=["chakra"], min=0.06),
    dict(item="Arrows with crimson fletching stuck in the wet sand", src="start_beats / palette", tags=["arrows"], min=0.004),
    dict(item="Dark slate ocean and mirror-like wet shore", src="start_beats / palette", tags=["sea"], min=0.08),
    dict(item="Dripping water streams off the rising ring", src="vfx_elements", tags=["drips"], min=0.0005),
    dict(item="Low-angle shoreline OTS framing through the chakra", src="camera_angle / camera_movement", cam=dict(z_max=1.0, lens_max=35, pitch_min=-2)),
    dict(item="Warm golden-hour horizon rim light and emissive golden chakra glow", src="lighting", visual=True),
    dict(item="2D anime cel look: dark linework, 2-tone shading, teal-blue skin, gold, sunset amber, slate sea", src="art_style / palette", visual=True),
]
VISUAL = {6: "pass: low sunset sun glowing on the horizon behind Krishna rims him and streaks the mirror-wet sand; the gold ring and its glowline read warm and emissive", 7: "partial: dark ink lines and posterized 2-tone shading over teal-slate sky, gold, sunset amber and slate sea, but the wet sand goes blotchy beige under posterize, the crimson fletching is tiny, and the rig's blue-violet skin stands in for teal-blue"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sd = Vector((0.15, 1.0, math.tan(math.radians(3.5)))).normalized()
    k.world_sky(zenith=(0.12, 0.16, 0.3), horizon=(1.0, 0.55, 0.22), ground=(0.2, 0.12, 0.1), strength=1.0, sun_dir=sd,
                sun_color=(1.0, 0.75, 0.4), sun_glow=4.0, glow_size=0.012)
    k.sun(azimuth=175, elevation=5, color=(1.0, 0.62, 0.3), strength=2.5)
    k.light("AREA", (0, -14, 6), color=(0.55, 0.6, 0.85), energy=2500, size=12, target=(0, 2, 1))   # cool twilight fill

    sand = k.mat_noise("wet_sand", (0.22, 0.15, 0.1), (0.34, 0.24, 0.15), scale=2, rough=0.3, bump=0.1)
    k.tag(k.plane("shore", 80, 40, (0, -10, 0), sand), "sea")
    k.tag(k.plane("wet_mirror", 80, 14, (0, 6, 0.005), k.mat("mirror_sand", (0.12, 0.1, 0.1), 0.04, spec=0.8)), "sea")
    k.tag(k.plane("ocean", 800, 400, (0, 213, -0.05), k.mat("slate_sea", (0.03, 0.05, 0.07), 0.08, spec=0.7)), "sea")

    kp = Vector((0.0, 2.0, 0))
    h = k.hero("krishna", tuple(kp), face=8, pose_name="stand")
    bpy.context.view_layer.update()
    head = A.bone_pt(h, ["head"]) or Vector((0, 3, 1.6))

    cam = Vector((0.1, -7.6, 0.55))
    cpos = Vector((0.0, -4.0, 0.85))
    R = 1.12
    gold = k.mat("chakra_gold", (1.0, 0.68, 0.2), 0.3, metal=1.0)
    glow = k.emission("chakra_glow", (1.0, 0.75, 0.3), 4.0)
    # open carved ring (no hub or spokes, so it frames the shot): rim, inner carved band, beads, outward blade teeth
    C = [k.torus("chakra_rim", R, 0.08, (0, 0, 0), gold, rot=(90, 0, 0), seg=96, minor=10),
         k.torus("chakra_inner", R * 0.86, 0.035, (0, 0, 0), gold, rot=(90, 0, 0), seg=96, minor=8),
         k.torus("chakra_glowline", R * 0.93, 0.018, (0, -0.03, 0), glow, rot=(90, 0, 0), seg=96, minor=6)]
    for i in range(24):
        a = 2 * math.pi * i / 24
        C.append(k.sphere(f"chakra_bead{i}", 0.04, (math.cos(a) * R * 0.93, -0.02, math.sin(a) * R * 0.93), gold, seg=8))
        b = a + math.pi / 24
        C.append(k.ribbon(f"chakra_tooth{i}", [(math.cos(a) * R, 0, math.sin(a) * R), (math.cos(b) * R * 1.28, 0, math.sin(b) * R * 1.28)],
                          [0.16, 0.0], gold if i % 2 else glow, up=(0, 1, 0)))
    ch = k.join(C, "chakra")
    ch.location = cpos
    ch.rotation_euler = (cam - cpos).to_track_quat("-Y", "Z").to_euler()
    k.tag(ch, "chakra")
    k.light("POINT", tuple(cpos + Vector((0, -0.6, 0.4))), color=(1.0, 0.7, 0.3), energy=120, size=0.4)
    # small sand spill where the ring breaks the surface
    k.sphere("sand_heap", 1.0, (cpos.x, cpos.y, -0.78), sand, seg=24, scale=(1.3, 0.5, 0.9))
    # dripping water streams off the ring
    wm = k.emission("drip_m", (0.7, 0.9, 1.0), 2.5)
    D = []
    for i, a in enumerate((200, 230, 260, 290, 320, 340)):
        p = cpos + Vector((math.cos(math.radians(a)) * R, -0.1, math.sin(math.radians(a)) * R + 0.02))
        if p.z < 0.05:
            continue
        D.append(k.ribbon(f"drip{i}", [p, p - Vector((0, 0, min(p.z, 0.4 + 0.1 * i)))], [0.025, 0.006], wm, up=(0, 1, 0)))
    for o in D:
        o.visible_shadow = False
        k.tag(o, "drips")

    # spent arrows in the sand, crimson fletching
    shaft = k.mat("arrow_shaft", (0.35, 0.24, 0.12), 0.6)
    tipm = k.mat("arrow_tip", (0.5, 0.5, 0.5), 0.3, metal=1.0)
    red = k.mat("fletch_red", (0.75, 0.05, 0.05), 0.6)
    import random
    rnd = random.Random(4)
    for i, (x, y) in enumerate(((-0.38, -6.4), (0.45, -6.0), (-0.75, -5.3), (0.85, -5.0), (-1.2, -1.0), (1.2, 0.5), (-1.0, 1.5), (1.5, -2.5))):
        tilt = Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.5, -0.1), 1.0)).normalized()
        p0 = Vector((x, y, -0.1))
        p1 = p0 + tilt * 0.95
        a = k.arrow(tuple(p1), tuple(p0), r=0.012, m=shaft, head_m=tipm, name=f"arrow{i}")
        k.tag(a, "arrows")
        for j, sgn in enumerate((-1, 1)):
            f = k.ribbon(f"fletch{i}{j}", [p1 - tilt * 0.2, p1], [0.05, 0.02], red, up=(sgn, 0, 0.2))
            k.tag(f, "arrows")

    k.camera(tuple(cam), (0.0, 0, 1.3), lens=30)
    k.post(bloom=0.2, bloom_threshold=1.4, posterize=10, ink=0.8, vignette=0.2, saturation=1.15, contrast=6)
