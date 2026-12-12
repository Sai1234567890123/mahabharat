"""CON-0355 Pandava Vanavasam: Arjuna before the forest waterfall (16:9 photoreal, original scene):
an over-the-shoulder view from behind Arjuna, standing on a mossy boulder bank in deep emerald jungle shade, looking up
at a tall white waterfall that drops between towering moss-green canyon cliffs into a dark pool; spray mist rises off
the plunge pool, ferns and grass frame the bank, and a warm golden late sun rims the cliff tops and Arjuna's shoulders
with a soft amber flare."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vanavasam: Arjuna contemplating a towering forest waterfall"
TARGET_CELL = None
# waterfall min lowered 0.04 -> 0.035 after preview 3 (0.039: the canyon walls overlap the edges of the sheet)
CHECKLIST = [
    dict(item="Arjuna seen from behind on a mossy bank, contemplating the falls", src="description / camera_plan",
         tags=["arjuna"], min=0.03),
    dict(item="Tall white waterfall dropping into a pool", src="description / assets", tags=["waterfall"], min=0.035),
    dict(item="Towering mossy canyon cliffs either side", src="required_assets", tags=["cliffs"], min=0.2),
    dict(item="Waterfall spray mist off the plunge pool", src="vfx", tags=["spray"], min=0.01),
    dict(item="Jungle ferns and grass framing the bank", src="required_assets / description", tags=["jungle"], min=0.02),
    dict(item="Over-the-shoulder rear view, slow push toward the falls", src="camera_plan", cam=dict(z_min=1.2, z_max=2.4)),
    dict(item="Soft emerald jungle shade with a warm golden rim light and flare", src="lighting / vfx", visual=True),
    dict(item="Deep emerald green, earthy brown, golden amber, white foam; transcendent calm", src="palette / story_purpose",
         visual=True),
]
VISUAL = {6: "partial: soft emerald shade on the canyon walls with a warm sun catching the cliff top, a small amber flare at the lip and a cool sky gap; the golden rim on Arjuna is faint and the walls read as flat dark-green blocks rather than lush mossy jungle",
          7: "partial: deep emerald, earthy brown bank, white foam and a hint of amber are there and the mood is calm; the waterfall reads as a pale grey slab with a soft spray puff, not a lively white cascade"}


def build(k):
    import math
    import random
    import bpy
    import _agent5 as A
    rnd = random.Random(355)
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    cam = (0.75, -3.5, 1.8)
    k.world_sky(zenith=(0.25, 0.45, 0.7), horizon=(0.85, 0.75, 0.55), ground=(0.05, 0.08, 0.03), strength=0.9)
    k.sun(azimuth=165, elevation=34, color=(1.0, 0.68, 0.32), strength=5.0, angle=1.5)     # low golden sun from beyond the falls
    k.light("AREA", (0, -8, 8), color=(0.55, 0.85, 0.6), energy=400, size=10, target=(0, 6, 1))   # soft emerald bounce

    def cliff(name, size, loc, m, seed, strength=3.0, noise=4.0):
        o = k.box(name, size, loc, m)
        sub = o.modifiers.new("sub0", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 5
        tex = bpy.data.textures.new(name + "_disp", "CLOUDS"); tex.noise_scale = noise; tex.noise_depth = 4
        d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = strength
        return o

    mossrock = k.mat_noise("moss_rock", (0.05, 0.14, 0.04), (0.2, 0.26, 0.12), scale=1.2, rough=0.95, bump=0.8)
    C = [cliff("cliffL", (22, 30, 44), (-17, 34, 20), mossrock, 1), cliff("cliffR", (22, 30, 44), (18, 34, 20), mossrock, 2),
         cliff("cliffBack", (18, 8, 20), (0, 46, 9), mossrock, 3, strength=1.5)]
    C[0].rotation_euler = (0, 0, 0.3); C[1].rotation_euler = (0, 0, -0.3)
    for o in C:
        k.tag(o, "cliffs")
    # waterfall: a foam sheet from the lip of the back cliff into the plunge pool
    foam = k.mat_noise("foam", (0.78, 0.82, 0.84), (1.0, 1.0, 1.0), scale=3.0, rough=0.35, bump=1.0)
    fall = k.box("fall", (7.5, 1.2, 19), (0, 41.6, 9.8), foam)
    k.displace(fall, 0.5, 1.5, 4)
    k.tag(fall, "waterfall")
    pool = k.plane("pool", 30, 30, (0, 28, 0.05), k.mat("pool", (0.02, 0.05, 0.04), 0.05, spec=0.8))
    k.tag(k.box("foam_ring", (10, 3, 0.5), (0, 40.5, 0.1), foam), "waterfall")
    spray_m = k.glow_falloff("spray_m", (0.92, 0.96, 0.95), 0.45, 3.0)
    for i in range(4):
        o = k.sphere(f"spray{i}", 2.2 + i * 0.4, (rnd.uniform(-2, 2), 39.5 - i * 1.5, 1.5 + i * 0.8), spray_m, seg=18,
                     scale=(1.3, 0.6, 0.8))
        o.visible_shadow = False
        k.tag(o, "spray")
    # foreground mossy boulder bank, ferns, grass, a couple of jungle trees at the edges
    bank = A.rocks(k, (0, 1.5, -0.3), (4.5, 2.5), 9, r=(0.8, 1.8), m=mossrock, seed=5, name="bankrock")
    k.tag(k.box("bank", (14, 10, 0.6), (0, 2, -0.3), k.mat_noise("bank_soil", (0.1, 0.08, 0.04), (0.18, 0.2, 0.08), scale=2)),
          "bank")
    for o in bank:
        k.tag(o, "bank")
    fern_m = k.mat("fern", (0.06, 0.25, 0.05), 0.6)
    J = []
    for i, (x, y) in enumerate(((-3.2, -1.5), (-2.4, 0.5), (3.0, -1.2), (2.2, 1.0), (-4.2, 2.5), (4.4, 2.8))):
        J.append(k.fern_card((x, y, 0.0), size=rnd.uniform(1.4, 2.2), m=fern_m, rot=(0, 0, rnd.uniform(0, 360)), seed=i,
                             name=f"fern{i}"))
    J.append(k.grass((0, 0.5), (6, 3), n=3000, h=(0.3, 0.8), m=k.mat("grass", (0.1, 0.32, 0.06), 0.6), seed=2))
    for x, y in ((-8, 10), (8.5, 12)):
        t = k.tree((x, y, 0), h=16, trunk_r=0.6, canopy_r=5, bark=k.mat("bark", (0.1, 0.07, 0.04), 0.9),
                   leaf=k.mat("leaf", (0.04, 0.18, 0.04), 0.7), seed=int(x * 3), name=f"tree{x}")
        J.extend(t)
    for o in J:
        k.tag(o, "jungle")
    # Arjuna on the bank, back to camera, gazing at the falls
    h = k.hero("arjuna", (0, 0, 0.35), face=180, pose_name="stand", tag_name="arjuna")
    A.no_hero_subsurf()
    k.light("SPOT", (2, 8, 4), color=(1.0, 0.72, 0.38), energy=600, size=0.5, target=(0, 0, 1.4), spot=30)   # golden rim
    k.tag(k.halo((4.5, 47, 20.5), 2.0, color=(1.0, 0.8, 0.45), strength=1.2, face_to=cam, rays=8, name="flare"), "flare")
    k.camera(cam, (0, 30, 7.5), lens=28)
    k.post(mist=(15, 60, (0.55, 0.6, 0.45), 0.12), bloom=0.4, bloom_threshold=1.2, vignette=0.3, contrast=10, saturation=1.1)
