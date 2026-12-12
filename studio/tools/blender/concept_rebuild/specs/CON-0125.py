"""CON-0125 Frontal 4-horse ratha charge composition for Arjuna's battle entry. Dramatic golden-hour CGI/AI
painting look: four white steeds galloping forward toward camera pulling the ornate gilded chariot with Arjuna
drawing Gandiva & Hanuman banner aloft, rolling hoof dust plumes, baroque storm clouds, and crepuscular rays."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Frontal Four-Horse White-Steed Ratha Charge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Four white war horses charging forward in frontal composition", src="original_shot_description / required_assets", tags=["horses"], min=0.06),
    dict(item="Ornate gilded Arjuna chariot and crimson Hanuman war banner behind horses", src="original_shot_description / palette", tags=["chariot"], min=0.05),
    dict(item="Arjuna drawing glowing bow atop the charging chariot", src="original_shot_description / style", tags=["arjuna"], min=0.02),
    dict(item="Thick rolling golden-lit hoof and wheel dust plumes", src="lighting_plan / vfx_elements", tags=["dust"], min=0.03),
    dict(item="Sculpted baroque storm clouds and golden sunrays overhead", src="style / lighting_plan", tags=["clouds"], min=0.06),
    dict(item="Low-angle upward tracking shot facing the charge", src="camera_plan / camera_angle", cam=dict(lens_max=34, z_max=1.3, pitch_min=3)),
    dict(item="Backlit golden afternoon sunrays rim-lighting ivory manes, bronze trim, and dark cloud undersides", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.12, 0.14, 0.22), horizon=(0.95, 0.62, 0.22), ground=(0.2, 0.12, 0.06), strength=1.15,
                sun_dir=(0.12, 1.0, 0.16), sun_color=(1.0, 0.76, 0.3), sun_glow=3.4, glow_size=0.16)
    k.sun(azimuth=172, elevation=14, color=(1.0, 0.76, 0.32), strength=5.8, angle=2.5)

    k.ground(size=350, c1=(0.24, 0.16, 0.09), c2=(0.44, 0.3, 0.16), scale=0.45, rough=0.9, bump=0.45)

    # Four white war steeds charging forward toward camera
    ivory = k.mat("ivory_steeds", (0.92, 0.89, 0.84), rough=0.42, spec=0.55)
    hs = k.kit("krk_horse_team", (0.0, -0.35, 0.0), face=8, scale=1.0, m=ivory)
    k.tag(hs, "horses")

    # Ornate gilded Arjuna chariot + crimson Hanuman banner
    ch = k.kit("krk_arjuna_chariot", (-0.52, 3.7, 0.0), face=8, scale=1.05)
    bn = k.kit("krk_ape_banner", (-0.42, 4.3, 0.35), face=8, scale=1.0)
    for o in (ch, bn):
        k.tag(o, "chariot")

    # Arjuna atop the ratha drawing Gandiva with glowing arrow flare
    h = k.hero("arjuna", (-0.42, 3.25, 1.12), face=-82, pose_name="bow_full_draw", scale=1.0, tag_name="arjuna")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    gold_b = k.mat("gandiva_g", (0.95, 0.72, 0.2), rough=0.25, metal=0.9)
    glow_a = k.emission("arrow_flare", (1.0, 0.86, 0.3), 18.0)
    bw = k.bow(tuple(L), h=1.7, m=gold_b, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    arr = k.arrow(tuple(R), tuple(L + d * 0.4), r=0.016, m=gold_b, head_m=glow_a, name="charge_arrow")
    for o in (bw, arr):
        k.tag(o, "arjuna")

    # Thick rolling golden-lit hoof & wheel dust plumes
    dc = A.solid_clouds((0.0, 0.8, 0.45), (3.8, 2.2, 0.35), n=12, r=(0.9, 1.8), c1=(0.56, 0.38, 0.18),
                        c2=(0.88, 0.62, 0.28), seed=125, emit=0.5, name="hoof_dust")
    k.tag(dc, "dust")

    # Baroque sculpted storm clouds + sunlit crepuscular rays
    sc = A.solid_clouds((0.0, 22.0, 10.5), (16.0, 4.0, 2.5), n=14, r=(2.5, 4.8), c1=(0.16, 0.16, 0.22),
                        c2=(0.45, 0.34, 0.24), seed=6, emit=0.5, name="baroque_clouds")
    rays = k.light_rays((1.5, 22.0, 8.0), (0.0, -2.0, 1.0), n=10, length=28, spread=10.0, width=(0.8, 2.5),
                        color=(1.0, 0.8, 0.38), strength=3.4, seed=4)
    for o in [sc] + rays:
        k.tag(o, "clouds")

    k.light("SPOT", (0.5, 6.5, 4.0), color=(1.0, 0.78, 0.32), energy=3200, size=0.8, target=(0, 1.0, 1.5), spot=50)
    k.light("AREA", (1.8, -5.0, 2.0), color=(1.0, 0.84, 0.55), energy=140, size=3.0, target=(0, 0.5, 1.3))

    k.camera((0.65, -6.2, 0.95), (-0.1, 1.8, 1.95), lens=28)
    k.post(mist=(15, 95, (0.72, 0.5, 0.26), 0.34), bloom=0.7, contrast=10, saturation=1.12, vignette=0.22)
