"""CON-0293 16mm nocturnal camp / street council two-shot (Ekachakra / Varanavata): intimate over-the-shoulder
two-shot in a cramped nocturnal timber-and-sandstone interior lit by a warm oil lamp with soft halation,
amber-ochre skin tones, earthy khaki textures, deep charcoal shadows, and 16mm film grain."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "16mm Nocturnal Council: Over-the-Shoulder Two-Shot in Oil-Lamp Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna in warm oil-lamp key light facing his companion", src="original_shot_description / lighting_plan", tags=["hero"], min=0.08),
    dict(item="Over-the-shoulder foreground figure framing the left edge", src="original_shot_description", tags=["companion"], min=0.07, where="left"),
    dict(item="Practical glowing oil lamp casting warm halation between them", src="story_purpose / lighting_plan", tags=["lamp"], min=0.004),
    dict(item="Cramped nocturnal sandstone and timber camp/street walls", src="original_shot_description / lighting_plan", tags=["alley"], min=0.25),
    dict(item="Intimate medium-close documentary framing", src="camera_plan", cam=dict(lens_min=38)),
    dict(item="16mm analog film texture with warm amber-ochre lamp falloff, soft halation, earthy khaki, and velvety charcoal shadows", src="lighting_plan", visual=True),
]
VISUAL = {5: "partial: warm amber lamp falloff with soft halation on Krishna, khaki walls and deep charcoal shadows read; grain is light and the OTS companion is a soft pale primitive (sage) with its head cut by the top edge"}
# a3 fix (13 Dec): lamp moved from behind the companion to screen right of Krishna; warm back-wall practical.


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.01, 0.012, 0.02), horizon=(0.03, 0.025, 0.03), ground=(0.01, 0.01, 0.01), strength=0.6)
    # cramped nocturnal street/camp walls in earthy sandstone-khaki & dark timber
    wall_m = k.mat_noise("khaki_plaster", (0.14, 0.11, 0.08), (0.28, 0.22, 0.16), scale=2.2, rough=0.88, bump=0.5)
    wood_m = k.mat_noise("dark_timber", (0.04, 0.025, 0.015), (0.09, 0.055, 0.03), scale=3.0, rough=0.75, bump=0.4)
    alley = [
        k.plane("camp_floor", 12, 16, (0, 2, 0), wall_m),
        k.box("wall_left", (0.4, 12.0, 4.0), (-1.9, 2.0, 2.0), wall_m),
        k.box("wall_right", (0.4, 12.0, 4.0), (1.9, 2.0, 2.0), wall_m),
        k.box("wall_back", (4.5, 0.4, 4.0), (0.0, 6.2, 2.0), wood_m),
        k.pillar((-1.55, 2.4, 0), h=3.8, r=0.16, m=wood_m, bands=2, name="post_l"),
        k.pillar((1.55, 2.4, 0), h=3.8, r=0.16, m=wood_m, bands=2, name="post_r"),
        k.box("lintel", (4.2, 0.5, 0.35), (0, 2.4, 3.3), wood_m),
    ]
    for o in alley:
        k.tag(o, "alley")
    # over-the-shoulder foreground companion on the left (facing +Y toward Krishna)
    comp_cloth = k.mat("khaki_shawl", (0.24, 0.2, 0.14), rough=0.85)
    comp = a4.sage(k, (-0.58, -0.35, 0.0), face=155, seated=False, cloth=comp_cloth, beard=True, look_up=0, palms=False, scale=1.02, name="ots_companion")
    k.tag(comp, "companion")
    # Krishna facing the companion in warm oil-lamp key
    k.hero("krishna", (0.28, 1.05, 0.0), -25, "stand", scale=1.0, tag_name="hero")
    # practical glowing brass oil lamp suspended/set between them
    brass_m = k.mat("oil_brass", (0.72, 0.5, 0.18), rough=0.3, metal=0.9)
    flame_m = k.emission("oil_flame", (1.0, 0.58, 0.16), 16.0)
    lamp = [
        k.cyl("lamp_stand", 0.04, 1.15, (0.75, 0.9, 0.0), brass_m, seg=10),
        k.cyl("lamp_bowl", 0.12, 0.08, (0.75, 0.9, 1.15), brass_m, seg=14, r2=0.16),
        k.sphere("lamp_flame", 0.055, (0.75, 0.9, 1.28), flame_m, seg=10, scale=(0.7, 0.7, 1.5)),
    ]
    for o in lamp:
        k.tag(o, "lamp")
    k.light("POINT", (0.7, 0.85, 1.36), color=(1.0, 0.6, 0.2), energy=140, size=0.22)
    k.light("POINT", (1.3, 4.6, 2.3), color=(1.0, 0.55, 0.2), energy=45, size=0.3)  # a3: shopfront glow on the back walls
    k.light("AREA", (1.2, -0.8, 2.0), color=(0.25, 0.35, 0.55), energy=28, size=2.0, target=(0.28, 1.05, 1.4))
    k.camera((-0.82, -1.65, 1.52), (0.12, 1.05, 1.48), lens=45, dof_target=(0.28, 1.05, 1.5), fstop=2.8)
    k.post(mist=(4, 18, (0.04, 0.03, 0.03), 0.35), bloom=0.65, bloom_threshold=1.0, vignette=0.4,
           contrast=6, saturation=0.95, grain=0.05)
