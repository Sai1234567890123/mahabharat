"""REF-0388 Darshan in the Hastinapura Vishnu sanctum, through the iris portal (reel rebuild, original scene, 9:16):
a dead-centre, symmetrical, locked-off view through a circular granite doorway (the iris portal of the reel's
transition) into a pitch-black garbhagriha: a tall dark-stone four-armed Vishnu idol with a gold crown, gold conch and
discus, a white namam mark and flower garlands stands on a pedestal under a gold relief torana arch, lit only by the
flickering orange flames of two brass oil-lamp stands and a row of small floor lamps. Low-key chiaroscuro, photoreal.
The idol is a generic Vishnu form built from primitives (not a copy of any temple's murti)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Darshan: lamp-lit Vishnu sanctum through the circular iris portal"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Centred dark-stone Vishnu idol with gold crown in the sanctum", src="middle_beats / end_beats", tags=["idol"],
         min=0.03, where="center"),
    dict(item="Flickering orange oil-lamp flames either side", src="middle_beats / vfx_elements", tags=["flames"], min=0.003),
    dict(item="Gold reliefs catching the flame glow", src="vfx_elements / blender_tasks", tags=["reliefs"], min=0.01),
    dict(item="Circular doorway iris-portal framing the shot", src="vfx_elements", tags=["portal"], min=0.15),
    dict(item="Dead-centre symmetrical locked-off framing", src="camera_angle / camera_movement",
         cam=dict(pitch_min=-6, pitch_max=6, lens_min=40)),
    dict(item="Low-key orange oil-lamp chiaroscuro inside pitch darkness", src="lighting", visual=True),
    dict(item="Weathered granite grey, pitch-black void, blazing saffron-orange lamp gold; awe of darshan", src="palette / atmosphere",
         visual=True),
]
VISUAL = {5: "partial: low-key lamp-lit sanctum inside a dark granite iris with two brass lamp stands and floor lamps blazing; the lamp light washes the idol and walls bronze-orange instead of leaving a pitch-black void with a dark stone murti picked out by flame highlights",
          6: "partial: saffron-orange lamp gold, gold torana and crown, black corners and the circular iris read well; the granite reads warm brown rather than weathered grey and the idol stone reads bronze, not black (generic primitive Vishnu, not a copy of any murti)"}


def build(k):
    import math
    import bpy
    k.render_setup(samples=20, style="photoreal", exposure=0.9)
    cam = (0.0, -9.0, 1.85)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.002, 0.0015, 0.001), ground=(0, 0, 0), strength=0.1)
    granite = k.mat_noise("granite", (0.07, 0.07, 0.07), (0.18, 0.17, 0.16), scale=8.0, rough=0.8, bump=0.4)
    # sanctum box: floor, back and side walls (dark)
    k.box("floor", (8, 10, 0.2), (0, 0, -0.1), granite)
    k.box("back_wall", (8, 0.3, 6), (0, 1.6, 3), granite)
    for sx in (-1, 1):
        k.box(f"side_wall{sx}", (0.3, 10, 6), (sx * 3.2, 0, 3), granite)
    # iris portal: a granite wall with a round doorway between camera and sanctum
    wall = k.box("portal_wall", (6, 0.5, 8), (0, -5.8, 2.0), granite)
    hole = k.cyl("portal_hole", 0.6, 2.0, (0, -4.8, 1.85), None, seg=64, rot=(90, 0, 0))
    bo = wall.modifiers.new("iris", "BOOLEAN"); bo.object = hole; bo.operation = "DIFFERENCE"
    hole.hide_render = True; hole.hide_viewport = True
    gold = k.mat("gold", (0.9, 0.62, 0.2), 0.28, metal=1.0)
    ring = k.torus("portal_ring", 0.62, 0.05, (0, -6.06, 1.85), gold, rot=(90, 0, 0), seg=64, minor=8)
    k.tag(wall, "portal"); k.tag(ring, "portal")
    # pedestal + idol (generic four-armed Vishnu, primitives)
    stone = k.mat("idol_stone", (0.06, 0.06, 0.065), 0.25, spec=0.8)
    I = [k.box("pedestal", (1.3, 1.0, 0.6), (0, 0.6, 0.3), granite),
         k.box("pedestal_lotus", (1.1, 0.8, 0.12), (0, 0.6, 0.66), gold),
         k.cyl("legs", 0.26, 1.0, (0, 0.6, 0.72), stone, seg=16, r2=0.24),
         k.cyl("torso", 0.27, 0.75, (0, 0.6, 1.72), stone, seg=16, r2=0.33),
         k.sphere("head", 0.17, (0, 0.6, 2.62), stone, seg=16, scale=(0.9, 0.9, 1.1))]
    for side in (-1, 1):
        I.append(k.cyl(f"lower_arm{side}", 0.06, 0.75, (side * 0.38, 0.55, 1.45), stone, seg=10))
        I.append(k.cyl(f"upper_arm{side}", 0.06, 0.55, (side * 0.45, 0.6, 2.2), stone, seg=10, rot=(0, side * -25, 0)))
    for o in I:
        k.tag(o, "idol")
    G = [k.cyl("crown", 0.24, 0.7, (0, 0.6, 2.74), gold, seg=12, r2=0.08),
         k.sphere("crown_top", 0.08, (0, 0.6, 3.48), gold, seg=10),
         k.torus("discus", 0.12, 0.025, (-0.62, 0.55, 2.68), gold, rot=(90, 0, 0), seg=24, minor=6),
         k.sphere("conch", 0.08, (0.62, 0.55, 2.68), k.mat("conch_white", (0.9, 0.88, 0.82), 0.4), seg=10,
                  scale=(0.8, 0.8, 1.4)),
         k.torus("kavach", 0.28, 0.03, (0, 0.42, 2.25), gold, rot=(80, 0, 0), seg=32, minor=6)]
    flower = k.mat("garland", (0.95, 0.4, 0.05), 0.6)
    for j in range(14):
        a = math.pi * (0.15 + 0.7 * j / 13)
        G.append(k.sphere(f"garland{j}", 0.05, (0.32 * math.cos(a) * -1, 0.3, 2.3 - 0.75 * math.sin(a)), flower, seg=8))
    k.tag(k.box("namam", (0.05, 0.02, 0.14), (0, 0.44, 2.66), k.emission("namam_white", (1, 1, 1), 1.5)), "idol")
    # torana arch of gold reliefs around the idol
    for t in range(13):
        a = math.pi * t / 12
        G.append(k.sphere(f"torana{t}", 0.11, (1.05 * math.cos(a), 1.0, 1.9 + 1.55 * math.sin(a)), gold, seg=10))
    for side in (-1, 1):
        G.append(k.box(f"torana_post{side}", (0.14, 0.14, 1.2), (side * 1.05, 1.0, 1.3), gold))
    G.append(k.torus("prabha", 1.05, 0.04, (0, 1.05, 1.9), gold, rot=(90, 0, 0), seg=48, minor=6))
    for o in G:
        k.tag(o, "reliefs")
    # brass oil-lamp stands and floor lamps
    brass = k.mat("brass", (0.6, 0.38, 0.12), 0.3, metal=1.0)
    flame = k.emission("flame", (1.0, 0.45, 0.08), 14.0)
    for side in (-1, 1):
        x = side * 0.95
        k.tag(k.cyl(f"lampstand{side}", 0.04, 1.3, (x, -0.3, 0), brass, seg=10), "lamps")
        for tier, (r, z) in enumerate(((0.22, 0.9), (0.15, 1.15), (0.08, 1.35))):
            k.tag(k.cyl(f"lamptray{side}{tier}", r, 0.03, (x, -0.3, z), brass, seg=20), "lamps")
            n = 4 + tier * -1
            for q in range(max(1, n)):
                aa = 2 * math.pi * q / max(1, n)
                f = k.sphere(f"flame{side}{tier}{q}", 0.045, (x + r * 0.8 * math.cos(aa), -0.3 + r * 0.8 * math.sin(aa), z + 0.06),
                             flame, seg=8, scale=(0.8, 0.8, 2.0))
                f.visible_shadow = False
                k.tag(f, "flames")
        k.light("POINT", (x, -0.45, 1.25), color=(1.0, 0.45, 0.1), energy=220, size=0.1)
    for j in range(5):
        x = -0.6 + j * 0.3
        f = k.sphere(f"floorflame{j}", 0.045, (x, -0.1, 0.14), flame, seg=8, scale=(0.8, 0.8, 2.0))
        f.visible_shadow = False
        k.tag(f, "flames")
        k.tag(k.cyl(f"floorlamp{j}", 0.05, 0.08, (x, -0.1, 0.02), brass, seg=10), "lamps")
    k.light("POINT", (0, -0.2, 0.3), color=(1.0, 0.5, 0.12), energy=80, size=0.2)
    k.light("POINT", (0, -6.4, 2.6), color=(1.0, 0.5, 0.15), energy=60, size=0.5)    # lamp spill on the portal face
    k.light("SPOT", (0, -1.2, 1.1), color=(1.0, 0.55, 0.18), energy=120, size=0.3, target=(0, 0.6, 2.2), spot=40, blend=0.8)  # lamp glow up the idol
    k.camera(cam, (0, 0, 1.85), lens=50)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.2, contrast=14, saturation=1.15)
