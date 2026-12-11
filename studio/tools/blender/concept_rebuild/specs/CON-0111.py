"""CON-0111 EP01 Arjuna vs Karna: Rangabhoomi / Kurukshetra Karna archery & glowing Kavach-Kundal benchmark.
Stylized 3D mythological CGI with warm golden-hour sunlight flooding a grand sandstone arena colonnade, radiant
Surya chest armor (kavach) and earrings (kundal), and an emerald-green arrow trajectory streak."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Kavach-Kundal and Emerald Arrow in Sandstone Arena"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna drawing bow in heroic medium-wide arena stance", src="description / style", tags=["karna"], min=0.03),
    dict(item="Glowing golden Kavach chest-armor and Kundal earrings", src="style lighting / vfx_elements", tags=["kavach"], min=0.004),
    dict(item="Grand sandstone colosseum arena tiers and carved pillars behind", src="style art_style", tags=["arena"], min=0.14),
    dict(item="Emerald-green arrow trajectory streak", src="style palette / vfx_elements", tags=["arrow_streak"], min=0.004),
    dict(item="Low heroic arena camera angle", src="camera_angle", cam=dict(lens_min=30, z_max=1.35, pitch_min=1)),
    dict(item="Bright golden-hour sunlight on sandstone with warm bronze rim light and emissive Surya gold", src="lighting", visual=True),
    dict(item="Palette: warm sandstone gold, bronze skin, royal blue/saffron accents, emerald green arrow", src="palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.4, 0.64), horizon=(0.94, 0.68, 0.36), ground=(0.4, 0.25, 0.14), strength=1.1,
                sun_dir=(-0.35, 1.0, 0.28), sun_color=(1.0, 0.8, 0.45), sun_glow=2.4, glow_size=0.18)
    k.sun(azimuth=-135, elevation=28, color=(1.0, 0.82, 0.5), strength=5.5, angle=2.5)

    k.ground(size=300, c1=(0.45, 0.3, 0.16), c2=(0.62, 0.44, 0.24), scale=0.45, rough=0.88, bump=0.35)

    # Grand sandstone colosseum arena colonnade & stepped tiers behind
    sand_m = k.mat_noise("sandstone", (0.58, 0.38, 0.18), (0.76, 0.54, 0.28), scale=0.5, rough=0.75, bump=0.45)
    saffron_b = k.mat("arena_banner", (0.85, 0.28, 0.06), rough=0.7)
    AR = [
        k.box("tier1", (36.0, 3.5, 2.4), (0, 12.0, 1.2), sand_m),
        k.box("tier2", (38.0, 4.0, 3.2), (0, 15.5, 3.4), sand_m),
        k.box("tier_wall", (40.0, 1.5, 8.0), (0, 18.0, 7.0), sand_m),
    ]
    for i in range(-4, 5):
        px = i * 3.6
        AR.append(k.pillar((px, 11.2, 2.4), h=5.5, r=0.45, m=sand_m, bands=5, name=f"acol{i}"))
        if i % 2 == 0:
            AR.append(k.ribbon(f"aban{i}", [(px + 1.8, 11.0, 7.6), (px + 1.8, 10.9, 5.2), (px + 1.8, 11.0, 3.6)],
                               [0.65, 0.58, 0.32], saffron_b, up=(0, 1, 0)))
    AR.append(k.spire((-9.0, 22.0, 6.0), h=14.0, r=2.6, m=sand_m, tiers=7, name="arena_spireL"))
    AR.append(k.spire((9.5, 22.0, 6.0), h=14.0, r=2.6, m=sand_m, tiers=7, name="arena_spireR"))
    for o in AR:
        k.tag(o, "arena")

    # Karna drawing bow in arena foreground
    h = k.hero("karna", (0.0, 0.0, 0.0), face=15, pose_name="bow_full_draw", scale=1.0, tag_name="karna")
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    bow_g = k.mat("vijaya_gold", (0.85, 0.62, 0.18), rough=0.25, metal=0.9)
    bw = k.bow(tuple(L), h=1.65, m=bow_g, rot=(0, 0, yaw), draw=max(0.1, (R - L).length - 0.1), name="vijaya")
    k.tag(bw, "karna")

    # Glowing Kavach Surya chest-disc & Kundal earrings
    kav_m = k.emission("surya_kavach", (1.0, 0.78, 0.2), 10.0)
    kv = [
        k.disc("kavach_disc", 0.14, (0.04, -0.17, 1.32), kav_m, rot=(82, 0, -15), seg=24),
        k.torus("kavach_ring", 0.15, 0.016, (0.04, -0.17, 1.32), kav_m, rot=(82, 0, -15), seg=32, minor=6),
        k.sphere("kundal_l", 0.032, (-0.09, -0.05, 1.57), kav_m, seg=12),
        k.sphere("kundal_r", 0.032, (0.11, -0.09, 1.57), kav_m, seg=12),
    ]
    kj = k.join(kv, "kavach")
    kj.visible_shadow = False
    k.tag(kj, "kavach")

    # Emerald-green arrow and glowing trajectory streak
    em_m = k.emission("emerald_arrow", (0.1, 0.98, 0.36), 16.0)
    em_soft = k.glow_falloff("emerald_streak", (0.12, 0.95, 0.4), 9.0, 1.0)
    arr = k.arrow(tuple(R), tuple(L + d * 0.45), r=0.015, m=em_m, head_m=em_m, name="em_arr")
    st = k.ribbon("em_trail", [tuple(R - d * 0.4), tuple(L + d * 0.2), tuple(L + d * 1.4)],
                  [0.02, 0.08, 0.0], em_soft, up=(0, 1, 0))
    st.visible_shadow = False
    for o in (arr, st):
        k.tag(o, "arrow_streak")

    # Arena landing dust & golden sunlit motes
    k.tag(A.haze_card("arena_dust", (0.0, 5.5, 1.2), (16.0, 2.8), color=(0.92, 0.72, 0.45), alpha=0.18, rot=(88, 0, 0), strength=0.7), "ground")
    k.motes((0.0, 0.8, 1.4), (3.0, 2.0, 1.2), n=90, r=(0.01, 0.025), color=(1.0, 0.84, 0.4), strength=10, seed=111)

    # Warm sandstone bounce & kavach gold light
    k.light("AREA", (0.0, -2.5, 0.2), color=(1.0, 0.75, 0.42), energy=140, size=2.4, target=(0, 0, 1.3))
    k.light("POINT", (0.05, -0.35, 1.32), color=(1.0, 0.76, 0.25), energy=55, size=0.2)

    k.camera((-1.15, -3.55, 1.05), (0.1, 0.2, 1.45), lens=38)
    k.post(mist=(18, 110, (0.78, 0.56, 0.32), 0.28), bloom=0.7, contrast=8, saturation=1.1, vignette=0.2)
