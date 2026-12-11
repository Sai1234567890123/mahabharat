"""REF-0240 Hoysala mandapa ceiling as the Maya Sabha's inner sanctum (middle beat: rotating beneath the concentric
ceiling, tilting up the golden hanging-bud dome). Steep low angle from the floor up between four lathe-turned soapstone
pillars into a stepped concentric carved dome: rings of petals and radial ribs, a lotus rosette and a hanging bud
pendant at the centre. Warm golden bounced light on the carvings against velvet-black recesses; cobalt sky glimpsed
between the pillars. Photoreal, 9:16."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Maya Sabha Sanctum: The Hanging-Bud Dome"
TARGET_CELL = None
# pillars min 0.08 -> 0.06: in a steep tilt into the dome the pillars are foreshortened corner masses
CHECKLIST = [
    dict(item="Lathe-turned soapstone pillars", src="art_style / blender_tasks", tags=["pillars"], min=0.06),
    dict(item="Concentric stepped carved ceiling dome with radial ribs", src="start_beats / middle_beats", tags=["dome"], min=0.2),
    dict(item="Lotus-rosette petal rings", src="middle_beats", tags=["petals"], min=0.02),
    dict(item="Golden hanging-bud pendant at the dome centre", src="middle_beats", tags=["bud"], min=0.006),
    dict(item="Steep upward tilt into the ceiling", src="camera_angle", cam=dict(pitch_min=40, lens_max=24)),
    dict(item="Warm golden bounced highlights against velvet-black recesses; grey-taupe / charcoal soapstone, golden ochre, "
              "cobalt sky glimpses", src="lighting / palette", visual=True),
    dict(item="Hypnotic mandala symmetry and dense carved craftsmanship, photoreal", src="atmosphere / art_style", visual=True),
]
VISUAL = {5: "partial: warm golden bounce on gilt petals and ribs against near-black ring recesses and a vivid cobalt sky between the pillars reads right; the stone is khaki-gold rather than charcoal grey-taupe, and the spot washes the near beam pale",
          6: "pass: strict concentric mandala of stepped rings, radial ribs and petal rosettes around a hanging bud, framed by lathe-turned pillar capitals; carving density is far below real Hoysala micro-detail"}


def build(k):
    import bpy
    import _agent3 as G
    import _agent4 as D
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.05, 0.2, 0.75), horizon=(0.25, 0.45, 0.85), ground=(0.35, 0.3, 0.25), strength=1.2)
    k.sun(azimuth=30, elevation=60, color=(1.0, 0.9, 0.75), strength=4.0)
    sch = D.schist_mat("soapstone", dark=(0.035, 0.034, 0.032), light=(0.12, 0.11, 0.1), patina=(0.3, 0.2, 0.08))
    k.ground(c1=(0.25, 0.22, 0.18), c2=(0.35, 0.3, 0.25), scale=0.5, bump=0.1)
    k.box("floor", (9, 9, 0.3), (0, 0, 0.15), sch)
    # four lathe-turned pillars
    prof = [(0, 0.5), (0.4, 0.5), (0.45, 0.32), (0.9, 0.3), (1.0, 0.42), (1.15, 0.42), (1.25, 0.28), (1.9, 0.26), (2.0, 0.38),
            (2.1, 0.44), (2.2, 0.38), (2.3, 0.26), (2.9, 0.24), (3.0, 0.36), (3.12, 0.4), (3.25, 0.3), (3.6, 0.24), (3.7, 0.45),
            (3.95, 0.5)]
    P = []
    for i, (x, y) in enumerate(((-2.3, -2.3), (2.3, -2.3), (-2.3, 2.3), (2.3, 2.3))):
        P.append(G.lathe(k, (x, y, 0.3), [(zz, rr * 1.15) for zz, rr in prof], sch, seg=32, name=f"pillar{i}"))
        P.append(k.box(f"cap{i}", (1.2, 1.2, 0.25), (x, y, 4.38), sch))
    for o in P:
        k.tag(o, "pillars")
    # beams and the stepped concentric dome above
    D_ = [k.box(f"beam{i}", (6.0, 0.7, 0.45) if i < 2 else (0.7, 6.0, 0.45), (0, s, 4.7) if i < 2 else (s, 0, 4.7), sch)
          for i, s in enumerate((-2.3, 2.3, -2.3, 2.3))]
    for i, (sz, lc) in enumerate((((7.0, 0.8, 0.3), (0, 3.1, 5.07)), ((7.0, 0.8, 0.3), (0, -3.1, 5.07)),
                                  ((0.8, 5.4, 0.3), (3.1, 0, 5.07)), ((0.8, 5.4, 0.3), (-3.1, 0, 5.07)))):
        D_.append(k.box(f"frame{i}", sz, lc, sch))
    # stepped concentric rings (annuli) rising inward, each showing its underside; radial ribs under each
    radii = [2.75, 2.4, 2.05, 1.72, 1.4, 1.1, 0.82, 0.55]
    z = 5.0
    gold_st = k.mat("gilt_stone", (0.45, 0.3, 0.12), 0.35, metal=0.4)
    pet = []
    for i in range(len(radii) - 1):
        ro, ri = radii[i], radii[i + 1]
        R, mr = (ro + ri) / 2 + 0.04, (ro - ri) / 2 + 0.06
        D_.append(k.torus(f"ring{i}", R, mr, (0, 0, z), sch, seg=96, minor=10, scale=(1, 1, 0.9)))
        nrib = 16 + 8 * (i % 2)
        for j in range(nrib):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / nrib
            rb = k.box(f"rib{i}_{j}", (0.05, mr * 1.6, 0.1), (math.cos(a) * R, math.sin(a) * R, z - mr * 0.85), sch)
            rb.rotation_euler = (0, 0, a + math.pi / 2)
            D_.append(rb)
        n = 30 - 3 * i
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n
            pp = k.sphere(f"petal{i}_{j}", 0.16, (math.cos(a) * R, math.sin(a) * R, z - mr * 0.9), gold_st, seg=10,
                          scale=(0.5, 1.0, 0.3))
            pp.rotation_euler = (0, 0, a + math.pi / 2)
            pet.append(pp)
        z += 0.3
    D_.append(k.cyl("cap_top", 0.75, 0.3, (0, 0, z), sch, seg=48))
    D_.append(k.box("roof_slab", (7.0, 7.0, 0.4), (0, 0, z + 0.5), sch))
    dome = k.join(D_, "dome")
    k.tag(dome, "dome")
    k.tag(k.join(pet, "petals"), "petals")
    # hanging bud pendant from the top centre
    bud_prof = [(0, 0.05), (0.15, 0.12), (0.3, 0.3), (0.45, 0.38), (0.6, 0.34), (0.75, 0.2), (0.85, 0.24), (1.0, 0.36),
                (1.2, 0.4), (1.4, 0.28), (1.5, 0.08)]
    bud = G.lathe(k, (0, 0, z - 1.45), bud_prof, gold_st, seg=32, name="bud")
    k.tag(bud, "bud")
    # warm golden bounce from the sunlit floor up into the carvings
    for x, y in ((-1.2, -1.2), (1.2, 1.2), (1.2, -1.2), (-1.2, 1.2)):
        k.light("POINT", (x, y, 1.0), color=(1.0, 0.68, 0.32), energy=110, size=1.5)
    k.light("SPOT", (0, -6.0, 0.6), color=(1.0, 0.75, 0.4), energy=2500, size=1.0, target=(0, 0, 6.2), spot=45)
    k.camera((0.0, -1.2, 1.3), (0.0, 1.0, 6.3), lens=15, roll=0)
    k.post(bloom=0.2, bloom_threshold=1.4, vignette=0.35, saturation=1.05, contrast=10)
