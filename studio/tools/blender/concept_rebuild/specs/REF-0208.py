"""REF-0208 Day 17 sunken wheel (reel rebuild, original scene): wide low-angle 9:16 silhouette of Karna's chariot tilted
and sunk in battlefield mud against a scorched crimson sky, Karna braced at the swallowed wheel, Krishna-Arjuna's
chariot with white horses approaching through red-lit smoke; dust motes and ash; live-action twilight grade."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna's Chariot Swallowed by the Mud at Crimson Dusk"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna's chariot tilted and sunk in the mud", src="start_beats", tags=["sunk_chariot"], min=0.06),
    dict(item="Karna straining at the sunken wheel", src="start_beats / mahabharata_application", tags=["karna"], min=0.01),
    dict(item="Krishna-Arjuna's chariot with white horses approaching", src="start_beats / palette", tags=["arjuna_chariot"], min=0.008),
    dict(item="Rolling red-lit smoke plumes", src="vfx_elements / atmosphere", tags=["smoke"], min=0.04),
    dict(item="Churned dark mud swallowing the wheel", src="start_beats / art_style", tags=["mud"], min=0.03),
    dict(item="Low-angle heroic silhouette framing", src="camera_angle", cam=dict(z_max=1.2, pitch_min=0)),
    dict(item="Crimson-orange sunset backlight, warm rims, deep soot shadows, drifting ash", src="lighting / vfx", visual=True),
    dict(item="Scorched crimson, burnt amber, soot black, bronze highlights, ivory horses", src="palette", visual=True),
]
VISUAL = {6: "pass: low crimson-orange sun glow behind the tilted chariot, wet mud picks up red sky reflections, soot-black foreground, embers and ash drift; rims are thin (Karna reads as a dark shape at the wheel, not a rim-lit face)",
          7: "partial: scorched crimson, burnt amber and soot black dominate; bronze wheel highlights are faint and Arjuna's white team reads as a small dark-red silhouette in the haze, not ivory"}
CAM = (-2.6, 0.2, 0.5)


def build(k):
    import _agent1
    import _agent2
    rnd = random.Random(208)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.02, 0.03), horizon=(1.0, 0.3, 0.07), ground=(0.08, 0.03, 0.02), strength=1.3,
                sun_dir=(0.15, 1.0, 0.07), sun_color=(1.0, 0.45, 0.12), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=172, elevation=5, color=(1.0, 0.45, 0.15), strength=4.0, angle=2)
    k.ground(size=500, c1=(0.12, 0.06, 0.035), c2=(0.22, 0.12, 0.06), scale=0.5, bump=0.5)
    # churned mud patch around the chariot (dark, wet, displaced)
    mud_m = k.mat_noise("mud", (0.03, 0.017, 0.01), (0.09, 0.05, 0.03), scale=2.0, rough=0.18, bump=0.8)
    mud = k.sphere("mud", 1.0, (0.0, 6.0, -0.05), mud_m, seg=48, scale=(1, 1, 1))
    mud.scale = (8.0, 6.0, 0.32)
    import bpy
    bpy.context.view_layer.objects.active = mud
    mud.select_set(True)
    bpy.ops.object.transform_apply(scale=True)
    mud.select_set(False)
    k.displace(mud, strength=0.25, size=0.6, seed=3)
    k.tag(mud, "mud")
    # Karna's chariot: profile to camera, rolled toward us and sunk ~0.7 m on the near wheel
    ch = k.kit("krk_rank_chariot_red", (0.4, 7.4, -0.75), face=95)
    ch.rotation_euler = (0, math.radians(-13), math.radians(95))
    k.tag(ch, "sunk_chariot")
    # the swallowed near wheel, half under the mud, Karna hauling at it
    bronze = k.mat("wheel_bronze", (0.45, 0.26, 0.1), 0.45, metal=0.7)
    wh = k.wheel((0.1, 5.7, 0.35), r=1.45, m=bronze, face=95)
    wh.rotation_euler = (math.radians(-12), 0, math.radians(95))
    k.tag(wh, "sunk_chariot")
    # Karna at the wheel (braced pose, facing the wheel / chariot side)
    h = k.hero("karna", (-1.35, 5.1, 0.0), face=60, pose_name="braced", scale=1.0)
    _agent2.tint_hero(h, (0.25, 0.08, 0.03), fac=0.25, blend="MULTIPLY")
    # Krishna-Arjuna chariot approaching from deep left behind the smoke, white team
    ivory = k.mat("ivory", (0.85, 0.78, 0.66), 0.55)
    ac = k.kit("krk_arjuna_chariot", (-4.6, 25, 0), face=-15, scale=1.1)
    team = k.kit("krk_horse_white", (-4.6, 21.2, 0), face=-15, scale=1.1)
    team2 = k.kit("krk_horse_white", (-6.4, 21.6, 0), face=-12, scale=1.1)
    for o in (ac, team, team2):
        k.tag(o, "arjuna_chariot")
    # distant battlefield silhouettes
    sil = k.silhouette_mat("sil", (0.05, 0.015, 0.01))
    k.soldier_line(-40, 40, 70, 40, kind="krk_kaurava_soldier", m=sil, seed=4, tag_name="army")
    k.kit("krk_chariot_wreck", (12, 26, 0), face=40, scale=1.2, m=sil)
    # red-lit smoke plumes rising behind
    S = _agent1.cloud_cards(k, (2, 45, 12), (30, 8, 9), 16, r=(6, 12), c1=(0.55, 0.08, 0.03), c2=(0.95, 0.35, 0.1),
                            strength=0.9, seed=5, name="smoke", squash=0.7)
    for o in S:
        k.tag(o, "smoke")
    # drifting ash / glowing dust motes
    k.motes((0, 12, 3), (14, 10, 4), n=160, r=(0.015, 0.04), color=(1.0, 0.5, 0.15), strength=8, seed=7, name="dust")
    _agent1.ash_splinters(k, (0, 10, 4), (10, 8, 4), n=50, seed=8, size=(0.05, 0.15))
    # warm rim from the low sun, faint cool-red fill so faces keep a little shape
    k.light("SPOT", (2, 20, 2.5), color=(1.0, 0.4, 0.12), energy=4000, size=1.0, target=(-0.8, 5.5, 1.2), spot=40)
    k.light("AREA", (-6, -4, 3), color=(0.6, 0.25, 0.2), energy=150, size=4, target=(-1, 5, 1))
    k.camera(CAM, (0.2, 10.0, 2.9), lens=22)
    k.post(mist=(18, 90, (0.75, 0.2, 0.07), 0.45), bloom=0.5, bloom_threshold=1.0, grain=0.03, vignette=0.35,
           saturation=1.15, contrast=12)
