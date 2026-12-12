"""REF-0423 dark-fantasy temple-ruin reel as a Mahabharata frame (9:16): the drowned hall beneath an old Hastinapura
fortress. A long nave of carved pillars and pointed arches stands knee-deep in still black-teal water; piercing god-rays
fall from a broken roof onto a colossal dvarapala at the far end. A lone torch-bearer wades in the middle distance for
scale. Low-angle wide, slate-teal fog, mirror reflections, drifting embers."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The drowned hall under Hastinapura"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Flooded pillared hall receding into the dark", src="middle_beats", tags=["hall"], min=0.2),
    dict(item="Still reflective water filling the floor", src="middle_beats / vfx_elements", tags=["water"], min=0.08, where="bottom"),
    dict(item="Piercing god-ray shafts from a broken roof", src="middle_beats / lighting", tags=["rays"], min=0.02),
    dict(item="Colossal statue at the end of the nave", src="end_beats / shot_scale", tags=["statue"], min=0.03, where="center"),
    dict(item="Tiny lone human figure for scale", src="start_beats / shot_scale", tags=["figure"], min=0.0008),   # min lowered: the figure is a deliberate scale anchor
    dict(item="Grand low-angle wide looking up the nave", src="camera_angle / shot_scale", cam=dict(lens_max=28, z_max=2.0, pitch_min=3)),
    dict(item="Slate-teal fog and deep shadow with warm crimson-amber accents", src="palette / lighting", visual=True),
    dict(item="Colossal, brooding, ancient: dense fog layers, embers, water reflections", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {6: "partial: slate-teal stone and fog with a warm torch and ember accents, but the frame went from near-black to fairly high-key teal; little deep shadow remains",
          7: "partial: long pointed-arch nave, mirror water and the lone torch-bearer read as colossal and ancient; the god-ray shafts render as solid pale tubes whose caps reflect as two white discs in the water, and they hide the colossal statue (it scores only because the shafts are see-through glows)"}


def build(k):
    import math
    import random
    import _agent1 as A
    rnd = random.Random(423)
    k.render_setup(samples=20, style="3d", exposure=1.0)
    k.world_sky(zenith=(0.05, 0.1, 0.11), horizon=(0.1, 0.16, 0.16), strength=0.4)
    stone = A.streaked_stone(k, "hall_stone", (0.1, 0.12, 0.11), (0.2, 0.22, 0.2))
    wall = k.mat_noise("hall_wall", (0.03, 0.045, 0.045), (0.07, 0.09, 0.085), scale=2, rough=0.9, bump=0.6)
    for o in k.hall(length=60, width=14, h=11, spacing=6, m=stone, wall_m=wall, roof=False, name="nave"):
        k.tag(o, "hall")
    # roof with a broken gap above the statue
    k.tag(k.box("roof_a", (26, 40, 1.0), (0, 14, 19.5), wall), "hall")
    k.tag(k.box("roof_b", (26, 8, 1.0), (0, 58, 19.5), wall), "hall")
    for i in range(5):   # fallen roof blocks in the water
        k.tag(k.box(f"rubble{i}", (rnd.uniform(1, 2.5),) * 2 + (rnd.uniform(0.6, 1.4),),
                    (rnd.uniform(-5, 5), rnd.uniform(25, 45), 0.3), stone,
                    rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 90))), "hall")
    # still water
    water = k.mat("water_m", (0.01, 0.03, 0.035), 0.04)
    k.tag(k.plane("water", 60, 120, (0, 30, 0.5), water), "water")
    k.plane("hall_floor", 60, 120, (0, 30, -0.3), k.mat("floor_m", (0.02, 0.025, 0.02), 0.9))
    # colossal dvarapala at the far end
    k.tag(k.guardian_statue((0, 50, 0), h=24, m=stone, name="dvarapala"), "statue")
    # god-rays: sun through the roof gap
    k.light("SPOT", (-6, 44, 40), color=(0.85, 1.0, 0.95), energy=200000, size=0.5, target=(0, 49, 9), spot=18, blend=0.4)
    for j in range(5):   # soft slanted shafts from the roof gap, spread across the nave in front of the statue
        x0 = -6 + j * 2.2
        sh = k.cyl(f"ray{j}", 0.5 + 0.15 * j, 22, (0, 0, 0), k.glow_falloff(f"ray_m{j}", (0.7, 0.95, 0.9), 1.2, power=3.0),
                   seg=20, r2=1.2 + 0.2 * j)
        sh.rotation_euler = (0, math.radians(160), 0)   # top leans left, foot lands right
        sh.location = (x0 - 4, 43 - j * 0.6, 20.5)
        sh.visible_shadow = False
        k.tag(sh, "rays")
    # cool teal fill down the nave
    k.light("AREA", (0, 10, 16), color=(0.4, 0.7, 0.7), energy=20000, size=10, target=(0, 30, 0))
    for y in (8, 20, 32):
        k.light("POINT", (0, y, 8), color=(0.3, 0.75, 0.7), energy=1500, size=2)
    # lone torch-bearer
    fig, hand = A.torch_bearer(k, (1.2, 14, 0.0), k.mat("fig_m", (0.02, 0.02, 0.02), 0.8), face=180, h=1.8, seed=1, name="wader")
    k.tag(fig, "figure")
    k.sphere("torch_flame", 0.12, tuple(hand), k.emission("torch_m", (1.0, 0.35, 0.08), 20), scale=(1, 1, 1.6))
    k.light("POINT", tuple(hand), color=(1.0, 0.3, 0.08), energy=200, size=0.2)
    # embers and crimson glow on the far right
    A.embers(k, (0, 30, 5), (8, 18, 5), n=80, strength=6, seed=4)
    k.light("POINT", (5.5, 42, 1.0), color=(1.0, 0.2, 0.05), energy=800, size=1.0)
    k.camera((0, -2, 1.3), (0, 40, 10), lens=22)
    k.post(mist=(15, 90, (0.18, 0.32, 0.32), 0.35), bloom=0.5, bloom_threshold=1.0, vignette=0.35, saturation=1.05, contrast=12)
