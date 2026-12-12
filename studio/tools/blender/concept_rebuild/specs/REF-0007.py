"""REF-0007 (reel 9:16) Krishna's cosmic Vishnu form: Krishna levitates above a pink lotus between ornate golden carved
temple pillars, the Sudarshana chakra, gada and conch floating around him before a blazing solar mandala halo, with
pink-violet and cyan celestial clouds below. Heroic low angle, symmetric. Matches the reel's framing/light/palette beat
(F3) only; extra arms of the cosmic form are not modelled (no rig)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna's Cosmic Form before the Solar Mandala"
CHECKLIST = [
    dict(item="Divine form (Krishna) floating, centred", src="analysis F3 / start_beats", tags=["krishna"], min=0.04),
    dict(item="Blazing golden solar halo / mandala behind", src="vfx_elements / analysis F3", tags=["halo"], min=0.08),
    dict(item="Floating Sudarshana chakra, gada and conch", src="analysis F3", tags=["weapons"], min=0.01),
    dict(item="Ornate golden carved temple pillars framing", src="analysis F1 / blender_tasks", tags=["pillars"], min=0.08),
    dict(item="Pink lotus and pink-blue celestial clouds", src="start_beats / mahabharata_application", tags=["lotus_clouds"], min=0.06),
    dict(item="Heroic low angle, symmetric framing", src="camera_angle / composition", cam=dict(pitch_min=5, lens_max=40)),
    dict(item="Burnished gold, saffron, celestial pink-violet and cyan palette; blinding solar backlight", src="palette / lighting", visual=True),
    dict(item="Devotional mythic grandeur", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "partial: burnished gold pillars, saffron-gold solar mandala and violet sky read, pink lotus and pink-blue clouds are there, but the halo bloom washes the centre pale cream and cyan is barely present", 7: "partial: symmetric floating divine form with chakra, gada and conch between golden pillars reads devotional; only two arms (no multi-arm rig) and the lotus is a faint pink fan"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.12, 0.08, 0.25), horizon=(0.75, 0.45, 0.6), ground=(0.3, 0.2, 0.4), strength=1.0)
    k.light("AREA", (0, -12, 4), color=(1.0, 0.85, 0.7), energy=9000, size=6, target=(0, 0, 4.5))
    cam = Vector((0, -8.8, 1.6))
    C = Vector((0, 0, 4.2))
    # solar mandala halo behind
    H = [k.halo((0, 4, 5.6), 4.6, color=(1.0, 0.72, 0.3), strength=7, face_to=tuple(cam), rings=3, rays=24, name="solar_halo")]
    H.append(k.disc("sun_core", 1.8, (0, 4.2, 5.6), k.emission("sun_core_m", (1.0, 0.8, 0.45), 6), rot=(90, 0, 0)))
    for o in H:
        k.tag(o, "halo")
    k.light("POINT", (0, 3, 5.2), color=(1.0, 0.7, 0.35), energy=6000, size=2)
    h = k.hero("krishna", (0, 0, 2.35), face=0, pose_name="levitate", scale=2.6, tag_name="krishna")
    # floating weapons
    gold = k.mat("gold", (0.95, 0.68, 0.25), 0.25, metal=1.0)
    glow = k.emission("chakra_glow", (1.0, 0.75, 0.3), 25)
    W = [A.chakra(k, (-2.5, -0.5, 6.8), 0.7, gold, glow, face_to=tuple(cam)),
         k.kit("krk_gada", (2.4, -0.5, 3.6), face=0, scale=2.6, m=gold),
         k.kit("krk_conch", (-2.3, -0.5, 3.9), face=0, scale=3.5)]
    W[1].rotation_euler = (0, math.radians(-20), 0)
    for o in W:
        k.tag(o, "weapons")
    # pink lotus below the feet and pink-blue cloud bank
    pink = k.mat("lotus", (1.0, 0.45, 0.6), 0.5, emit=(1.0, 0.5, 0.65), emit_strength=0.6)
    L = []
    for ring, (n, r, tilt) in enumerate(((10, 1.3, 40), (8, 0.9, 60))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            base = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 2.3))
            tip = base + Vector((math.cos(a) * r, math.sin(a) * r, r * math.tan(math.radians(tilt)) * 0.6))
            L.append(k.ribbon(f"petal{ring}_{i}", [base, base.lerp(tip, 0.5), tip], [0.15, 0.55, 0.02], pink,
                              up=(0, 0, 1)))
    L += A.cloud_cards(k, (0, 6, 0.2), (14, 5, 0.8), 20, r=(2.5, 5), c1=(1.0, 0.45, 0.7), c2=(0.4, 0.7, 1.0),
                       strength=0.8, seed=7, name="celestial_clouds", squash=0.45, power=2.0)
    for o in L:
        k.tag(o, "lotus_clouds")
    # ornate golden carved pillars either side
    bronze = k.mat_noise("temple_gold", (0.5, 0.3, 0.08), (0.9, 0.65, 0.25), scale=12, rough=0.35, metal=0.9, bump=0.8)
    P = []
    for sx in (-1, 1):
        for j, y in enumerate((-1.5, 4.5)):
            P += [k.pillar((sx * (3.0 + 0.5 * j), y, -1), h=14, r=0.55, m=bronze, bands=9, name=f"pillar{sx}{j}")]
            for b in range(5):
                P.append(k.torus(f"carve{sx}{j}{b}", 0.62, 0.09, (sx * (3.0 + 0.5 * j), y, 0.5 + b * 2.6), bronze, seg=32, minor=8))
    for o in P:
        k.tag(o, "pillars")
    A.embers(k, (0, 1, 4), (5, 3, 4), n=80, color=(1.0, 0.7, 0.3), strength=10, seed=2)
    k.camera(tuple(cam), (0, 0, 5.1), lens=30)
    k.post(bloom=1.0, bloom_threshold=0.9, vignette=0.3, saturation=1.15, contrast=8)
