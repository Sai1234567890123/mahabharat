"""CON-0030 Avian Wing-Feather SSS Shader Standard: look-dev study of overlapping primary wing feathers with
thin-sheet subsurface scattering backlit by a rose-gold sunset sky. 3D Lookdev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Avian Wing-Feather SSS Shader Standard"
CHECKLIST = [
    dict(item="Sculpted wing showing overlapping primary & secondary feathers with SSS", src="description / assets", tags=["wing"], min=0.12, where="center"),
    dict(item="Distant flock silhouettes separated by hazy scatter", src="lighting / assets", tags=["flock"], min=0.004),
    dict(item="Soft rose-gold sunset clouds behind the wing", src="lighting", tags=["clouds"], min=0.08),
    dict(item="Look-dev medium telephoto camera with subtle DOF", src="camera", cam=dict(lens_min=40, lens_max=65, dof=True)),
    dict(item="Rose-gold sunset backlight illuminating translucent feather edges (SSS)", src="lighting", visual=True),
    dict(item="Airy transcendent mythic flight look-dev clarity", src="story / vfx", visual=True),
]
TARGET_CELL = (7, 5)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_dir = Vector((0.1, 1.0, 0.18)).normalized()
    k.world_sky(
        zenith=(0.32, 0.22, 0.26),
        horizon=(0.95, 0.66, 0.54),
        ground=(0.40, 0.28, 0.24),
        strength=1.0,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.76, 0.58),
        sun_glow=8.0,
        glow_size=0.14,
    )
    k.sun(azimuth=184, elevation=11, color=(1.0, 0.70, 0.52), strength=6.0)

    # Primary wing study with thin-sheet SSS shader
    sss_m = a1.sss_feather_mat(k, "primary_feather_sss", color=(0.28, 0.11, 0.08), sss_radius=(1.0, 0.42, 0.22),
                               sss_weight=0.85, rough=0.35)
    wing = a1.feather_wing(k, (-2.1, 0.0, 2.0), span=4.8, side=1, m=sss_m, rot=(-28, 12, -12), flap=10.0,
                           name="sss_wing_study", primaries=16, secondaries=12)
    # Add sculpted leading-edge wing bone / coverts for look-dev silhouette readability
    covert_m = k.mat("wing_covert", (0.20, 0.09, 0.07), rough=0.45)
    spine = k.cyl("wing_rachis", 0.09, 4.6, (-2.1, -0.1, 2.05), covert_m, seg=12, r2=0.025, rot=(-12, 82, -12))
    k.tag(k.join([wing, spine], "wing_study"), "wing")

    # Strong rear backlight right behind the overlapping feather vanes to drive SSS glow
    k.light("AREA", (0.2, 4.5, 2.8), color=(1.0, 0.68, 0.48), energy=3200, size=3.5, target=(0.2, 0.0, 2.2))
    k.light("AREA", (-1.5, -3.5, 2.4), color=(0.68, 0.58, 0.75), energy=140, size=3.0, target=(0.2, 0.0, 2.2))

    # Distant flock silhouettes in hazy scatter layers behind
    rnd = random.Random(30)
    bird_m = k.mat("far_bird_m", (0.25, 0.14, 0.13), rough=0.7)
    flock = []
    for i in range(18):
        b = a1.bird_silhouette(k, (rnd.uniform(-7, 7), rnd.uniform(14, 34), rnd.uniform(1.0, 5.5)),
                               span=rnd.uniform(0.6, 1.1), m=bird_m,
                               rot=(rnd.uniform(-8, 12), rnd.uniform(-12, 12), 170 + rnd.uniform(-20, 20)),
                               flap=rnd.uniform(-0.2, 0.5), name=f"study_bird{i}")
        flock.append(b)
    k.tag(k.join(flock, "distant_flock"), "flock")

    # Soft dusty rose-amber clouds behind
    cloud_m = k.glow_falloff("rose_cloud_m", (0.94, 0.65, 0.54), 1.1, 1.6)
    for i, (cx, cy, cz, sx, sz) in enumerate(((-8, 28, 1.5, 14, 4), (9, 32, 3.0, 15, 4.5), (0, 42, -1.0, 26, 5))):
        c = k.sphere(f"sss_cl{i}", 1.0, (cx, cy, cz), cloud_m, seg=14, scale=(sx, 3.5, sz))
        c.visible_shadow = False
        k.tag(c, "clouds")

    k.camera((0.25, -4.6, 2.25), (0.2, 0.0, 2.25), lens=50, dof_target=(0.2, 0.0, 2.25), fstop=3.2)
    k.post(mist=(10, 55, (0.90, 0.64, 0.54), 0.42), bloom=0.7, bloom_threshold=0.88, vignette=0.25, saturation=1.05)
