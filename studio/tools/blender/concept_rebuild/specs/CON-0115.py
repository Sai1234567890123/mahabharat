"""CON-0115 Over-the-shoulder medium close-up behind Arjuna at full draw of Gandiva on his chariot deck, Krishna at the
reins, the Kaurava chariot line strung across the dusty horizon under a blazing low sunset. Backlit gold-orange rim,
glowing arrowhead, charcoal silhouettes, drifting embers."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gandiva Drawn: Over Arjuna's Shoulder at the Kaurava Line"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full draw, framed over the shoulder", src="original_shot_description", tags=["arjuna", "bow"], min=0.01),
    dict(item="Glowing arrowhead on the drawn arrow", src="lighting_plan", tags=["arrowhead"], min=0.0005),
    dict(item="Distant Kaurava chariot line on the horizon", src="original_shot_description", tags=["enemy_line"], min=0.004),
    dict(item="Blazing low sunset sun behind the line", src="lighting_plan / palette", tags=["sun"], min=0.003),
    dict(item="Drifting embers and battlefield dust", src="vfx_requirements", tags=["embers", "dust"], min=0.002),
    dict(item="Slight low-angle OTS", src="camera_plan", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Backlit gold-orange rim, burnt amber/bronze, charcoal silhouettes", src="lighting_plan / palette", visual=True),
]
VISUAL = {6: "pass: burnt-crimson sky with a white-hot low sun haloed in orange behind the silhouetted Kaurava chariot line, Arjuna a charcoal rim-lit OTS mass at full draw with Gandiva catching gold and the arrowhead glow now clear of his bow hand; drifting ember specks read across the frame (a touch large/bright with bloom)"}


def build(k):
    import bpy
    from mathutils import Vector
    import moves
    from bows import Bow, make_arrow, place_arrow
    import _agent2 as A
    rnd = random.Random(15)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.015, 0.02), horizon=(0.62, 0.08, 0.03), ground=(0.15, 0.04, 0.02), strength=0.8,
                sun_dir=(0.05, 1.0, 0.05), sun_color=(1.0, 0.35, 0.08), sun_glow=2.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=6, color=(1.0, 0.42, 0.12), strength=5.0, angle=1.5)
    k.ground(size=600, c1=(0.16, 0.06, 0.03), c2=(0.3, 0.14, 0.07), scale=0.4, bump=0.4)
    # Arjuna has stepped down beside his chariot (camera can't fit behind him on the deck); Krishna (kit figure) at the reins
    k.tag(k.kit("krk_arjuna_chariot", (-5.5, 5, 0), 180, 1.0), "chariot")
    k.tag(k.kit("krk_horse_team", (-5.5, 5, 0), 180, 1.0), "chariot")
    k.tag(k.kit("krk_pandava_archer", (-5.25, 5.35, 1.07), 180, 1.0, m=k.mat("krishna_m", (0.8, 0.55, 0.1), 0.5)), "krishna")
    # Arjuna at full draw aiming up the field (+Y): aim direction angle = face
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0, 0, 0), face=90, pose_name="bow_full_draw")
    bow = Bow.gandiva(); bow.attach(h); bow.draw_to(moves.bow_string_point(h), f)
    k.tag(bow.obj, "bow")
    bpy.context.view_layer.update()
    sp = moves.bow_string_point(h)
    grip, _ = A.hand_pos(h, "L")
    d = (grip - sp).normalized()
    ar = make_arrow("gold"); place_arrow(ar, sp, grip + d, f); k.tag(ar, "bow")
    tip = sp + d * 0.86
    tip = sp + d * 0.95   # past the bow hand so it clears the grip from the OTS camera
    k.tag(k.sphere("arrowhead_glow", 0.05, tuple(tip), k.emission("tip_m", (1.0, 0.8, 0.35), 40), seg=10), "arrowhead")
    k.tag(k.halo(tuple(tip), 0.07, color=(1.0, 0.7, 0.3), strength=1.3, face_to=(-1.0, -1.6, 1.35), rays=8,
                 name="tip_halo"), "arrowhead")
    k.light("POINT", tuple(tip + Vector((0, -0.2, 0))), color=(1.0, 0.65, 0.25), energy=15, size=0.1)
    # Kaurava chariot line on the horizon with soldiers, all near-silhouette against the sun
    sil = k.silhouette_mat()
    for i, x in enumerate(range(-48, 49, 8)):
        kind = "krk_rank_chariot_red" if i % 2 else "krk_duryodhana_chariot" if i == 5 else "krk_rank_chariot"
        k.tag(k.kit(kind, (x + rnd.uniform(-2, 2), 46 + rnd.uniform(-2, 2), 0), rnd.uniform(-10, 10), 1.0, m=sil), "enemy_line")
    k.soldier_line(-55, 55, 42, 30, kind="krk_kaurava_soldier", m=sil, seed=2, face=0, jitter=1.5, tag_name="enemy_line")
    # sun disc sitting just over the line
    k.tag(k.sphere("sun_disc", 16, (40, 320, 14), k.emission("sun_m", (1.0, 0.72, 0.32), 10), seg=24), "sun")
    # dust and embers
    dm = k.mat_noise("dust_m", (0.55, 0.3, 0.14), (0.8, 0.5, 0.25), scale=1.2, rough=1.0, bump=0.1)
    k.tag(A.cloud_bank((0, 54, 0.5), (70, 4, 0.6), n=26, r=(2, 4), m=dm, seed=3, name="dust_far", disp=1.0), "dust")
    k.tag(k.motes((0, 6, 2.2), (6, 5, 1.8), n=200, r=(0.012, 0.03), color=(1.0, 0.45, 0.08), strength=12, seed=7, name="embers"), "embers")
    # warm rim from the sun side, faint bronze fill from below
    k.light("AREA", (2, 5, 2.5), color=(1.0, 0.55, 0.2), energy=500, size=3, target=(0, 0, 1.5))
    k.light("AREA", (-3, -4, 0.3), color=(0.6, 0.3, 0.15), energy=80, size=4, target=(0, 0, 1.3))
    k.camera((-1.0, -1.6, 1.35), (1.0, 12, 1.95), lens=35)
    k.post(mist=(30, 400, (0.55, 0.1, 0.04), 0.3), bloom=0.6, contrast=12, saturation=1.2, vignette=0.4)
