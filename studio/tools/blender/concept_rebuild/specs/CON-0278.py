"""CON-0278 Krishna skimming the midnight Yamuna: blue-skinned youthful Krishna crouches low and surfs across churning
sapphire water, one hand trailing a crisp white spray, saffron silk streaming. Low wave-level parallel tracking camera,
moonlit teal water reflections against a warm golden rim on his skin and silk, violet forest banks, river mist and
floating bioluminescent motes. Lush painterly stylised 3D."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Krishna Skimming the Midnight Yamuna"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blue-skinned youthful Krishna in saffron silk skimming low, centre frame", src="description", tags=["krishna"], min=0.03,
         where="center"),
    dict(item="His hand trailing a crisp white water spray", src="description / camera", tags=["spray"], min=0.01),
    dict(item="Churning midnight-blue river water", src="description / palette", tags=["water"], min=0.3),
    dict(item="Stylised cresting wave meshes and foam ribbons", src="vfx", tags=["foam"], min=0.02),
    dict(item="Violet-blue forest banks of the Yamuna behind", src="palette / atmosphere", tags=["banks"], min=0.03),
    dict(item="Floating bioluminescent bokeh motes", src="atmosphere / vfx", tags=["motes"], min=0.003),
    dict(item="Low wave-level tracking camera skimming the water", src="camera", cam=dict(z_max=0.8, lens_min=30)),
    dict(item="Moonlit blue-teal water against warm golden rim on blue skin and saffron silk", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: midnight-blue river, violet-black banks, turquoise bokeh motes, white spray trail and a warm gold rim on saffron silk read; a blown white specular pool sits on the foreground water, the hero's skin is a baked texture (no skin material to re-skin) so it reads blue-grey only from the cool light, and the foam crests read as flat white bands"}


def water_grid(k, size, n, m, waves, name="water"):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        v.co.z = sum(a * math.sin(fx * x + fy * y + ph) for a, fx, fy, ph in waves)
    return k.mesh_obj(name, bm, m, smooth=True)


def build(k):
    import bpy
    import moves
    import _agent4 as a4
    rnd = random.Random(278)
    k.render_setup(samples=20, style="3d", exposure=0.4)
    k.world_sky(zenith=(0.005, 0.01, 0.04), horizon=(0.03, 0.06, 0.14), ground=(0.005, 0.01, 0.03), strength=1.0, stars=0.5)
    k.sun(azimuth=200, elevation=14, color=(0.55, 0.8, 1.0), strength=2.2, angle=10)
    # moon low behind, mirrored as a teal glitter path
    k.tag(k.sphere("moon", 3.0, (-14, 70, 11), k.emission("moon_m", (0.85, 0.95, 1.0), 6)), "moon")
    wm = k.mat("yamuna", (0.01, 0.04, 0.12), 0.22, spec=0.6)
    waves = [(0.12, 0.9, 0.2, 0), (0.08, 0.3, 1.3, 1), (0.05, 2.1, 1.1, 2), (0.15, 0.25, 0.4, 3)]
    w = water_grid(k, 160, 260, wm, waves)
    k.tag(w, "water")
    # cresting wave lips with foam ribbons
    foam = k.mat("foam", (0.9, 0.95, 1.0), 0.5, emit=(0.4, 0.85, 1.0), emit_strength=0.25)
    for i in range(9):
        x0, y0 = rnd.uniform(-6, 6), rnd.uniform(1.8, 9)
        L = rnd.uniform(2.5, 5)
        crest = k.sphere(f"crest{i}", 1.0, (x0, y0, 0.0), wm, seg=24, scale=(L, 0.45, 0.45))
        crest.rotation_euler = (0, 0, math.radians(rnd.uniform(-15, 15)))
        k.tag(crest, "water")
        pts = [(x0 - L * 0.9 + 2 * L * 0.9 * t / 8, y0 - 0.12, 0.38 + 0.08 * math.sin(t)) for t in range(9)]
        k.tag(k.ribbon(f"foam{i}", pts, [0.08, 0.3, 0.4, 0.45, 0.45, 0.42, 0.35, 0.22, 0.06], foam, up=(0, 1, 0.4)), "foam")
    # Krishna: rigged hero, crouched surf stance, right hand trailing in the water, left arm out for balance
    h = k.hero("krishna", (0, 0.4, 0.15), face=70, pose_name="stand", tag_name="krishna")
    h.reset()
    h.move("torso", (0, 0, -0.42))
    h.move("foot_ik.L", (0.25, -0.35, 0)); h.move("foot_ik.R", (-0.25, 0.35, 0))
    h.turn("chest", "X", 22, keep=True)
    moves.arm(h, "R", (0.4, 0.3, -0.85), (0.3, 0.5, -0.8), (0.2, 0.5, -0.8))
    moves.arm(h, "L", (0.9, -0.1, 0.3), (0.85, 0.2, 0.45), (0.8, 0.3, 0.5))
    h.turn("head", "X", -8)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    blue = k.mat("krishna_blue", (0.08, 0.22, 0.6), 0.45)
    names = set()
    for o in h.rig.children_recursive:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            if sl.material:
                names.add(sl.material.name)
                if "skin" in sl.material.name.lower() or "body" in sl.material.name.lower():
                    sl.material = blue
    print("krishna mats:", sorted(names))
    # saffron silk streaming back from the shoulders
    silk = k.mat("saffron_silk", (0.95, 0.42, 0.04), 0.4)
    sh = a4.head_point(h, 0.0) + Vector((0, 0, -0.15))
    for j, dz in enumerate((0.0, -0.25)):
        pts = [sh + Vector((-0.1 - 0.3 * t, 0.1 + 0.08 * t, dz + 0.12 * math.sin(t * 2.4) - 0.1 * t)) for t in range(6)]
        rb = k.ribbon(f"silk{j}", [tuple(p) for p in pts], [0.14, 0.18, 0.2, 0.18, 0.14, 0.06], silk, up=(0, 0.3, 1))
        k.tag(rb, "krishna")
    # hand spray: white droplets fanning back along -X from the trailing hand
    hb = "hand_fk.R" if "hand_fk.R" in h.rig.pose.bones else None
    hand = h.rig.matrix_world @ h.rig.pose.bones[hb].tail if hb else Vector((0.3, 0.2, 0.2))
    sp = k.mat("spray", (0.95, 0.98, 1.0), 0.3, emit=(0.8, 0.92, 1.0), emit_strength=1.5)
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    for i in range(500):
        t = rnd.random()
        p = Vector((hand.x - 0.2 - 3.2 * t, hand.y + rnd.uniform(-0.3, 0.3) * (0.3 + t), max(hand.z, 0.15) + 0.9 * t * (1.2 - t)
                    + rnd.uniform(-0.15, 0.15) * t))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.012, 0.035), matrix=Matrix.Translation(p))
    so = k.mesh_obj("spray", bm, sp)
    k.tag(so, "spray")
    k.tag(k.ribbon("wake", [(hand.x - 3.5 + 0.45 * i, hand.y + 0.05 * math.sin(i), 0.22 + 0.04 * i) for i in range(8)],
                   [0.25, 0.22, 0.2, 0.18, 0.15, 0.12, 0.08, 0.02], foam, up=(0, 1, 0.3)), "spray")
    # violet forest banks + mist
    leaf = k.mat_noise("violet_leaf", (0.05, 0.02, 0.12), (0.12, 0.05, 0.22), scale=2, rough=0.8)
    for i in range(16):
        x = -40 + i * 5.5 + rnd.uniform(-2, 2)
        b = k.sphere(f"bank{i}", rnd.uniform(4, 7), (x, rnd.uniform(28, 34), rnd.uniform(0, 3)), leaf, seg=16, scale=(1.2, 0.8, 1.0))
        k.displace(b, 0.8, 1.5, seed=i)
        k.tag(b, "banks")
    for i in range(4):
        d = k.disc(f"mist{i}", rnd.uniform(9, 14), (rnd.uniform(-20, 20), rnd.uniform(20, 26), 1.5),
                   a4.soft_glow(f"mist{i}_m", (0.25, 0.45, 0.65), 0.35, 1.5, noise=0.5), rot=(90, 0, 0))
        d.visible_shadow = False
        k.tag(d, "mist")
    k.tag(k.motes((0, 4, 2.0), (9, 6, 2.0), n=160, r=(0.03, 0.07), color=(0.3, 1.0, 0.9), strength=8, seed=5, name="biolum"), "motes")
    # warm golden rim from behind-left, cool moon fill from the front
    k.light("AREA", (-3, 4, 3), color=(1.0, 0.7, 0.3), energy=900, size=1.5, target=(0, 0.4, 1.0))
    k.light("SPOT", (2, -5, 2), color=(0.5, 0.75, 1.0), energy=600, size=1.0, target=(0, 0.4, 0.9), spot=35)
    k.camera((0.6, -4.6, 0.55), (-0.2, 0.6, 0.85), lens=35, dof_target=(0, 0.4, 0.9), fstop=4)
    k.post(mist=(15, 60, (0.05, 0.1, 0.22), 0.35), bloom=0.5, bloom_threshold=0.9, kuwahara=4, vignette=0.3, contrast=10,
           saturation=1.15)
