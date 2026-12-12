"""CON-0040 Shami Tree Weapon Awakening: slow low push-in as Arjuna approaches a gnarled ancient Shami tree at
twilight while concentric pale-gold and saffron energy rings pulse softly around the hidden weapons above. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Shami Tree Weapon Awakening"
CHECKLIST = [
    dict(item="Gnarled ancient Shami tree silhouette dominating the center", src="description / assets", tags=["tree"], min=0.14, where="center"),
    dict(item="Hidden weapons bundle resting in the upper branches", src="description", tags=["weapons"], min=0.002),
    dict(item="Concentric pale-gold & saffron energy rings pulsing above", src="description / lighting", tags=["rings"], min=0.015, where="upper_half"),
    dict(item="Arjuna approaching the tree in twilight foreground", src="description", tags=["arjuna"], min=0.02),
    dict(item="Twilight grass & mist lit by the rising emissive rings", src="lighting / set", tags=["mist"], min=0.04),
    dict(item="Slow low push-in camera tilted slightly up", src="camera", cam=dict(lens_max=36, z_max=1.3, pitch_min=8)),
    dict(item="Hypnotic pale-gold & saffron glow in deep twilight forest fog", src="lighting / vfx", visual=True),
]
TARGET_CELL = (0, 3)
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.018, 0.015, 0.055), horizon=(0.08, 0.045, 0.14), ground=(0.015, 0.012, 0.03), strength=0.75)
    k.sun(azimuth=175, elevation=8, color=(0.38, 0.35, 0.72), strength=0.8)
    k.ground(c1=(0.025, 0.025, 0.045), c2=(0.045, 0.04, 0.075), scale=0.6)

    # Gnarled ancient Shami tree at center
    bark = k.mat_noise("shami_bark", (0.04, 0.035, 0.05), (0.09, 0.07, 0.10), scale=3.5, rough=0.92, bump=0.7)
    leaf = k.mat("shami_leaf", (0.03, 0.035, 0.065), rough=0.88)
    trunk, canopy = k.tree((0.0, 6.5, 0.0), h=10.5, trunk_r=1.15, canopy_r=8.2, bark=bark, leaf=leaf, seed=40, roots=12, name="shami_tree")
    k.tag(trunk, "tree"); k.tag(canopy, "tree")

    # Hidden sacred weapons bundle in the upper tree fork
    cloth_m = k.mat("bundle_cloth", (0.28, 0.20, 0.12), rough=0.85)
    gold_m = k.mat("weapon_gold", (0.95, 0.72, 0.25), rough=0.25, metal=0.9)
    wp = [
        k.cyl("weapon_wrap", 0.24, 1.4, (0.0, 5.7, 5.4), cloth_m, seg=12, rot=(12, 75, 10)),
        k.bow((0.0, 5.55, 5.65), h=1.8, m=gold_m, rot=(15, 78, 5), string_m=gold_m, name="hidden_gandiva"),
        k.sword((-0.15, 5.5, 5.35), length=1.1, m=gold_m, rot=(20, 70, 15), name="hidden_sword"),
    ]
    for o in wp:
        k.tag(o, "weapons")

    # Concentric pale-gold & saffron energy torus rings pulsing around the weapons and trunk
    gold_em = k.emission("shami_pale_gold", (1.0, 0.80, 0.36), 16.0)
    saffron_em = k.emission("shami_saffron", (1.0, 0.42, 0.12), 14.0)
    violet_glow = k.glow_falloff("shami_aura", (0.75, 0.35, 0.85), 3.0, 1.5)
    ring_specs = [
        (3.4, 0.055, (0.0, 5.7, 5.7), (10, -8, 0), gold_em),
        (2.3, 0.045, (0.0, 5.7, 6.2), (-8, 12, 0), saffron_em),
        (4.2, 0.050, (0.0, 6.2, 4.4), (6, 4, 0), saffron_em),
        (2.8, 0.035, (0.0, 6.2, 2.2), (0, 0, 0), gold_em),
    ]
    for i, (R, r, loc, rot, m) in enumerate(ring_specs):
        t = k.torus(f"shami_ring{i}", R, r, loc, m, rot=rot, seg=72, minor=8)
        t.visible_shadow = False
        k.tag(t, "rings")
    halo = k.sphere("ring_aura", 2.2, (0.0, 5.7, 5.7), violet_glow, seg=18, scale=(1.4, 0.8, 1.0))
    halo.visible_shadow = False
    k.tag(halo, "rings")

    # Ring lights illuminating bark, mist, and twilight forest floor solely from the rings
    k.light("POINT", (0.0, 5.3, 5.7), color=(1.0, 0.72, 0.32), energy=2600, size=1.2)
    k.light("POINT", (0.0, 5.5, 2.2), color=(1.0, 0.45, 0.16), energy=1200, size=1.5)

    # Arjuna approaching in foreground looking up
    k.hero("arjuna", (-1.35, 0.4, 0.0), face=158, pose_name="stand", tag_name="arjuna")

    # Tall twilight grass & glowing fog banks
    grass_m = k.mat("twilight_grass", (0.04, 0.05, 0.08), rough=0.75)
    k.tag(k.grass((0.0, 3.5, 0.0), (10, 8), n=3500, h=(0.35, 0.85), m=grass_m, seed=40), "mist")
    mist_s = k.glow_falloff("twilight_mist_s", (0.85, 0.45, 0.35), 0.75, 1.8)
    mist_b = k.glow_falloff("twilight_mist_b", (0.28, 0.34, 0.78), 0.85, 1.8)
    for i, (mx, my, mz, sx, m) in enumerate(((-2.5, 6.0, 1.0, 4.5, mist_s), (2.8, 7.5, 1.2, 5.0, mist_b), (0.0, 9.5, 2.0, 7.5, mist_b))):
        c = k.sphere(f"shami_mist{i}", 1.0, (mx, my, mz), m, seg=14, scale=(sx, 2.2, 1.4))
        c.visible_shadow = False
        k.tag(c, "mist")

    k.camera((0.6, -5.2, 0.85), (0.0, 6.2, 4.0), lens=28)
    k.post(mist=(8, 45, (0.14, 0.09, 0.24), 0.42), bloom=0.95, bloom_threshold=0.82, vignette=0.4, contrast=10, saturation=1.12)
