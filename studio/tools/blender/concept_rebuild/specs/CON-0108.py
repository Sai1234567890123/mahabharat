"""CON-0108 S1E01 The Scribe: Devotional Ganesha chest-up portrait in warm Procreate-style painterly illustration.
Warm ochre-terracotta elephant-headed Ganesha sculpted cleanly from smooth primitives (since no Ganesha rig exists),
tiered golden crown, pearl garlands, crimson shawl, bright marigold halo, graphic white clouds, periwinkle sky."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Devotional Ganesha Portrait with Marigold Halo and Hermitage Glow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical chest-up Ganesha figure with elephant trunk, ears, tusks, and crimson shawl", src="style / story_purpose", tags=["ganesha"], min=0.10, where="center"),
    dict(item="Ornate tiered gold crown and pearl garlands", src="style art_style", tags=["crown"], min=0.025),
    dict(item="Bright marigold halo glow behind head", src="style lighting", tags=["halo"], min=0.04),
    dict(item="Graphic pure-white storybook clouds framing periwinkle sky", src="style vfx_elements", tags=["clouds"], min=0.02),
    dict(item="Eye-level straight-on devotional portrait framing", src="camera_angle / style", cam=dict(lens_min=40, z_min=1.2, z_max=1.8, pitch_min=-6, pitch_max=6)),
    dict(item="Soft storybook diya/sunlight illumination with warm crimson shading", src="lighting_plan", visual=True),
    dict(item="Palette: vivid crimson-magenta, marigold yellow, periwinkle violet-blue, white pearls, warm ochre", src="palette", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render (Ganesha built from sculpted primitives; no Ganesha rig exists)",
    6: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="painterly", exposure=0.1)
    k.world_sky(zenith=(0.28, 0.32, 0.7), horizon=(0.56, 0.54, 0.84), ground=(0.35, 0.25, 0.42), strength=1.15)
    k.sun(azimuth=25, elevation=42, color=(1.0, 0.88, 0.65), strength=2.8, angle=12.0)

    # Hermitage stone terrace parapet ground behind
    stone_m = k.mat("hermitage_stone", (0.45, 0.34, 0.28), rough=0.8)
    k.ground(size=120, c1=(0.4, 0.28, 0.22), c2=(0.52, 0.38, 0.28), scale=0.6, bump=0.2)
    parapet = k.box("parapet", (8.0, 0.4, 0.9), (0, 1.2, 0.45), stone_m)
    k.tag(parapet, "ground")

    cam = (0.0, -2.35, 1.48)

    # Marigold halo behind head
    h_obj = k.halo((0.0, 0.45, 1.62), 0.72, color=(1.0, 0.76, 0.14), strength=9.5, face_to=cam, rings=2, rays=12, name="marigold_halo")
    k.tag(h_obj, "halo")

    # Graphic white storybook cloud clusters
    cloud_m = k.mat("storybook_cloud", (0.96, 0.96, 0.98), rough=0.9, emit=(0.95, 0.95, 1.0), emit_strength=0.4)
    CL = []
    for side in (-1, 1):
        for dx, dy, dz, r in [(0.85, 0.75, 1.12, 0.34), (1.15, 0.8, 1.24, 0.28), (0.65, 0.82, 1.02, 0.26), (1.05, 0.9, 1.75, 0.22)]:
            CL.append(k.sphere(f"cld_{side}_{dx}", r, (side * dx, dy, dz), cloud_m, seg=14, scale=(1.35, 0.6, 0.85)))
    cj = k.join(CL, "clouds")
    cj.visible_shadow = False
    k.tag(cj, "clouds")

    # Ganesha bust sculpted from smooth primitives (warm ochre-terracotta + crimson shawl + gold + pearls)
    skin = k.mat("ganesha_skin", (0.78, 0.42, 0.26), rough=0.45, spec=0.35)
    crimson = k.mat("crimson_silk", (0.72, 0.08, 0.24), rough=0.55)
    saffron = k.mat("saffron_trim", (0.95, 0.56, 0.08), rough=0.45)
    ivory = k.mat("ivory_tusk", (0.96, 0.94, 0.88), rough=0.3)
    dark_eye = k.mat("eye_m", (0.05, 0.03, 0.04), rough=0.15, spec=0.9)
    gold = k.mat("gold_orn", (0.95, 0.72, 0.18), rough=0.25, metal=0.9)
    pearl = k.mat("pearl_m", (0.98, 0.97, 0.96), rough=0.2, spec=0.8)

    G = [
        k.cyl("torso", 0.30, 0.55, (0, 0, 0.82), skin, seg=24, r2=0.25),
        k.sphere("chest", 0.31, (0, 0.02, 1.22), skin, seg=24, scale=(1.15, 0.78, 0.92)),
        k.sphere("shoulder_l", 0.13, (-0.33, 0.02, 1.27), skin, seg=16),
        k.sphere("shoulder_r", 0.13, (0.33, 0.02, 1.27), skin, seg=16),
        k.cyl("uarm_l", 0.085, 0.34, (-0.36, 0.0, 0.96), skin, seg=14, r2=0.095, rot=(0, -10, 0)),
        k.cyl("uarm_r", 0.085, 0.34, (0.36, 0.0, 0.96), skin, seg=14, r2=0.095, rot=(0, 10, 0)),
        # Crimson shawl draped across shoulders & chest
        k.torus("shawl_drape", 0.32, 0.075, (0, 0.01, 1.22), crimson, rot=(18, 0, 0), seg=32, minor=10, scale=(1.15, 0.8, 0.9)),
        k.ribbon("shawl_sash", [(-0.28, -0.18, 1.32), (-0.08, -0.25, 1.15), (0.18, -0.24, 0.96)], [0.14, 0.16, 0.14], saffron, up=(0, 1, 0)),
        # Head & elephant ears
        k.sphere("head", 0.21, (0, -0.02, 1.56), skin, seg=24, scale=(0.98, 1.0, 1.06)),
        k.sphere("ear_l", 0.19, (-0.26, 0.04, 1.56), skin, seg=18, scale=(0.95, 0.22, 1.15)),
        k.sphere("ear_r", 0.19, (0.26, 0.04, 1.56), skin, seg=18, scale=(0.95, 0.22, 1.15)),
        k.sphere("ear_in_l", 0.13, (-0.25, 0.02, 1.55), saffron, seg=14, scale=(0.85, 0.15, 0.95)),
        k.sphere("ear_in_r", 0.13, (0.25, 0.02, 1.55), saffron, seg=14, scale=(0.85, 0.15, 0.95)),
        # Eyes & tilak
        k.sphere("eye_l", 0.022, (-0.085, -0.19, 1.61), dark_eye, seg=12),
        k.sphere("eye_r", 0.022, (0.085, -0.19, 1.61), dark_eye, seg=12),
        k.box("tilak", (0.025, 0.02, 0.06), (0, -0.215, 1.67), crimson),
        # Tusks (right whole, left shorter broken)
        k.cyl("tusk_r", 0.022, 0.16, (0.10, -0.17, 1.46), ivory, seg=12, r2=0.004, rot=(115, 0, -18)),
        k.cyl("tusk_l", 0.022, 0.075, (-0.10, -0.17, 1.46), ivory, seg=12, r2=0.016, rot=(115, 0, 18)),
    ]
    # Curved trunk (chain of smooth spheres sweeping gently down and left)
    trunk_pts = [(0.0, -0.18, 1.53), (0.0, -0.25, 1.44), (-0.02, -0.29, 1.34), (-0.06, -0.30, 1.24),
                 (-0.12, -0.28, 1.17), (-0.16, -0.24, 1.19)]
    for i, tp in enumerate(trunk_pts):
        G.append(k.sphere(f"trunk{i}", 0.068 - i * 0.008, tp, skin, seg=14))
    gj = k.join(G, "ganesha")
    k.tag(gj, "ganesha")

    # Tiered gold crown + pearl garlands
    CR = [
        k.torus("crown_band", 0.195, 0.026, (0, -0.01, 1.72), gold, seg=32, minor=8),
        k.cyl("crown_t1", 0.16, 0.11, (0, -0.01, 1.73), gold, seg=24, r2=0.12),
        k.cyl("crown_t2", 0.11, 0.10, (0, -0.01, 1.84), gold, seg=24, r2=0.06),
        k.sphere("crown_finial", 0.045, (0, -0.01, 1.97), gold, seg=14, scale=(0.8, 0.8, 1.4)),
        k.sphere("crown_gem", 0.032, (0, -0.21, 1.75), crimson, seg=12),
    ]
    for i in range(13):
        a = -0.9 + i * 0.15
        CR.append(k.sphere(f"pearl_n{i}", 0.018, (math.sin(a) * 0.22, -0.22 - math.cos(a) * 0.04, 1.24 - math.cos(a) * 0.08), pearl, seg=10))
    for i in range(11):
        a = -0.75 + i * 0.15
        CR.append(k.sphere(f"pearl_c{i}", 0.014, (math.sin(a) * 0.19, -0.19 - math.cos(a) * 0.02, 1.71), pearl, seg=8))
    crj = k.join(CR, "crown_pearls")
    k.tag(crj, "crown")

    # Gentle floating light motes on left edge
    m = k.motes((-0.85, -0.3, 1.55), (0.35, 0.2, 0.55), n=36, r=(0.008, 0.018), color=(1.0, 0.86, 0.4), strength=10, seed=108)
    k.tag(m, "motes")

    # Warm diya/storybook key & soft violet-periwinkle fill
    k.light("AREA", (0.8, -2.0, 1.3), color=(1.0, 0.82, 0.52), energy=140, size=1.8, target=(0, 0, 1.45))
    k.light("AREA", (-1.4, -1.8, 1.9), color=(0.75, 0.72, 1.0), energy=65, size=2.2, target=(0, 0, 1.5))

    k.camera(cam, (0.0, 0.0, 1.46), lens=48)
    k.post(bloom=0.5, kuwahara=4, saturation=1.18, contrast=6, vignette=0.15)
