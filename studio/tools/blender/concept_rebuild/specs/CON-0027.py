"""CON-0027 Dusk Rim-Lit Portrait Reaction: tight 85 mm shallow-DOF close-up with blazing golden rim light cutting
hair, ear-ornaments, and tilak against warm blurred dusk. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Dusk Rim-Lit Portrait Reaction"
CHECKLIST = [
    dict(item="Tight hero portrait showing startled face, ornaments, and tilak", src="description / assets", tags=["hero"], min=0.18, where="center"),
    dict(item="Warm blurred dusk foliage silhouette in background", src="set", tags=["trees"], min=0.01),
    dict(item="Warm golden dusk motes in shallow-DOF background", src="vfx", tags=["motes"], min=0.001),
    dict(item="Locked 85 mm intimate portrait camera with shallow DOF", src="camera", cam=dict(lens_min=75, lens_max=95, dof=True)),
    dict(item="Blazing golden rear sunset rim light + soft sky fill", src="lighting", visual=True),
    dict(item="Subtle startled dread against warm dusk", src="story / animation", visual=True),
]
TARGET_CELL = (1, 5)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def startled_beat(h):
    """Subtle wide-eyed startled recoil portrait beat."""
    import moves
    moves.arm(h, "L", (0.25, -0.35, -0.65), (-0.15, -0.6, 0.35), (-0.2, -0.5, 0.55))
    moves.arm(h, "R", *moves.DOWN)
    h.turn("head", "Z", -10)
    h.turn("head", "X", -4, keep=True)
    h.keys(dict(jaw_open=0.12, brow_up=0.55, wide_eyes=0.6))


def build(k):
    from mathutils import Vector
    k.POSES["startled_beat"] = startled_beat
    k.render_setup(samples=20, style="3d", exposure=0.0)
    sun_dir = Vector((-0.25, 1.0, 0.15)).normalized()
    k.world_sky(
        zenith=(0.14, 0.10, 0.22),
        horizon=(1.0, 0.50, 0.16),
        ground=(0.12, 0.07, 0.08),
        strength=1.0,
        sun_dir=sun_dir,
        sun_color=(1.0, 0.72, 0.30),
        sun_glow=9.0,
        glow_size=0.12,
    )
    k.sun(azimuth=195, elevation=9, color=(1.0, 0.62, 0.20), strength=6.0)
    k.ground(c1=(0.08, 0.05, 0.04), c2=(0.14, 0.09, 0.06), scale=0.6)

    k.hero("krishna", (0.0, 0.0, 0.0), face=12, pose_name="startled_beat", tag_name="hero")

    # Subtle golden kundala ear-ornaments & pale tilak catch-light on forehead
    gold = k.mat("kundala_gold", (1.0, 0.76, 0.28), rough=0.18, metal=1.0)
    tilak_m = k.mat("tilak_sandal", (0.95, 0.88, 0.72), rough=0.4, emit=(1.0, 0.9, 0.7), emit_strength=0.4)
    for sx in (-1, 1):
        k.tag(k.torus(f"kundala{sx}", 0.028, 0.007, (sx * 0.092, -0.015, 1.595), gold, rot=(0, 90, 12)), "hero")
    k.tag(k.box("tilak_mark", (0.010, 0.008, 0.048), (-0.018, -0.105, 1.675), tilak_m, rot=(0, 0, 12)), "hero")

    # Strong low rear golden sunset rim lights + soft dusk sky fill on face
    k.light("AREA", (0.95, 1.35, 1.85), color=(1.0, 0.65, 0.22), energy=950, size=0.8, target=(0.0, 0.0, 1.62))
    k.light("AREA", (-0.85, 1.45, 1.75), color=(1.0, 0.58, 0.18), energy=750, size=1.0, target=(0.0, 0.0, 1.62))
    k.light("AREA", (-0.9, -1.8, 1.65), color=(0.45, 0.58, 0.95), energy=95, size=2.2, target=(0.0, 0.0, 1.60))

    # Distant blurred dusk trees & warm dusk motes
    bark = k.mat("dusk_bark", (0.08, 0.05, 0.04), 0.9)
    leaf = k.mat("dusk_leaf", (0.09, 0.07, 0.05), 0.85)
    for i, (tx, ty) in enumerate(((-4.5, 16), (4.8, 18), (-1.8, 22), (2.4, 24))):
        tr, ca = k.tree((tx, ty, 0), h=8.0, trunk_r=0.35, canopy_r=3.2, bark=bark, leaf=leaf, seed=i + 27, name=f"dusk_tr{i}")
        k.tag(tr, "trees"); k.tag(ca, "trees")

    mt = k.motes((0.0, 7.0, 1.8), (3.5, 4.0, 1.2), n=70, r=(0.018, 0.045), color=(1.0, 0.72, 0.32), strength=7.0, seed=27, name="dusk_motes")
    k.tag(mt, "motes")

    k.camera((0.12, -1.32, 1.63), (0.0, 0.0, 1.63), lens=85, dof_target=(0.0, -0.05, 1.64), fstop=1.6)
    k.post(mist=(8, 40, (0.65, 0.35, 0.20), 0.3), bloom=0.7, bloom_threshold=0.88, vignette=0.38, contrast=8, saturation=1.12)
