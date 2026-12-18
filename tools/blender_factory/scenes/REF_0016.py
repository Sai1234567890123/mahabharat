"""Bespoke Blender scene module for REF-0016: Himalayan Autumn Vista -> Mythic Bird Spread -> Graphic Cut.

Matches work/contact_sheets/REF-0016_DfKbf3UvhPL.jpg & manifest spec:
- F1 (frames 1..~36%): High panoramic rooftop vista with dark curved tiled eaves
  flanked by 4 fluttering crimson flags overlooking a dark-roofed autumn valley
  town, burnt-orange/olive autumn tree clusters, and snow-capped Himalayan peaks
  bathed in golden late-afternoon raking sunlight.
- F2 (frames ~38%..86%, hero_frame ~66%): Steep worm's-eye reveal from the leaf-strewn
  rooftop edge as a colossal golden-crimson feathered mythic bird spreads its wings
  into a centered U-curve wingspan silhouette amid swirling embers & falling leaves.
- F3 (final ~12%): Abrupt graphic smash cut to a pitch-black void with vibrating
  emissive neon red & white scribbled outlines tracing the U-curve wing silhouette.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _catmull_rom(pts: list[Vector], t: float) -> Vector:
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(n - 1, int(u))
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2 = f * f
    f3 = f2 * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def _make_snow_mountain_mat(name: str = "Mat_Himalayan_Peaks") -> bpy.types.Material:
    """Height-blended dark slate mountain rock & warm late-afternoon snow caps."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.78)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.5
    ns.inputs["Detail"].default_value = 6.0

    # Combine Object Z + noise for rugged snowline
    mul_n = nt.nodes.new("ShaderNodeMath")
    mul_n.operation = "MULTIPLY"
    mul_n.inputs[1].default_value = 0.35
    add_z = nt.nodes.new("ShaderNodeMath")
    add_z.operation = "ADD"

    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mul_n.inputs[0])
    nt.links.new(sep.outputs["Z"], add_z.inputs[0])
    nt.links.new(mul_n.outputs["Value"], add_z.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.09, 0.08, 0.08, 1.0)    # dark slate slope
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (0.98, 0.90, 0.80, 1.0)    # sunlit warm snow
    mid = ramp.color_ramp.elements.new(0.48)
    mid.color = (0.28, 0.22, 0.18, 1.0)                            # timber/scree transition
    nt.links.new(add_z.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_himalayan_range(mat: bpy.types.Material, coll: bpy.types.Collection) -> None:
    """Create multi-plane jagged snow-capped Himalayan ridges framing the valley."""
    rng = random.Random(1601)
    for idx, (rx, ry, rz, w, d, h, seed_off) in enumerate((
        (0.0, 145.0, -14.0, 220.0, 58.0, 56.0, 1.0),
        (-58.0, 118.0, -14.0, 130.0, 48.0, 44.0, 2.3),
        (58.0, 120.0, -14.0, 130.0, 48.0, 46.0, 3.7),
    )):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=42, y_subdivisions=22, size=1.0, location=(rx, ry, rz))
        ridge = bpy.context.active_object
        ridge.name = f"Himalayan_Ridge_{idx:02d}"
        bm = bmesh.new()
        bm.from_mesh(ridge.data)
        for v in bm.verts:
            u = v.co.x
            w_y = v.co.y
            env = max(0.0, 1.0 - abs(w_y * 2.0)) ** 1.35
            peak = (
                abs(math.sin(u * 6.5 + seed_off)) * 0.65
                + abs(math.cos(u * 13.0 - w_y * 5.0 + seed_off)) * 0.35
            )
            z = (peak * h * env) + rng.uniform(-0.8, 0.8) * env
            v.co = Vector((u * w, w_y * d, z))
        bm.normal_update()
        bm.to_mesh(ridge.data)
        bm.free()
        ridge.data.materials.append(mat)
        scene_kit.link_to(ridge, coll)


