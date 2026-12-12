"""CON-0341 Crimson Sabha hall lighting lock (Hastinapura, 3D lookdev): an eye-level symmetrical one-point view down the
raised central aisle of a dark pillared hall with pointed arches, a red overhead canopy of hanging cloth, red haze, cool
charcoal stone shadows in the side colonnades, and a lone silhouette backlit in the crimson-glowing far archway."""
TITLE = "Crimson Sabha hall with backlit silhouette in the far archway"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Modular arched pillars down both sides", src="required_assets", tags=["pillars"], min=0.08),
    dict(item="Central raised aisle", src="required_assets / camera", tags=["aisle"], min=0.04, where="lower_third"),
    dict(item="Red overhead canopy silhouette", src="required_assets / description", tags=["canopy"], min=0.03, where="upper_half"),
    dict(item="Backlit central silhouette at the archway", src="description", tags=["silhouette"], min=0.0012),
    dict(item="Glowing far archway (soft bloom)", src="vfx / description", tags=["archway"], min=0.01),
    dict(item="Eye-level symmetrical one-point perspective", src="camera", cam=dict(z_min=1.2, z_max=2.4, pitch_min=-6, pitch_max=8)),
    dict(item="High-contrast crimson rim light vs cool dark stone shadows, red haze", src="lighting / vfx", visual=True),
    dict(item="Palette charcoal, obsidian, crimson, blush highlights; ominous", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "pass: hard crimson rim on the colonnade pillars and canopy, near-black stone, red haze down the nave and a blazing far archway; the cool blue shadow fill is faint (reads mostly red/black)",
          7: "partial: charcoal/obsidian/crimson and blush highlights read ominous; the far archway glow clips to a flat blush rectangle (pointed arch only at its head) and the backlit figure is a kit soldier silhouette standing in for Duryodhana"}


def build(k):
    import random
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.005, 0.005), horizon=(0.05, 0.01, 0.01), ground=(0.01, 0.01, 0.01), strength=0.3)
    stone = k.mat_noise("charcoal_stone", (0.08, 0.08, 0.09), (0.16, 0.15, 0.16), scale=3, rough=0.75)
    dark = k.mat("obsidian", (0.02, 0.02, 0.025), 0.4)
    fl = k.ground(c1=(0.03, 0.03, 0.035), c2=(0.07, 0.065, 0.07), scale=1.0, bump=0.2)
    H = k.hall(length=30, width=12, h=8, spacing=5, m=stone, wall_m=dark, back_wall=False, roof=True, name="sabha")
    for o in H:
        k.tag(o, "pillars")
    for s in (-1, 1):
        k.box(f"sidewall{s}", (0.6, 36, 20), (s * 10, 12, 10), dark)
    # far wall with a pointed archway opening
    k.box("endwall_l", (8, 1.0, 20), (-6.5, 27, 10), dark)
    k.box("endwall_r", (8, 1.0, 20), (6.5, 27, 10), dark)
    k.box("endwall_top", (6, 1.0, 11.5), (0, 27, 15.25), dark)
    k.tag(k.arch((-2.5, 26.4, 9.5), (2.5, 26.4, 9.5), 2.5, 0.5, stone, name="far_arch", pointed=1.0), "archway")
    glow = A.gradient_emit("arch_glow", (1.0, 0.12, 0.06), (0.8, 0.02, 0.02), strength=2.5, axis="Y", lo=-0.5, hi=0.5)
    gp = k.plane("arch_light", 5, 11, (0, 28.5, 5.5), glow, rot=(90, 0, 0))
    k.tag(gp, "archway")
    k.light("POINT", (0, 25, 4), (1.0, 0.15, 0.08), 6000, 2.0)
    # raised central aisle
    k.tag(k.box("aisle", (3.2, 32, 0.3), (0, 11, 0.15), k.mat("aisle_m", (0.2, 0.17, 0.17), 0.35)), "aisle")
    k.tag(k.box("aisle_edge_l", (0.15, 32, 0.32), (-1.65, 11, 0.16), k.emission("aisle_trim", (0.6, 0.08, 0.06), 0.8)), "aisle")
    k.tag(k.box("aisle_edge_r", (0.15, 32, 0.32), (1.65, 11, 0.16), k.emission("aisle_trim2", (0.6, 0.08, 0.06), 0.8)), "aisle")
    # red overhead canopy: hanging cloth festoons between the arches
    red = k.mat("canopy_red", (0.45, 0.03, 0.03), 0.7, emit=(0.5, 0.03, 0.03), emit_strength=0.25)
    rnd = random.Random(4)
    for i in range(6):
        d = A.drape(k, f"canopy{i}", 11.5, 2.2 + rnd.uniform(-0.3, 0.6), (0, 3 + i * 5, 8.6), 0, red, folds=7, depth=0.25)
        d.rotation_euler.x = 3.14159
        d.location.z = 13.2
        k.tag(d, "canopy")
    # crimson rim lights along the colonnades, cool fill in the side aisles
    for i in range(5):
        for s in (-1, 1):
            k.light("POINT", (s * 7.8, 2 + i * 5.5, 6.5), (1.0, 0.1, 0.06), 220, 0.5)
    k.light("AREA", (0, -4, 10), (0.35, 0.45, 0.75), 700, 6, target=(0, 12, 0))
    for s in (-1, 1):
        k.light("SPOT", (s * 2.5, -4, 4), (0.4, 0.55, 0.9), 2500, 0.5, target=(-s * 5.5, 10, 4), spot=40)
    # lone silhouette in the archway (Duryodhana's figure)
    k.tag(k.kit("krk_kaurava_soldier", (0, 15.5, 0.3), 0, m=k.silhouette_mat()), "silhouette")
    k.motes((0, 12, 4), (5, 12, 4), n=250, r=(0.008, 0.02), color=(1.0, 0.4, 0.3), strength=2.0, seed=3, name="dust")
    k.camera((0, -5, 1.7), (0, 26, 3.0), lens=28)
    k.post(mist=(4, 30, (0.2, 0.025, 0.03), 0.4), bloom=0.7, bloom_threshold=0.8, contrast=15, vignette=0.35, saturation=1.1)
