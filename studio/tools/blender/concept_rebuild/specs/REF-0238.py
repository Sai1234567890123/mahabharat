"""REF-0238 Vishvaroopa reveal, end of the pull-back: far below, the tiny golden chariot of Arjuna with its flag sits in
the fiery crimson war-mist of Kurukshetra; above it towers Krishna's cosmic form, blue-skinned, many-headed and
many-armed, garlanded and holding a golden gada, chakra and conch, crowned by a vast golden halo against a violet
nebula. Matches the reel's painted devotional hierarchy (tiny chariot vs towering deity), saffron-gold / celestial
blue / royal purple / crimson palette, 9:16 vertical. Extra heads and arms are primitives on the Krishna rig."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vishvaroopa: The Cosmic Form Over the Tiny Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering blue-skinned cosmic form (Krishna)", src="end_beats / application", tags=["krishna"], min=0.1),
    dict(item="Many heads and many arms", src="end_beats", tags=["arms"], min=0.03),
    dict(item="Vast golden halo crowning the form", src="end_beats / lighting", tags=["halo"], min=0.03),
    dict(item="Tiny golden chariot with flag far below", src="start_beats / end_beats", tags=["chariot"], min=0.002, where="bottom"),
    dict(item="Violet cosmic nebula sky", src="end_beats / palette", tags=["nebula"], min=0.12),
    dict(item="Fiery crimson-orange war clouds below", src="start_beats / lighting", tags=["clouds"], min=0.05),
    dict(item="Giant golden gada and white/pink floral garlands", src="middle_beats", tags=["gada"], min=0.004),
    dict(item="Extreme low-angle monumental hierarchy", src="camera_angle", cam=dict(z_max=4.0, pitch_min=10)),
    dict(item="Golden aura radiating from chest/halo into crimson lower clouds and cool violet sky; saffron-gold, celestial blue, "
              "royal purple palette; painted devotional finish", src="lighting / palette / art_style", visual=True),
]
VISUAL = {8: "pass: golden halo and aura radiate from chest and crown into crimson-orange lower clouds and a violet nebula; celestial-blue many-armed form, white/pink garlands, gold gada and chakra, tiny chariot with saffron flag below; painterly kuwahara finish. Partial notes: the rig is re-skinned all blue (no purple sashes), the extra heads are lost in the halo glow and the topmost crown is cropped"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3 as G
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.04, 0.25), horizon=(0.6, 0.2, 0.15), ground=(0.2, 0.08, 0.05), strength=0.8)
    k.ground(c1=(0.3, 0.14, 0.06), c2=(0.45, 0.24, 0.1), scale=0.4, bump=0.3)
    # the cosmic form: Krishna rig at 55x, re-skinned celestial blue
    S = 55.0
    kx, ky = 0.0, 48.0
    blue = k.mat("cosmic_blue", (0.08, 0.2, 0.7), 0.5, emit=(0.1, 0.25, 0.8), emit_strength=0.6)
    h = k.hero("krishna", (kx, ky, 0), face=0, pose_name="mudra", scale=S, silhouette=blue)
    k.tag(h.rig, "krishna")
    bpy.context.view_layer.update()
    W = h.rig.matrix_world
    shL, shR = W @ h.pb["upper_arm_fk.L"].head, W @ h.pb["upper_arm_fk.R"].head
    hd = None
    for nm in ("head", "spine.006", "neck"):
        if nm in h.pb:
            hd = W @ h.pb[nm].tail if nm != "head" else W @ (h.pb[nm].head + (h.pb[nm].tail - h.pb[nm].head) * 0.5)
            break
    hd = hd or (shL + shR) / 2 + Vector((0, 0, 0.3 * S))
    goldm = k.mat("divine_gold", (0.95, 0.65, 0.15), 0.25, metal=1.0, emit=(1.0, 0.65, 0.2), emit_strength=1.0)
    P = []
    # extra heads: two each side, stepping back, crowned
    for i, (dx, dz) in enumerate(((-0.24, -0.02), (0.24, -0.02), (-0.44, -0.07), (0.44, -0.07), (0, 0.2))):
        c = hd + Vector((dx * S, 0.05 * S * abs(dx) * 3, dz * S))
        r = 0.095 * S * (1 - abs(dx) * 0.6)
        P.append(k.sphere(f"xhead{i}", r, tuple(c), blue, seg=16, scale=(0.85, 0.9, 1.05)))
        P.append(k.cyl(f"xcrown{i}", r * 0.7, r * 1.1, tuple(c + Vector((0, 0, r * 0.7))), goldm, seg=10, r2=r * 0.2))
    # extra arms fanning from the shoulders
    rnd = random.Random(4)
    hands = []
    for side, sh in ((1, shL), (-1, shR)):
        for j, a in enumerate((-25, 5, 35, 65)):
            ar = math.radians(a)
            d = Vector((side * math.cos(ar), -0.25, math.sin(ar))).normalized()
            L = 0.62 * S
            el = sh + d * L * 0.5 + Vector((0, -0.05 * S, -0.04 * S))
            tip = sh + d * L
            for nm, p0, p1, r0, r1 in ((f"xarm{side}{j}u", sh, el, 0.055, 0.045), (f"xarm{side}{j}f", el, tip, 0.045, 0.035)):
                o = k.cyl(nm, r0 * S, (p1 - p0).length, (0, 0, 0), blue, seg=12, r2=r1 * S)
                o.location = p0
                o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
                P.append(o)
            P.append(k.sphere(f"xhand{side}{j}", 0.05 * S, tuple(tip), blue, seg=10))
            P.append(k.torus(f"xbangle{side}{j}", 0.045 * S, 0.008 * S, tuple(el.lerp(tip, 0.85)), goldm, seg=24, minor=6))
            hands.append(tip)
    for o in P:
        k.tag(o, "arms")
    # attributes: chakra (gold disc ring), conch (white), gada (gold) in the raised hands
    k.tag(k.torus("chakra", 0.12 * S, 0.018 * S, tuple(hands[3] + Vector((0, -0.05 * S, 0.12 * S))), goldm, rot=(90, 0, 0), seg=48,
                  minor=8), "arms")
    k.tag(k.sphere("conch", 0.07 * S, tuple(hands[7] + Vector((0, -0.04 * S, 0.08 * S))), k.mat("conch_white", (0.95, 0.92, 0.88), 0.3),
                   seg=12, scale=(0.7, 0.7, 1.3)), "arms")
    g0 = hands[1]
    gd = A.mace((0, 0, 0), (0.35, -0.05, 1.3), m=goldm, head_m=goldm, name="gada")
    gd.scale = (S * 0.3, S * 0.3, S * 0.3)
    gd.location = g0 - Vector((0.35, -0.05, 1.3)).normalized() * 0.2 * S
    k.tag(gd, "gada")
    # garlands: white/pink floral swags over the chest
    chest = (shL + shR) / 2
    flower_w = k.mat("garland_white", (0.95, 0.92, 0.9), 0.6)
    flower_p = k.mat("garland_pink", (0.95, 0.5, 0.6), 0.6)
    for i, sag in enumerate((0.25, 0.4, 0.55)):
        for t in range(21):
            u = t / 20
            p = shL.lerp(shR, u) + Vector((0, -0.14 * S, -sag * S * math.sin(math.pi * u)))
            k.tag(k.sphere(f"flower{i}_{t}", 0.03 * S, tuple(p), flower_w if (t + i) % 2 else flower_p, seg=8), "gada")
    # golden halo crowning the form + aura rays
    cam = Vector((-2.5, -32.0, 2.0))
    k.tag(k.halo(tuple(hd + Vector((0, 0.3 * S, 0.05 * S))), 0.75 * S, color=(1.0, 0.72, 0.25), strength=6, face_to=tuple(cam),
                 rings=3, rays=24, name="halo"), "halo")
    rays = k.light_rays(tuple(chest + Vector((0, 0.1 * S, 0))), tuple(cam + Vector((0, 0, -10))), n=10, length=60, spread=25,
                        width=(1.0, 8.0), color=(1.0, 0.7, 0.3), strength=0.8, seed=2, name="aura_rays")
    k.light("POINT", tuple(chest + Vector((0, -0.4 * S, 0))), color=(1.0, 0.7, 0.3), energy=4.0e5, size=5)
    k.light("POINT", tuple(hd + Vector((0, 0.2 * S, 0.1 * S))), color=(1.0, 0.75, 0.35), energy=3.0e5, size=5)
    # violet nebula behind
    neb = G.noise_emission_mat("nebula_m", (0.12, 0.03, 0.3), (0.65, 0.3, 0.85), strength=1.2, scale=1.6)
    nb = k.plane("nebula", 260, 200, (0, 130, 70), neb)
    nb.rotation_euler = (math.radians(80), 0, 0)
    k.tag(nb, "nebula")
    k.tag(k.motes((0, 100, 70), (80, 5, 50), n=300, r=(0.1, 0.35), color=(1.0, 0.95, 0.9), strength=8, seed=1, name="stars"), "nebula")
    # crimson war clouds below the form, around the chariot
    cl = A.solid_clouds((0, 22, 0), (40, 12, 1.5), n=18, r=(3, 7), c1=(0.6, 0.1, 0.03), c2=(0.95, 0.4, 0.1), seed=6, emit=1.2)
    k.tag(cl, "clouds")
    # tiny golden chariot with flag, bottom-left
    ch = k.kit("krk_rank_chariot", (-3.4, 2.0, 0), 30, 1.0)
    pole = k.cyl("flag_pole", 0.05, 4.0, (-3.4, 2.4, 1.0), goldm, seg=8)
    flag = k.ribbon("flag", [(-3.4, 2.4, 4.8), (-2.7, 2.5, 4.6), (-2.1, 2.6, 4.7)], [0.7, 0.6, 0.4],
                    k.mat("flag_saffron", (1.0, 0.45, 0.05), 0.7, emit=(1.0, 0.45, 0.05), emit_strength=1.0), up=(0, 1, 0))
    for o in (ch, pole, flag):
        k.tag(o, "chariot")
    k.light("POINT", (-2.0, -0.5, 3.0), color=(1.0, 0.6, 0.25), energy=400, size=1.0)
    k.camera(tuple(cam), (0.0, 48.0, 40.0), lens=22)
    k.post(mist=(30, 160, (0.6, 0.25, 0.2), 0.35), bloom=0.6, bloom_threshold=1.0, kuwahara=6, vignette=0.35, saturation=1.15,
           contrast=10)
