"""REF-0414 rebuilt as an original Bhima battlefield entrance (9:16, epic 3D): Bhima lands in a low crouch on the
dusty Kurukshetra plain, one hand braced on the ground, the other thrown up to catch his golden gada as it
plummets from the sky like a comet. Behind him a blazing oversized orange sunset orb rim-lights his gold crown and
armour; a golden dust shockwave ring rolls outward across the field, embers swirl, and the Kaurava army stands in
dark umber silhouette on the horizon. Low heroic upward angle. Bhima is played by the Karna rig (gold armour and
crown, red-warm costume; no Bhima rig)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Bhima's entrance: the golden gada falls from the sunset"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Gold-armoured hero landed in a low crouch (Bhima)", src="middle_beats / mahabharata_application", tags=["bhima"],
         min=0.03),
    dict(item="Oversized orange sunset orb directly behind him", src="lighting", tags=["sun"], min=0.04),
    dict(item="Expanding golden ground shockwave dust ring", src="vfx_elements / middle_beats", tags=["shockwave"], min=0.03),
    dict(item="Golden gada plummeting into his outstretched hand with a comet streak", src="middle_beats / vfx_elements",
         tags=["gada", "streak"], min=0.003),
    dict(item="Army silhouettes on the sunset horizon", src="shot_scale / palette", tags=["army"], min=0.004),
    dict(item="Low-angle heroic upward camera", src="camera_angle", cam=dict(z_max=1.0, pitch_min=4)),
    dict(item="Blazing sunset orb rim-lighting the hero gold, warm glints on armour, swirling embers and dust haze",
         src="lighting / vfx_elements", visual=True),
    dict(item="Scorching sunset orange, burnished gold, deep crimson, dark umber silhouettes, warm dusty amber",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "partial: the orb sits right behind him and rims his gold crown and armour with warm glints, embers swirl; but the orb "
       "reads pale peach rather than blazing, there are no smoky shafts, and the comet streak is a flat pale wedge",
    7: "pass: sunset-orange sky, burnished gold armour and gada, crimson dhoti, umber army silhouettes, amber dust ring "
       "(the dust reads a little cream)",
}


def _land(h):
    """superhero-style landing crouch: knees deep, left hand braced on the ground, right arm thrown up to the sky"""
    from moves import arm
    h.move("torso", (0, -0.05, -0.5))
    h.move("foot_ik.L", (0.12, -0.35, 0.0)); h.move("foot_ik.R", (-0.1, 0.3, 0.0))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "L", (0.35, -0.55, -0.75), (0.25, -0.5, -0.85), (0.2, -0.4, -0.9))
    arm(h, "R", (0.3, -0.25, 0.9), (0.15, -0.2, 0.97), (0.1, -0.15, 0.98))
    h.fingers("R", 30, spread=20); h.fingers("L", 10, spread=15)
    h.turn("head", "X", -22, keep=True)


def build(k):
    from mathutils import Vector
    import _agent5 as a5
    rnd = random.Random(414)
    k.POSES["land_414"] = _land
    k.render_setup(samples=16, style="3d", exposure=0.0)
    cam = (0.9, -5.2, 0.6)
    k.world_sky(zenith=(0.12, 0.04, 0.02), horizon=(1.0, 0.36, 0.06), ground=(0.3, 0.15, 0.06), strength=0.8)
    k.ground(size=600, c1=(0.36, 0.22, 0.1), c2=(0.5, 0.32, 0.15), scale=0.4, bump=0.4)
    # oversized sunset orb on the camera-hero line, low over the horizon
    d = (Vector((0, 0.3, 1.0)) - Vector(cam)).normalized()
    sp = Vector(cam) + Vector((d.x, d.y, 0)).normalized() * 420
    sp.z = 420 * math.tan(math.radians(9.0))
    sun = k.sphere("sun_orb", 58, tuple(sp), k.emission("sun_m", (1.0, 0.4, 0.06), 3.0), seg=48)
    sun.visible_shadow = False
    k.tag(sun, "sun")
    k.tag(k.sphere("sun_core", 44, tuple(sp + Vector((0, -10, 0))), k.emission("sun_core_m", (1.0, 0.6, 0.2), 3.4), seg=48), "sun")
    k.sun(azimuth=180 + math.degrees(math.atan2(d.x, d.y)) * 0, elevation=8, color=(1.0, 0.55, 0.2), strength=4.0, angle=3)
    # Bhima: crouched landing, gold armour (Karna rig)
    h = k.hero("karna", (0, 0.3, 0), face=-8, pose_name="land_414", scale=1.05, tag_name="bhima")
    hr = a5.hand(h, "R")
    # warm front fill for the gold glints, orange rim behind
    k.light("AREA", (2.5, -4.5, 1.2), color=(1.0, 0.65, 0.35), energy=220, size=2, target=(0, 0.3, 1.0))
    k.light("POINT", (-0.8, 2.2, 2.5), color=(1.0, 0.5, 0.15), energy=500, size=0.5)
    # the golden gada plummeting into the raised hand, comet streak trailing up and back
    gold = k.mat("gada_gold", (1.0, 0.68, 0.25), 0.25, metal=1.0)
    g0 = hr + Vector((0.05, 0.0, 0.9))
    gd = a5.gada(k, g0, g0 + Vector((-0.1, 0.05, 1.2)), gold, r=0.26, name="gada")
    k.tag(gd, "gada")
    top = g0 + Vector((-1.6, 3.0, 9.0))
    st = k.ribbon("streak", [g0 + Vector((-0.08, 0.05, 1.3)), top], [0.55, 0.05], k.glow_falloff("streak_m", (1.0, 0.75, 0.3), 1.5, 1.4),
                  up=tuple((Vector(cam) - g0).normalized()))
    st.visible_shadow = False
    k.tag(st, "streak")
    # golden dust shockwave ring rolling out across the field (solid dust lumps + a thin glowing crest)
    dm = k.mat("shock_dust", (0.85, 0.55, 0.22), 0.9, emit=(1.0, 0.6, 0.2), emit_strength=0.3)
    S = []
    for ring, (R, n, rr) in enumerate(((2.4, 40, (0.12, 0.26)), (4.0, 56, (0.15, 0.32)))):
        for i in range(n):
            a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / n
            r = rnd.uniform(*rr)
            S.append(k.sphere(f"shock{ring}_{i}", r, (math.cos(a) * R, 0.3 + math.sin(a) * R, r * 0.4), dm, seg=10, scale=(1.6, 1.0, 0.5)))
        crest = k.torus(f"shock_crest{ring}", R, 0.06, (0, 0.3, 0.16), k.emission(f"crest_m{ring}", (1.0, 0.7, 0.3), 2.0), seg=128, minor=6)
        crest.visible_shadow = False
        S.append(crest)
    for o in S:
        k.tag(o, "shockwave")
    # Kaurava army in umber silhouette on the horizon, under the orb
    sil = k.silhouette_mat("umber_sil", (0.05, 0.025, 0.012))
    for i, (y, n) in enumerate(((20, 44), (30, 56))):
        A = k.soldier_line(-y * 0.8, y * 0.8, y, n, kind="krk_kaurava_soldier", m=sil, seed=i, tag_name="army")
        for o in (A if isinstance(A, (list, tuple)) else [A]):
            k.tag(o, "army")
    # embers and dust haze
    k.motes((0, 1.5, 2.0), (6, 4, 3), n=260, r=(0.01, 0.03), color=(1.0, 0.55, 0.15), strength=3.0, seed=5, name="embers")
    k.camera(cam, (0, 0.3, 1.9), lens=40, roll=-2)
    k.post(mist=(25, 160, (1.0, 0.45, 0.15), 0.22), bloom=0.6, bloom_threshold=1.0, vignette=0.35, contrast=12, saturation=1.15)
