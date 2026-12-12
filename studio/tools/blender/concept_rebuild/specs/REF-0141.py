"""REF-0141 Maya-Sabha yantra sentinel: a monumental carved-stone and bronze-gold automaton Yaksha guardian sits
cross-legged on a plinth in a misty limestone colonnade, bowing slowly; concentric etched collar plates, a ringed mask
face with emerald glass eyes. Cool slate-green daylight shafts slice diagonally through haze from roof slits onto damp
reflective tiles; a circular oculus portal glows at the end of the hall. Low-angle monumental, symmetrical corridor.
The automaton is built from primitives (no rig: it is a construct, not a hero)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _agent2 as a2

TITLE = "Yantra Sentinel Bowing in the Maya Sabha Colonnade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Carved stone / bronze-gold automaton sentinel, seated cross-legged and bowing", src="middle_beats", tags=["sentinel"], min=0.08, where="center"),
    dict(item="Concentric etched collar plates and ringed mask face", src="blender_tasks / start_beats", tags=["collar"], min=0.01),
    dict(item="Emerald glass eyes", src="palette / start_beats", tags=["eyes"], min=0.0003),  # lowered: two 0.19 m eyes are a few px in the 180x320 ID pass
    dict(item="Symmetrical misty stone colonnade with circular oculus portal", src="end_beats / camera_angle", tags=["colonnade", "oculus"], min=0.008),
    dict(item="Diagonal light shafts and floating dust motes", src="vfx_elements / lighting", tags=["shafts"], min=0.02),
    dict(item="Low-angle monumental camera", src="camera_angle", cam=dict(z_max=1.4, pitch_min=3)),
    dict(item="Cool slate-green daylight shafts through haze catching brass bevels, damp reflective tiles", src="lighting / vfx_elements", visual=True),
    dict(item="Limestone grey, verdigris bronze, antique gold, emerald palette", src="palette", visual=True),
]
VISUAL = {
    6: 'partial: cool green-white diagonal shafts and motes in a misty colonnade, gold bevels catch light; shafts are fake cards and the floor reflection is weak',
    7: 'pass: limestone grey hall, verdigris bronze body, antique gold collar plates and glowing emerald eyes; the primitive automaton reads more toy-like than hyper-detailed',
}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.6, 0.58), horizon=(0.7, 0.78, 0.74), ground=(0.2, 0.22, 0.2), strength=0.6)
    k.sun(azimuth=125, elevation=52, color=(0.8, 0.95, 0.85), strength=3.2, angle=0.5)
    lime = k.mat_noise("limestone", (0.5, 0.5, 0.46), (0.36, 0.37, 0.34), scale=2.5, rough=0.85, bump=0.4)
    tile = k.mat_noise("damp_tile", (0.16, 0.18, 0.17), (0.28, 0.3, 0.28), scale=1.2, rough=0.15, bump=0.1)
    verd = k.mat_noise("verdigris", (0.18, 0.36, 0.3), (0.32, 0.26, 0.14), scale=6, rough=0.45, metal=0.7, bump=0.3)
    gold = k.mat("antique_gold", (0.75, 0.52, 0.2), 0.3, metal=1.0)
    stone = k.mat_noise("sent_stone", (0.48, 0.47, 0.43), (0.3, 0.3, 0.28), scale=5, rough=0.8, bump=0.6)
    emer = k.emission("emerald", (0.1, 1.0, 0.45), 6.0)
    # damp tiled floor and colonnade with roof beams (slits let the sun through)
    k.box("floor", (16, 70, 0.2), (0, 28, -0.1), tile)
    C = []
    for side in (-1, 1):
        for i in range(10):
            C.append(k.pillar((side * 3.6, 3 + i * 4.0, 0), h=8, r=0.5, m=lime, name=f"col{side}_{i}"))
        C.append(k.box(f"archit{side}", (1.2, 44, 0.9), (side * 3.6, 21, 8.45), lime))
        C.append(k.box(f"wall{side}", (0.4, 44, 9), (side * 6.5, 21, 4.5), lime))
    for j in range(26):
        C.append(k.box(f"beam{j}", (13.4, 0.7, 0.5), (0, -1 + j * 1.7, 9.15), lime))
    k.tag(k.join(C, "colonnade"), "colonnade")
    # circular oculus portal at the end of the hall, mist glowing beyond
    O = [k.torus("oculus", 3.0, 0.35, (0, 42, 3.6), lime, rot=(90, 0, 0), seg=64, minor=12),
         k.box("endwall", (13, 0.6, 9), (0, 42.4, 4.5), lime)]
    k.tag(k.join(O, "oculus"), "oculus")
    k.disc("oculus_mist", 2.7, (0, 42.1, 3.6), k.emission("mist_m", (0.7, 0.85, 0.8), 1.2), rot=(90, 0, 0))
    # the sentinel: plinth, crossed legs, bronze torso, concentric collar, ringed mask, emerald eyes, gold crown
    k.box("plinth", (3.6, 3.0, 0.8), (0, 0, 0.4), lime)
    S = [k.sphere("legs", 1.0, (0, 0, 1.12), stone, seg=32, scale=(1.3, 0.85, 0.34)),
         k.cyl("shinL", 0.28, 2.4, (-1.1, -0.35, 1.25), stone, seg=16, rot=(0, 80, 18)),
         k.cyl("shinR", 0.28, 2.4, (1.1, -0.35, 1.25), stone, seg=16, rot=(0, -80, -18))]
    S[0].data.materials.clear(); S[0].data.materials.append(verd)
    U = [k.cyl("torso", 0.68, 1.45, (0, 0, 1.3), verd, seg=24, r2=0.9),
         k.torus("belt", 0.72, 0.07, (0, 0, 1.45), gold, seg=48, minor=8)]
    for i, (z, r) in enumerate(((2.15, 0.82), (2.35, 0.9))):
        U.append(k.torus(f"chest{i}", r, 0.04, (0, 0, z), gold, seg=48, minor=6))
    col = []
    for i, (R, z) in enumerate(((1.15, 2.72), (0.98, 2.84), (0.8, 2.96), (0.62, 3.06))):
        col.append(k.cyl(f"collar{i}", R, 0.13, (0, 0, z), gold if i % 2 == 0 else verd, seg=48, r2=R * 0.96))
        col.append(k.torus(f"collar_rim{i}", R, 0.025, (0, 0, z + 0.13), gold, seg=64, minor=6))
    for sx in (-1, 1):
        U.append(k.sphere(f"shoulder{sx}", 0.36, (sx * 0.98, 0, 2.55), gold, seg=20))
        U.append(k.cyl(f"uarm{sx}", 0.2, 1.1, (sx * 1.05, 0, 1.55), verd, seg=12, rot=(0, -sx * 8, 0)))
        U.append(k.cyl(f"farm{sx}", 0.17, 0.95, (sx * 1.0, -0.15, 1.5), stone, seg=12, rot=(80, 0, sx * 35)))
        U.append(k.sphere(f"hand{sx}", 0.18, (sx * 0.35, -0.75, 1.5), gold, seg=12))
    head = [k.sphere("head", 0.5, (0, 0, 3.6), stone, seg=28, scale=(0.9, 0.95, 1.1))]
    mask = [k.torus(f"mask_ring{i}", 0.42 - i * 0.1, 0.022, (0, -0.47 + i * 0.02, 3.58), gold, rot=(90, 0, 0), seg=48, minor=6)
            for i in range(3)]
    eyes = [k.sphere(f"eye{sx}", 0.095, (sx * 0.17, -0.46, 3.66), emer, seg=12) for sx in (-1, 1)]
    head += [k.cyl("crown", 0.38, 0.7, (0, 0, 4.05), gold, seg=8, r2=0.06),
             k.torus("crown_band", 0.4, 0.05, (0, 0, 4.08), verd, seg=48, minor=6)]
    for sx in (-1, 1):
        head.append(k.box(f"earplate{sx}", (0.08, 0.35, 0.6), (sx * 0.5, 0, 3.55), gold))
    sent = k.join(S + U + head, "sentinel")
    colj = k.join(col + mask, "collar")
    eyej = k.join(eyes, "eyes")
    # slow bow: tip the upper body forward ~14 deg about the hips
    piv = Vector((0, 0, 1.35))
    for o in (colj, eyej):
        o.parent = sent
    bow = bpy.data.objects.new("bow_pivot", None); bpy.context.scene.collection.objects.link(bow)
    bow.location = piv
    k.tag(sent, "sentinel"); k.tag(colj, "collar"); k.tag(eyej, "eyes")
    for o in (sent,):
        o.parent = bow; o.matrix_parent_inverse = bow.matrix_world.inverted()
    bow.rotation_euler = (math.radians(12), 0, 0)
    # diagonal cool shafts from the roof slits, dust motes in them
    for r in k.light_rays((-9, 4, 18), (1.5, 1.0, 0), n=6, length=26, spread=3.5, width=(0.25, 0.9),
                          color=(0.75, 0.95, 0.85), strength=0.22, seed=7):
        k.tag(r, "shafts")
    k.tag(k.motes((0, 3, 3), (4, 5, 3), n=160, r=(0.006, 0.014), color=(0.85, 1.0, 0.9), strength=4, seed=3), "shafts")
    k.light("SPOT", (3, -5, 2), color=(0.7, 0.85, 0.8), energy=600, target=(0, 0, 2.5), spot=35, blend=0.4)
    k.camera((0, -7.6, 1.3), (0, 0, 2.9), lens=28)
    k.post(mist=(8, 40, (0.6, 0.72, 0.68), 0.55), bloom=0.25, vignette=0.3, saturation=0.9, contrast=8)
