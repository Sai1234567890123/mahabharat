"""REF-0196 Terrain + grass + cloth pipeline test, Mahabharata version: low-angle vertical hero shot of Karna (rig)
in weathered bronze armour standing in tall scattered olive grass on eroded arid terrain, his uttariya cape lifting
in the wind, Gaea-style eroded slate-grey mountains behind under a flat overcast sky, ground-hugging fog cards and a
bright misty horizon backlight."""
TITLE = "Karna in tall olive grass before eroded slate mountains, overcast"
TARGET_CELL = (5, 2)
CHECKLIST = [
    dict(item="Armoured warrior (Karna) hero placed on the terrain", src="start_beats / middle_beats", tags=["karna"], min=0.04, where="center"),
    dict(item="Cloth-sim cape / uttariya", src="middle_beats / mahabharata_application", tags=["cape"], min=0.005),
    dict(item="Tall scattered olive-green grass", src="middle_beats / palette", tags=["grass"], min=0.12),
    dict(item="Eroded heightfield mountains / canyon terrain", src="start_beats", tags=["mountains"], min=0.08),
    dict(item="Ground-hugging fog cards", src="vfx_elements", tags=["fog"], min=0.03),
    dict(item="Low-angle vertical hero shot", src="camera_angle", cam=dict(z_max=1.0, pitch_min=0)),
    dict(item="Overcast diffused sky light with bright misty horizon backlight", src="lighting", visual=True),
    dict(item="Muted olive grass, slate-grey fog, weathered bronze/gunmetal armour, warm ochre rock accents", src="palette", visual=True),
]
VISUAL = {
    6: 'partial: flat overcast grey sky and soft diffuse light read; the horizon is not brighter than the sky and the fog is a flat white band, so no misty backlight',
    7: 'partial: olive grass, slate-grey mountains and bronze armour read; the cape is a saturated red-orange, no ochre rock accents, mountains are faceted low-poly',
}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.42, 0.45, 0.48), horizon=(0.78, 0.8, 0.8), ground=(0.2, 0.2, 0.15), strength=1.3)
    k.ground(c1=(0.12, 0.12, 0.06), c2=(0.3, 0.26, 0.14), scale=0.8)
    cam = (0.2, -3.9, 0.85)
    rock = k.mat_noise("rock", (0.22, 0.22, 0.24), (0.5, 0.45, 0.38), scale=0.5, rough=0.9, bump=0.8)
    M = [k.mountains((0, 70, 0), 160, 28, depth=30, m=rock, seed=4, peaks=8),
         k.mountains((-20, 40, 0), 60, 12, depth=16, m=rock, seed=7, peaks=5)]
    S.tag_all(k, M, "mountains")
    g = k.grass((0, 6), (14, 8.5), n=9000, h=(0.4, 1.0), m=k.mat_noise("grassm", (0.12, 0.16, 0.04), (0.35, 0.38, 0.12),
                                                                             scale=3, rough=0.7), seed=2, lean=0.3)
    k.tag(g, "grass")
    h = k.hero("karna", (0, 0, 0), -8, "stand")
    k.tag(h.rig, "karna")
    # uttariya cape blown to the right from the shoulders
    nk = S.bone_pos(h, "neck") if "neck" in h.pb else S.bone_pos(h, "head") - Vector((0, 0, 0.15))
    cloth = k.mat("uttariya", (0.45, 0.08, 0.04), rough=0.8)
    cape = k.ribbon("cape", [nk + Vector((0, 0.12, -0.05)), nk + Vector((0.4, 0.35, -0.3)), nk + Vector((0.9, 0.55, -0.55)),
                             nk + Vector((1.4, 0.7, -0.6))], [0.35, 0.4, 0.32, 0.2], cloth, up=(0, 1, 0.3))
    k.tag(cape, "cape")
    # fog cards hugging the ground
    F = [S.haze(k, f"fog{i}", (random.Random(i).uniform(-8, 8), 8 + i * 6, 0.8), 30, 2.6, cam, (0.8, 0.82, 0.84), 0.9, 1.3)
         for i in range(4)]
    S.tag_all(k, F, "fog")
    k.sun(175, 12, color=(1.0, 0.95, 0.85), strength=1.5)
    k.light("AREA", (-2, -4, 3), color=(0.85, 0.88, 0.95), energy=300, size=5, target=(0, 0, 1.2))
    k.camera(cam, (0, 2, 1.45), lens=30)
    k.post(mist=(8, 70, (0.75, 0.77, 0.78), 0.6), bloom=0.4, contrast=8, saturation=0.85, vignette=0.25)
