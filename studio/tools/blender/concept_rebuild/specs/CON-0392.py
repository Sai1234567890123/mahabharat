"""CON-0392 Sahyadri / Gandhamadana Kokankada cliff vista (Indian mountain geography): maroon-cloaked hiker on a
warm ochre cliff ledge pointing out over jagged dark volcanic green-black ridges and pale valley mist banks under
a deep cobalt sky with blazing midday sun glare and a dark eagle circling high above."""
import math

TITLE = "Sahyadri / Gandhamadana cliff overlook: maroon traveler, jagged ridges & eagle"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Maroon-cloaked traveler on the cliff ledge pointing across the canyon", src="description / palette", tags=["hiker"], min=0.03, where="left"),
    dict(item="Warm ochre stratified cliff rock ledge in the foreground", src="palette / description", tags=["cliff_ledge"], min=0.14, where="bottom"),
    dict(item="Jagged dark volcanic green-black Sahyadri mountain ridges", src="required_assets / palette", tags=["mountain_ridges"], min=0.16),
    dict(item="Pale high-altitude valley mist cloud banks below the ridges", src="vfx / palette", tags=["valley_mist"], min=0.10),
    dict(item="Dark eagle soaring high in the cobalt sky near the sun", src="description", tags=["eagle"], min=0.004, where="top"),
    dict(item="Blazing white high-altitude sun disc and lens flare", src="lighting / vfx", tags=["sun_glare"], min=0.015, where="top"),
    dict(item="Low over-the-shoulder cliff edge framing tilting toward sky and ridges", src="camera", cam=dict(lens_max=30, z_max=2.4, pitch_min=1)),
    dict(item="Bright high-altitude midday sun against deep cobalt sky, dark volcanic ridges, and pale valley mist", src="lighting", visual=True),
]
VISUAL = {7: "partial: deep cobalt zenith, white sun glare and pale mist banks read well; ridges are smooth faceted cones rather than jagged basalt, and the ochre ledge goes brown-grey in shade"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)

    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    k.world_sky(zenith=(0.02, 0.10, 0.55), horizon=(0.40, 0.60, 0.86), ground=(0.24, 0.22, 0.16),
                strength=1.0, sun_dir=(0.22, 0.92, 0.34), sun_color=(1.0, 0.96, 0.88), sun_glow=0.6, glow_size=0.03)
    k.sun(azimuth=155, elevation=32, color=(1.0, 0.96, 0.88), strength=2.6)

    ochre_rock = k.mat_noise("kokankada_ochre", (0.26, 0.14, 0.05), (0.42, 0.26, 0.11), scale=1.4, rough=0.88, bump=0.55)
    volc_ridge = k.mat_noise("sahyadri_ridge", (0.04, 0.08, 0.05), (0.10, 0.16, 0.10), scale=0.8, rough=0.85, bump=0.55)

    # Warm ochre foreground cliff ledge
    ledge = k.box("kokan_ledge", (8.5, 6.0, 3.2), (-1.4, -1.5, -0.4), ochre_rock, rot=(0, -6, 12))
    sp_fg = k.sphere("cliff_boulder", 1.2, (1.8, -0.8, 0.6), ochre_rock, seg=12, scale=(1.4, 1.0, 0.65))
    k.tag(ledge, "cliff_ledge")
    k.tag(sp_fg, "cliff_ledge")

    # Maroon-cloaked traveler pointing out over the abyss
    maroon = k.mat("maroon_hoodie", (0.38, 0.05, 0.08), rough=0.72)
    hiker = k.hero("arjuna", (-2.6, -1.9, 1.08), 155, "pointing", tag_name="hiker", silhouette=maroon)
    A.slim(hiker, 1)

    # Jagged dark volcanic Sahyadri ridges & pale valley mist cloud banks
    r1 = k.mountains((0.0, 36.0, -8.0), width=95.0, height=18.0, depth=12.0, m=volc_ridge, seed=92, peaks=9, name="sahyadri_r1")
    r2 = k.mountains((-18.0, 52.0, -8.0), width=110.0, height=24.0, depth=14.0, m=volc_ridge, seed=93, peaks=10, name="sahyadri_r2")
    k.tag(r1, "mountain_ridges")
    k.tag(r2, "mountain_ridges")

    mist_m = k.mat("valley_mist_w", (0.9, 0.92, 0.95), rough=0.95, emit=(0.8, 0.84, 0.9), emit_strength=0.5)
    k.tag(A.blobs(k, "val_mist_l", (-12.0, 26.0, -1.8), (12.0, 6.0, 3.0), 12, (3.2, 6.2), mist_m, seed=1), "valley_mist")
    k.tag(A.blobs(k, "val_mist_r", (14.0, 28.0, -1.6), (12.0, 6.0, 3.0), 12, (3.2, 6.2), mist_m, seed=2), "valley_mist")
    k.tag(A.blobs(k, "val_mist_c", (2.0, 31.0, -1.5), (16.0, 4.0, 2.5), 14, (3.5, 6.5), mist_m, seed=3), "valley_mist")

    # Blazing white high-altitude sun glare & dark eagle circling high in the cobalt sky
    sun_d = k.disc("sun_disc", 3.2, (7.5, 62.0, 24.0), k.emission("sun_white", (1.0, 0.98, 0.92), 16.0), rot=(90, 0, 0), seg=48)
    sun_h = k.halo((7.5, 61.5, 24.0), 7.5, (1.0, 0.96, 0.86), 10.0, face_to=(-1.6, -4.8, 1.65), rings=1, rays=12, name="sun_fl")
    k.tag(sun_d, "sun_glare")
    k.tag(sun_h, "sun_glare")

    import _agent1 as A1
    eagle_m = k.silhouette_mat("eagle_blk", (0.02, 0.02, 0.025))
    eagle = A1.bird(k, (-0.4, 15.0, 8.2), 3.4, eagle_m, face=60, flap=0.15, pitch=-10, bank=38, name="soaring_eagle", feathers=5)
    k.tag(eagle, "eagle")

    k.camera((-1.6, -4.8, 1.65), (1.0, 22.0, 4.8), lens=24)
    k.post(mist=(26, 105, (0.72, 0.82, 0.92), 0.34), bloom=0.55, bloom_threshold=0.9, contrast=8, saturation=1.12, vignette=0.15)
