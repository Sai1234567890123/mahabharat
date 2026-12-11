"""CON-0115 OTS bow-draw framing for Arjuna/Krishna chariot standoff against the Kaurava line. High-contrast
silhouette & rim-lit stylized realism (300/Baahubali fiery amber-crimson aesthetic): over-the-shoulder Arjuna drawing
Gandiva with incandescent arrowhead overlooking distant Kaurava chariots, war elephant, and sunset dust."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "OTS Bow Draw Overlooking Distant Kaurava Chariot Line"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Over-the-shoulder Arjuna silhouette drawing Gandiva in foreground", src="original_shot_description / animation_requirements", tags=["arjuna"], min=0.05, where="left"),
    dict(item="Gandiva bow and incandescent glowing arrowhead aimed downrange", src="lighting_plan / required_assets", tags=["bow_arrow"], min=0.005),
    dict(item="Distant Kaurava chariot line and war elephant silhouettes", src="original_shot_description / style", tags=["enemy_line"], min=0.02),
    dict(item="Drifting fiery twilight embers and sunset horizon glow", src="vfx_requirements / style", tags=["embers"], min=0.002),
    dict(item="Slight low-angle over-the-shoulder framing", src="camera_plan", cam=dict(lens_min=32, z_max=1.6, pitch_min=0)),
    dict(item="Monochromatic fiery burnt-amber/crimson backlighting against deep obsidian silhouettes", src="lighting_plan / palette", visual=True),
    dict(item="Dusty, ember-filled apocalyptic Kurukshetra twilight", src="story_purpose / atmosphere", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.025, 0.015), horizon=(1.0, 0.44, 0.07), ground=(0.04, 0.015, 0.01), strength=1.15,
                sun_dir=(0.06, 1.0, 0.07), sun_color=(1.0, 0.52, 0.1), sun_glow=4.5, glow_size=0.14)
    k.sun(azimuth=176, elevation=6, color=(1.0, 0.5, 0.12), strength=7.0, angle=2.0)

    k.ground(size=400, c1=(0.04, 0.018, 0.012), c2=(0.09, 0.032, 0.018), scale=0.45, bump=0.4)

    # Arjuna foreground OTS silhouette drawing Gandiva toward the enemy line
    sil = k.silhouette_mat((0.014, 0.009, 0.009))
    h = k.hero("arjuna", (-0.65, -1.2, 0.0), face=68, pose_name="bow_full_draw", scale=1.0, silhouette=sil, tag_name="arjuna")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    bow_m = k.mat("gandiva_rim", (0.04, 0.02, 0.01), rough=0.25, metal=0.8)
    head_em = k.emission("arrowhead_incand", (1.0, 0.85, 0.3), 24.0)
    bw = k.bow(tuple(L), h=1.7, m=bow_m, string_m=head_em, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="gandiva")
    arr = k.arrow(tuple(R), tuple(L + d * 0.45), r=0.016, m=bow_m, head_m=head_em, name="ots_arrow")
    for o in (bw, arr):
        k.tag(o, "bow_arrow")

    # Distant Kaurava chariot line, war elephant, and soldiers silhouetted against fiery horizon
    EN = [
        k.kit("krk_rank_chariot_red", (-5.5, 19.0, 0), 175, 1.0, sil),
        k.kit("krk_rank_chariot", (1.5, 22.0, 0), 182, 1.0, sil),
        k.kit("krk_rank_chariot_red", (8.0, 20.0, 0), 190, 1.0, sil),
        k.kit("krk_war_elephant", (4.5, 26.0, 0), 180, 1.0, sil),
    ]
    EN += k.soldier_line(-14, 14, 16.5, 22, kind="krk_kaurava_soldier", m=sil, seed=115)
    for o in EN:
        k.tag(o, "enemy_line")

    # Blazing sun disc & drifting embers + kicking chariot dust plumes
    k.disc("sun_disc", 6.5, (2.5, 70.0, 6.2), k.emission("sun_m", (1.0, 0.82, 0.3), 12.0), rot=(90, 0, 0))
    dc = A.solid_clouds((1.0, 18.0, 1.4), (11.0, 3.0, 0.8), n=10, r=(1.4, 2.8), c1=(0.55, 0.18, 0.04),
                        c2=(0.85, 0.35, 0.08), seed=5, emit=0.5, name="battle_dust")
    emb = A.embers((0.0, 3.5, 1.4), (4.5, 4.5, 1.8), n=220, color=(1.0, 0.55, 0.12), strength=24, seed=8,
                   streak=0.22, dirn=(0.45, 0.1, 0.65), name="twilight_embers")
    for o in (dc, emb):
        k.tag(o, "embers")

    # Rim spotlight on Arjuna & bow
    k.light("SPOT", (0.2, 2.5, 2.4), color=(1.0, 0.52, 0.12), energy=2200, size=0.4, target=(-0.6, -1.1, 1.4), spot=45)
    k.light("POINT", tuple(L + d * 0.4), color=(1.0, 0.72, 0.25), energy=90, size=0.15)

    k.camera((-1.25, -2.85, 1.32), (0.45, 12.0, 1.85), lens=40)
    k.post(mist=(14, 105, (0.78, 0.28, 0.06), 0.52), bloom=0.8, contrast=14, saturation=1.2, vignette=0.35)
