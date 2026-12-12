"""REF-0237 Pashupata awakening: warrior atop mossy forest temple stairs holding glowing crescent weapon under blue lightning."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Mossy Temple Stairs, Crescent Astra & Blue Lightning"
TARGET_CELL = (4, 2)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Warrior standing atop mossy temple stairs with weapon raised", src="start_beats / middle_beats", tags=["warrior"], min=0.025, where="center"),
    dict(item="Glowing golden-white crescent weapon held aloft", src="middle_beats / vfx_elements", tags=["weapon"], min=0.008, where="upper_half"),
    dict(item="Mossy dark stone temple stairs and flanking forest trees", src="start_beats / lighting", tags=["stairs"], min=0.25, where="bottom"),
    dict(item="Warm amber stone lanterns lining the temple stair edges", src="start_beats / lighting", tags=["lanterns"], min=0.004),
    dict(item="Crackling blue sky lightning bolt striking above the shrine", src="middle_beats / vfx_elements", tags=["lightning"], min=0.015, where="top"),
    dict(item="Low-to-high temple stair framing", src="camera_angle", cam=dict(lens_max=32, pitch_min=12)),
    dict(item="Cool emerald-teal night shadows lit by warm amber lanterns and blue lightning", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.12)
    k.world_sky(zenith=(0.02, 0.06, 0.14), horizon=(0.06, 0.18, 0.24), ground=(0.015, 0.035, 0.025), strength=0.55)

    # Mossy stepped stone temple stairs + flanking emerald forest canopy
    moss_st = k.mat_noise("mossy_stairs", (0.04, 0.09, 0.06), (0.11, 0.19, 0.10), scale=1.8, rough=0.85, bump=0.45)
    bark = k.mat("temple_bark", (0.04, 0.03, 0.025), rough=0.9)
    leaf = k.mat("temple_leaf", (0.02, 0.09, 0.05), rough=0.8)

    k.tag(k.plane("forest_floor", 80, 80, (0, 12, 0), moss_st), "stairs")
    for i in range(10):
        y = -1.0 + i * 0.72
        h = (i + 1) * 0.28
        w = 7.2 - i * 0.22
        k.tag(k.box(f"mst_{i}", (w, 0.8, h), (0, y, h / 2), moss_st), "stairs")
    for side in (-1, 1):
        tr, lf = k.tree((side * 5.2, 4.5, 0), h=9.0, trunk_r=0.55, canopy_r=4.2, bark=bark, leaf=leaf, seed=int(side + 3), name=f"f_tree_{side}")
        k.tag(tr, "stairs"); k.tag(lf, "stairs")
        k.tag(k.pillar((side * 2.8, 5.5, 2.8), h=4.2, r=0.35, m=moss_st, bands=3, name=f"tpil_{side}"), "stairs")

    # Warm amber stone lanterns lining the stairs
    lan_em = k.emission("amber_lantern", (1.0, 0.58, 0.14), 12.0)
    for side in (-1, 1):
        for ly, lz in ((0.2, 0.85), (2.4, 1.65), (4.6, 2.55)):
            lx = side * 2.5
            k.tag(k.box(f"lped_{side}_{ly}", (0.35, 0.35, 0.65), (lx, ly, lz), moss_st), "lanterns")
            lg = k.sphere(f"lbulb_{side}_{ly}", 0.13, (lx, ly, lz + 0.42), lan_em, seg=10)
            lg.visible_shadow = False
            k.tag(lg, "lanterns")
            k.light("POINT", (lx, ly, lz + 0.45), color=(1.0, 0.55, 0.14), energy=260, size=0.25)

    # Warrior atop stairs holding glowing crescent Astra aloft
    war = k.hero("karna", (0.0, 5.4, 2.8), face=0, pose_name="arms_raised", tag_name="warrior")
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    cam_pos = (0.0, -6.2, 0.9)
    cres = k.smear((0.0, 5.25, 5.15), 0.72, -25, 205, width=0.22, color=(1.0, 0.88, 0.45), strength=16.0,
                   plane_rot=(90, 0, 0), name="crescent_astra")
    chalo = k.halo((0.0, 5.25, 5.15), 0.85, (1.0, 0.75, 0.32), strength=12.0, face_to=cam_pos, rings=1, rays=8, name="cres_glow")
    k.tag(cres, "weapon"); k.tag(chalo, "weapon")

    # Crackling blue lightning striking above the shrine
    b1 = _agent3.lightning_bolt(k, (-1.2, 6.2, 11.5), (0.0, 5.4, 5.25), width=0.08, jitter=0.45, segs=14,
                                color=(0.35, 0.78, 1.0), strength=20.0, up=(0, -1, 0), seed=37, name="sky_bolt1")
    b2 = _agent3.lightning_bolt(k, (1.5, 6.4, 11.2), (0.1, 5.4, 5.35), width=0.05, jitter=0.42, segs=12,
                                color=(0.72, 0.92, 1.0), strength=16.0, up=(0, -1, 0), seed=38, name="sky_bolt2")
    k.tag(b1, "lightning"); k.tag(b2, "lightning")

    k.light("SPOT", (0.0, 5.5, 9.5), color=(0.35, 0.72, 1.0), energy=4200, size=1.0, target=(0.0, 5.4, 3.8), spot=45)
    k.camera(cam_pos, (0.0, 4.5, 3.2), lens=26)
    k.post(mist=(8, 42, (0.05, 0.14, 0.20), 0.45), bloom=0.8, bloom_threshold=0.78, posterize=12, ink=0.85, contrast=10, vignette=0.3)
