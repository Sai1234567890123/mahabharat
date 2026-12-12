"""REF-0235 Sky duel, Bhishma vs Parashurama: golden-armoured Karna-rig warrior (as Bhishma) hangs in the pale altitude
sky with long arcing crown plumes, spinning his staff into a dive as white-gold lightning arcs erupt from it, the
blue-robed sage-warrior opponent braced below-left above the cloud floor. Matches the reel's dramatic low-angle skyward
hero shot, crisp cool overcast daylight vs blinding warm golden-white lightning (9:16). Original Mahabharata staging."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sky Duel: The Spinning Staff"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Golden-armoured warrior hovering in the sky (Karna rig as Bhishma)", src="start_beats / art_style", tags=["karna"],
         min=0.035, where="upper_half"),
    dict(item="Long arcing crown plumes", src="start_beats / blender_tasks", tags=["plumes"], min=0.004),
    dict(item="Spinning staff with motion streaks", src="start_beats / vfx_elements", tags=["staff"], min=0.01),
    dict(item="White-gold lightning arcs erupting from the staff", src="middle_beats / vfx_elements", tags=["lightning"], min=0.008),
    dict(item="Blue-robed opponent (Parashurama) braced in the sky", src="middle_beats / end_beats", tags=["opponent"], min=0.008),
    dict(item="Cloud floor far below / altitude", src="atmosphere", tags=["clouds"], min=0.05),
    dict(item="Dramatic low-angle skyward hero shot", src="camera_angle", cam=dict(pitch_min=10)),
    dict(item="Crisp cool overcast sky daylight vs blinding warm golden-white lightning and dark rim-lit armour", src="lighting / palette",
         visual=True),
]
VISUAL = {7: "partial: crisp cool cerulean-to-pale sky, white-gold lightning and spin streak off the staff, golden-orange armoured warrior; he is lit bright rather than dark rim-lit, the plumes are thin tan ribbons, and the blue-robed opponent is a pale-blue kit archer with a primitive robe tail. Karna min set 0.035 (medium-wide aerial shot)"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent5 as F
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.18, 0.32, 0.55), horizon=(0.62, 0.7, 0.78), ground=(0.5, 0.55, 0.6), strength=1.2)
    k.sun(azimuth=150, elevation=50, color=(0.95, 0.97, 1.0), strength=3.0, angle=3)
    # hero hovering, staff overhead mid-spin, body twisting into the dive
    loc = Vector((0.6, 7.0, 3.2))
    h = k.hero("karna", tuple(loc), face=-30, pose_name="stand")
    arm(h, "R", (0.5, -0.2, 0.8), (0.3, -0.4, 0.85), (0.2, -0.4, 0.9))
    arm(h, "L", (0.7, -0.3, 0.2), (0.6, -0.7, 0.3), (0.5, -0.8, 0.3))
    h.fingers("R", 85); h.fingers("L", 20)
    h.move("foot_ik.L", (0.1, -0.2, 0.35)); h.move("foot_ik.R", (-0.1, 0.25, 0.1))
    h.turn("head", "X", 12)
    h.key_all(bpy.context.scene.frame_current)
    h.rig.rotation_euler = (math.radians(15), math.radians(-10), math.radians(-30))
    bpy.context.view_layer.update()
    hr, _ = A.hand_pos(h, "R")
    wood = k.mat("staff_dark", (0.08, 0.05, 0.03), 0.4)
    gold = k.mat("staff_gold", (0.9, 0.65, 0.25), 0.25, metal=1.0)
    d = Vector((1.0, 0.2, 0.35)).normalized()
    st = k.cyl("staff", 0.035, 2.6, (0, 0, 0), wood, seg=10)
    st.location = hr - d * 1.3; st.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(st, "staff")
    for s in (-1, 1):
        k.tag(k.sphere(f"staff_cap{s}", 0.07, tuple(hr + d * 1.3 * s), gold, seg=10), "staff")
    # spin streak (smear disc around the hand)
    for i, (r, a0, a1) in enumerate(((1.3, 20, 250), (1.15, 200, 330))):
        sm = k.smear(tuple(hr), r, a0, a1, width=0.3, color=(1.0, 0.92, 0.75), strength=5, plane_rot=(70, 15, -30), name=f"spin{i}")
        k.tag(sm, "staff")
    # white-gold lightning erupting off the staff ends
    bm = k.emission("bolt_wg", (1.0, 0.92, 0.7), 35)
    rnd = random.Random(5)
    for i in range(7):
        s0 = hr + d * 1.3 * (1 if i % 2 else -1)
        e = s0 + Vector((rnd.uniform(-2.5, 2.5), rnd.uniform(-1, 1), rnd.uniform(-2.5, 1.5)))
        k.tag(F.bolt(k, tuple(s0), tuple(e), 9, 0.3, bm, 30 + i, f"arc{i}", w=0.05), "lightning")
    k.light("POINT", tuple(hr), color=(1.0, 0.85, 0.55), energy=1500, size=0.3)
    # crown plumes: long arcing ribbons from the crown sweeping back
    plume = k.mat("plume", (0.6, 0.35, 0.12), 0.6)
    bpy.context.view_layer.update()
    head = h.rig.matrix_world @ h.pb["head"].head if "head" in h.pb else loc + Vector((0, 0, 1.75))
    head = Vector(head) + Vector((0, 0, 0.28))
    for s in (-1, 1):
        pts = [head + Vector((s * 0.06, 0, 0)), head + Vector((s * 0.35, 0.3, 0.6)), head + Vector((s * 0.9, 0.7, 0.9)),
               head + Vector((s * 1.6, 1.0, 0.7)), head + Vector((s * 2.2, 1.3, 0.2))]
        r = k.ribbon(f"plume{s}", pts, [0.05, 0.09, 0.09, 0.07, 0.02], plume, up=(0, 1, 0.3))
        r.modifiers.new("s", "SOLIDIFY").thickness = 0.02
        k.tag(r, "plumes")
    # opponent below-left: blue-robed figure (kit soldier re-robed), braced on a cloud
    blue = k.mat("blue_robe", (0.35, 0.55, 0.7), 0.7)
    op = k.kit("krk_pandava_archer", (-2.3, 10.5, 0.3), 40, 1.2, blue)
    k.tag(op, "opponent")
    k.tag(k.ribbon("op_robe", [(-2.3, 10.6, 1.6), (-2.9, 11.0, 1.7), (-3.7, 11.3, 1.4), (-4.5, 11.5, 1.5)], [0.4, 0.45, 0.35, 0.1],
                   blue, up=(0, 1, 0.3)), "opponent")
    # cloud floor below
    cl = A.solid_clouds((0, 38, -3), (40, 18, 1.0), n=24, r=(4, 9), c1=(0.6, 0.65, 0.72), c2=(0.92, 0.94, 0.96), seed=3,
                        name="cloudfloor", emit=0.4)
    k.tag(cl, "clouds")
    k.camera((1.3, 4.1, 1.7), (0.2, 7.5, 3.7), lens=24, roll=-8)
    k.post(bloom=0.8, bloom_threshold=0.9, vignette=0.3, saturation=1.05, contrast=8)
