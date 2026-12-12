"""REF-0140 Pre-vis discipline plate: a neutral-grey studio cyc with a 4-view Arjuna turnaround (front, 3/4, side, back)
lit by a hard directional key and strong rim, and behind it a 2.39:1 letterboxed opening onto a dusky Kurukshetra
warzone (teal-slate smoke, amber fire glow, a chariot and soldiers on the ridge in hard backlight). Mahabharata
application: 4-view neutral-grey character sheets + 21:9 anamorphic, hard-rim-light rules (no flat exposure)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _agent2 as a2

TITLE = "Arjuna 4-View Sheet with 21:9 Warzone Plate"
TARGET_CELL = None
CHECKLIST = [
    dict(item="4-view character turnaround on neutral grey (front, 3/4, side, back)", src="shot_scale / blender_tasks", tags=["turnaround"], min=0.03),
    dict(item="Neutral studio-grey backdrop / cyc", src="palette", tags=["cyc"], min=0.2),
    dict(item="21:9 (2.39:1) letterboxed widescreen battle plate", src="blender_tasks / shot_scale", tags=["plate"], min=0.05),
    dict(item="Warzone on the ridge: chariot and soldiers in the plate", src="start_beats / atmosphere", tags=["warzone"], min=0.004),
    dict(item="Volumetric battle smoke and fire glow", src="vfx_elements", tags=["smoke"], min=0.01),
    dict(item="Eye-level camera on the sheet", src="camera_angle", cam=dict(z_max=2.0, z_min=1.0, pitch_min=-5, pitch_max=15)),
    dict(item="Hard directional key, strong rim/backlight, deep shadows (not flat exposure)", src="lighting", visual=True),
    dict(item="Teal-slate shadows, warm amber highlights, neutral grey turnaround", src="palette", visual=True),
]
VISUAL = {
    6: 'partial: hard spot key pool and teal/amber rim spots on the turnaround, but the neutral wall fill flattens contrast; shadows are not crushed',
    7: 'pass: neutral studio grey sheet, teal-slate smoke and amber fire sky in the letterboxed 2.39:1 plate; the 3/4 view reads close to frontal',
}


def build(k):
    import bpy
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.12, 0.15), horizon=(0.95, 0.5, 0.2), ground=(0.08, 0.08, 0.08), strength=1.2,
                sun_dir=(0.2, 1.0, 0.06), sun_color=(1.0, 0.55, 0.2), sun_glow=1.5, glow_size=0.01)
    grey = k.mat("studio_grey", (0.36, 0.36, 0.36), 0.75)
    matte = k.mat("matte_black", (0.01, 0.01, 0.01), 0.9)
    # cyc: floor + back wall with a 2.39:1 opening (wall built from four slabs around the hole) + black letterbox bars
    W0, H0, zc, yw = 7.0, 7.0 / 2.39, 4.05, 6.0
    C = [k.box("cyc_floor", (14, 18, 0.1), (0, 0, -0.05), grey),
         k.box("wall_low", (14, 0.3, zc - H0 / 2), (0, yw, (zc - H0 / 2) / 2), grey),
         k.box("wall_high", (14, 0.3, 12), (0, yw, zc + H0 / 2 + 6), grey)]
    for sx in (-1, 1):
        C.append(k.box(f"wall_side{sx}", (3.5, 0.3, H0 + 0.1), (sx * (W0 / 2 + 1.75), yw, zc), grey))
    k.tag(k.join(C, "cyc"), "cyc")
    L = [k.box("bar_top", (W0 + 0.6, 0.1, 0.3), (0, yw - 0.2, zc + H0 / 2 + 0.15), matte),
         k.box("bar_bot", (W0 + 0.6, 0.1, 0.3), (0, yw - 0.2, zc - H0 / 2 - 0.15), matte)]
    for sx in (-1, 1):
        L.append(k.box(f"bar_side{sx}", (0.3, 0.1, H0 + 0.6), (sx * (W0 / 2 + 0.15), yw - 0.2, zc), matte))
    k.tag(k.join(L, "plate"), "plate")
    # the warzone beyond: a ridge with a chariot and soldiers in hard amber backlight, smoke columns, fire glow
    k.ground(size=500, c1=(0.1, 0.1, 0.09), c2=(0.16, 0.14, 0.12), loc=(0, 0, -0.3))
    ridge = k.mat_noise("ridge_m", (0.06, 0.07, 0.07), (0.12, 0.11, 0.1), scale=0.3, rough=0.9)
    k.sphere("ridge", 1.0, (0, 70, -34), ridge, seg=48, scale=(90, 60, 42))
    sil = k.mat("war_sil", (0.03, 0.03, 0.035), 0.8)
    W = [k.kit("krk_rank_chariot", (-6, 52, 6.0), 70, scale=1.0, m=sil)]
    W += k.soldier_line(-20, 22, 54, 12, kind="krk_kaurava_soldier", m=sil, seed=3, face=90, tag_name="warzone")
    for r in W[1:]:
        r.location.z = 6.0
    k.tag(W[0], "warzone")
    smoke = k.mat("smoke_m", (0.12, 0.2, 0.22), 1.0, emit=(0.08, 0.14, 0.16), emit_strength=0.5)
    sm = [a2.cloud_bank((x, 75, 14), (5, 4, 6), n=6, r=(4, 7), m=smoke, seed=i, name=f"smoke{i}", squash=1.4)
          for i, x in enumerate((-22, 14, 30))]
    for s in sm:
        k.tag(s, "smoke")
    fire = k.emission("fire_m", (1.0, 0.42, 0.08), 6.0)
    F = [k.sphere(f"fire{i}", 0.9 + 0.3 * (i % 2), (x, 58, 7.3), fire, seg=12, scale=(2.2, 1, 0.7))
         for i, x in enumerate((-16, -2, 9, 19))]
    k.tag(k.join(F, "fires"), "smoke")
    a2.embers((0, 60, 10), (24, 4, 5), n=120, color=(1.0, 0.5, 0.12), strength=10, seed=2)
    # Arjuna turnaround: one rig (front) + three baked copies (3/4, side, back)
    xs = (-1.65, -0.55, 0.55, 1.65)
    h = k.hero("arjuna", (xs[0], 0, 0), face=0, pose_name="stand", scale=1.0, tag_name="turnaround")
    meshes = a2.bake_hero(h)
    for x, f in zip(xs[1:], (45, 90, 180)):
        k.tag(a2.place_baked(meshes, (x, 0, 0), face=f, name=f"turn{f}"), "turnaround")
    # hard directional key from front-left, strong teal-white rims from behind on both sides, low grey fill
    k.light("SPOT", (-5, -6, 5), color=(1.0, 0.86, 0.7), energy=2600, size=0.1, target=(0, 0, 1.0), spot=40, blend=0.1)
    k.light("SPOT", (4.5, 3.5, 3.0), color=(0.7, 0.9, 1.0), energy=1800, size=0.1, target=(0, 0, 1.2), spot=45, blend=0.2)
    k.light("SPOT", (-4.5, 3.5, 3.0), color=(1.0, 0.65, 0.35), energy=1400, size=0.1, target=(0, 0, 1.2), spot=45, blend=0.2)
    k.light("AREA", (0, -8, 7), color=(0.92, 0.94, 0.96), energy=700, size=6, target=(0, 6, 5))
    k.camera((0, -10, 1.6), (0, 6, 3.6), lens=38)
    k.post(grain=0.04, vignette=0.3, saturation=0.95, contrast=12)