def _build_curved_roof(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    width: float,
    depth: float,
    height: float,
    roof_mat: bpy.types.Material,
    wall_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a dark Himalayan/East-Asian curved-eave tiled pavilion roof & timber base."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    # Timber pavilion lower walls
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -height * 0.55))
    body = bpy.context.active_object
    body.name = f"{name}_Walls"
    body.scale = (width * 0.78, depth * 0.76, height * 0.9)
    body.data.materials.append(wall_mat)
    scene_kit.link_to(body, coll)
    body.parent = root

    # Sweeping upturned gable roof mesh
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=12, size=1.0, location=(0.0, 0.0, 0.0))
    roof = bpy.context.active_object
    roof.name = f"{name}_Tiles"
    bm = bmesh.new()
    bm.from_mesh(roof.data)
    for v in bm.verts:
        ux = v.co.x
        vy = v.co.y
        ridge_drop = (abs(vy * 2.0) ** 1.35) * height * 0.72
        eave_curl = (abs(ux * 2.0) ** 2.6) * height * 0.28 + (abs(vy * 2.0) ** 2.2) * height * 0.14
        tile_rib = math.sin(ux * 34.0) * 0.035
        v.co = Vector((ux * width, vy * depth, height * 0.65 - ridge_drop + eave_curl + tile_rib))
    bm.normal_update()
    bm.to_mesh(roof.data)
    bm.free()
    roof.data.materials.append(roof_mat)
    scene_kit.link_to(roof, coll)
    roof.parent = root
    return root


