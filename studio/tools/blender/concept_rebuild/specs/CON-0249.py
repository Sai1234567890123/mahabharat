"""CON-0249 river gorge: sheer mossy limestone wall rising straight from dark emerald water, thin plunging waterfall."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import _agent4 as a4

TITLE = "Vanaparva Gorge: Sheer Walls over Emerald Water"
TARGET_CELL = (8, 4)
CHECKLIST = [
    dict(item="Towering vertical rock wall rising straight out of the water", src="description", tags=["cliff"], min=0.35),
    dict(item="Dark mirror-emerald river water with ripples", src="description", tags=["water"], min=0.2, where="bottom"),
    dict(item="Slender plunging waterfall ribbon down the cliff", src="vfx", tags=["waterfall"], min=0.0005),
    dict(item="Distant gorge walls fading into haze", src="description", tags=["far_cliffs"], min=0.02),
    dict(item="Water-level camera tilted up, wide lens", src="camera", cam=dict(z_max=3.0, pitch_min=3, lens_max=35)),
    dict(item="Soft even overcast light revealing moss and strata", src="lighting", visual=True),
    dict(item="Emerald water, moss green, limestone tan-grey, overcast white sky", src="palette", visual=True),
]
VISUAL = {
    5: "pass: soft overcast skylight, no hard shadows, moss patches and strata read up the wall",
    6: "partial: moss green / limestone tan / pale sky / dark teal water all present; water is more teal than emerald, sky has no cloud texture; waterfall is a slender line (foreshortened along the wall)",
}


def rock_wall(k, name, w, h, m, seg=(90, 70), amp=6.0, seed=0):
    """vertical grid in the XZ plane (face -Y), pushed along Y by layered noise with horizontal strata"""
    import bmesh
    from mathutils import noise, Vector
    bm = bmesh.new()
    nx, nz = seg
    vs = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            x, z = (i / nx - 0.5) * w, j / nz * h
            p = Vector((x / 110.0 + seed, z / 70.0, seed * 0.3))
            d = noise.fractal(p, 1.0, 2.0, 5) * amp + math.sin(z * 0.25 + noise.noise(p) * 2) * amp * 0.1 + noise.noise(p * 8) * amp * 0.15
            row.append(bm.verts.new((x, d, z)))
        vs.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    return k.mesh_obj(name, bm, m, smooth=True)


def build(k):
    rnd = random.Random(249)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.55, 0.6, 0.66), horizon=(0.82, 0.85, 0.86), strength=1.6)
    lime = k.mat_noise("limestone", (0.012, 0.05, 0.012), (0.3, 0.25, 0.2), scale=0.02, rough=0.85, bump=1.5, detail=12)
    rp = [n for n in lime.node_tree.nodes if n.type == "VALTORGB"][0].color_ramp
    rp.elements[0].position, rp.elements[1].position = 0.42, 0.58   # crisp moss vs bare limestone patches
    far = k.mat("far_rock", (0.12, 0.17, 0.15), rough=0.9)
    # main cliff: right side, running away from camera along +Y
    c = rock_wall(k, "cliff", 900, 320, lime, amp=10, seed=1)
    c.rotation_euler = (0, 0, math.radians(-78))
    c.location = (40, 300, -5)
    k.tag(c, "cliff")
    # opposite wall, far left, hazy
    for j, (x, y, rz) in enumerate([(-260, 700, 70), (-120, 1300, 20)]):
        f = rock_wall(k, f"far{j}", 900, 260 - j * 40, far, amp=20, seed=5 + j, seg=(60, 40))
        f.rotation_euler = (0, 0, math.radians(rz))
        f.location = (x, y, -5)
        k.tag(f, "far_cliffs")
    # river: dark emerald mirror with ripple bump
    water = k.mat_noise("river", (0.004, 0.02, 0.012), (0.01, 0.035, 0.02), scale=0.6, rough=0.04, bump=0.08, detail=4)
    k.tag(k.plane("water", 4000, 4000, (0, 1000, 0), water), "water")
    # waterfall: thin white ribbon from the cliff lip, mist at the base
    fall = k.ribbon("waterfall", [(12, 355, 230), (11.5, 355, 150), (11, 355, 70), (10.5, 355, 1)], [4.0, 5.0, 6.0, 7.0],
                    k.mat("fall", (0.85, 0.88, 0.88), rough=0.3, emit=(0.8, 0.85, 0.85), emit_strength=0.6), up=(1, 0, 0))
    k.tag(fall, "waterfall")
    mist = k.sphere("fall_mist", 10, (9, 353, 2), a4.soft_glow("mist_m", (0.8, 0.85, 0.85), 0.6), seg=16, scale=(1.5, 1.0, 0.6))
    k.tag(mist, "waterfall")
    k.sun(azimuth=200, elevation=60, color=(0.9, 0.93, 1.0), strength=0.6, angle=20)
    k.camera((-40, -160, 1.6), (25, 150, 70), lens=24)
    k.post(mist=(150, 1200, (0.7, 0.75, 0.76), 0.6), contrast=8, saturation=1.05, vignette=0.15)
