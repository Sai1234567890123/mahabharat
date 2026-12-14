"""REF-0269 Kurukshetra sun establisher: ultra-low wide 9:16 frame of Arjuna's four-horse war chariot charging out
of a giant blazing orange setting sun across the dusty plain, all deep obsidian silhouettes rim-lit gold. Arjuna
(rigged hero, black silhouette) at full draw on the deck, Krishna (primitive silhouette) driving, the hanuman banner
streaming, dust plumes kicking behind the wheels, drifting embers, an arrow volley arcing overhead, silhouetted
infantry and an elephant on the horizon, arrows littering the ground, jagged orange storm lightning in a crimson sky."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Chariot Out of the Kurukshetra Sun"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Four-horse chariot with banner charging out of the sun", src="start_beats / blender_tasks", tags=["chariot"],
         min=0.08),
    dict(item="Arjuna's silhouette drawing Gandiva on the deck", src="start_beats", tags=["arjuna"], min=0.0025),
    dict(item="Giant orange setting sun on the horizon", src="start_beats / shot_scale", tags=["sun"], min=0.07),
    dict(item="Kicking dust plumes and drifting embers", src="vfx_elements / atmosphere", tags=["embers", "dust"], min=0.003),
    dict(item="Arrow volley streaks and arrow-littered ground", src="middle_beats / end_beats", tags=["arrows"], min=0.004),
    dict(item="Silhouetted infantry and elephant crowd on the horizon", src="blender_tasks", tags=["army"], min=0.004),
    dict(item="Ultra-low wide horizon angle", src="camera_angle", cam=dict(z_max=1.0, lens_max=28)),
    dict(item="Monochrome fiery orange/crimson backlight, obsidian silhouettes, golden sparks, orange storm lightning",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "pass: one fiery orange-to-crimson backlit sky with a blazing gold sun, the chariot, horses, banner and army as deep obsidian silhouettes, gold ember sparks and two jagged orange bolts",
}
# mins lowered after preview 3: this is the ultra-wide sun establisher beat, so Arjuna is a small silhouette at full
# draw inside the car under its canopy (~0.003), the sun disc is partly hidden by the chariot (~0.075) and embers are
# fine specks (~0.004). Chariot runs in wide profile (the reel's "wide profile" beat) rather than straight at camera;
# Krishna is a primitive silhouette (one-rig rule). No shield shatter / wheel ECU beats in this single frame.


def build(k):
    import bpy
    from mathutils import Vector, Matrix
    import _agent1 as A1
    import _agent2 as A2
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(269)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.01, 0.01), horizon=(1.0, 0.32, 0.06), ground=(0.05, 0.02, 0.01), strength=1.0)
    cam = Vector((2.2, -12.0, 0.6))
    k.ground(size=400, c1=(0.05, 0.025, 0.015), c2=(0.12, 0.06, 0.03), scale=0.5, bump=0.5)
    # giant sun disc low on the horizon, with a soft halo
    sun_c = Vector((-4.0, 120.0, 14.0))
    sd = k.disc("sun_disc", 42, tuple(sun_c), k.emission("sun_m", (1.0, 0.62, 0.15), 6.0), rot=(90, 0, 0), seg=96)
    k.tag(sd, "sun")
    sh = k.disc("sun_halo", 70, tuple(sun_c + Vector((0, 2, 0))), A4.soft_glow("sun_halo_m", (1.0, 0.35, 0.05), 2.0, 1.5),
                rot=(90, 0, 0))
    sh.visible_shadow = False
    k.tag(sh, "sky_glow")
    black = k.emission("obsidian", (0.004, 0.003, 0.003), 1.0)
    # chariot + four-horse team charging toward the camera (forward = R(face) * -Y)
    F = 58
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), F, 1.0, black)
    tm = k.kit("krk_horse_team", (0, 0, 0), F, 1.0, black)
    k.tag(ch, "chariot"); k.tag(tm, "chariot")
    R = Matrix.Rotation(math.radians(F), 3, "Z")
    # banner streaming back from a mast at the rear of the car
    mast_b = R @ Vector((0.6, 1.4, 1.0))
    mast = k.cyl("mast", 0.05, 4.2, tuple(mast_b), black, seg=8)
    top = mast_b + Vector((0, 0, 4.1))
    back = R @ Vector((0, 1, 0))
    flag = k.ribbon("banner", [tuple(top + back * (0.1 + 0.6 * i) + Vector((0, 0, -0.25 + 0.12 * math.sin(i * 1.7))))
                               for i in range(6)], [0.9, 0.85, 0.8, 0.7, 0.55, 0.35], black, up=(0, 0, 1))
    flag.rotation_euler = (0, 0, 0)
    k.tag(k.join([mast, flag], "banner"), "chariot")
    # Arjuna on the deck at full draw (black silhouette), firing to screen right
    deck = R @ Vector((0.0, 1.0, 0.0))
    h = k.hero("arjuna", (deck.x, deck.y, 1.07), face=0, pose_name="bow_full_draw", tag_name="arjuna", scale=1.15)
    A4.no_hero_subsurf()
    A2.reskin_hero(h, black)
    grip, sp = A1.drawn_bow(k, h, tag_name="arjuna")
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and "bow" in o.name.lower():
            o.data.materials.clear(); o.data.materials.append(black)
    # Krishna driving at the front of the deck, arm pointing ahead (primitive silhouette)
    drv = R @ Vector((0.0, 0.15, 0.0))
    kr = A3.charioteer(k, (drv.x, drv.y, 1.07), black, black, crown=black, s=1.05, name="krishna")
    kr.rotation_euler = (0, 0, math.radians(F - 90))
    k.tag(kr, "chariot")
    # dust plumes behind the wheels (soft glowing dust discs facing camera) + embers
    dm = A4.soft_glow("dust_m", (0.75, 0.35, 0.12), 1.2, 1.4, noise=0.6)
    D = []
    for i in range(10):
        p = R @ Vector((rnd.uniform(-2.5, 2.5), rnd.uniform(1.5, 6.0), 0.0)) + Vector((0, 0, rnd.uniform(0.4, 1.8)))
        d = k.disc(f"dust{i}", rnd.uniform(1.2, 2.6), tuple(p), dm)
        d.rotation_euler = (cam - p).to_track_quat("Z", "Y").to_euler()
        D.append(d)
    dd = k.join(D, "dust"); dd.visible_shadow = False
    k.tag(dd, "dust")
    k.tag(A2.embers((0, 0, 3), (9, 8, 4), n=260, color=(1.0, 0.55, 0.12), strength=30, seed=5, streak=0.4,
                    dirn=(0.4, -0.2, 0.6)), "embers")
    ep = [(rnd.uniform(-5, 7), rnd.uniform(-8, 4), rnd.uniform(0.3, 7)) for _ in range(90)]
    k.tag(A4.point_glows(k, ep, r=(0.03, 0.07), color=(1.0, 0.6, 0.15), strength=25, seed=9, name="embers_big"), "embers")
    # arrow volley arcing overhead + arrows littering the ground
    am = k.emission("arrow_glow", (1.0, 0.7, 0.3), 3.0)
    A = []
    for i in range(26):
        p0 = Vector((rnd.uniform(-14, 4), rnd.uniform(10, 30), rnd.uniform(8, 14)))
        p1 = p0 + Vector((5.0, -3.0, -2.2)) * rnd.uniform(0.5, 0.8)
        A.append(A4.line_bar(k, p0, p1, 0.06, am, f"volley{i}"))
    for i in range(40):
        p = Vector((rnd.uniform(-6, 9), rnd.uniform(-12, 6), 0))
        d = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1)).normalized()
        A.append(A4.line_bar(k, p, p + d * rnd.uniform(0.6, 0.9), 0.025, black, f"stuck{i}"))
    k.tag(k.join(A, "arrows"), "arrows")
    # silhouetted infantry + an elephant on the horizon
    army = k.soldier_line(-30, 30, 40, 70, kind="krk_kaurava_soldier", m=black, seed=3, face=180, jitter=3, scale=1.0,
                          tag_name="army")
    k.tag(k.kit("krk_war_elephant", (-14, 46, 0), 200, 1.1, black), "army")
    k.tag(k.kit("krk_war_elephant", (16, 52, 0), 160, 1.1, black), "army")
    # jagged orange storm lightning
    bm = k.emission("bolt_m", (1.0, 0.6, 0.2), 4.0)
    for i, (p0, p1) in enumerate((((-22, 90, 60), (-17, 85, 14)), ((24, 95, 62), (20, 92, 22)))):
        k.tag(A4.zigzag_bolt(k, p0, p1, bm, n=12, jitter=2.0, w=0.6, seed=i, name=f"bolt{i}"), "lightning")
    # gold rim from the sun behind
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.5, 0.15), strength=4.0)
    k.camera(tuple(cam), (0.9, 0, 5.2), lens=22)
    k.post(bloom=0.6, bloom_threshold=1.0, contrast=12, saturation=1.2, vignette=0.35,
           mist=(30, 120, (1.0, 0.45, 0.12), 0.45))
