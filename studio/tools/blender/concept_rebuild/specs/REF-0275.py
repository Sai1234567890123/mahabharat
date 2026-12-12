"""REF-0275 as the S1E01 teaser hook (9:16): golden-hour Kurukshetra; blue-skinned Krishna stands before the golden
Kapidhwaja chariot raising the Panchajanya conch to his lips, crimson banners snapping on the chariot, and behind him
the massed chariot and cavalry phalanx charges through a wall of sunlit hoof dust under a low blazing sun. Slight low
heroic angle, warm trailer grade. (Krishna rig tinted blue, primitive conch, kit chariots/cavalry; no studio slate, logo
or text; the 2.39:1 letterbox is left out because it would leave a thin band of a 9:16 frame.)"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Panchajanya at golden hour: the conch before the charge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue-skinned Krishna raising the Panchajanya conch to his lips", src="start_beats / end_beats / palette", tags=["krishna"], min=0.05),
    dict(item="The white Panchajanya conch at his mouth", src="start_beats", tags=["conch"], min=0.003),
    dict(item="Ornate golden chariot with crimson battle banners behind him", src="start_beats / middle_beats / palette", tags=["chariot"], min=0.05),
    dict(item="Massed chariot and cavalry phalanx charging across the dusty plain", src="start_beats / shot_scale", tags=["army"], min=0.01),
    dict(item="Dense sunlit hoof-dust clouds", src="vfx_elements", tags=["dust"], min=0.06),
    dict(item="Eye-level to slight low heroic angle", src="camera_angle", cam=dict(z_max=1.6, pitch_min=0)),
    dict(item="Blazing golden sunset directional light with bloom; sapphire skin, brass-gold, ochre dust, crimson banners", src="lighting / palette", visual=True),
    dict(item="Photoreal historical-epic trailer look with warm golden-hour grade", src="art_style / atmosphere", visual=True),
]
VISUAL = {
    6: "partial: warm low backlight rims Krishna and the brass-gold chariot, sapphire-violet skin, crimson banners and ochre dust read; the sun disc sits hidden behind the chariot canopy, so the sky is a dull beige haze instead of a blazing golden sunset, and the phalanx is only a small strip of dust on the right",
    7: "partial: grounded epic-trailer look with a warm grade and mist; the hoof dust is a soft haze rather than dense clouds, and the conch is held at the chin rather than pressed to the lips",
}

CAM = (0.9, -3.4, 1.15)


def conch_blow(h):
    from moves import arm
    arm(h, "R", (0.35, -0.55, -0.35), (-0.45, -0.45, 0.8), (-0.5, -0.3, 0.8))
    arm(h, "L", (0.35, -0.55, -0.4), (-0.5, -0.5, 0.72), (-0.6, -0.35, 0.7))
    h.fingers("L", 60); h.fingers("R", 60)
    h.turn("head", "X", -10)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent3 as a3
    import _agent5 as a5
    k.POSES["conch_blow"] = conch_blow
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((-0.1, 1.0, 0.085)).normalized()
    k.world_sky(zenith=(0.25, 0.3, 0.4), horizon=(1.0, 0.62, 0.3), ground=(0.2, 0.13, 0.07), strength=1.0,
                sun_dir=tuple(sun_dir), sun_color=(1.0, 0.65, 0.3), sun_glow=2.0, glow_size=0.01)
    k.sun(azimuth=185, elevation=6, color=(1.0, 0.62, 0.3), strength=4.0)
    k.ground(size=500, c1=(0.4, 0.28, 0.16), c2=(0.55, 0.4, 0.24), scale=0.4, bump=0.5)
    # Krishna with the conch
    h = k.hero("krishna", (0.0, 0.0, 0.0), face=-12, pose_name="conch_blow", tag_name="krishna")
    a3.no_hero_subsurf()
    a5.tint_hero(h, (0.05, 0.22, 0.85), fac=0.5, blend="COLOR")
    bpy.context.view_layer.update()
    hl, _ = a2.hand_pos(h, "L")
    hr, _ = a2.hand_pos(h, "R")
    hp = a2.head_pos(h)
    mouth = Vector((hp.x, hp.y - 0.11, hp.z - 0.06))
    mid = (hl + hr) / 2
    d = (mid - mouth)
    if d.length < 0.05:
        d = Vector((0.1, -0.2, -0.05))
    d.normalize()
    shell = k.mat("conch_m", (0.95, 0.9, 0.82), rough=0.3)
    band = k.mat("conch_gold", (1.0, 0.7, 0.25), rough=0.25, metal=1.0)
    c0 = mouth + d * 0.02
    P = [k.sphere("conch_body", 0.075, tuple(c0 + d * 0.14), shell, seg=20, scale=(1.0, 1.0, 1.0)),
         a5.beam(k, "conch_spire", tuple(c0 + d * 0.2), tuple(c0 + d * 0.33), 0.06, 0.004, shell),
         a5.beam(k, "conch_lip", tuple(c0), tuple(c0 + d * 0.12), 0.022, 0.06, shell),
         k.torus("conch_band", 0.07, 0.008, tuple(c0 + d * 0.2), band, rot=(0, 0, 0))]
    P[-1].rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(P, "conch")
    # golden chariot behind with crimson banners
    ch = k.kit("krk_arjuna_chariot", (-2.5, 4.2, 0), -105)
    team = k.kit("krk_horse_team", (-2.5, 4.2, 0), -105)
    red = k.mat("banner_m", (0.6, 0.03, 0.03), rough=0.7)
    pole = k.mat("pole_gold", (0.9, 0.62, 0.22), rough=0.3, metal=1.0)
    bn = []
    for i, (x, y, hh) in enumerate([(-3.5, 4.6, 5.6), (-1.6, 3.9, 5.0)]):
        bn.append(k.cyl(f"bpole{i}", 0.04, hh + 0.9, (x, y, 0), pole, seg=8))
        bn.append(a1.hanging_banner(k, (x + 0.45, y, hh + 0.85), 0.8, 1.9, red, face=-10, sway=0.8, seed=i + 3, name=f"banner{i}"))
    k.tag([ch, team] + bn, "chariot")
    # phalanx charging out of the dust
    army = []
    army += k.soldier_line(-14, 16, 17, 8, kind="krk_rank_chariot", seed=1, face=-170, jitter=1.5, tag_name="army")
    army += k.soldier_line(-20, 22, 22, 16, kind="krk_pandava_cavalry", seed=2, face=-170, jitter=1.2, tag_name="army")
    army += k.soldier_line(-30, 26, 38, 12, kind="krk_rank_chariot", seed=3, face=-170, jitter=2.0, tag_name="army")
    dust_m = k.mat_noise("dust_m", (0.7, 0.45, 0.24), (0.95, 0.7, 0.42), scale=0.4, rough=1.0, bump=0.2)
    dust = [a2.cloud_bank((0, 27, 1.5), (26, 3, 1.0), n=26, r=(2.0, 4.0), m=dust_m, seed=5, name="dust", squash=0.6, disp=0.8)]
    for i, (x, y, z, w, hh, al) in enumerate([(-2, 25, 2.2, 40, 5, 0.6), (0, 34, 4, 70, 9, 0.75), (2, 14, 1.0, 26, 2.4, 0.45)]):
        dust.append(k.plane(f"dust_card{i}", w, hh, (x, y, z),
                            a5.mist_card_mat(f"dustc_m{i}", color=(1.0, 0.68, 0.36), alpha=al, strength=1.2, scale=0.08), rot=(90, 0, 0)))
    k.tag(dust, "dust")
    # sun disc low behind the army, warm rim on Krishna, sapphire fill from the sky
    sun = k.sphere("sun_disc", 6.0, tuple(Vector((0, 0, 0)) + sun_dir * 300), k.emission("sun_m", (1.0, 0.75, 0.4), 6.0), seg=24)
    k.light("SPOT", (1.5, 2.5, 2.4), (1.0, 0.6, 0.25), 2500, 0.3, target=(0, 0, 1.5), spot=30).visible_camera = False
    k.light("SPOT", (2.5, -3.0, 2.5), (0.85, 0.75, 0.7), 900, 1.0, target=(0, 0, 1.4), spot=35).visible_camera = False
    k.camera(CAM, (-0.15, 0.0, 1.55), lens=35)
    k.post(mist=(10, 80, (1.0, 0.66, 0.38), 0.4), bloom=0.6, bloom_threshold=0.85, vignette=0.35, contrast=8, saturation=1.1,
           tint=(1.0, 0.85, 0.65, 0.12))
