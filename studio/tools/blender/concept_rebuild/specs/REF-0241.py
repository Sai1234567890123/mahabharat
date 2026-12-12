"""REF-0241 Krishna dancing atop fanned multi-hooded Kaliya serpent rising from misty Yamuna waves with glowing footprints."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Krishna Dancing on Multi-Hooded Kaliya"
TARGET_CELL = (4, 4)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Dusk-blue Krishna in saffron dhoti dancing atop serpent hood", src="middle_beats / palette", tags=["krishna"], min=0.03),
    dict(item="Fanned multi-hooded dark wet-scaled Kaliya rising from river", src="middle_beats / art_style", tags=["kaliya"], min=0.12, where="center"),
    dict(item="Glowing golden footprints illuminating the dark serpent scales", src="end_beats / vfx_elements", tags=["footprints"], min=0.003),
    dict(item="Turbulent misty slate-teal Yamuna river waves below", src="art_style / palette", tags=["river"], min=0.18, where="bottom"),
    dict(item="Golden chakra aura ring behind Krishna", src="middle_beats / vfx_elements", tags=["aura"], min=0.02),
    dict(item="Heroic misty low-angle framing", src="camera_angle", cam=dict(lens_max=34, pitch_min=5)),
    dict(item="Cool misty slate-teal river pierced by warm sunset rim and glowing gold aura", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def _kaliya_hoods(k, loc, scale_m):
    parts = [k.cyl("kal_neck", 0.95, 2.4, (0, 0.5, -0.5), scale_m, seg=18, r2=0.72, rot=(-12, 0, 0))]
    # Five fanned cobra hoods rising behind/around the central crest
    for idx, (ang, dx, dz, s) in enumerate(((-48, -1.65, 1.35, 0.85), (-24, -0.85, 1.85, 0.95),
                                            (0, 0.0, 2.05, 1.1), (24, 0.85, 1.85, 0.95), (48, 1.65, 1.35, 0.85))):
        parts.append(k.sphere(f"kal_hood_{idx}", 0.55 * s, (dx, 0.55, dz + 0.35), scale_m, seg=14, scale=(1.1, 0.42, 1.35)))
        parts.append(k.sphere(f"kal_snout_{idx}", 0.32 * s, (dx, -0.15, dz - 0.15), scale_m, seg=12, scale=(0.85, 1.45, 0.55)))
    # Flat central dance stage crest across the main hood
    parts.append(k.cyl("kal_stage", 0.95, 0.32, (0, 0.0, 1.68), scale_m, seg=20, r2=0.88))
    h = k.join(parts, "kaliya")
    h.location = loc
    return h


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.08, 0.16, 0.22), horizon=(0.34, 0.44, 0.48), ground=(0.03, 0.08, 0.10),
                strength=0.8, sun_dir=(0.0, 1.0, 0.15), sun_color=(1.0, 0.72, 0.34), sun_glow=1.4, glow_size=0.22)

    # Misty slate-teal Yamuna river waves
    yamuna = k.mat_noise("yamuna_waves", (0.03, 0.09, 0.12), (0.10, 0.24, 0.28), scale=1.2, rough=0.12, spec=0.92, bump=0.45)
    k.tag(k.plane("yamuna_river", 160, 160, (0, 25, 0), yamuna), "river")
    foam = k.mat("river_foam", (0.58, 0.68, 0.72), rough=0.55)
    k.tag(k.torus("splash_ring", 2.4, 0.18, (0, 2.0, 0.12), foam, seg=48, minor=8, scale=(1.2, 0.9, 0.4)), "river")

    # Fanned wet-scaled multi-hooded Kaliya rising out of river
    scale_m = k.mat_noise("kaliya_scales", (0.03, 0.035, 0.04), (0.09, 0.10, 0.11), scale=8.0, rough=0.18, spec=0.85, bump=0.6)
    k.tag(_kaliya_hoods(k, (0.0, 2.0, 0.0), scale_m), "kaliya")

    # Glowing golden footprints illuminating central hood
    fp_em = k.emission("gold_footprint", (1.0, 0.80, 0.28), 14.0)
    for sx, sy in ((-0.22, 1.75), (0.18, 1.45), (-0.12, 1.25)):
        fp = k.disc(f"fp_{sx}_{sy}", 0.11, (sx, sy, 2.03), fp_em, seg=14)
        fp.scale = (0.65, 1.35, 1.0)
        fp.visible_shadow = False
        k.tag(fp, "footprints")

    # Krishna dancing atop Kaliya's central hood
    kr = k.hero("krishna", (0.0, 1.95, 2.02), face=-12, pose_name="mudra", tag_name="krishna")
    kr.move("foot_ik.L", (0.18, -0.1, 0.18))
    moves.arm(kr, "R", (-0.35, -0.3, 0.25), (-0.45, -0.4, 0.55), (-0.52, -0.45, 0.78))
    kr.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Golden chakra aura ring behind Krishna
    cam_pos = (0.4, -5.6, 1.35)
    aura = k.halo((0.0, 2.4, 3.1), 1.35, (1.0, 0.78, 0.28), strength=14.0, face_to=cam_pos, rings=2, rays=14, name="krishna_chakra")
    k.tag(aura, "aura")

    k.sun(azimuth=168, elevation=14, color=(1.0, 0.72, 0.34), strength=4.2, angle=4.0)
    k.light("AREA", (-2.5, -3.5, 4.0), color=(0.45, 0.72, 0.85), energy=550, size=4.0, target=(0, 2.0, 2.2))

    k.camera(cam_pos, (0.0, 2.0, 2.2), lens=26)
    k.post(mist=(10, 55, (0.28, 0.40, 0.45), 0.52), bloom=0.75, bloom_threshold=0.8, contrast=10, vignette=0.3)
