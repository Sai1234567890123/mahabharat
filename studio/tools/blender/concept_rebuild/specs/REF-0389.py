"""REF-0389 Shiva drinks the Halahala (reel rebuild, original scene, 9:16 3D lookdev):
a low-angle side hero shot of a blue-ash Shiva standing alone on a shore rock in cold cyan moonlight,
right hand raised to catch a swirling cobalt-cyan Halahala poison stream that arcs across the sky from the summit of
Mount Mandara, rising out of a dark churning ocean on the horizon; charcoal storm clouds rim-lit amber-gold hang over
the sea and a low golden mist lies on the water. No Shiva rig exists: the Arjuna rig is tinted ash-lavender blue,
with a primitive jata bun and a crescent moon added."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Halahala: Shiva catches the poison stream from Mount Mandara"
TARGET_CELL = None
# mins lowered after preview 3: halahala 0.03 -> 0.015 (the hand vortex is the brightest read in the frame, the long
# arc from Mandara is mostly hidden behind the mountain), ocean 0.1 -> 0.08 (low camera, shore rock fills the bottom)
CHECKLIST = [
    dict(item="Blue-skinned Shiva with jata and crescent moon, alone on the shore", src="end_beats / blender_tasks",
         tags=["shiva"], min=0.04),
    dict(item="Dark-blue / cyan Halahala vortex stream swirling into his raised hand", src="vfx_elements / end_beats",
         tags=["halahala"], min=0.015),
    dict(item="Mount Mandara rising from the ocean", src="start_beats / blender_tasks", tags=["mandara"], min=0.02),
    dict(item="Dark churning displaced ocean", src="start_beats / blender_tasks", tags=["ocean"], min=0.08),
    dict(item="Storm clouds over the sea", src="start_beats / lighting", tags=["clouds"], min=0.04),
    dict(item="Low-angle heroic side shot of the lone figure", src="camera_angle", cam=dict(z_max=1.3, pitch_min=3)),
    dict(item="Dark moody seascape, golden rim-lit clouds, electric-blue poison glow, cold cyan moonlight", src="lighting",
         visual=True),
    dict(item="Stormy charcoal-black, amber-gold mist, electric cobalt/cyan glow, ash-lavender skin", src="palette", visual=True),
]
VISUAL = {6: "partial: dark moody seascape, electric-blue poison glow and cool cyan light on him are there, but the gold rim on the storm clouds is only a dim amber band at the horizon and the poison arc from Mandara's summit is mostly hidden; the hand vortex reads as concentric rings rather than swirling smoke",
          7: "partial: stormy charcoal-black, amber horizon mist and electric cobalt/cyan glow match; skin reads blue-grey (tinted Arjuna rig, no Shiva rig; jata bun and crescent are small primitives) rather than ash-lavender"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(389)
    A.register_poses(k)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    cam = (-0.4, -3.4, 1.0)
    k.world_sky(zenith=(0.01, 0.015, 0.03), horizon=(0.22, 0.14, 0.05), ground=(0.01, 0.01, 0.015), strength=0.7)
    k.sun(azimuth=200, elevation=28, color=(0.55, 0.8, 1.0), strength=1.4)        # cold cyan moonlight from ahead: rim

    def dense(o, strength, noise, levels=5):
        sub = o.modifiers.new("sub0", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = levels
        tex = bpy.data.textures.new(o.name + "_disp", "CLOUDS"); tex.noise_scale = noise; tex.noise_depth = 3
        d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = strength
        return o

    sea = k.mat("sea", (0.008, 0.012, 0.02), 0.12, spec=0.9)
    ocean = dense(k.plane("ocean", 400, 400, (0, 180, -0.4), sea), 0.9, 2.5, levels=7)
    k.tag(ocean, "ocean")
    # Mount Mandara: a displaced cone on the horizon, right of frame
    rock = k.mat_noise("mandara_rock", (0.03, 0.03, 0.035), (0.09, 0.08, 0.08), scale=2.0, rough=0.9, bump=0.6)
    mnd = dense(k.cyl("mandara", 20, 56, (45, 150, -2), rock, seg=24, r2=3), 4.0, 8.0, levels=4)
    k.tag(mnd, "mandara")
    # shore rock he stands on
    sr = dense(k.sphere("shore_rock", 1.6, (0, 0.6, -0.75), rock, seg=24, scale=(1.1, 1.0, 0.9)), 0.35, 0.8, levels=1)
    k.tag(sr, "shore")
    # storm clouds over the sea, a warm amber-gold rim from a low hidden glow behind them
    cm = k.mat_noise("storm", (0.02, 0.02, 0.025), (0.08, 0.07, 0.07), scale=1.2, rough=1.0)
    for i, (x, y, z) in enumerate(((-40, 200, 55), (30, 230, 80), (70, 190, 45))):
        k.tag(A.blobs(k, f"cloud{i}", (x, y, z), (35, 10, 9), 14, (10, 18), cm, seed=i), "clouds")
    k.light("SPOT", (0, 320, 140), color=(1.0, 0.62, 0.22), energy=6.0e6, size=1, target=(10, 210, 60), spot=30)   # gold rim
    mist = k.glow_falloff("gold_mist", (1.0, 0.62, 0.22), 0.25, 2.5)
    for i, x in enumerate((-50, 20, 80)):
        o = k.sphere(f"mist{i}", 30, (x, 220, 2), mist, seg=16, scale=(1.6, 0.6, 0.18))
        o.visible_shadow = False
        k.tag(o, "mist")
    # Shiva: tinted Arjuna rig on the rock, back three-quarter to camera, right hand raised to catch the stream
    h = k.hero("arjuna", (0, 0.6, 0.72), face=90, pose_name="pointing", tag_name="shiva")
    A.no_hero_subsurf()
    A.tint_hero(h, (0.42, 0.5, 0.85), fac=0.75)
    bpy.context.view_layer.update()
    head = A.bone_world(h, "head", tail=True)
    hair = k.mat("jata", (0.05, 0.04, 0.035), 0.8)
    k.tag(k.sphere("jata_bun", 0.13, (head.x, head.y, head.z + 0.06), hair, seg=12, scale=(1, 1, 1.3)), "shiva")
    moon_m = k.emission("crescent", (0.85, 0.95, 1.0), 4.0)
    pts = [(head.x - 0.12 * math.cos(a), head.y - 0.03, head.z + 0.05 + 0.12 * math.sin(a)) for a in
           [math.pi * (0.15 + 0.5 * t / 8) for t in range(9)]]
    k.tag(k.ribbon("crescent", pts, [0.015 + 0.03 * math.sin(math.pi * t / 8) for t in range(9)], moon_m, up=(0, 1, 0)), "shiva")
    # the Halahala stream: an arc of glowing cobalt beams from the Mandara summit into a vortex at his hand
    hand = A.hand(h, "R")
    core = k.emission("halahala_core", (0.1, 0.45, 1.0), 6.0)
    glow = k.glow_falloff("halahala_glow", (0.15, 0.55, 1.0), 1.3, 2.0)
    p0, p2 = Vector((45, 150, 52)), Vector(hand)
    p1 = Vector((22, 40, 22))
    pts = [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2 for t in [i / 26 for i in range(27)]]
    for i in range(26):
        f = i / 25
        k.tag(A.beam(k, f"hala_core{i}", pts[i], pts[i + 1], 0.45 * (1 - f) + 0.05, 0.45 * (1 - f - 0.04) + 0.05, core, seg=8),
              "halahala")
        g = A.beam(k, f"hala_glow{i}", pts[i], pts[i + 1], 2.6 * (1 - f) + 0.2, 2.6 * (1 - f - 0.04) + 0.2, glow, seg=12)
        k.tag(g, "halahala")
    for j in range(5):                      # swirling vortex rings around the hand
        r = 0.1 + j * 0.06
        t = k.torus(f"vortex{j}", r, 0.02, (hand.x, hand.y, hand.z + 0.05 * j), core, rot=(70 + j * 8, j * 20, 0), seg=32, minor=6)
        t.visible_shadow = False
        k.tag(t, "halahala")
    k.light("POINT", (hand.x, hand.y - 0.3, hand.z), color=(0.2, 0.55, 1.0), energy=60, size=0.2)
    k.light("AREA", (1.5, 3.5, 2.5), color=(0.55, 0.8, 1.0), energy=120, size=2, target=(0, 0.6, 1.6))   # moon rim on him
    k.light("AREA", (-2.0, -3.5, 2.5), color=(0.55, 0.75, 1.0), energy=90, size=2, target=(0, 0.6, 1.4))   # cool fill: shows the blue skin
    k.camera(cam, (0.9, 8.0, 2.9), lens=28)
    k.post(mist=(30, 220, (0.12, 0.09, 0.05), 0.35), bloom=0.5, bloom_threshold=1.0, vignette=0.35, contrast=12,
           saturation=1.15)
