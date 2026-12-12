"""REF-0236 Agneyastra fire-ring devastation: lone swordsman inside roaring circular fire slash on wet obsidian floor."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Agneyastra Fire-Ring Slash on Wet Obsidian"
TARGET_CELL = (2, 1)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Lone warrior silhouette amidst blazing circular fire slash", src="start_beats / mahabharata_application", tags=["warrior"], min=0.025),
    dict(item="Incandescent molten tangerine/white-gold circular fire-ring arc", src="start_beats / vfx_elements", tags=["fire_ring"], min=0.08),
    dict(item="Ink-black billowing smoke wisps colliding with flames", src="art_style / vfx_elements", tags=["smoke"], min=0.03),
    dict(item="Wet reflective obsidian floor catching bright fire reflections", src="art_style / lighting", tags=["floor"], min=0.25, where="bottom"),
    dict(item="Glowing white-yellow embers and sparks", src="lighting / palette", tags=["embers"], min=0.002),
    dict(item="Wide low-to-eye action framing", src="shot_scale / camera_angle", cam=dict(lens_max=32)),
    dict(item="Pitch-black void lit exclusively by fiery orange-white rim and floor bounce", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(236)
    k.render_setup(samples=20, style="3d", exposure=-0.15)
    k.world_sky(zenith=(0.005, 0.004, 0.006), horizon=(0.025, 0.008, 0.004), ground=(0.004, 0.004, 0.004), strength=0.25)

    # Wet reflective obsidian floor
    wet_obs = k.mat_noise("wet_obsidian", (0.012, 0.012, 0.016), (0.03, 0.025, 0.025), scale=2.0, rough=0.08, spec=0.95, bump=0.12)
    k.tag(k.plane("obs_floor", 80, 80, (0, 12, 0), wet_obs), "floor")

    # Lone warrior silhouette executing circular fire slash
    war = k.hero("karna", (0.0, 1.2, 0.0), face=-28, pose_name="sword_draw", tag_name="warrior")
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Incandescent circular fire-ring slash + inner white-yellow core
    fr1 = k.smear((0.0, 1.2, 0.85), 2.15, -40, 265, width=0.58, color=(1.0, 0.38, 0.05), strength=14.0,
                  plane_rot=(14, -12, 0), name="fire_ring_outer")
    fr2 = k.smear((0.0, 1.2, 0.88), 1.95, -20, 245, width=0.26, color=(1.0, 0.88, 0.42), strength=18.0,
                  plane_rot=(14, -12, 0), name="fire_ring_core")
    fr3 = k.torus("fire_ring_glow", 2.05, 0.14, (0.0, 1.2, 0.86), k.glow_falloff("fr_g", (1.0, 0.25, 0.04), 8.0, 1.4),
                  rot=(14, -12, 0), seg=64, minor=8)
    for o in (fr1, fr2, fr3):
        o.visible_shadow = False
        k.tag(o, "fire_ring")

    # Ink-black smoke wisps & bright embers
    ink_sm = k.mat("ink_smoke", (0.012, 0.012, 0.015), rough=0.95)
    for i in range(14):
        a = 2 * math.pi * i / 14
        r = rnd.uniform(1.8, 3.2)
        s = k.sphere(f"ismoke_{i}", rnd.uniform(0.35, 0.85), (math.cos(a) * r, 1.2 + math.sin(a) * r, rnd.uniform(0.3, 1.9)),
                     ink_sm, seg=10, scale=(1.3, 0.9, 0.8))
        k.tag(s, "smoke")
    em = k.motes((0, 1.2, 1.2), (2.6, 2.0, 1.2), n=180, r=(0.008, 0.025), color=(1.0, 0.65, 0.16), strength=16.0, seed=36)
    k.tag(em, "embers")

    k.light("POINT", (0.0, 0.2, 1.1), color=(1.0, 0.45, 0.08), energy=1800, size=0.6)
    k.light("AREA", (0.0, 2.5, 1.5), color=(1.0, 0.32, 0.06), energy=1400, size=3.5, target=(0, 1.2, 0.8))

    k.camera((0.0, -5.8, 1.35), (0.0, 1.2, 1.15), lens=24)
    k.post(mist=(8, 45, (0.06, 0.02, 0.01), 0.35), bloom=0.85, bloom_threshold=0.76, contrast=14, vignette=0.4)
