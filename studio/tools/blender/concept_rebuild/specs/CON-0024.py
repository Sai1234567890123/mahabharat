"""CON-0024 Circular Astra-Channeling Stance: low 50 mm heroic close-up of Karna's hands weaving a circular mudra,
concentric amber-gold astra rings and glowing particles forming between the palms in cold slate dust mist just before
release. Moody storm backlight + warm glowing palm rim. Photoreal epic cinema."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Circular Astra-Channeling Stance"
CHECKLIST = [
    dict(item="Warrior (hands/forearms) weaving a mudra in close-up", src="description / assets", tags=["hero"], min=0.12),
    dict(item="Concentric glowing gold rings around the hands", src="description / style vfx", tags=["rings"], min=0.02),
    dict(item="Glowing mudra particles", src="assets", tags=["particles"], min=0.0005),
    dict(item="Cold dust mist / storm sky behind", src="description / vfx", tags=["mist"], min=0.15),
    dict(item="Low 50 mm hero close-up", src="camera", cam=dict(lens_min=45, lens_max=55, z_max=1.3, pitch_min=0)),
    dict(item="Moody storm backlight + warm glowing palm rim", src="lighting", visual=True),
    dict(item="Apocalyptic, misty, mythic climax tension before release", src="vfx / story", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "pass: dark slate storm behind, cool rim on helmet and shoulder, warm gold glow from the palms lights the chest", 6: "partial: tense dark mood with gold motes reads, but the bloomed rings hide the hands themselves, so the mudra shape is not legible; no visible dust mist layer"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.04, 0.05), horizon=(0.12, 0.14, 0.16), ground=(0.06, 0.06, 0.06), strength=1.0)
    k.sun(azimuth=170, elevation=20, color=(0.6, 0.7, 0.85), strength=2.5)        # cold storm backlight
    k.ground(c1=(0.12, 0.12, 0.12), c2=(0.22, 0.21, 0.2), scale=0.5, bump=0.4)
    h = k.hero("karna", (0, 0, 0), face=-10, pose_name="mudra", tag_name="hero")
    bpy.context.view_layer.update()
    hl = A.bone_pt(h, ["hand_fk.L"], "tail") or Vector((0.2, -0.3, 1.2))
    hr = A.bone_pt(h, ["hand_fk.R"], "tail") or Vector((-0.2, -0.3, 1.2))
    c = (hl + hr) / 2 + Vector((0, -0.12, 0))
    cam = Vector((0.35, -2.0, 0.95))
    # concentric amber-gold rings between and around the palms
    gold = k.emission("ring_gold", (1.0, 0.62, 0.18), 12)

    R = []
    for i, r in enumerate((0.08, 0.13, 0.19)):
        t = k.torus(f"ring{i}", r, 0.006 + 0.003 * i, tuple(c), gold, seg=96, minor=6)
        t.rotation_euler = (cam - c).to_track_quat("Z", "Y").to_euler()
        t.rotation_euler.x += math.radians(15 * i - 10)
        t.visible_shadow = False
        R.append(t)
    for o in R:
        k.tag(o, "rings")
    k.tag(k.motes(tuple(c), (0.6, 0.4, 0.5), n=70, r=(0.003, 0.007), color=(1.0, 0.7, 0.3), strength=8, seed=2,
                  name="mudra_motes"), "particles")
    k.light("POINT", tuple(c), color=(1.0, 0.6, 0.2), energy=15, size=0.1)          # warm palm glow / rim
    k.light("AREA", (-1.5, 2.0, 2.0), color=(0.65, 0.75, 0.9), energy=500, size=2, target=(0, 0, 1.4))
    # cold dust mist + storm clouds behind
    M = A.cloud_cards(k, (0, 25, 6), (25, 8, 8), 14, r=(5, 10), c1=(0.06, 0.075, 0.09), c2=(0.18, 0.21, 0.24),
                      strength=0.6, seed=4, name="mist")
    M += A.cloud_cards(k, (0, 6, 1.0), (6, 2, 0.6), 8, r=(1.5, 3), c1=(0.14, 0.15, 0.16), c2=(0.22, 0.23, 0.24),
                       strength=0.25, seed=9, name="dust", squash=0.4)
    for o in M:
        k.tag(o, "mist")
    k.camera(tuple(cam), tuple(c + Vector((0, 0, 0.12))), lens=50, dof_target=tuple(c), fstop=2.8)
    k.post(mist=(6, 40, (0.16, 0.18, 0.2), 0.3), bloom=0.9, bloom_threshold=0.9, vignette=0.35, saturation=0.9,
           contrast=10)
