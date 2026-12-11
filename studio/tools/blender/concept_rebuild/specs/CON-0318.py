"""CON-0318 Aarti in dense fog: steep drone down-angle over riverfront ghat steps dissolved in amber pre-dawn fog,
only a straight diagonal line of eight glowing aarti flames (and faint silhouette worshippers) piercing the mist."""
import math
TITLE = "Pre-dawn ghat aarti: a line of flames through amber fog"
CHECKLIST = [
    dict(item="A straight line of 7-9 glowing aarti flames through the mist", src="camera / description", tags=["flames"], min=0.002, where="center"),
    dict(item="Ghat steps nearly dissolved in the fog", src="camera", tags=["ghat"], min=0.2),
    dict(item="Thick volumetric fog over everything", src="lighting / vfx", tags=["fog"], min=0.6),
    dict(item="Worshippers read only as dark silhouettes by the flames", src="style", tags=["crowd"], min=0.001),
    dict(item="Steep high-altitude drone down-angle", src="camera", cam=dict(pitch_max=-35, z_min=20)),
    dict(item="Warm amber/burnt-ochre fog pierced only by pinpoint orange flame blooms", src="lighting", visual=True),
    dict(item="Palette: smoky burnt umber, saffron-amber fog gradient, incandescent orange-gold points", src="palette", visual=True),
]
TARGET_CELL = (3, 6)
VISUAL = {5: "pass: dense amber volumetric fog everywhere, the only light sources are eight orange flame blooms; the lit step reads as a glowing band (a bit stronger than the reel's isolated points)",
          6: "pass: burnt-umber edges, saffron-amber fog gradient, orange-gold points; ghat steps still show as faint stripes, slightly more geometry than 'dissolved'"}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=-1.3)
    k.world_sky(zenith=(0.35, 0.18, 0.06), horizon=(0.5, 0.28, 0.1), ground=(0.2, 0.1, 0.04), strength=0.6)
    # ghat: broad stone steps descending toward the river (-Y), dark umber stone
    stone = k.mat_noise("ghat_stone", (0.12, 0.07, 0.035), (0.22, 0.13, 0.07), scale=1.5, rough=0.9)
    steps = [k.box(f"step{i}", (60, 2.0, 0.5 * (12 - i)), (0, 10 - i * 2.0, 0.25 * (12 - i)), stone) for i in range(12)]
    gh = k.join(steps, "ghat")
    gh.location.z -= 3.0
    k.tag(gh, "ghat")
    water = k.plane("river", 120, 60, (0, -42, -2.9), k.mat("river", (0.05, 0.03, 0.015), 0.15))
    k.tag(water, "ghat")
    # line of 8 aarti lamps along one ghat step, running diagonally across frame
    flame_m = k.emission("flame", (1.0, 0.3, 0.04), 80.0)
    halo_m = k.glow_falloff("flame_halo", (1.0, 0.32, 0.05), 3.0, 3.0)
    lamps = []
    cam = Vector((-14.0, -36.0, 40.0))
    for i in range(8):
        p = Vector((-10.5 + i * 3.0, 0.0, 0.0))
        p.z = 0.5 + 0.25           # top of the step at y=0 is z=0.5 (after the -3 shift)
        f = k.sphere(f"flame{i}", 0.16, p, flame_m, seg=12, scale=(1, 1, 1.6))
        lamps.append(f)
        k.light("POINT", tuple(p + Vector((0, 0, 0.3))), (1.0, 0.42, 0.1), 1200, 0.15)
        d = k.disc(f"flame_halo{i}", 0.5, (0, 0, 0), halo_m)
        d.location = p
        d.rotation_euler = (cam - p).to_track_quat("Z", "Y").to_euler()
        d.visible_shadow = False
        lamps.append(d)
    for o in lamps:
        k.tag(o, "flames")
    # priests / worshippers: kit figures, pure silhouettes behind each flame
    sil = k.silhouette_mat()
    src = k.kit("krk_pandava_archer", (-10.5, 0.7, 0.5), 180, 0.9, m=sil)
    crowd = [src] + [k.instance(src, (-10.5 + i * 3.0, 0.7, 0.5), 180, 0.9) for i in range(1, 8)]
    for c in crowd:
        k.tag(c, "crowd")
    # dense amber fog: one volume slab around the ghat (real scattering of the flame points)
    fog = k.volume_box((70, 60, 14), (0, -4, 2), density=0.1, color=(0.9, 0.5, 0.22), anisotropy=0.5,
                       emit=(0.5, 0.2, 0.05), emit_strength=0.02)
    k.tag(fog, "fog")
    k.sun(azimuth=200, elevation=12, color=(1.0, 0.5, 0.2), strength=0.8)
    k.camera(tuple(cam), (0.0, 0.0, 0.0), lens=55)
    k.post(mist=(30, 60, (0.3, 0.14, 0.05), 0.4), bloom=0.8, bloom_threshold=0.7, vignette=0.45, contrast=6)
