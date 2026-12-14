"""REF-0212 Leap through the banner rigging (reel rebuild, original Mahabharata scene): low Dutch-angle shot up the
bronze dhvaja mast of a war chariot at dusk on Kurukshetra. Arjuna leaps mid-air across the mast's rope stays, one
hand reaching for a line, his uttariya and dhoti ends whipping behind in long arcs, a near-black silhouette with a
fiery rim against an intense crimson-orange backlit sky of red smoke; a fire-arrow blast bursts behind the rigging,
embers fly, a Kaurava warrior charges in silhouette below and a huge bronze chariot wheel fills the bottom corner.
Anime cel look (posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Arjuna Leaps the Banner Rigging"
TARGET_CELL = None
# arjuna min 0.015: a side-on mid-air leap silhouette reads clearly at ~0.02 of a 9:16 frame
CHECKLIST = [
    dict(item="Hero mid-leap, a clear silhouette against the bright backlit sky", src="middle_beats / blender_tasks",
         tags=["arjuna"], min=0.015),
    dict(item="Overlapping uttariya / dhoti arcs trailing the leap", src="animation_style / mahabharata_application",
         tags=["cloth"], min=0.006),
    dict(item="Rope stays and rigging lines whipping across the frame", src="middle_beats / vfx_elements", tags=["ropes"],
         min=0.008),
    dict(item="Explosive blast with sparks and flying embers", src="start_beats / vfx_elements", tags=["blast", "embers"],
         min=0.003),
    dict(item="Warm bronze machinery: mast and giant chariot wheel; a heavy warrior charging below",
         src="end_beats / palette", tags=["bronze", "charger"], min=0.01),
    dict(item="Low upward Dutch angle along the mast", src="camera_angle", cam=dict(z_max=1.5, pitch_min=10)),
    dict(item="Intense crimson-orange backlight turning the figures near-black with fiery rim edges", src="lighting",
         visual=True),
    dict(item="Deep scarlet, fiery vermilion, silhouette black, warm bronze highlights; red smoky haze", src="palette / atmosphere",
         visual=True),
]
VISUAL = {6: "partial: intense crimson-orange sky backlights the mast, rigging, leaping Arjuna and the charging warrior into near-black shapes; the fiery rim is only a faint red edge and the leap pose and trailing cloth merge into one dark mass at thumbnail size", 7: "partial: deep scarlet, vermilion and silhouette black dominate with red smoke banks and embers; the bronze mast and wheel read as dark rather than warm bronze, and the blast is a flat white disc with spikes (no pencil-study strip, single final frame only)"}
CAM = (0.6, -9.0, 1.0)


def build(k):
    import bpy
    from mathutils import Vector
    import moves
    import _agent3 as A3
    rnd = random.Random(212)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.6, 0.06, 0.03), horizon=(1.0, 0.45, 0.1), ground=(0.08, 0.02, 0.01), strength=1.6)
    # strong backlight from behind the scene (camera at -Y), weak warm fill so faces stay near-black
    k.sun(azimuth=180, elevation=18, color=(1.0, 0.35, 0.08), strength=5.0, angle=2)
    k.ground(size=300, c1=(0.08, 0.02, 0.01), c2=(0.16, 0.05, 0.02), scale=0.3)
    # red nebula smoke banks behind the rigging
    S = A3.cloud_cards(k, (0, 40, 6), (30, 6, 6), 14, r=(6, 12), c1=(0.45, 0.04, 0.02), c2=(0.9, 0.2, 0.05), strength=1.0,
                       seed=3, name="smoke", squash=0.55)
    for o in S:
        k.tag(o, "smoke")
    # bronze dhvaja mast with a crossbar spar and a pennant
    bronze = k.mat("bronze", (0.55, 0.3, 0.12), 0.35, metal=1.0)
    M = [k.cyl("mast", 0.22, 17, (-4.5, 7.0, 0), bronze, seg=16, r2=0.14),
         k.cyl("spar", 0.12, 9, (-9.0, 7.0, 12.5), bronze, seg=12, rot=(0, 90, 0)),
         k.torus("mast_ring", 0.32, 0.08, (-4.5, 7.0, 12.5), bronze, seg=24, minor=6)]
    k.tag(M, "bronze")
    flag = k.ribbon("pennant", [(-4.5, 7.0, 16.3), (-2.5, 7.3, 16.0), (-0.3, 7.6, 16.4), (1.5, 7.8, 15.9)],
                    [1.4, 1.2, 0.9, 0.4], k.mat("pennant_m", (0.6, 0.05, 0.02), 0.8))
    k.tag(flag, "bronze")
    # giant bronze chariot wheel in the bottom-right corner, near camera
    whl = k.wheel((3.6, 1.0, 1.4), r=1.4, spokes=12, m=bronze, rim_m=bronze, face=70, name="big_wheel")
    for o in (whl if isinstance(whl, (list, tuple)) else [whl]):
        k.tag(o, "bronze")
    # rope stays from the mast top and spar
    rope = k.mat("rope", (0.05, 0.02, 0.01), 0.9)
    top = Vector((-4.5, 7.0, 16.5))
    R = []
    for i, end in enumerate(((7.0, 9.0, 0.0), (5.0, 3.5, 0.0), (-9.0, 4.0, 0.0), (-13.5, 7.0, 12.5))):
        e = Vector(end)
        sag = (top + e) / 2 + Vector((0, 0, -0.4))
        pts = [top.lerp(sag, t / 6) if t <= 6 else sag.lerp(e, (t - 6) / 6) for t in range(13)]
        R.append(A3.streak(k, f"stay{i}", pts, [0.07] * 13, rope, CAM))
    # loose whipping line the hero reaches for
    pts = [Vector((-4.5, 7.0, 12.5)) + Vector((0.4 * t, -0.55 * t, -0.42 * t + 0.6 * math.sin(t * 0.7))) for t in range(16)]
    R.append(A3.streak(k, "loose_line", pts, [0.06] * 16, rope, CAM))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "ropes")
    # fire-arrow blast behind the rigging (upper right), embers
    bc = Vector((7.0, 24.0, 17.0))
    B = [k.sphere("blast_core", 2.6, tuple(bc), k.emission("blast_m", (1.0, 0.9, 0.6), 3.0), seg=16),
         A3.starburst(k, tuple(bc + Vector((0, -1, 0))), 20, r=(3.0, 9.0), w=0.6, m=k.emission("spark_m", (1.0, 0.8, 0.4), 3.0),
                      cam=CAM, seed=4)]
    for o in B:
        k.tag(o, "blast")
    k.tag(k.motes((1.5, 4, 7), (8, 6, 7), n=150, r=(0.03, 0.065), color=(1.0, 0.5, 0.12), strength=3, seed=5, name="embers"),
          "embers")
    # Arjuna mid-leap to screen right across the stays, reaching for the loose line
    hp = Vector((0.3, -4.0, 2.8))
    h = k.hero("arjuna", tuple(hp), face=75, pose_name="stand", tag_name="arjuna")
    A3.no_hero_subsurf()
    h.move("foot_ik.L", (0, -0.45, 0.55)); h.turn("foot_ik.L", "X", -25)
    h.move("foot_ik.R", (0, 0.5, 0.4)); h.turn("foot_ik.R", "X", 40)
    h.move("torso", (0, -0.08, -0.05)); h.turn("torso", "X", 14, keep=True)
    moves.arm(h, "L", (0.25, -0.55, 0.8), (0.15, -0.45, 0.88), (0.1, -0.4, 0.9))      # reaching up-forward
    moves.arm(h, "R", (0.55, 0.55, -0.35), (0.45, 0.7, -0.2), (0.4, 0.75, -0.15))     # flung back for balance
    h.turn("head", "X", -12)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    sh = (h.rig.matrix_world @ h.pb["chest"].matrix).translation
    hip = (h.rig.matrix_world @ h.pb["torso"].matrix).translation
    # uttariya (shoulder cloth) and dhoti end whipping back opposite the leap (hero moves +X): S-curve arcs
    cloth = k.mat("uttariya", (0.35, 0.03, 0.02), 0.7)
    C = []
    for j, (root, L, amp, w0) in enumerate(((sh, 1.9, 0.35, 0.4), (hip, 1.4, 0.25, 0.3))):
        pts = [root + Vector((-L * t / 10, 0.8 * t / 10, amp * math.sin(t * 0.8 + j) - 0.25 * t / 10)) for t in range(11)]
        c = A3.streak(k, f"cloth{j}", pts, [w0 * (1 - 0.6 * t / 10) for t in range(11)], cloth, CAM)
        c.modifiers.new("sol", "SOLIDIFY").thickness = 0.03
        C.append(c)
    k.tag(C, "cloth")
    # Kaurava warrior charging in silhouette below-left, heavy and low
    sil = k.emission("sil_black", (0.0, 0.0, 0.0), 1.0)
    ch = k.kit("krk_kaurava_soldier", (-2.2, -1.5, 0), face=-60, scale=1.15, m=sil)
    k.tag(ch, "charger")
    # rim: warm orange behind the figures, tiny warm fill from the camera side
    k.light("SPOT", (1.0, 0.5, 4.5), color=(1.0, 0.45, 0.12), energy=4000, size=1.0, target=tuple(hp), spot=40)
    k.light("POINT", (0.5, -6.0, 3.0), color=(1.0, 0.5, 0.3), energy=40, size=1.0)
    cam = k.camera(CAM, (-0.3, 6.0, 6.5), lens=28, roll=-14)
    k.post(mist=(20, 60, (0.9, 0.25, 0.08), 0.35), bloom=0.25, bloom_threshold=1.5, posterize=10, ink=0.9, vignette=0.3,
           saturation=1.15, contrast=12)
