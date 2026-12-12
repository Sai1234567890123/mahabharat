"""CON-0108 S1E01 The Scribe: devotional storybook portrait of Ganesha, the scribe. Symmetrical chest-up medium close-up,
eye level, straight on; marigold halo behind his head, gold mukut and ornaments, pearl strands, crimson-magenta shaded
body against a graphic periwinkle sky with soft white cloud shapes and a few floating motes. Ganesha is built from
primitives (no Ganesha rig exists)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ganesha the Scribe: Marigold Halo Portrait"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Ganesha chest-up, centred and symmetrical", src="original_shot_description / shot_scale", tags=["ganesha"], min=0.2, where="center"),
    dict(item="Bright marigold halo glow behind the head", src="lighting", tags=["halo"], min=0.04),
    dict(item="Gold ornaments: mukut crown, armlets, pearl strands", src="art_style / palette", tags=["ornaments"], min=0.02),
    dict(item="Graphic white cloud aura shapes", src="vfx_elements / atmosphere", tags=["clouds"], min=0.04),
    dict(item="Periwinkle violet-blue sky", src="art_style / palette", tags=["sky"], min=0.15),
    dict(item="Floating light motes on the left edge", src="vfx_elements", tags=["motes"], min=0.0005),
    dict(item="Eye-level straight-on portrait framing", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=6, lens_min=50)),
    dict(item="Warm, intimate devotional serenity: crimson-magenta, marigold, periwinkle, pearl white", src="palette / story_purpose", visual=True),
]
VISUAL = {7: "partial: warm storybook portrait with crimson-magenta robe, gold mukut, pearl strands, white clouds on periwinkle; halo reads pale gold rather than deep marigold and the primitive Ganesha is a simple toy-like build (no hands, no modak/stylus)"}


def build(k):
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.4, 0.85), horizon=(0.6, 0.6, 0.95), ground=(0.4, 0.35, 0.6), strength=0.6)
    k.tag(k.plane("sky", 30, 18, (0, 8, 1.4), k.emission("sky_m", (0.42, 0.45, 0.9), 1.0), rot=(90, 0, 0)), "sky")
    # white graphic cloud shapes, low on both sides, behind the figure
    cm = k.emission("cloud_m", (0.95, 0.95, 1.0), 1.2)
    for side in (-1, 1):
        C = [k.sphere(f"cl{side}{i}", r, (side * x, 3.0, z), cm, seg=20, scale=(1, 0.3, 0.8))
             for i, (x, z, r) in enumerate(((2.6, -0.2, 0.9), (1.8, -0.5, 0.8), (3.4, 0.3, 0.7), (3.0, -0.8, 1.0), (1.2, -1.0, 0.7)))]
        k.tag(k.join(C, f"clouds{side}"), "clouds")
    # Ganesha from primitives
    skin = k.mat("skin_m", (0.8, 0.24, 0.2), rough=0.6)          # warm crimson-pink shading
    robe = k.mat("robe_m", (0.75, 0.04, 0.22), rough=0.5)          # magenta-crimson
    gold = k.mat("gold_m", (1.0, 0.68, 0.18), rough=0.25, metal=1.0)
    pearl = k.mat("pearl_m", (0.95, 0.94, 0.9), rough=0.2)
    G = [k.sphere("head", 0.36, (0, 0, 1.95), skin, seg=32, scale=(1.0, 0.95, 1.0)),
         k.sphere("chest", 0.62, (0, 0.05, 1.05), robe, seg=32, scale=(1.15, 0.7, 0.95)),
         k.sphere("belly", 0.55, (0, -0.05, 0.6), skin, seg=32, scale=(1.05, 0.8, 0.8))]
    for s in (-1, 1):
        ear = k.sphere(f"ear{s}", 0.42, (s * 0.48, 0.08, 1.92), skin, seg=24, scale=(0.75, 0.08, 1.0))
        ear.rotation_euler = (0, 0, math.radians(-s * 15))
        G += [ear, k.sphere(f"shoulder{s}", 0.26, (s * 0.7, 0.05, 1.3), skin, seg=20),
              k.sphere(f"eye{s}", 0.035, (s * 0.13, -0.32, 2.02), k.mat("eye_m", (0.02, 0.01, 0.01)), seg=12)]
    # trunk curling to his left, and one tusk
    from mathutils import Vector
    pts = A.bezier((0, -0.28, 1.85), (0.05, -0.45, 1.35), (0.28, -0.42, 1.12), n=14)
    for i, p in enumerate(pts):
        G.append(k.sphere(f"trunk{i}", 0.13 - 0.007 * i, p, skin, seg=16))
    G.append(k.cyl("tusk", 0.035, 0.16, (-0.14, -0.33, 1.72), pearl, seg=10, r2=0.01, rot=(70, 0, -20)))
    gan = k.join(G, "ganesha_body")
    k.tag(gan, "ganesha")
    # ornaments: mukut, tilak band, armlets, pearl strands
    O = [k.cyl("mukut", 0.26, 0.48, (0, 0.02, 2.42), gold, seg=12, r2=0.05),
         k.torus("crownband", 0.27, 0.035, (0, 0.02, 2.24), gold, seg=48, minor=8),
         k.sphere("crowngem", 0.05, (0, -0.25, 2.3), k.emission("ruby_m", (0.9, 0.05, 0.1), 2.0), seg=12)]
    for s in (-1, 1):
        O.append(k.torus(f"armlet{s}", 0.2, 0.03, (s * 0.7, 0.05, 1.18), gold, seg=32, minor=6, rot=(0, 90, 0)))
    for j, (R, z) in enumerate(((0.42, 1.2), (0.52, 1.05))):
        for i in range(22):
            a = math.radians(200 + 140 * i / 21)
            O.append(k.sphere(f"pearl{j}_{i}", 0.03, (math.cos(a) * R, -0.42 - 0.05 * j + 0.0 * a, z + math.sin(a) * R * 0.5 + 0.2), pearl, seg=8))
    k.tag(k.join(O, "ornaments"), "ornaments")
    # marigold halo behind the head
    cam = (0, -6.5, 1.75)
    k.tag(k.halo((0, 0.9, 2.05), 0.85, color=(1.0, 0.5, 0.03), strength=5, face_to=cam, rays=16, name="halo"), "halo")
    k.tag(k.disc("halo_disc", 0.75, (0, 0.95, 2.05), k.emission("halo_disc_m", (1.0, 0.55, 0.05), 1.0), rot=(90, 0, 0)), "halo")
    k.tag(k.motes((-1.6, 0, 1.6), (0.35, 0.3, 0.9), n=25, r=(0.006, 0.015), color=(1.0, 0.92, 0.7), strength=6, seed=3), "motes")
    # soft flat storybook light
    k.light("AREA", (0, -5, 2.5), color=(1.0, 0.92, 0.82), energy=600, size=5, target=(0, 0, 1.6))
    k.light("AREA", (0, 2, 3.5), color=(1.0, 0.7, 0.3), energy=300, size=2, target=(0, 0, 1.9))
    k.camera(cam, (0, 0, 1.68), lens=54)
    k.post(bloom=0.4, posterize=9, ink=0.8, saturation=1.2, contrast=6, vignette=0.15)
