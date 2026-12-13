"""REF-0155 Kurukshetra dawn-mist lookdev (the reel's 092-100 golden foggy battlefield beat): a tiny lone warrior
(Arjuna rig, dark against the fog) stands among planted spears and swords whose brass hilts glow like lamps, red
petals and embers drift low over the ground, dark tree trunks frame the sides and warm god-rays fall through thick
golden-amber dawn fog. Monumental scale: the figure is small in a wide frame."""
TITLE = "Golden dawn fog over Kurukshetra: lone warrior among glowing planted spears"
TARGET_CELL = (2, 5)
CHECKLIST = [
    dict(item="Tiny human-scale figure in a vast misty landscape", src="shot_scale", tags=["warrior"], min=0.004),
    dict(item="Planted spears / swords with glowing markers (battlefield graveyard)", src="end_beats", tags=["markers"], min=0.01),
    dict(item="Red petals / ember drift", src="vfx_elements / end_beats", tags=["petals"], min=0.002),
    dict(item="Volumetric god-rays through drifting fog banks", src="vfx_elements / lighting", tags=["rays"], min=0.05),
    dict(item="Dark tree trunks framing the misty field", src="end_beats / mahabharata_application", tags=["trees"], min=0.08),
    dict(item="Wide eye-level misty composition", src="camera_angle", cam=dict(z_max=2.5, lens_max=35)),
    dict(item="Warm golden dawn fog lighting", src="lighting", visual=True),
    dict(item="Golden dawn amber with dark olive trees and red petal accents", src="palette", visual=True),
]
VISUAL = {6: "pass: warm golden-amber dawn fog, soft ray fan through the trees, glowing hilt lamps", 7: "partial: golden amber, dark trunks, red petal/ember accents read; fog is a flat yellow wash with a hard horizon line, trees lack olive foliage. vs_target_cell is rough/low: 16:9 sheet, the 9:16 cell slices teal-forest and black frames together with the golden ones"}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.16, 0.12, 0.03), horizon=(0.5, 0.38, 0.12), ground=(0.2, 0.15, 0.05), strength=1.0)
    k.ground(c1=(0.12, 0.09, 0.03), c2=(0.3, 0.22, 0.08), scale=0.7)
    cam = (0, -10, 1.6)
    k.sun(170, 30, color=(1.0, 0.8, 0.45), strength=3.0)
    bark = k.mat_noise("bark", (0.03, 0.03, 0.015), (0.1, 0.08, 0.04), scale=4, rough=0.9, bump=0.6)
    rnd = random.Random(3)
    T = []
    for i, (x, y, r) in enumerate(((-4.2, -3, 0.55), (4.0, -2, 0.5), (-6, 4, 0.7), (6.5, 6, 0.8), (-3, 14, 0.6),
                                   (3.5, 16, 0.6), (-9, 12, 0.9), (9, 14, 0.9), (-1.5, 24, 0.7), (2, 28, 0.8))):
        T.append(k.cyl(f"trunk{i}", r, 22, (x, y, 0), bark, seg=10, r2=r * 0.6))
        for j in range(1):
            b = k.cyl(f"br{i}{j}", r * 0.3, rnd.uniform(3, 6), (0, 0, 0), bark, seg=6, r2=0.03)
            b.location = (x, y, rnd.uniform(6, 14))
            b.rotation_euler = (0, math.radians(rnd.choice((-1, 1)) * rnd.uniform(35, 60)), 0)
            T.append(b)
    S.tag_all(k, T, "trees")
    # planted weapons with glowing brass hilt lamps
    steel = k.mat("spear", (0.08, 0.07, 0.05), rough=0.5, metal=0.6)
    glow = k.emission("hilt_glow", (1.0, 0.85, 0.4), 18)
    M = []
    for i in range(16):
        x, y = rnd.uniform(-4, 4), rnd.uniform(-4, 10)
        hgt = rnd.uniform(1.2, 2.0)
        sp = k.cyl(f"sp{i}", 0.04, hgt, (x, y, 0), steel, seg=6)
        sp.rotation_euler = (math.radians(rnd.uniform(-12, 12)), math.radians(rnd.uniform(-12, 12)), 0)
        bar = k.box(f"guard{i}", (0.5, 0.08, 0.08), (x, y, hgt * 0.75), glow)
        M += [sp, bar, k.sphere(f"lamp{i}", 0.1, (x, y, hgt * 0.75 + 0.06), glow, seg=8)]
    S.tag_all(k, M, "markers")
    # tiny warrior, centre, among the markers
    h = k.hero("arjuna", (0.4, 3.5, 0), 10, "stand", silhouette=k.mat("sil", (0.03, 0.025, 0.015), rough=0.8))
    k.tag(h.rig, "warrior")
    # red petals / embers low over the ground
    k.tag(S.embers(k, (0, 0, 0.6), (6, 5, 0.6), n=260, color=(0.9, 0.08, 0.04), strength=6, seed=4), "petals")
    k.tag(S.embers(k, (0, -4, 0.3), (3, 2, 0.3), n=80, color=(1.0, 0.25, 0.05), strength=14, seed=6, name="petals2"), "petals")
    # god-rays and fog banks
    R = k.light_rays((3, 30, 26), (0, 4, 0), n=10, length=40, spread=14, width=(0.6, 2.5), color=(1.0, 0.82, 0.45),
                     strength=0.5, seed=1)
    R += [S.haze(k, f"fogbank{i}", (rnd.uniform(-6, 6), 4 + i * 5, 1.2), 22, 3.5, cam, (1.0, 0.78, 0.4), 0.3, 1.5)
          for i in range(4)]
    S.tag_all(k, R, "rays")
    k.camera(cam, (0, 6, 2.6), lens=28)
    k.post(mist=(6, 45, (0.7, 0.52, 0.2), 0.5), bloom=0.8, contrast=8, saturation=1.1, vignette=0.45)
