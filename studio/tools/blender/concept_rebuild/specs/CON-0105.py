"""CON-0105 EP01 Arjuna vs Karna: Extreme wide celestial storm & divine arrival (Indra/Parjanyastra). Low-angle
monumental tilt up into a swirling thunderhead vortex, electric cyan-white lightning arcs, warm amber sunset peach
horizon glow, ground-impact blue shockwave ring, and Arjuna looking up from a dark basalt ridge."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Celestial Storm Vortex and Divine Lightning Arrival"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero on rocky ground/cliff looking up at the storm", src="story_purpose", tags=["hero"], min=0.02, where="lower_third"),
    dict(item="Swirling dark thunderhead cloud vortex overhead", src="style vfx_elements", tags=["storm_clouds"], min=0.12, where="upper_half"),
    dict(item="Jagged electric cyan-white lightning bolts", src="lighting_plan / vfx_elements", tags=["lightning"], min=0.008),
    dict(item="Ground-impact blue shockwave ring", src="style vfx_elements", tags=["shockwave"], min=0.004),
    dict(item="Monumental low-angle tilt up into storm clouds", src="camera_plan", cam=dict(lens_max=26, z_max=1.3, pitch_min=10)),
    dict(item="High-contrast cyan-white lightning vs warm amber sunset peach horizon & storm indigo", src="lighting / palette", visual=True),
    dict(item="Awe-inspiring mythic storm-summoning scale", src="story_purpose / atmosphere", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.03, 0.04, 0.14), horizon=(0.68, 0.34, 0.24), ground=(0.04, 0.04, 0.06), strength=1.1,
                sun_dir=(0.25, 1.0, 0.08), sun_color=(1.0, 0.58, 0.25), sun_glow=2.6, glow_size=0.18)
    k.sun(azimuth=165, elevation=8, color=(1.0, 0.6, 0.28), strength=4.0, angle=3.0)

    k.ground(size=400, c1=(0.05, 0.05, 0.08), c2=(0.12, 0.11, 0.16), scale=0.4, bump=0.4)
    rock = k.mat_noise("basalt", (0.04, 0.04, 0.07), (0.11, 0.1, 0.15), scale=1.2, rough=0.85, bump=0.6)
    ridge = k.box("cliff_ridge", (10.0, 4.5, 1.2), (0, -2.5, 0.1), rock, rot=(2, 0, -4))
    k.tag(ridge, "ground")

    # Hero on foreground ridge looking up into the vortex
    h = k.hero("arjuna", (0.0, -2.4, 0.7), face=170, pose_name="arms_raised", scale=1.05, tag_name="hero")
    k.tag(h.rig, "hero")

    # Swirling storm vortex overhead
    C = []
    for ring_i, (r, z, n, col1, col2) in enumerate([
        (16.0, 13.0, 14, (0.06, 0.07, 0.14), (0.14, 0.15, 0.26)),
        (10.5, 15.5, 12, (0.08, 0.09, 0.18), (0.2, 0.22, 0.34)),
        (5.5, 18.0, 8, (0.12, 0.15, 0.28), (0.28, 0.34, 0.48)),
    ]):
        for j in range(n):
            a = 2 * math.pi * j / n + ring_i * 0.4
            cx, cy = math.cos(a) * r, 24.0 + math.sin(a) * (r * 0.45)
            cl = A.solid_clouds((cx, cy, z), (2.2, 1.5, 1.0), n=3, r=(2.4, 4.2), c1=col1, c2=col2,
                                seed=ring_i * 20 + j, name=f"vc_{ring_i}_{j}", emit=0.55)
            C.append(cl)
    for cl in C:
        k.tag(cl, "storm_clouds")

    # Jagged electric cyan-white lightning bolts descending from vortex
    rnd = random.Random(105)
    bolt_m = k.emission("lightning_m", (0.65, 0.94, 1.0), 32.0)
    core_m = k.emission("lightning_core", (0.95, 0.99, 1.0), 45.0)
    B = []
    for i in range(6):
        x0 = -10.0 + i * 4.0 + rnd.uniform(-1.0, 1.0)
        y0 = 18.0 + rnd.uniform(-3.0, 5.0)
        z0 = 15.5
        pts = [Vector((x0, y0, z0))]
        for step in range(1, 9):
            t = step / 8.0
            pts.append(Vector((
                x0 + math.sin(step * 1.9 + i) * 1.4 + rnd.uniform(-0.8, 0.8),
                y0 - t * 4.0,
                z0 * (1.0 - t) + 0.5,
            )))
        B.append(k.ribbon(f"bolt{i}", pts, [0.22 * (1.0 - s / 10.0) + 0.05 for s in range(len(pts))],
                          core_m if i % 2 == 0 else bolt_m, up=(0, 1, 0)))
    bj = k.join(B, "lightning")
    bj.visible_shadow = False
    k.tag(bj, "lightning")

    # Ground-impact blue shockwave ring
    for o in k.shock_rings((0.0, 2.5, 0.75), [2.6, 4.4], color=(0.35, 0.85, 1.0), strength=14.0, thick=0.08, name="shock"):
        k.tag(o, "shockwave")

    # Lighting: blinding cyan lightning flashes + warm golden horizon rim on hero
    k.light("POINT", (0.0, 14.0, 13.0), color=(0.55, 0.9, 1.0), energy=14000, size=2.0)
    k.light("SPOT", (-2.5, 4.0, 4.5), color=(0.5, 0.88, 1.0), energy=1800, size=0.6, target=(0, -2.4, 1.7), spot=45)
    k.light("AREA", (2.5, 3.0, 1.8), color=(1.0, 0.65, 0.3), energy=350, size=2.5, target=(0, -2.4, 1.5))

    k.camera((1.5, -8.5, 0.85), (0.0, 12.0, 6.2), lens=20)
    k.post(mist=(20, 140, (0.14, 0.14, 0.25), 0.4), bloom=0.8, bloom_threshold=0.9, posterize=10,
           ink=0.75, contrast=10, saturation=1.1, vignette=0.25)
