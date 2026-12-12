"""CON-0272 classical oil-painting portrait: Arjuna at full draw of the Gandiva on the deck of his ornate golden
chariot, seen from a low eye level so the near wheel and the bow arc frame him on the diagonal; a rival Kaurava
chariot charges across the mid-ground of the dusty plain under a pale cerulean-parchment sky. Bright luminous
daylight with chiaroscuro modelling, painterly (kuwahara) finish, no VFX."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Arjuna Draws the Gandiva from the Golden Chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna drawing the Gandiva, medium heroic portrait", src="description", tags=["arjuna"], min=0.03, where="center"),
    dict(item="Ornate golden chariot with its curved wheel framing him", src="description / camera", tags=["chariot"], min=0.12),
    dict(item="Gandiva bow arc in hand", src="description / assets (gandiva_bow_asset)", tags=["gandiva"], min=0.003),
    dict(item="Rival chariot visible in the mid-ground", src="description", tags=["rival"], min=0.006),
    dict(item="Pale cerulean-parchment sky", src="palette", tags=["sky"], min=0.15, where="upper_half"),
    dict(item="Low heroic eye-level camera", src="camera", cam=dict(z_max=2.2, pitch_min=-2, lens_min=30)),
    dict(item="Bright luminous daylight, rich chiaroscuro modelling on gold and flesh", src="lighting", visual=True),
    dict(item="Burnished gold, ivory dhoti, bronze flesh, pale cerulean sky; classical oil-painting finish", src="palette / style", visual=True),
]
VISUAL = {6: "partial: bright daylight on burnished gold, sun-side highlights on the chariot and lions, a warm fill on Arjuna; chiaroscuro is mild (flat bright sky, little shadow depth) and the bow arc and string are thin at preview size",
          7: "partial: burnished gold chariot, Arjuna's ivory-and-dark costume, kuwahara oil-paint softening; the sky is pale grey-blue rather than cerulean-parchment, the rival chariot is small and hard to read behind the gold lions, and the kit Arjuna rig stands in for a Renaissance figure"}


def bone(h, names):
    import bpy
    bpy.context.view_layer.update()
    for n in names:
        pb = h.rig.pose.bones.get(n)
        if pb is not None:
            return h.rig.matrix_world @ pb.head
    return None


def build(k):
    import bpy
    import _agent4 as a4
    k.render_setup(samples=20, style="painterly", exposure=0.3)
    k.world_sky(zenith=(0.32, 0.5, 0.72), horizon=(0.86, 0.8, 0.66), ground=(0.4, 0.33, 0.24), strength=1.6)
    k.sun(azimuth=-60, elevation=38, color=(1.0, 0.93, 0.8), strength=4.5)
    k.ground(c1=(0.42, 0.33, 0.22), c2=(0.56, 0.45, 0.31), scale=0.8, rough=0.95)
    # the sky as a big painted backdrop card (tag for the check)
    k.tag(k.plane("sky_card", 700, 300, (220, 220, 130), k.emission("sky_m", (0.62, 0.74, 0.86), 1.3), rot=(90, 0, -45)), "sky")
    # Arjuna's golden chariot, side-on, horses heading to frame right
    ch = k.kit("krk_arjuna_chariot", (0, 0, 0), 90)
    k.tag(ch, "chariot")
    h = k.hero("arjuna", (-0.8, 0.0, 1.07), face=-25, pose_name="bow_full_draw", tag_name="arjuna")
    L = bone(h, ["hand_fk.L", "hand.L"]) or Vector((0.0, -0.6, 2.5))
    R = bone(h, ["hand_fk.R", "hand.R"]) or Vector((-1.2, 0.0, 2.5))
    gold = k.mat("gandiva_gold", (0.85, 0.6, 0.22), rough=0.25, metal=1.0)
    back = (R - L)
    back.z = 0
    back.normalize()
    up = Vector((0, 0, 1))
    top, bot = L + up * 0.95 + back * 0.3, L - up * 0.95 + back * 0.3
    limbs = a4.tube(k, [top, L + up * 0.5 - back * 0.05, L, L - up * 0.5 - back * 0.05, bot], 0.03, 0.02, gold, name="gandiva_limb")
    s = k.mat("string", (0.9, 0.88, 0.8), rough=0.5)
    st = a4.tube(k, [top, R, bot], 0.006, 0.006, s, name="gandiva_string", seg=6)
    arr = a4.tube(k, [R + (R - L).normalized() * 0.1, L - (R - L).normalized() * 0.35], 0.008, 0.008,
                  k.mat("arrow", (0.3, 0.2, 0.1), rough=0.5), name="arrow", seg=6)
    for o in (limbs, st, arr):
        k.tag(o, "gandiva")
    # rival Kaurava chariot charging across the mid-ground
    rv = k.kit("krk_rank_chariot_red", (5, 27, 0), -60)
    k.tag(rv, "rival")
    k.soldier_line(-25, 30, 48, 14, kind="krk_kaurava_soldier", m=None, seed=2, face=180, tag_name="army")
    # bounce fill to keep the shadow side warm (classical glaze)
    k.light("AREA", (3, -6, 1.2), color=(1.0, 0.8, 0.6), energy=500, size=3, target=(-0.8, 0, 2.2))
    k.camera((1.0, -6.6, 2.2), (-0.6, 0.0, 2.45), lens=50)
    k.post(mist=(30, 160, (0.8, 0.75, 0.62), 0.35), kuwahara=5, vignette=0.25, contrast=8, saturation=1.05)
