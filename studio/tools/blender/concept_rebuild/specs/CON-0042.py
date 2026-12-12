"""CON-0042 Real-Time EEVEE Mist Look-Dev Template: a near-black midnight forest clearing around one huge twisted sacred
tree. Neon emissive torus rings (magenta, cyan, crimson) climb the trunk and ripple outward across the grass, lighting the
bark and a soft coloured ground mist; a lone warrior (Arjuna rig, arms raised) stands at the roots as the power awakens.
Low-angle hero view from under the canopy. Glow spheres stand in for the volumetric fog (cheap, no volume)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Real-Time EEVEE Mist Look-Dev Template"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Huge twisted sacred tree, full trunk and canopy", src="style shot_scale (wide full-tree)", tags=["tree"], min=0.1),
    dict(item="Vertical climbing emissive torus rings around the trunk", src="animation / vfx_elements", tags=["rings"], min=0.01),
    dict(item="Ground-ripple light rings spreading over the grass", src="vfx_elements", tags=["ground_rings"], min=0.006, where="bottom"),
    dict(item="Coloured glowing forest mist around the roots and branches", src="atmosphere / lighting_plan", tags=["mist"], min=0.04),
    dict(item="Warrior awakening the power at the roots", src="vfx_requirements (sacred power awakening)", tags=["arjuna"], min=0.006),
    dict(item="Low-angle hero view under the canopy", src="style camera_angle", cam=dict(lens_max=28, pitch_min=6)),
    dict(item="Near-black night lit only by magenta, cyan and crimson rings bouncing on bark and grass", src="lighting / palette", visual=True),
    dict(item="Hypnotic mystical forest ritual mood", src="story_purpose / vfx_requirements", visual=True),
]
VISUAL = {6: "pass: near-black indigo night, magenta/cyan/crimson rings light the bark, ground rings and mist; warrior lit by the rings",
          7: "pass: rings climbing the twisted trunk over a ringed clearing read as a hypnotic ritual; mist is glow banks, not true volume"}

MAG, CYA, CRI = (1.0, 0.1, 0.75), (0.1, 0.85, 1.0), (1.0, 0.08, 0.12)


def build(k):
    import math
    import random
    rnd = random.Random(42)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.005, 0.02), horizon=(0.015, 0.015, 0.045), ground=(0.01, 0.01, 0.015), strength=1.0)
    k.ground(c1=(0.03, 0.035, 0.02), c2=(0.07, 0.065, 0.04), scale=0.3, bump=0.5)
    bark = k.mat_noise("bark", (0.09, 0.055, 0.035), (0.28, 0.18, 0.11), scale=6, rough=0.85, bump=0.9)
    leaf = k.mat_noise("leaf", (0.04, 0.07, 0.025), (0.12, 0.17, 0.06), scale=3, rough=0.8, bump=0.4)
    t, c = k.tree((0, 0, 0), h=17, trunk_r=1.5, canopy_r=10, bark=bark, leaf=leaf, seed=7, roots=0, canopy_blobs=26, flat=0.8)
    k.tag(t, "tree"); k.tag(c, "tree")
    # twisted buttress roots flaring from the trunk base
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.3
        pts = [(math.cos(a) * 1.2, math.sin(a) * 1.2, 1.8), (math.cos(a + 0.3) * 2.4, math.sin(a + 0.3) * 2.4, 0.5),
               (math.cos(a + 0.5) * 3.6, math.sin(a + 0.5) * 3.6, 0.05)]
        r = k.ribbon(f"buttress{i}", pts, [0.7, 0.45, 0.15], bark, up=(math.cos(a + 1.57), math.sin(a + 1.57), 0))
        r.modifiers.new("sol", "SOLIDIFY").thickness = 0.35
        k.tag(r, "tree")
    # twisting strands spiralling up the trunk (gnarled, twisted look)
    for st in range(4):
        pts, ws = [], []
        for i in range(25):
            t = i / 24
            a = st * math.pi / 2 + t * 2.6 * math.pi
            rr = 1.5 - 0.5 * t + 0.25
            pts.append((math.cos(a) * rr, math.sin(a) * rr, 0.3 + t * 11.5))
            ws.append(0.7 - 0.4 * t)
        sp = k.ribbon(f"twist{st}", pts, ws, bark, up=(0, 0, 1))
        sp.modifiers.new("sol", "SOLIDIFY").thickness = 0.45
        k.tag(sp, "tree")
    # dark forest behind
    for j in range(7):
        x, y = rnd.choice((-1, 1)) * rnd.uniform(12, 30), rnd.uniform(8, 40)
        bt, bc = k.tree((x, y, 0), h=rnd.uniform(12, 18), trunk_r=0.7, canopy_r=6, bark=bark, leaf=leaf, seed=j, canopy_blobs=8,
                        name=f"bgtree{j}")
        k.tag(bt, "forest"); k.tag(bc, "forest")
    k.tag(k.grass((0, -2), (16, 12), n=5000, h=(0.3, 0.9), m=k.mat("grass_m", (0.12, 0.16, 0.06), 0.8), seed=3), "grass")

    # climbing rings around the trunk (slightly tilted, cycling colours) with bounce lights
    cols = (MAG, CYA, CRI)
    for i, z in enumerate((1.6, 3.8, 6.0, 8.2, 10.4)):
        col = cols[i % 3]
        R = 2.6 - 0.15 * i
        r = k.torus(f"climb{i}", R, 0.09, (0, 0, z), k.emission(f"climb_m{i}", col, 9.0), rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), 0),
                    seg=96, minor=8)
        r.visible_shadow = False
        k.tag(r, "rings")
        g = k.torus(f"climb_glow{i}", R, 0.45, (0, 0, z), k.glow_falloff(f"climb_g{i}", col, 1.3, 2.0), seg=96, minor=10,
                    scale=(1, 1, 0.5))
        g.visible_shadow = False
        k.tag(g, "rings_glow")
        k.light("POINT", (0.4, -R - 0.6, z), color=col, energy=260, size=0.4)
        k.light("POINT", (-R - 0.5, 0.6, z), color=col, energy=160, size=0.4)
    # ground ripple rings
    for i, R in enumerate((4.2, 6.5, 9.2, 12.5)):
        col = cols[(i + 1) % 3]
        r = k.torus(f"ripple{i}", R, 0.16 + 0.04 * i, (0, 0, 0.06), k.emission(f"ripple_m{i}", col, 8.0), seg=160, minor=6)
        r.visible_shadow = False
        k.tag(r, "ground_rings")
        g = k.torus(f"ripple_glow{i}", R, 0.6, (0, 0, 0.1), k.glow_falloff(f"ripple_g{i}", col, 1.2, 2.0), seg=160, minor=8,
                    scale=(1, 1, 0.25))
        g.visible_shadow = False
        k.tag(g, "ripple_glow")
        k.light("POINT", (0, -R, 0.4), color=col, energy=120, size=0.5)
    # coloured mist: low flattened glow banks around roots and in the branches
    for j in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(3, 11)
        z = rnd.choice((0.6, 9, 12))
        if z < 1 and math.sin(a) * rr < 0:
            a += math.pi
        col = cols[j % 3] if j % 2 else (0.3, 0.2, 0.7)
        s = k.sphere(f"mist{j}", rnd.uniform(3, 5.5), (math.cos(a) * rr, max(math.sin(a) * rr, -6), z),
                     k.glow_falloff(f"mist_m{j}", col, 0.18, 2.5), seg=20, scale=(1.6, 1.2, 0.45))
        s.visible_shadow = False
        k.tag(s, "mist")
    k.tag(k.motes((0, -1, 4), (6, 5, 4), n=120, r=(0.02, 0.05), color=CYA, strength=6, name="spores"), "motes")

    k.hero("arjuna", (1.2, -10.0, 0), face=175, pose_name="arms_raised", tag_name="arjuna")
    k.light("SPOT", (0.5, -12.5, 5), color=(0.6, 0.4, 1.0), energy=260, size=0.5, target=(1.2, -10.0, 1.2), spot=25)
    k.light("POINT", (1.2, -8.8, 1.6), color=CYA, energy=60, size=0.3)

    k.camera((3.0, -16.0, 1.3), (0.5, 0, 4.6), lens=20)
    k.post(mist=(14, 60, (0.06, 0.03, 0.12), 0.3), bloom=0.7, bloom_threshold=1.0, vignette=0.35, saturation=1.15, contrast=8)
