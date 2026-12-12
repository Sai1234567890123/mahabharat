"""CON-0358 Monochrome B&W elder monologue portrait (Vyasa, Bhishma, or Vidura): locked chest-up medium close-up
looking slightly up from eye-level, strong overhead/front stage key light carving silver-white hair, beard, and
expressive brow out of a pitch-black stage backdrop."""
import math

TITLE = "Monochrome elder monologue: stark overhead key carving silver beard from black"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Elder speaker in chest-up medium close-up portrait", src="description / shot scale", tags=["elder"], min=0.14, where="center"),
    dict(item="Crisp white curly hair and elder beard carved by overhead light", src="lighting / description", tags=["beard_hair"], min=0.03),
    dict(item="Subtle dark patterned Sabha architectural stage frame", src="art style", tags=["stage_frame"], min=0.06),
    dict(item="Pitch-black stage backdrop behind the speaker", src="lighting / palette", tags=["backdrop"], min=0.20),
    dict(item="Locked straight-on slightly low-angle portrait framing", src="camera", cam=dict(lens_min=50, z_min=1.2, z_max=1.8, pitch_min=0)),
    dict(item="High-contrast pure grayscale chiaroscuro carving white hair and skin out of pitch black", src="lighting", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses2(k)

    k.render_setup(samples=20, style="photoreal", exposure=0.05)
    k.world_sky(zenith=(0.006, 0.006, 0.006), horizon=(0.01, 0.01, 0.01), ground=(0.004, 0.004, 0.004), strength=0.3)

    # Pitch-black stage backdrop + subtle dark grey patterned Sabha frame pillars on edges
    blk_bg = k.plane("stage_backdrop", 12.0, 10.0, (0.0, 3.2, 1.8), k.mat("pitch_blk", (0.005, 0.005, 0.005), 0.95, spec=0.02), rot=(90, 0, 0))
    k.tag(blk_bg, "backdrop")
    dark_trim = k.mat_noise("kurta_pattern", (0.04, 0.04, 0.045), (0.10, 0.10, 0.11), scale=12.0, rough=0.85)
    for sx in (-1, 1):
        p = k.pillar((sx * 1.15, 2.2, 0.0), h=3.6, r=0.18, m=dark_trim, name=f"st_pil{sx}")
        k.tag(p, "stage_frame")
    stage_fl = k.plane("stage_floor", 8.0, 8.0, (0.0, 1.0, 0.0), dark_trim)
    k.tag(stage_fl, "stage_frame")

    # Elder speaker (monochrome grey skin & dark patterned kurta)
    elder_m = k.mat_noise("elder_mono", (0.28, 0.28, 0.28), (0.42, 0.42, 0.42), scale=18.0, rough=0.62)
    elder = k.hero("karna", (0.0, 0.0, 0.0), 8, "counsel", tag_name="elder", silhouette=elder_m)
    A.slim(elder, 1)

    # Sculpted crisp white curly elder hair & flowing beard around the head/chin
    hw = A.bone_world(elder, "head")
    hx, hy, hz = hw.x, hw.y, hw.z
    white_hair = k.mat_noise("silver_beard", (0.72, 0.72, 0.74), (0.94, 0.94, 0.96), scale=28.0, rough=0.75, bump=0.45)
    beard_parts = [
        k.sphere("beard_main", 0.11, (hx, hy - 0.10, hz - 0.06), white_hair, seg=14, scale=(0.95, 0.65, 1.45)),
        k.sphere("moustache", 0.045, (hx, hy - 0.13, hz - 0.01), white_hair, seg=10, scale=(1.9, 0.6, 0.6)),
        k.sphere("hair_top", 0.14, (hx, hy + 0.02, hz + 0.10), white_hair, seg=14, scale=(1.05, 1.1, 0.85)),
    ]
    for sx in (-1, 1):
        beard_parts.append(k.sphere(f"hair_side{sx}", 0.08, (hx + sx * 0.11, hy + 0.01, hz + 0.02), white_hair, seg=10, scale=(0.6, 0.9, 1.2)))
    bh = k.join(beard_parts, "elder_beard_hair")
    k.tag(bh, "beard_hair")

    # Strong overhead/front stage key light + crisp white rim
    k.light("AREA", (0.2, -1.6, 3.0), (1.0, 1.0, 1.0), 380, 0.9, target=(hx, hy, hz))
    k.light("AREA", (-1.4, 0.8, 2.5), (0.95, 0.95, 0.98), 220, 0.8, target=(hx, hy, hz))

    k.camera((0.0, -1.85, 1.46), (hx, hy, hz + 0.02), lens=65)
    k.post(contrast=16, saturation=0.0, vignette=0.30)
