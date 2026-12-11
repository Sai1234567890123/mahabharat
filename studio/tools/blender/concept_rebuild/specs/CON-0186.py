"""CON-0186 OTS deep-perspective weapon-clash: foreground warrior extending arm toward hovering lightning-wreathed mace."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "OTS Foreshortened Lightning Weapon-Clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground warrior in lower-right OTS extending arm toward clash", src="description / camera", tags=["warrior"], min=0.04, where="right"),
    dict(item="Crimson cape flowing behind foreground warrior", src="lighting / palette", tags=["cape"], min=0.015),
    dict(item="Hovering lightning-wreathed mace in mid-air clash upper-left", src="description / assets", tags=["weapon"], min=0.004, where="left"),
    dict(item="Blinding white-blue lightning impact flare and forked lightning arcs", src="vfx / lighting", tags=["lightning"], min=0.018),
    dict(item="Wide low OTS diagonal perspective", src="camera", cam=dict(lens_max=28, z_max=1.3)),
    dict(item="Blinding white-blue lightning flare casting crisp violet-electric rims", src="lighting", visual=True),
    dict(item="Bold inked 2D cel-shaded comic-book style against deep storm-violet sky", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.025, 0.10), horizon=(0.14, 0.09, 0.24), ground=(0.04, 0.04, 0.06), strength=0.65)

    # Motion-streaked slate-grey ground & dark stormy cloud ridges
    k.ground(size=240, c1=(0.10, 0.11, 0.15), c2=(0.22, 0.24, 0.29), scale=2.2, rough=0.85, bump=0.35)
    k.tag(k.mountains((0, 60, 0), 160, 14, depth=25, m=k.mat("storm_ridge", (0.07, 0.06, 0.12), 0.95), seed=7), "ground")

    # Foreground warrior extending arm forward-left from lower-right OTS
    kar = k.hero("karna", (1.1, -1.2, 0.0), face=55, pose_name="stand", tag_name="warrior")
    moves.arm(kar, "L", (0.2, -0.55, -0.15), (-0.15, -0.95, 0.25), (-0.45, -1.25, 0.45))
    moves.arm(kar, "R", (-0.35, 0.25, -0.55), (-0.45, 0.35, -0.7), (-0.5, 0.4, -0.85))
    kar.turn("chest", "Z", 22, keep=True)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Crimson cape flowing in lower-right foreground
    cape_m = k.mat("crimson_cape", (0.58, 0.035, 0.045), rough=0.7)
    cape = k.ribbon("cape", [(1.05, -1.05, 1.48), (1.42, -1.35, 1.15), (1.75, -1.65, 0.65), (2.05, -1.9, 0.25)],
                    [0.35, 0.52, 0.65, 0.55], cape_m, up=(0, -1, 0))
    k.tag(cape, "cape")

    # Hovering lightning-wreathed mace/gada in mid-air clash + distant opponent silhouette
    gada = k.kit("krk_gada", (-1.1, 2.0, 2.1), face=35, scale=1.45, m=k.mat("clash_gada", (0.28, 0.30, 0.36), 0.25, metal=0.9))
    gada.rotation_euler = (math.radians(55), math.radians(-35), math.radians(35))
    k.tag(gada, "weapon")
    opp = k.kit("krk_kaurava_soldier_b", (-2.6, 5.2, 0.0), face=-25, scale=1.2, m=k.silhouette_mat("opp_sil", (0.03, 0.025, 0.05)))
    k.tag(opp, "weapon")

    # Blinding white-blue lightning impact flare & forked lightning veins
    cam_pos = (1.85, -3.2, 1.05)
    flare = k.halo((-1.1, 2.0, 2.1), 1.35, (0.65, 0.92, 1.0), strength=20.0, face_to=cam_pos, rings=1, rays=16, name="clash_flare")
    k.tag(flare, "lightning")
    bolt_pts = [
        ((-1.1, 2.0, 2.1), (0.35, -0.35, 1.75)),
        ((-1.1, 2.0, 2.1), (-2.6, 3.2, 3.8)),
        ((-1.1, 2.0, 2.1), (-2.8, 2.5, 0.4)),
        ((-1.1, 2.0, 2.1), (0.6, 3.5, 3.4)),
        ((-1.1, 2.0, 2.1), (-1.8, 1.2, 3.5)),
    ]
    for i, (p0, p1) in enumerate(bolt_pts):
        b = _agent3.lightning_bolt(k, p0, p1, width=0.055 if i == 0 else 0.04, jitter=0.35, segs=12,
                                   color=(0.55, 0.9, 1.0) if i % 2 else (0.95, 0.98, 1.0), strength=16.0,
                                   up=(0, -1, 0), seed=50 + i, name=f"fork_{i}")
        k.tag(b, "lightning")

    # Electric lightning key casting crisp rims on cape & musculature
    k.light("POINT", (-1.1, 1.8, 2.1), color=(0.55, 0.88, 1.0), energy=1200, size=0.4)
    k.light("SPOT", (-1.1, 2.0, 2.2), color=(0.75, 0.72, 1.0), energy=1800, size=0.5, target=(1.1, -1.2, 1.2), spot=55)

    k.camera(cam_pos, (-0.4, 1.5, 1.65), lens=22)
    k.post(mist=(12, 70, (0.09, 0.06, 0.16), 0.45), bloom=0.8, bloom_threshold=0.8, posterize=10, ink=1.0,
           ink_color=(0.02, 0.01, 0.03), contrast=12, vignette=0.35)