def _build_autumn_valley_town(
    ground_mat: bpy.types.Material,
    roof_mat: bpy.types.Material,
    wall_mat: bpy.types.Material,
    autumn_mats: list[bpy.types.Material],
    coll: bpy.types.Collection,
) -> None:
    """Create the sloping autumn valley floor, clustered tiled town roofs, and golden-crimson trees."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=160.0, location=(0.0, 56.0, -14.5))
    floor = bpy.context.active_object
    floor.name = "Autumn_Valley_Floor"
    bm = bmesh.new()
    bm.from_mesh(floor.data)
    for v in bm.verts:
        v.co.z = math.sin(v.co.x * 0.08) * 1.6 + max(0.0, (v.co.y - 45.0) * 0.06)
    bm.normal_update()
    bm.to_mesh(floor.data)
    bm.free()
    floor.data.materials.append(ground_mat)
    scene_kit.link_to(floor, coll)

    rng = random.Random(1602)
    # Valley town pavilion roofs below foreground terrace
    for idx in range(18):
        hx = rng.uniform(-34.0, 34.0)
        hy = rng.uniform(22.0, 74.0)
        hz = -12.8 + max(0.0, (hy - 45.0) * 0.05)
        _build_curved_roof(
            f"Town_Roof_{idx:02d}",
            loc=(hx, hy, hz),
            rot_deg=(0.0, 0.0, rng.uniform(-22.0, 22.0)),
            width=rng.uniform(5.2, 8.6),
            depth=rng.uniform(4.2, 6.5),
            height=rng.uniform(1.8, 2.8),
            roof_mat=roof_mat,
            wall_mat=wall_mat,
            coll=coll,
        )

    # Autumn tree clusters (burnt orange, gold, crimson, olive)
    for idx in range(42):
        tx = rng.uniform(-44.0, 44.0)
        ty = rng.uniform(14.0, 82.0)
        tz = -13.2 + max(0.0, (ty - 45.0) * 0.05)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(1.6, 3.2), location=(tx, ty, tz + 1.8))
        tree = bpy.context.active_object
        tree.name = f"Autumn_Tree_{idx:02d}"
        tree.scale = (rng.uniform(0.9, 1.3), rng.uniform(0.9, 1.3), rng.uniform(0.75, 1.15))
        tree.data.materials.append(autumn_mats[idx % len(autumn_mats)])
        scene_kit.link_to(tree, coll)


def _build_crimson_war_flag(
    name: str,
    loc: tuple[float, float, float],
    pole_mat: bpy.types.Material,
    flag_mat: bpy.types.Material,
    frames: int,
    phase: float,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a tall wooden flag pole with a fluttering crimson banner."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.045, depth=4.6, location=(0.0, 0.0, 2.3))
    pole = bpy.context.active_object
    pole.name = f"{name}_Pole"
    pole.data.materials.append(pole_mat)
    scene_kit.link_to(pole, coll)
    pole.parent = root

    bm = bmesh.new()
    rows, cols = 8, 4
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        x = t * 1.95
        y = math.sin(t * math.pi * 2.2 + phase) * 0.16
        half_h = 0.56 * (1.0 - 0.35 * t)
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((x, y, 4.0 + u * 2.0 * half_h - t * 0.18)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_ClothMesh")
    bm.to_mesh(mesh)
    bm.free()

    cloth = bpy.data.objects.new(f"{name}_Cloth", mesh)
    bpy.context.scene.collection.objects.link(cloth)
    scene_kit.link_to(cloth, coll)
    cloth.parent = root
    cloth.data.materials.append(flag_mat)

    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        cloth.rotation_euler = Euler((math.radians(5.0 * math.sin(idx * 1.4 + phase)), 0.0, math.radians(12.0 * math.cos(idx * 1.2 + phase))), "XYZ")
        cloth.keyframe_insert("rotation_euler", frame=f)
    return root


def _build_mythic_bird(
    crimson_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    beak_mat: bpy.types.Material,
    eye_mat: bpy.types.Material,
    frames: int,
    hero_frame: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build the colossal golden-crimson feathered mythic bird with articulated U-curve wings."""
    root = bpy.data.objects.new("Mythic_Garuda_Bird", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Torso & white-gold breast core (smooth shaded)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(0.0, 0.0, 0.0))
    torso = bpy.context.active_object
    torso.name = "Bird_Torso"
    torso.scale = (0.95, 1.15, 1.50)
    torso.data.materials.append(crimson_mat)
    for p in torso.data.polygons:
        p.use_smooth = True
    scene_kit.link_to(torso, coll)
    torso.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.82, location=(0.0, -0.42, -0.15))
    breast = bpy.context.active_object
    breast.name = "Bird_Gold_Breast"
    breast.scale = (0.92, 0.72, 1.20)
    breast.data.materials.append(gold_mat)
    for p in breast.data.polygons:
        p.use_smooth = True
    scene_kit.link_to(breast, coll)
    breast.parent = root

    # Arched neck, head, golden crest plumes, and dark hooked beak pitched forward toward camera
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.38, depth=1.5, location=(0.0, -0.22, 1.85), rotation=(math.radians(24.0), 0.0, 0.0))
    neck = bpy.context.active_object
    neck.name = "Bird_Neck"
    neck.data.materials.append(crimson_mat)
    for p in neck.data.polygons:
        p.use_smooth = True
    scene_kit.link_to(neck, coll)
    neck.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.50, location=(0.0, -0.52, 2.65))
    head = bpy.context.active_object
    head.name = "Bird_Head"
    head.scale = (0.85, 1.15, 0.96)
    head.data.materials.append(crimson_mat)
    for p in head.data.polygons:
        p.use_smooth = True
    scene_kit.link_to(head, coll)
    head.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.22, radius2=0.015, depth=1.05, location=(0.0, -1.18, 2.52), rotation=(math.radians(-102.0), 0.0, 0.0))
    beak = bpy.context.active_object
    beak.name = "Bird_Beak"
    beak.data.materials.append(beak_mat)
    scene_kit.link_to(beak, coll)
    beak.parent = root

    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.09, location=(side * 0.30, -0.92, 2.74))
        eye = bpy.context.active_object
        eye.name = f"Bird_Eye_{side:+.0f}"
        eye.data.materials.append(eye_mat)
        scene_kit.link_to(eye, coll)
        eye.parent = root

    # Crown crest feathers
    for idx, (cx, cy, cz, pitch, yaw) in enumerate((
        (0.0, -0.22, 3.45, -14.0, 0.0),
        (-0.22, -0.08, 3.35, -20.0, -18.0),
        (0.22, -0.08, 3.35, -20.0, 18.0),
        (0.0, 0.08, 3.25, -34.0, 0.0),
    )):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.14, radius2=0.015, depth=1.25, location=(cx, cy, cz), rotation=(math.radians(pitch), 0.0, math.radians(yaw)))
        cr = bpy.context.active_object
        cr.name = f"Bird_Crest_{idx}"
        cr.data.materials.append(gold_mat)
        scene_kit.link_to(cr, coll)
        cr.parent = root

    def _make_tapered_feather_mesh(m_name: str, width: float, length: float) -> bpy.types.Mesh:
        bm = bmesh.new()
        segs = 6
        verts_l, verts_c, verts_r = [], [], []
        for s in range(segs):
            t = s / (segs - 1)
            z = (t - 0.35) * length
            w = width * math.sin(max(0.04, t) * math.pi * 0.92) * (1.0 - 0.45 * t)
            y_camber = math.sin(t * math.pi) * 0.08
            verts_l.append(bm.verts.new((-w, y_camber, z)))
            verts_c.append(bm.verts.new((0.0, y_camber - 0.04, z)))
            verts_r.append(bm.verts.new((w, y_camber, z)))
        for s in range(segs - 1):
            bm.faces.new((verts_l[s], verts_c[s], verts_c[s + 1], verts_l[s + 1]))
            bm.faces.new((verts_c[s], verts_r[s], verts_r[s + 1], verts_c[s + 1]))
        bm.normal_update()
        m = bpy.data.meshes.new(m_name)
        bm.to_mesh(m)
        bm.free()
        return m

    # Articulated U-curve feathered wings (crimson primaries + golden tips)
    for side in (-1.0, 1.0):
        wing_root = bpy.data.objects.new(f"Bird_Wing_{'L' if side < 0 else 'R'}", None)
        bpy.context.scene.collection.objects.link(wing_root)
        scene_kit.link_to(wing_root, coll)
        wing_root.parent = root
        wing_root.location = (side * 0.72, 0.05, 0.88)

        num_feathers = 15
        for i in range(num_feathers):
            t = i / (num_feathers - 1)
            arc_x = side * (0.55 + t * 5.2)
            arc_z = (t ** 1.75) * 4.6 - 0.45 * (1.0 - t)
            f_len = 2.6 + t * 2.5
            f_rot_y = side * (86.0 - t * 66.0)

            f_mesh = _make_tapered_feather_mesh(f"FeatherMesh_{side:+.0f}_{i:02d}", 0.28 + 0.08 * t, f_len)
            feather = bpy.data.objects.new(f"Bird_Feather_{'L' if side < 0 else 'R'}_{i:02d}", f_mesh)
            bpy.context.scene.collection.objects.link(feather)
            feather.location = (arc_x * 0.56, 0.08 * t, arc_z * 0.56)
            feather.rotation_euler = Euler((math.radians(-6.0), math.radians(-f_rot_y), math.radians(side * t * 14.0)), "XYZ")
            feather.data.materials.append(crimson_mat if i < 10 else gold_mat)
            scene_kit.link_to(feather, coll)
            feather.parent = wing_root

        # Wing-spread animation: folded low -> sweeping open into centered U-curve at hero_frame
        wing_keys = [
            (1,                          (0.0, side * 38.0, 0.0)),
            (max(2, round(frames * 0.36)), (0.0, side * 28.0, 0.0)),
            (hero_frame,                 (0.0, side * -6.0, 0.0)),
            (frames,                     (0.0, side * -12.0, 0.0)),
        ]
        for f, rdeg in wing_keys:
            fc = max(1, min(frames, f))
            wing_root.rotation_euler = Euler(tuple(math.radians(a) for a in rdeg), "XYZ")
            wing_root.keyframe_insert("rotation_euler", frame=fc)

    # Splayed golden tail plumes fanning downward
    for i in range(7):
        u = (i / 6.0) - 0.5
        t_mesh = _make_tapered_feather_mesh(f"TailFeatherMesh_{i:02d}", 0.24, 3.4 - abs(u) * 1.1)
        tail = bpy.data.objects.new(f"Bird_Tail_Plume_{i:02d}", t_mesh)
        bpy.context.scene.collection.objects.link(tail)
        tail.location = (u * 2.1, 0.32, -2.35)
        tail.rotation_euler = Euler((math.radians(14.0), math.radians(-u * 34.0), 0.0), "XYZ")
        tail.data.materials.append(gold_mat if i % 2 == 0 else crimson_mat)
        scene_kit.link_to(tail, coll)
        tail.parent = root

    return root


