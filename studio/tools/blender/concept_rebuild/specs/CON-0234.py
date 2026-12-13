"""CON-0234 Hand-drawn impasto sakuga impact: warrior silhouette releasing fiery Astra explosion amid gritty ruins."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Impasto Astra Explosion & Ruined Battlefield"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior silhouette at full draw amidst ruined stone battlefield", src="description / style", tags=["warrior"], min=0.03),
    dict(item="Gandiva bow and fiery Astra arrow release", src="story_purpose", tags=["bow"], min=0.005),
    dict(item="Swirling molten amber, saffron-gold, and vermilion impasto flame plumes", src="lighting_plan / style", tags=["explosion"], min=0.14),
    dict(item="Gritty shattered stone ruins and flying debris chunks", src="style (art_style/vfx_elements)", tags=["ruins"], min=0.22),
    dict(item="Dynamic Dutch-tilted sakuga combat framing", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.5)),
    dict(item="High-contrast fiery orange-gold emission against deep violet-indigo shadows", src="lighting_plan", visual=True),
    dict(item="Raw Arknights-inspired 2D impasto brushwork and cel flame smears", src="style / palette", visual=True),
]
VISUAL = {5: "pass: hot orange-gold burst and plumes against deep violet-maroon shadow, warrior rim-lit at frame left", 6: "partial: kuwahara + ink give painted cel smears and a hand-drawn spike burst, but no real impasto brush texture; the bow reads only as a thin dark arc"}


def build(k):
    import bpy
    import moves
    from bows import Bow
    import _agent3
    import _agent5
    rnd = random.Random(234)
    k.render_setup(samples=20, style="painterly", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.03, 0.11), horizon=(0.18, 0.08, 0.12), ground=(0.02, 0.02, 0.03), strength=0.5)

    # Gritty shattered stone ruins & battlefield ground
    ruin_m = k.mat_noise("grit_ruin", (0.045, 0.04, 0.055), (0.12, 0.10, 0.12), scale=2.2, rough=0.88, bump=0.6)
    k.tag(k.plane("ruin_ground", 80, 80, (0, 12, 0), ruin_m), "ruins")
    for rx, ry, rs, rr in ((-4.2, 5.5, (1.8, 1.4, 3.8), (0, 0, 18)), (4.5, 6.2, (2.2, 1.6, 4.5), (0, 0, -24)),
                           (-2.8, 9.5, (2.4, 1.8, 5.2), (0, 0, 12)), (3.2, 10.5, (2.0, 1.5, 4.0), (0, 0, -15))):
        b = k.box(f"ruin_blk_{rx}", rs, (rx, ry, rs[2] / 2 - 0.3), ruin_m, rot=rr)
        k.displace(b, 0.25, 1.2, int(abs(rx * 10)))
        k.tag(b, "ruins")
    for i in range(14):
        k.tag(k.box(f"chunk_{i}", (rnd.uniform(0.15, 0.45), rnd.uniform(0.15, 0.38), rnd.uniform(0.12, 0.35)),
                    (rnd.uniform(-3.2, 3.6), rnd.uniform(0.5, 5.5), rnd.uniform(0.3, 3.2)), ruin_m,
                    rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180))), "ruins")

    # Warrior releasing fiery Astra at full bow draw
    war = k.hero("arjuna", (-0.95, 0.8, 0.0), face=-42, pose_name="stand", tag_name="warrior")
    war.reset(); moves.bow_draw(war, 1.6); war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    bow = Bow.gandiva(); bow.attach(war); bow.draw_to(moves.bow_string_point(war), bpy.context.scene.frame_current)
    k.tag(bow.obj, "bow")

    # Swirling impasto molten amber/saffron/vermilion fire plumes & impact starburst
    cam_pos = (-0.2, -3.0, 1.1)
    # radial spike burst + small hot core instead of a face-on k.halo (that rendered as a solid white disc)
    core = _agent5.starburst(k, "detonation_core", (1.35, 3.2, 1.95), cam_pos, 22, 0.35, 2.6, 0.22,
                             k.emission("det_core_m", (1.0, 0.78, 0.35), 4.0), seed=234)
    pl1 = k.smear((1.1, 2.8, 1.85), 1.85, -35, 195, width=0.58, color=(1.0, 0.52, 0.08), strength=4.0,
                  plane_rot=(82, 12, -10), name="impasto_orange")
    pl2 = k.smear((1.2, 2.9, 1.95), 2.35, 15, 225, width=0.45, color=(0.95, 0.16, 0.06), strength=4.0,
                  plane_rot=(78, -18, 12), name="impasto_vermilion")
    pl3 = k.smear((0.9, 2.4, 1.65), 1.35, 110, 260, width=0.28, color=(1.0, 0.85, 0.25), strength=4.5,
                  plane_rot=(86, 8, -5), name="impasto_gold")
    sp = k.motes((0.8, 2.6, 1.9), (3.2, 2.0, 1.8), n=180, r=(0.01, 0.03), color=(1.0, 0.65, 0.14), strength=14.0, seed=34)
    for o in (core, pl1, pl2, pl3, sp):
        o.visible_shadow = False
        k.tag(o, "explosion")

    k.light("POINT", (1.2, 2.6, 1.9), color=(1.0, 0.55, 0.10), energy=2600, size=0.6)
    k.light("AREA", (-3.5, -2.0, 3.5), color=(0.25, 0.35, 0.72), energy=280, size=3.5, target=(-0.95, 0.8, 1.2))

    k.camera(cam_pos, (0.3, 1.8, 1.55), lens=26, roll=-10)
    k.post(mist=(10, 50, (0.18, 0.08, 0.12), 0.4), bloom=0.5, bloom_threshold=0.85, kuwahara=5, ink=0.85,
           ink_color=(0.02, 0.01, 0.02), contrast=12, vignette=0.35)
