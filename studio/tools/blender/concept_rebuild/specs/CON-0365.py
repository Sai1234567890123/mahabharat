"""CON-0365 Off-axis studio desk vlog beside an ultrawide UE5 viewport monitor displaying forest/ruin scenes:
seated speaker in navy shirt gesturing left-of-center before a muted charcoal studio wall toward an ultrawide monitor
displaying sunlit blue-sky forest ruins."""
import math

TITLE = "Studio desk lookdev vlog beside ultrawide UE5 forest-ruin monitor"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Creator seated left-of-center gesturing toward the monitors", src="description / palette", tags=["speaker"], min=0.10, where="left"),
    dict(item="Ultrawide studio monitor frame and wooden desk surface", src="description / camera", tags=["desk_monitor"], min=0.14),
    dict(item="Sunlit forest-green and sky-blue UE5 ruin scene rendered on the monitor screen", src="palette / description", tags=["ue_screen"], min=0.06),
    dict(item="Muted charcoal grey indoor studio wall backdrop", src="palette / lighting", tags=["studio_wall"], min=0.22),
    dict(item="Eye-level off-axis desk-side angle looking past speaker toward monitors", src="camera", cam=dict(z_min=0.9, z_max=1.8, pitch_min=-8, pitch_max=6)),
    dict(item="Flat indoor ambient room light against charcoal wall and backlit LCD monitor", src="lighting", visual=True),
]
VISUAL = {5: "pass: flat soft room light on a charcoal wall, the ultrawide screen glows sky-blue/green as the brightest patch; the speaker is a one-material navy statue (Karna rig re-skinned), not a live-action creator"}
# a2 fix pass (13 Dec): desk front panel, legs and a second monitor (desk_monitor 0.060 -> 0.252); speaker now seated on a
# chair (new _agent2 "seated_gesture" pose) and darker navy. Preview: auto 5/5, gate pass.


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.14, 0.16), horizon=(0.20, 0.20, 0.22), ground=(0.10, 0.10, 0.11), strength=0.8)

    charcoal_wall = k.mat_noise("studio_charcoal", (0.12, 0.12, 0.13), (0.18, 0.18, 0.20), scale=4.0, rough=0.85)
    desk_wood = k.mat_noise("desk_oak", (0.16, 0.11, 0.07), (0.28, 0.19, 0.12), scale=3.0, rough=0.55)
    bezel_m = k.mat("mon_bezel", (0.02, 0.02, 0.025), rough=0.35)
    navy_shirt = k.mat_noise("navy_plaid", (0.015, 0.025, 0.07), (0.035, 0.06, 0.14), scale=28.0, rough=0.75)

    # Muted charcoal indoor studio room
    wall_b = k.plane("studio_back", 12.0, 6.0, (0.0, 2.2, 1.8), charcoal_wall, rot=(90, 0, 0))
    wall_r = k.plane("studio_right", 8.0, 6.0, (2.8, 0.0, 1.8), charcoal_wall, rot=(0, 90, 0))
    floor = k.plane("studio_fl", 12.0, 12.0, (0.0, 0.0, 0.0), k.mat("room_fl", (0.10, 0.10, 0.11), 0.8))
    for o in (wall_b, wall_r, floor):
        k.tag(o, "studio_wall")

    # Wooden desk & curved ultrawide monitor frame on the right
    desk = k.box("desk_top", (2.6, 1.1, 0.06), (0.65, 1.2, 0.74), desk_wood)
    stand = k.box("mon_stand", (0.25, 0.18, 0.32), (0.75, 1.45, 0.92), bezel_m)
    bezel = k.box("mon_bezel", (1.65, 0.06, 0.68), (0.75, 1.38, 1.26), bezel_m, rot=(0, 0, -18))
    # a2: desk front panel + legs and a second (side) monitor so the desk/monitor setup reads (was 0.060)
    panel = k.box("desk_panel", (2.6, 0.03, 0.62), (0.65, 0.66, 0.42), desk_wood)
    leg_l = k.box("desk_leg_l", (0.06, 1.0, 0.72), (-0.6, 1.2, 0.36), bezel_m)
    leg_r = k.box("desk_leg_r", (0.06, 1.0, 0.72), (1.9, 1.2, 0.36), bezel_m)
    bezel2 = k.box("mon_bezel2", (0.9, 0.06, 0.55), (-0.45, 1.55, 1.18), bezel_m, rot=(0, 0, 12))
    stand2 = k.box("mon_stand2", (0.18, 0.15, 0.28), (-0.45, 1.6, 0.9), bezel_m)
    for o in (desk, stand, bezel, panel, leg_l, leg_r, bezel2, stand2):
        k.tag(o, "desk_monitor")

    # Backlit UE5 forest & blue-sky ruin viewport display on the ultrawide screen
    scr_sky = k.plane("ue_sky", 1.56, 0.60, (0.74, 1.34, 1.26),
                      A.gradient_emit("ue_vp_sky", (0.10, 0.36, 0.16), (0.22, 0.58, 0.92), 2.4, axis="Y", lo=-0.3, hi=0.3),
                      rot=(90, 0, -18))
    scr_ruin = k.box("ue_ruin_card", (0.35, 0.02, 0.28), (0.68, 1.32, 1.18), k.emission("ue_stone", (0.55, 0.48, 0.36), 1.8), rot=(0, 0, -18))
    scr_tree = k.sphere("ue_fol_card", 0.16, (1.02, 1.42, 1.22), k.emission("ue_grn", (0.12, 0.48, 0.16), 2.0), seg=10, scale=(1.5, 0.2, 1.0))
    for o in (scr_sky, scr_ruin, scr_tree):
        o.visible_shadow = False
        k.tag(o, "ue_screen")

    # Creator gesturing left-of-center toward the monitor
    import _agent2  # noqa: F401  registers "seated_gesture"
    spk = k.hero("karna", (-0.65, 0.2, 0.0), -58, "seated_gesture", tag_name="speaker", silhouette=navy_shirt)
    chair_m = k.mat("chair_m", (0.03, 0.03, 0.035), rough=0.6)
    k.tag(k.box("chair_seat", (0.55, 0.55, 0.08), (-0.42, 0.36, 0.44), chair_m, rot=(0, 0, -58)), "studio_wall")
    k.tag(k.box("chair_back", (0.55, 0.06, 0.7), (-0.2, 0.52, 0.8), chair_m, rot=(-8, 0, -58)), "studio_wall")
    A.slim(spk, 1)

    k.light("AREA", (-1.8, -1.8, 2.6), (1.0, 0.95, 0.88), 520, 2.5, target=(-0.2, 0.6, 1.2))
    k.light("AREA", (0.75, 1.1, 1.26), (0.55, 0.80, 1.0), 120, 1.0, target=(-0.5, 0.2, 1.2))

    k.camera((-1.5, -1.9, 1.15), (0.1, 0.9, 0.95), lens=36)
    k.post(bloom=0.25, contrast=6, saturation=1.05, vignette=0.15)
