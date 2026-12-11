"""CON-0319 Council-chamber costume/set cue: Karna seated on crimson cushions in a Dwaraka/Hastinapura royal chamber,
hunched forward with a fierce upward glance, a perforated sandstone jali screen glowing behind him (bright warm studio key)."""
import math
TITLE = "Karna coiled forward on crimson cushions before a sandstone jali"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Medium close-up of Karna seated, leaning forward intensely", src="description", tags=["karna"], min=0.10, where="center"),
    dict(item="Perforated sandstone jali screen behind him", src="lighting / story", tags=["jali"], min=0.15),
    dict(item="Royal crimson bolster and cushions framing the seat", src="palette / story", tags=["cushion"], min=0.02),
    dict(item="Royal chamber set: carved sandstone pillars", src="description", tags=["chamber"], min=0.02),
    dict(item="Slight high-angle three-quarter camera looking down at him", src="camera", cam=dict(lens_min=40, pitch_min=-25, pitch_max=-3)),
    dict(item="Bright warm studio interior light, crisp highlights on hair, bangles and the jali", src="lighting", visual=True),
    dict(item="Palette: royal crimson, warm sandstone yellow, silver trim, charcoal hair", src="palette", visual=True),
    dict(item="Coiled intensity, defiant resolve (2D anime cel look)", src="vfx / art style", visual=True),
]
VISUAL = {5: "pass: bright warm interior key, crisp highlights on crown, armour, armlets and the lit jali stone",
          6: "partial: royal crimson bolster/cushions, sandstone-yellow jali, charcoal hair read; his trim is gold from the kit costume, not silver",
          7: "partial: frontal seated MCU with a hard stare reads as resolve, but the forward hunch and upward glance are subtle; jali holes read a bit like polka dots"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="anime", exposure=-0.4)
    k.world_sky(zenith=(0.5, 0.38, 0.22), horizon=(0.8, 0.6, 0.35), strength=0.5)
    sand = k.mat_noise("sandstone", (0.62, 0.42, 0.2), (0.8, 0.6, 0.32), scale=5, rough=0.8, bump=0.2)
    floor = k.plane("floor", 14, 14, (0, 1, 0), k.mat_noise("floor_m", (0.5, 0.3, 0.14), (0.66, 0.44, 0.22), scale=2, rough=0.5))
    k.tag(floor, "chamber")
    # jali screen across the back, bright sunlit garden glow showing through the holes
    jali = k.plane("jali", 7.0, 3.6, (0, 1.4, 1.8), A.jali_mat("jali_m", (0.78, 0.55, 0.28), scale=5.5, hole=0.3), rot=(90, 0, 0))
    k.tag(jali, "jali")
    k.plane("garden_glow", 12, 6, (0, 2.6, 2.0), A.gradient_emit("glow_m", (1.0, 0.78, 0.45), (1.0, 0.9, 0.65), 1.6, axis="Y", lo=-3, hi=3), rot=(90, 0, 0))
    # jali frame + side pillars
    for x in (-3.6, 3.6):
        k.tag(k.pillar((x, 1.3, 0), h=3.4, r=0.28, m=sand, name=f"pil{x}"), "chamber")
    k.tag(k.box("lintel", (7.6, 0.4, 0.35), (0, 1.35, 3.75), sand), "chamber")
    k.tag(k.box("sill", (7.6, 0.4, 0.3), (0, 1.35, 0.15), sand), "chamber")
    # crimson seat: low platform, cushion, long bolster behind his hip
    crim = k.mat("crimson", (0.32, 0.005, 0.012), 0.5, spec=0.5)
    gold = k.mat("trim_gold", (0.85, 0.6, 0.2), 0.3, metal=0.9)
    k.tag(k.box("seat", (2.4, 1.4, 0.35), (0, 0.25, 0.18), crim), "cushion")
    bol = k.cyl("bolster", 0.2, 2.2, (-1.1, 0.75, 0.55), crim, rot=(0, 90, 0))
    k.tag(bol, "cushion")
    k.tag(k.cyl("bolster2", 0.18, 0.9, (-1.15, -0.05, 0.53), crim, rot=(90, 0, 0)), "cushion")
    for x in (-1.1, 1.1):
        k.torus(f"bol_band{x}", 0.2, 0.025, (x, 0.75, 0.55), gold, rot=(0, 90, 0))
    k.tag(k.box("pillow", (0.7, 0.35, 0.5), (0.9, 0.8, 0.6), crim, rot=(0, 0, -10)), "cushion")
    ka = k.hero("karna", (0, 0.2, 0.1), 28, "seated_lean")
    A.slim(ka, 1)
    # bright warm studio key (high front-left), fill, warm back rim through the jali
    k.light("AREA", (-2.2, -2.6, 3.4), (1.0, 0.86, 0.66), 480, 2.0, target=(0, 0.1, 1.1))
    k.light("AREA", (2.4, -2.0, 1.8), (1.0, 0.8, 0.6), 90, 3.0, target=(0, 0.1, 1.0))
    k.light("AREA", (0.6, 1.1, 2.6), (1.0, 0.75, 0.45), 260, 1.0, target=(0, 0.2, 1.3))
    k.motes((0, 1.0, 2.0), (3, 0.3, 1.5), 40, (0.006, 0.014), (1.0, 0.85, 0.6), 4.0, seed=3)
    cam = (1.0, -2.0, 2.0)
    k.camera(cam, (0.05, 0.15, 1.15), lens=58)
    k.post(bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.85, contrast=10, saturation=1.15, vignette=0.2)
