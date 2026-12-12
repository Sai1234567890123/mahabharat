"""REF-0059 Amrita ritual in the forest: a sunken circular mandala basin brims with luminous golden elixir in a dark
mossy grove; Krishna stands at the rim as a vertical gold beam rises (middle/end beats).
The reel is landscape; TARGET_CELL (2, 8) is a 9:16 strip of stacked gold-pool/mandala frames, so its score is rough."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Golden Amrita Mandala Basin in the Night Grove"
TARGET_CELL = (2, 8)
CHECKLIST = [
    dict(item="Sunken circular mandala basin of golden liquid", src="middle_beats / end_beats", tags=["basin"], min=0.15),
    dict(item="Figure at the rim tending the elixir", src="middle_beats", tags=["krishna"], min=0.008),
    dict(item="Colossal vertical gold beam", src="end_beats / vfx", tags=["beam"], min=0.02),
    dict(item="Mossy dark forest ring around the basin", src="palette / start_beats", tags=["forest"], min=0.08),
    dict(item="Floating fireflies / spirit motes", src="vfx_elements", tags=["motes"], min=0.001),
    dict(item="High over-the-shoulder wide view of the circular arena", src="camera_angle", cam=dict(pitch_max=-20)),
    dict(item="Midnight blue shadows vs luminous celestial gold bounce", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: luminous gold mandala pool and beam vs midnight-blue grove edges; Krishna reads only as a dark rim silhouette. Cell score rough (landscape reel)"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = Vector((1.6, -11.0, 7.5))
    k.world_sky(zenith=(0.01, 0.02, 0.06), horizon=(0.05, 0.08, 0.15), ground=(0.02, 0.03, 0.02), strength=0.6)
    k.ground(c1=(0.04, 0.07, 0.03), c2=(0.08, 0.12, 0.05), scale=0.5)
    stone = k.mat_noise("rim_stone", (0.25, 0.18, 0.08), (0.45, 0.33, 0.15), scale=5, rough=0.6)
    gold = k.mat("elixir", (1.0, 0.7, 0.2), 0.15, metal=0.3, emit=(1.0, 0.62, 0.15), emit_strength=1.0)
    lines = k.emission("mandala_lines", (1.0, 0.85, 0.5), 3.5)
    B = [k.torus("rim", 6.2, 0.6, (0, 0, 0.1), stone, seg=96, minor=12, scale=(1, 1, 0.5)),
         k.cyl("pool", 6.0, 0.05, (0, 0, 0.0), gold, seg=96)]
    for i, R in enumerate((1.2, 2.4, 3.6, 4.8)):
        B.append(k.torus(f"ring{i}", R, 0.04, (0, 0, 0.07), lines, seg=96, minor=6, scale=(1, 1, 0.3)))
    for i in range(16):
        a = 2 * math.pi * i / 16
        B.append(k.ribbon(f"spoke{i}", [(math.cos(a) * 1.2, math.sin(a) * 1.2, 0.07), (math.cos(a) * 4.8, math.sin(a) * 4.8, 0.07)],
                          [0.06, 0.06], lines))
        B.append(k.sphere(f"petal{i}", 0.5, (math.cos(a) * 3.0, math.sin(a) * 3.0, 0.06), lines, seg=12, scale=(1.0, 0.4, 0.05)))
    _s5.tag_all(k, B, "basin")
    h = k.hero("krishna", (0.6, -6.9, 0.0), face=180, pose_name="mudra")
    k.tag(h.rig, "krishna")
    beam = k.cyl("beam", 0.6, 40, (0, 0, 0), k.glow_falloff("beam_m", (1.0, 0.78, 0.35), 3.0, 1.5), seg=32, r2=0.9)
    beam.visible_shadow = False
    k.tag(beam, "beam")
    bark = k.mat("bark", (0.06, 0.05, 0.03), 0.9)
    moss = k.mat_noise("moss", (0.03, 0.08, 0.03), (0.08, 0.16, 0.05), scale=4)
    rnd = random.Random(2)
    F = []
    for i in range(22):
        a = 2 * math.pi * i / 22 + rnd.uniform(-0.1, 0.1)
        R = rnd.uniform(11.5, 16)
        F.append(k.tree((math.cos(a) * R, math.sin(a) * R, 0), h=rnd.uniform(10, 15), trunk_r=0.6, canopy_r=4, bark=bark, leaf=moss,
                        seed=i, name=f"tree{i}", canopy_blobs=6))
    F += [k.sphere(f"mrock{i}", rnd.uniform(0.5, 1.2), (math.cos(i * 0.7) * rnd.uniform(7.2, 9.5), math.sin(i * 0.7) * rnd.uniform(7.2, 9.5), 0), moss, seg=8, scale=(1, 1, 0.6), smooth=False) for i in range(9)]
    _s5.tag_all(k, F, "forest")
    k.tag(k.motes((0, 0, 3), (9, 9, 4), n=200, r=(0.03, 0.06), color=(1.0, 0.8, 0.4), strength=15, seed=1, name="motes"), "motes")
    k.light("POINT", (0, 0, 2), color=(1.0, 0.7, 0.3), energy=700, size=2)
    k.light("AREA", (0, 0, 30), color=(0.3, 0.45, 1.0), energy=3000, size=30, target=(0, 0, 0))
    k.camera(tuple(cam), (0, 0.5, 0.5), lens=26)
    k.post(bloom=0.8, bloom_threshold=0.9, kuwahara=5, vignette=0.4, saturation=1.1, contrast=8)
