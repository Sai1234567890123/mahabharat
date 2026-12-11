"""CON-0161 OTS two-warrior ashram guard: Arjuna and Bhima (Karna rig as a dark stand-in) guarding a sage at a glowing
yajna altar in a dark forest canyon. TARGET_CELL is in the true 10 x 10 grid of the landscape sheet (see specs/_agent3.py)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Two Brothers Guard the Yajna Fire in the Forest Canyon"
TARGET_CELL = (9, 6)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Warrior 1 (Arjuna) over-the-shoulder, foreground left", src="description", tags=["arjuna"], min=0.08, where="left"),
    dict(item="Warrior 2 (Bhima stand-in) over-the-shoulder, foreground right", src="description", tags=["bhima"], min=0.08, where="right"),
    dict(item="Glowing yajna fire altar between them", src="description / lighting", tags=["altar", "fire"], min=0.004, where="center"),
    dict(item="Sage tending the altar", src="description", tags=["sage"], min=0.002),
    dict(item="Volumetric sunbeam / light pillar piercing the dark canopy", src="lighting", tags=["beam"], min=0.02),
    dict(item="Dark forest canyon walls and trunks", src="assets (ancient_forest_biome)", tags=["forest"], min=0.2),
    dict(item="Eye-level OTS camera", src="camera", cam=dict(z_min=1.2, z_max=2.0, pitch_min=-8)),
    dict(item="Warm fire-amber against violet-indigo woods, rim-lit warriors", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: warm fire-amber shaft and rim-lit backs read; woods are more mauve-brown than violet-indigo, floor too bright; Bhima is a dark-material Karna rig stand-in"}


def build(k):
    import bpy
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.02, 0.08), horizon=(0.12, 0.06, 0.14), strength=0.6)
    k.ground(c1=(0.06, 0.04, 0.03), c2=(0.12, 0.08, 0.05), scale=1.5)
    # canyon walls + giant trunks
    rock = k.mat_noise("canyon", (0.08, 0.05, 0.09), (0.22, 0.13, 0.16), scale=0.8, rough=0.9, bump=0.8)
    bark = k.mat_noise("bark", (0.06, 0.04, 0.05), (0.16, 0.1, 0.1), scale=3, rough=0.9, bump=0.6)
    leaf = k.mat("leaf", (0.07, 0.04, 0.1), 0.9)
    F = []
    for sx in (-1, 1):
        for i in range(5):
            w = k.box(f"wall{sx}{i}", (6, 10, 30 + 6 * i), (sx * (7 + i * 1.2), 6 + i * 9, 15), rock, rot=(0, sx * 6, sx * 8))
            k.displace(w, 1.6, 2.0, i)
            F.append(w)
    rnd = random.Random(4)
    for i in range(8):
        sx = -1 if i % 2 else 1
        t, c = k.tree((sx * rnd.uniform(3.2, 6), rnd.uniform(7, 22), 0), h=rnd.uniform(16, 24), trunk_r=rnd.uniform(0.5, 0.9),
                      canopy_r=6, bark=bark, leaf=leaf, seed=i, roots=6, name=f"tree{i}")
        F += [t, c]
    for o in F:
        k.tag(o, "forest")
    # yajna altar: stepped brick kunda with fire and a pillar of light
    brick = k.mat_noise("brick", (0.3, 0.12, 0.05), (0.45, 0.22, 0.1), scale=6, rough=0.8)
    A = [k.box("kunda1", (2.2, 2.2, 0.3), (0, 9, 0.15), brick), k.box("kunda2", (1.7, 1.7, 0.3), (0, 9, 0.45), brick),
         k.box("kunda3", (1.2, 1.2, 0.25), (0, 9, 0.72), brick)]
    for o in A:
        k.tag(o, "altar")
    fm = k.glow_falloff("flame", (1.0, 0.55, 0.15), 30, 1.2)
    fl = []
    for i in range(9):
        a = 2 * math.pi * i / 9
        fl.append(k.cyl(f"flame{i}", 0.22, rnd.uniform(0.8, 1.5), (math.cos(a) * 0.25, 9 + math.sin(a) * 0.25, 0.85), fm, seg=10, r2=0.0))
    fl.append(k.sphere("fire_core", 0.4, (0, 9, 1.0), k.emission("core", (1.0, 0.75, 0.35), 40), seg=16))
    for o in fl:
        o.visible_shadow = False
        k.tag(o, "fire")
    pil = k.cyl("pillar", 0.3, 40, (0, 9.4, 0.8), k.glow_falloff("pillar_m", (1.0, 0.72, 0.3), 8, 1.0), seg=24, r2=0.5)
    pil.visible_shadow = False
    k.tag(pil, "beam")
    for o in k.light_rays((1, 14, 34), (0, 9, 0), n=5, length=36, spread=4, width=(0.6, 1.8), color=(1, 0.65, 0.3), strength=1.4, seed=1,
                          name="shaft"):
        k.tag(o, "beam")
    k.light("POINT", (0, 9, 1.6), color=(1.0, 0.55, 0.2), energy=4000, size=0.6)
    k.light("POINT", (0, 10, 6), color=(1.0, 0.7, 0.35), energy=3000, size=1.5)
    k.light("AREA", (0, 20, 12), color=(0.55, 0.35, 0.9), energy=3000, size=12, target=(0, 6, 4))
    k.tag(k.motes((0, 9, 3), (2.5, 2, 3), n=160, r=(0.01, 0.03), color=(1, 0.6, 0.2), strength=20, seed=3), "fire")
    # seated sage behind the fire (simple robed figure, small and backlit)
    robe = k.mat("robe", (0.75, 0.55, 0.35), 0.8)
    S = [k.cyl("sage_body", 0.38, 0.7, (-1.35, 8.4, 0.0), robe, seg=16, r2=0.2), k.sphere("sage_head", 0.15, (-1.35, 8.4, 0.85), robe, seg=12),
         k.cyl("sage_jata", 0.09, 0.22, (-1.35, 8.43, 0.95), robe, seg=10, r2=0.03)]
    for o in S:
        k.tag(o, "sage")
    # the two brothers, backs to camera, facing the altar (+Y)
    k.hero("arjuna", (-0.75, 0.0, 0), face=180, pose_name="stand")
    k.hero("karna", (0.8, 0.25, 0), face=172, pose_name="braced", tag_name="bhima",
           silhouette=k.mat("bhima_dark", (0.09, 0.05, 0.03), 0.6))
    import _agent3; _agent3.no_hero_subsurf()
    k.camera((0.05, -2.0, 1.6), (0.0, 10, 2.0), lens=30)
    k.post(mist=(8, 40, (0.16, 0.08, 0.16), 0.3), bloom=0.9, bloom_threshold=0.9, kuwahara=5, vignette=0.4, saturation=1.1)
