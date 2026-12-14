"""REF-0425 as a Mahabharata colour-script frame (9:16): the reel's last beat (cliff traveller, B&W value study wiping
to indigo twilight) restaged as Arjuna standing on a crag above Kurukshetra at dusk, Gandiva in hand, the camp fires
of the two armies far below. A vertical left-to-right wipe splits the frame: left of the line is the grayscale value
check, right of it the finished indigo/amber anime key. Cel-shaded anime post. (No other studio's characters or
designs: our rig, kit tents, primitive rocks.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Value-check wipe: Arjuna on the twilight crag"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone traveller-warrior silhouetted on the cliff edge", src="end_beats", tags=["hero"], min=0.03),
    dict(item="Craggy cliff mass under the figure", src="end_beats / shot_scale", tags=["cliff"], min=0.12),
    dict(item="Distant battlefield camp and valley below (Kurukshetra slate)", src="mahabharata_application", tags=["camp"], min=0.005),
    dict(item="Crescent moon in the twilight sky", src="lighting / atmosphere", tags=["moon"], min=0.0008),
    dict(item="Wide environmental silhouette framing, locked eye-level/low camera", src="shot_scale / camera_angle", cam=dict(z_max=3.0, lens_max=40)),
    dict(item="Vertical B&W-to-colour wipe: grayscale value study left, full colour right, crisp wipe edge", src="vfx_elements / animation_style", visual=True),
    dict(item="Indigo twilight palette with a warm amber horizon and rim light", src="palette / lighting", visual=True),
    dict(item="Cel-shaded anime look: flat value bands and ink edges", src="art_style", visual=True),
]
VISUAL = {
    5: "pass: left 42 % of the frame is a grayscale value study, right side full colour, split by a crisp bright vertical wipe line",
    6: "partial: indigo zenith and valley with a warm amber-salmon horizon and sun glow; the sky band reads more salmon than indigo and the foreground crag is near black",
    7: "partial: posterized value bands and ink edges read, but the rig keeps 3D texture and the ledge box shows hard straight edges",
}


def build(k):
    import bpy
    import _agent2 as a2
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.05, 0.22), horizon=(0.85, 0.42, 0.25), ground=(0.03, 0.03, 0.06), strength=1.0,
                sun_dir=(0.4, 1, 0.03), sun_color=(1.0, 0.55, 0.3), sun_glow=1.2, glow_size=0.01)
    k.sun(azimuth=160, elevation=6, color=(1.0, 0.6, 0.35), strength=2.5)
    k.light("AREA", (-3.0, -4.0, 4.0), (0.45, 0.5, 1.0), 550, 3, target=(0.6, 1, 1))
    # valley floor far below and the camp
    g = k.ground(size=900, c1=(0.06, 0.06, 0.1), c2=(0.1, 0.09, 0.13), scale=0.05, bump=0.1, loc=(0, 0, -40))
    k.tag(g, "camp")
    tents = []
    for i in range(10):
        t = k.kit("krk_war_tent" if i % 2 else "krk_war_tent_red", (-30 + i * 9, 85 + (i % 3) * 10, -40), face=i * 30, scale=2.5)
        tents.append(t)
    k.tag(tents, "camp")
    fires = a2.embers((10, 95, -39), (45, 15, 0.3), n=60, color=(1.0, 0.5, 0.15), strength=30, seed=3, name="fires")
    k.tag(fires, "camp")
    rg = k.mountains((0, 330), 700, 75, depth=60, m=k.mat("far_ridge", (0.08, 0.07, 0.16), rough=1), seed=2, name="ridge")
    rg.location.z -= 42.0
    # the crag the hero stands on
    rock = k.mat_noise("crag", (0.09, 0.08, 0.1), (0.2, 0.17, 0.18), scale=1.5, rough=0.95, bump=0.6)
    cl = a2.cliff_wall((1.5, 3.0, -30.6), size=(9, 10, 60), m=rock, seed=1, strength=0.8, noise=2.0)
    k.tag(cl, "cliff")
    ledge = k.box("ledge", (3.0, 3.0, 1.2), (0.6, 1.0, -0.6), rock)
    k.tag(ledge, "cliff")
    h = k.hero("arjuna", (0.6, 1.0, 0.0), face=-150, pose_name="stand", tag_name="hero")
    bpy.context.view_layer.update()
    gold = k.mat("bow_m", (0.5, 0.3, 0.1), rough=0.5, metal=0.6)
    pl, _ = a2.hand_pos(h, "L")
    bw = k.bow((pl.x - 0.31, pl.y, pl.z), 1.7, m=gold)
    k.tag(bw, "hero")
    # crescent moon (thin emissive arc)
    moon_m = k.emission("moon_m", (1.0, 0.95, 0.85), 3.0)
    mp = a2.arc_points((40, 100, 25), 3.5, 100, 260, n=20, plane="XZ")
    mo = k.ribbon("moon", mp, [0.3] + [1.4] * 9 + [1.6] + [1.4] * 9 + [0.3], moon_m, up=(0, 1, 0))
    k.tag(mo, "moon")
    k.camera((-1.4, -3.6, 1.9), (2.0, 6.0, 0.4), lens=35)
    nt = k.post(posterize=9, ink=0.85, bloom=0.25, saturation=1.15, contrast=10, vignette=0.25,
                tint=(0.7, 0.75, 1.0, 0.08))
    a2.bw_wipe(nt, split=0.42, tilt=0.0, edge=0.004)