def _build_f3_neon_impact_plate(
    plate_center: tuple[float, float, float],
    frames: int,
    f_cut: int,
    coll: bpy.types.Collection,
) -> None:
    """Build the F3 pitch-black graphic impact cut with glowing red-white scribbled U-wing outlines."""
    cx, cy, cz = plate_center

    # Pitch-black unlit background wall & enclosing shell so zero world/sun light leaks in
    black_mat = scene_kit.make_emissive_mat("Mat_Impact_PitchBlack", (0.0, 0.0, 0.0, 1.0), strength=0.0)
    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(cx, cy + 4.0, cz), rotation=(math.radians(90.0), 0.0, 0.0))
    wall = bpy.context.active_object
    wall.name = "F3_PitchBlack_Backdrop"
    wall.data.materials.append(black_mat)
    scene_kit.link_to(wall, coll)

    mat_neon_red = scene_kit.make_emissive_mat("Mat_Impact_NeonRed", (1.0, 0.04, 0.08, 1.0), strength=22.0)
    mat_neon_white = scene_kit.make_emissive_mat("Mat_Impact_NeonWhite", (1.0, 0.96, 0.94, 1.0), strength=26.0)
    mat_neon_gold = scene_kit.make_emissive_mat("Mat_Impact_NeonGold", (1.0, 0.62, 0.08, 1.0), strength=16.0)

    outline_root = bpy.data.objects.new("F3_Neon_Outline_Root", None)
    bpy.context.scene.collection.objects.link(outline_root)
    scene_kit.link_to(outline_root, coll)
    outline_root.location = (cx, cy, cz)

    rng = random.Random(1699)

    def _add_scribble_curve(name: str, pts: list[tuple[float, float, float]], rad: float, mat: bpy.types.Material) -> None:
        curve = bpy.data.curves.new(name, "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = rad
        curve.bevel_resolution = 2
        sp = curve.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts):
            p.co = (co[0], co[1], co[2], 1.0)
        obj = bpy.data.objects.new(name, curve)
        bpy.context.scene.collection.objects.link(obj)
        curve.materials.append(mat)
        scene_kit.link_to(obj, coll)
        obj.parent = outline_root

    # U-curve wing silhouettes (left & right layered red + white scribbled strokes)
    for side in (-1.0, 1.0):
        for layer, (mat_u, rad, jit) in enumerate(((mat_neon_red, 0.09, 0.14), (mat_neon_white, 0.055, 0.08), (mat_neon_gold, 0.04, 0.18))):
            pts = []
            for k in range(14):
                t = k / 13.0
                px = side * (0.7 + t * 5.8) + rng.uniform(-jit, jit)
                pz = -0.3 + (t ** 1.6) * 5.6 + rng.uniform(-jit, jit)
                pts.append((px, -0.05 * layer, pz))
            # Return along underside of wing feathers
            for k in range(11, -1, -1):
                t = k / 11.0
                px = side * (0.7 + t * 5.6) + rng.uniform(-jit, jit)
                pz = -1.35 + (t ** 1.55) * 4.8 + rng.uniform(-jit, jit)
                pts.append((px, -0.05 * layer, pz))
            _add_scribble_curve(f"F3_Wing_{side:+.0f}_{layer}", pts, rad, mat_u)

    # Central head/crest & splayed tail strokes
    _add_scribble_curve(
        "F3_Head_Crest",
        [(-0.5, -0.04, 1.1), (-0.7, -0.04, 2.8), (0.0, -0.04, 4.1), (0.7, -0.04, 2.8), (0.5, -0.04, 1.1), (0.0, -0.04, 0.4)],
        0.075,
        mat_neon_white,
    )
    for i in range(6):
        u = (i / 5.0) - 0.5
        _add_scribble_curve(
            f"F3_Tail_Stroke_{i}",
            [(u * 0.6, -0.06, -0.8), (u * 1.9, -0.06, -2.5), (u * 2.7, -0.06, -4.3)],
            0.065,
            mat_neon_red if i % 2 == 0 else mat_neon_white,
        )

    # Rapid hand-drawn jitter across the impact cut frames
    for f in range(f_cut, frames + 1):
        outline_root.location = (cx + rng.uniform(-0.14, 0.14), cy, cz + rng.uniform(-0.14, 0.14))
        outline_root.rotation_euler = Euler((0.0, math.radians(rng.uniform(-2.5, 2.5)), 0.0), "XYZ")
        outline_root.keyframe_insert("location", frame=f)
        outline_root.keyframe_insert("rotation_euler", frame=f)


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.10

    col_env = scene_kit.make_collection("REF0016_Himalaya_Town")
    col_roof = scene_kit.make_collection("REF0016_Foreground_Roof")
    col_bird = scene_kit.make_collection("REF0016_Mythic_Bird")
    col_fx = scene_kit.make_collection("REF0016_Leaves_Embers")
    col_lit = scene_kit.make_collection("REF0016_Cam_Lights")

    hero_frame = max(1, min(frames, round(frames * 0.66)))
    f_cut = max(hero_frame + 2, frames - max(3, frames // 8))

    # Warm cream & golden late-afternoon sky (rich contrast so mountain peaks silhouette clearly)
    scene_kit.setup_world_sky(
        horizon_col=(0.82, 0.62, 0.42, 1.0),
        mid_col=(0.56, 0.50, 0.46, 1.0),
        zenith_col=(0.24, 0.30, 0.42, 1.0),
        strength=0.92,
        sun_dir=(-0.22, 0.92, 0.26),
        sun_col=(1.0, 0.84, 0.52, 1.0),
        sun_glow_power=22.0,
    )

    mat_mountain = _make_snow_mountain_mat("Mat_Himalayan_Peaks")
    mat_ground = scene_kit.make_painterly_mat(
        "Mat_Autumn_Valley",
        dark_col=(0.10, 0.08, 0.04, 1.0),
        mid_col=(0.24, 0.16, 0.07, 1.0),
        bright_col=(0.48, 0.28, 0.10, 1.0),
        roughness=0.88,
    )
    mat_roof = scene_kit.make_painterly_mat(
        "Mat_Dark_Tiles",
        dark_col=(0.03, 0.035, 0.04, 1.0),
        mid_col=(0.08, 0.09, 0.10, 1.0),
        bright_col=(0.18, 0.16, 0.14, 1.0),
        roughness=0.62,
        bump_strength=0.35,
    )
    mat_wall = scene_kit.make_painterly_mat(
        "Mat_Timber_Wall",
        dark_col=(0.05, 0.03, 0.02, 1.0),
        mid_col=(0.14, 0.08, 0.05, 1.0),
        bright_col=(0.24, 0.15, 0.09, 1.0),
        roughness=0.78,
    )
    mat_autumn_orange = scene_kit.make_painterly_mat(
        "Mat_Autumn_Orange",
        (0.28, 0.07, 0.02, 1.0),
        (0.74, 0.24, 0.04, 1.0),
        (0.96, 0.54, 0.12, 1.0),
        roughness=0.74,
    )
    mat_autumn_gold = scene_kit.make_painterly_mat(
        "Mat_Autumn_Gold",
        (0.30, 0.14, 0.02, 1.0),
        (0.78, 0.46, 0.08, 1.0),
        (0.98, 0.78, 0.22, 1.0),
        roughness=0.72,
    )
    mat_autumn_olive = scene_kit.make_painterly_mat(
        "Mat_Autumn_Olive",
        (0.08, 0.10, 0.04, 1.0),
        (0.20, 0.24, 0.09, 1.0),
        (0.42, 0.40, 0.16, 1.0),
        roughness=0.80,
    )
    mat_crimson_flag = scene_kit.make_painterly_mat(
        "Mat_Crimson_WarFlag",
        (0.28, 0.015, 0.02, 1.0),
        (0.72, 0.06, 0.05, 1.0),
        (0.95, 0.22, 0.10, 1.0),
        roughness=0.48,
    )
    mat_bird_crimson = scene_kit.make_painterly_mat(
        "Mat_Garuda_Crimson",
        (0.22, 0.02, 0.02, 1.0),
        (0.74, 0.08, 0.05, 1.0),
        (0.98, 0.28, 0.10, 1.0),
        roughness=0.38,
    )
    mat_bird_gold = scene_kit.make_painterly_mat(
        "Mat_Garuda_Gold",
        (0.32, 0.16, 0.02, 1.0),
        (0.86, 0.56, 0.12, 1.0),
        (1.0, 0.88, 0.36, 1.0),
        roughness=0.30,
        metallic=0.35,
    )
    mat_beak = scene_kit.make_flat_mat("Mat_Bird_Beak", (0.04, 0.035, 0.04, 1.0), roughness=0.32)
    mat_eye = scene_kit.make_emissive_mat("Mat_Bird_Eye", (1.0, 0.86, 0.25, 1.0), strength=6.0)
    mat_ember = scene_kit.make_emissive_mat("Mat_Wing_Embers", (1.0, 0.48, 0.10, 1.0), strength=14.0)

    # 1. Himalayan Mountain Range + Autumn Valley Town
    _build_himalayan_range(mat_mountain, col_env)
    _build_autumn_valley_town(mat_ground, mat_roof, mat_wall, [mat_autumn_orange, mat_autumn_gold, mat_autumn_olive], col_env)

    # 2. Foreground Curved Rooftop Terrace + 4 Fluttering Crimson Flags (F1 & F2 foreground)
    _build_curved_roof(
        "Foreground_Pavilion_Roof",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        width=18.0,
        depth=11.0,
        height=2.2,
        roof_mat=mat_roof,
        wall_mat=mat_wall,
        coll=col_roof,
    )
    for idx, fx in enumerate((-6.4, -2.2, 2.2, 6.4)):
        _build_crimson_war_flag(
            f"Roof_Crimson_Flag_{idx}",
            loc=(fx, 3.8, 0.4),
            pole_mat=mat_wall,
            flag_mat=mat_crimson_flag,
            frames=frames,
            phase=idx * 1.1,
            coll=col_roof,
        )

    # 3. Colossal Golden-Crimson Feathered Bird rising from rooftop ridge (F2)
    bird = _build_mythic_bird(mat_bird_crimson, mat_bird_gold, mat_beak, mat_eye, frames, hero_frame, col_bird)
    bird_keys = [
        (1,                          (0.0, 8.2, -1.5), (8.0, 0.0, 0.0)),
        (max(2, round(frames * 0.34)), (0.0, 7.6,  1.8), (4.0, 0.0, 0.0)),
        (hero_frame,                 (0.0, 6.8,  5.6), (-6.0, 0.0, 0.0)),
        (frames,                     (0.0, 6.4,  6.4), (-8.0, 0.0, 0.0)),
    ]
    for f, bloc, brot in bird_keys:
        fc = max(1, min(frames, f))
        bird.location = bloc
        bird.rotation_euler = Euler(tuple(math.radians(a) for a in brot), "XYZ")
        bird.keyframe_insert("location", frame=fc)
        bird.keyframe_insert("rotation_euler", frame=fc)

    # 4. Golden Late-Afternoon Raking Sunlight + Wing Backlight + Autumn Mist & Sparks
    scene_kit.add_sun(
        "LateAfternoon_Raking_Sun",
        rot_deg=(68.0, -14.0, 162.0),
        energy=6.2,
        color=(1.0, 0.80, 0.48),
        angle_deg=3.5,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Bird_Heavenly_Backlight",
        loc=(0.0, 12.5, 9.2),
        target=(0.0, 6.8, 5.2),
        energy=4200.0,
        size=8.0,
        color=(1.0, 0.72, 0.34),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Rooftop_Warm_Bounce",
        loc=(0.0, -3.5, 1.8),
        target=(0.0, 6.8, 5.4),
        energy=1100.0,
        size=5.0,
        color=(1.0, 0.56, 0.24),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        name="Autumn_Valley_Mist",
        loc=(0.0, 58.0, 4.0),
        scale=(90.0, 110.0, 36.0),
        density=0.0042,
        color=(0.92, 0.78, 0.56, 1.0),
        anisotropy=0.68,
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Drifting_Autumn_Leaves",
        count=55,
        origin_box=((-8.0, 8.0), (-2.0, 12.0), (1.0, 9.0)),
        vel_range=((0.6, 1.8), (-0.4, 0.4), (-0.6, 0.3)),
        radius=0.065,
        mat=mat_autumn_orange,
        frames=frames,
        seed=1616,
        streak_scale=(1.4, 0.7, 0.25),
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Garuda_Sparks",
        count=75,
        origin_box=((-6.5, 6.5), (4.5, 9.5), (1.5, 9.5)),
        vel_range=((-0.8, 0.8), (-0.6, 0.2), (0.8, 2.4)),
        radius=0.038,
        mat=mat_ember,
        frames=frames,
        seed=1632,
        streak_scale=(0.6, 0.6, 2.2),
        coll=col_fx,
    )

    # 5. F3 Graphic Impact Cut Plate at (0, -220, 0)
    impact_center = (0.0, -220.0, 0.0)
    _build_f3_neon_impact_plate(impact_center, frames, f_cut, col_fx)

    # 6. Camera: F1 Panoramic Rooftop Push -> F2 Worm's-Eye Bird Reveal -> F3 Smash Cut
    cam_data = bpy.data.cameras.new("Ref0016_Epic_Cam")
    cam_data.lens = 24.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 600.0
    cam_data.dof.use_dof = False

    cam = bpy.data.objects.new("Ref0016_Epic_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    f2_end = max(2, f_cut - 1)
    cam_pts = [
        Vector((0.0, -7.2, 6.6)),    # F1: High rooftop vista overlooking 4 crimson flags, autumn town & snow peaks
        Vector((0.0, -4.4, 4.8)),    # Sweeping push across the tiled eaves
        Vector((0.0, -2.6, 1.85)),   # Descending onto rooftop edge for worm's-eye reveal
        Vector((0.0, -2.2, 1.55)),   # F2 (hero_frame): Steep worm's-eye upward angle on U-curve wingspan
        Vector((0.0, -2.0, 1.50)),   # Hold F2 end before smash cut
    ]
    tgt_pts = [
        Vector((0.0, 42.0, -1.5)),   # F1: Panoramic valley & Himalayan snow peaks
        Vector((0.0, 26.0, 1.8)),
        Vector((0.0, 6.8, 4.6)),
        Vector((0.0, 6.8, 5.4)),     # F2: Centered on Garuda's U-curve wingspan
        Vector((0.0, 6.8, 5.6)),
    ]

    for f in range(1, f2_end + 1):
        t = (f - 1) / max(1, f2_end - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    # Abrupt smash cut to F3 pitch-black neon impact silhouette for final frames
    for f in range(f_cut, frames + 1):
        cam.location = (0.0, impact_center[1] - 12.5, impact_center[2] + 0.4)
        cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    return hero_frame
