"""Bespoke Blender scene module for CON-0015: Night Camp Banner-Raise Crane (S6E14).

Based on REF-0005_De1pbGyBURN.jpg & CON-0015 manifest spec:
- Elevated circular sacred pavilion on Kurukshetra Ridge with inlaid Surya mandala
  floor, ringed colonnade arches, carved stone balustrade parapet, and flanking
  glowing `Urli` fire-pots.
- Vast lower Kurukshetra night camp valley (`z = -10.5m`) populated with lit
  `SM_krk_war_tent` arrays, parked `SM_krk_arjuna_chariot` & `SM_krk_bhishma_chariot`,
  hundreds of flickering camp fire-pots, and rising embers.
- Hero (`arjuna`) with billowing crimson-gold cloak executes an athletic sprint-to-halt
  into a powerful overhead hoist of the towering Kapi-Dhvaja war-standard
  (`SM_krk_ape_banner` + animated cloth pennant) at `hero_frame`.
- Smooth 24mm Catmull-Rom orbital crane + pitch transition circling the banner hoist
  before rising over the pavilion balustrade to reveal the glowing night camp valley.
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


def _make_ridge_mandala_mat(name: str = "Mat_Ridge_Mandala") -> bpy.types.Material:
    """Concentric radial stone mandala inlay for the sacred ridge pavilion floor."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.42)
    scene_kit._set_bsdf(bsdf, "Metallic", 0.14)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    vlen = nt.nodes.new("ShaderNodeVectorMath")
    vlen.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], vlen.inputs[0])

    mul_r = nt.nodes.new("ShaderNodeMath")
    mul_r.operation = "MULTIPLY"
    mul_r.inputs[1].default_value = 2.4
    sin_r = nt.nodes.new("ShaderNodeMath")
    sin_r.operation = "SINE"
    nt.links.new(vlen.outputs["Value"], mul_r.inputs[0])
    nt.links.new(mul_r.outputs["Value"], sin_r.inputs[0])

    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "RADIAL"
    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    mul_a.inputs[1].default_value = 12.0 * math.tau
    cos_a = nt.nodes.new("ShaderNodeMath")
    cos_a.operation = "COSINE"
    nt.links.new(tc.outputs["Object"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], mul_a.inputs[0])
    nt.links.new(mul_a.outputs["Value"], cos_a.inputs[0])

    mul_p = nt.nodes.new("ShaderNodeMath")
    mul_p.operation = "MULTIPLY"
    nt.links.new(sin_r.outputs["Value"], mul_p.inputs[0])
    nt.links.new(cos_a.outputs["Value"], mul_p.inputs[1])

    m01 = nt.nodes.new("ShaderNodeMapRange")
    m01.inputs["From Min"].default_value = -1.0
    m01.inputs["From Max"].default_value = 1.0
    nt.links.new(mul_p.outputs["Value"], m01.inputs["Value"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.04, 0.045, 0.08, 1.0)
    ramp.color_ramp.elements[1].position = 0.88
    ramp.color_ramp.elements[1].color = (0.52, 0.34, 0.12, 1.0)
    mid = ramp.color_ramp.elements.new(0.52)
    mid.color = (0.16, 0.07, 0.05, 1.0)
    nt.links.new(m01.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 18.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.25
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_sacred_pavilion(
    radius: float,
    stone_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    floor_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build the circular sacred ridge pavilion, ringed colonnade, and balustrade."""
    # Cliff-edge circular stone drum & inlaid mandala floor
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=12.0, location=(0.0, 0.0, -6.0))
    drum = bpy.context.active_object
    drum.name = "Pavilion_Ridge_Drum"
    drum.data.materials.append(stone_mat)
    scene_kit.link_to(drum, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=80, radius=radius - 0.5, depth=0.05, location=(0.0, 0.0, 0.02))
    floor = bpy.context.active_object
    floor.name = "Pavilion_Mandala_Floor"
    floor.data.materials.append(floor_mat)
    scene_kit.link_to(floor, coll)

    # Central stepped stone banner socket plinth
    for idx, (r, h, z) in enumerate(((1.65, 0.22, 0.11), (1.05, 0.26, 0.34))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=h, location=(0.0, 0.6, z))
        step = bpy.context.active_object
        step.name = f"Banner_Socket_Step_{idx}"
        step.data.materials.append(stone_mat if idx == 0 else gold_mat)
        scene_kit.link_to(step, coll)

    # Curved open-baluster stone balustrade overlooking the front/right camp valley
    bal_r = radius - 0.45
    segs = 26
    a_start, a_end = math.radians(-165.0), math.radians(15.0)
    step_a = (a_end - a_start) / segs
    for i in range(segs):
        am = a_start + (i + 0.5) * step_a
        bx, by = math.cos(am) * bal_r, math.sin(am) * bal_r
        seg_w = bal_r * abs(step_a) * 1.04
        for zc, hs in ((0.16, 0.32), (0.98, 0.16)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, zc))
            rail = bpy.context.active_object
            rail.name = f"Balustrade_Rail_{i:02d}_{zc:.1f}"
            rail.scale = (0.34, seg_w, hs)
            rail.rotation_euler = Euler((0.0, 0.0, am), "XYZ")
            rail.data.materials.append(stone_mat)
            scene_kit.link_to(rail, coll)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=0.62, location=(bx, by, 0.61))
        post = bpy.context.active_object
        post.name = f"Balustrade_Post_{i:02d}"
        post.data.materials.append(stone_mat)
        scene_kit.link_to(post, coll)

    # Ringed colonnade piers framing the rear sacred pavilion arc (angles 28..162 deg)
    col_r = radius - 1.1
    pillar_angles = [32.0, 52.0, 72.0, 108.0, 128.0, 148.0, 168.0]
    for idx, deg in enumerate(pillar_angles):
        ang = math.radians(deg)
        px, py = math.cos(ang) * col_r, math.sin(ang) * col_r
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.42, depth=7.2, location=(px, py, 3.6))
        pil = bpy.context.active_object
        pil.name = f"Pavilion_Pillar_{idx:02d}"
        pil.data.materials.append(stone_mat)
        scene_kit.link_to(pil, coll)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, 7.35))
        cap = bpy.context.active_object
        cap.name = f"Pavilion_Capital_{idx:02d}"
        cap.scale = (1.15, 1.15, 0.45)
        cap.rotation_euler = Euler((0.0, 0.0, ang), "XYZ")
        cap.data.materials.append(gold_mat)
        scene_kit.link_to(cap, coll)

    # Curved overhead pavilion ring beam connecting rear colonnade piers
    bpy.ops.mesh.primitive_torus_add(
        major_radius=col_r,
        minor_radius=0.38,
        major_segments=64,
        minor_segments=8,
        location=(0.0, 0.0, 7.75),
    )
    ring = bpy.context.active_object
    ring.name = "Pavilion_Crown_Ring"
    ring.data.materials.append(stone_mat)
    scene_kit.link_to(ring, coll)

    # Flanking glowing `Urli` fire-pots + blazing ember beds along the sacred dais
    ember_mat = scene_kit.make_emissive_mat("Mat_Urli_EmberBed", (1.0, 0.42, 0.06, 1.0), strength=10.0)
    for idx, (ux, uy) in enumerate(((-4.2, 2.2), (4.2, 2.2), (-5.8, -3.2), (5.8, -3.2))):
        scene_kit.import_mesh(
            "Urli",
            f"Pavilion_FirePot_{idx:02d}",
            loc=(ux, uy, 0.0),
            rot_deg=(0.0, 0.0, idx * 45.0),
            target_height=0.95,
            mat=gold_mat,
            coll=coll,
        )
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.45, location=(ux, uy, 0.72))
        fire_bed = bpy.context.active_object
        fire_bed.name = f"Pavilion_FireBed_{idx:02d}"
        fire_bed.scale = (1.0, 1.0, 0.45)
        fire_bed.data.materials.append(ember_mat)
        scene_kit.link_to(fire_bed, coll)


def _build_night_camp_valley(
    plaza_z: float,
    ground_mat: bpy.types.Material,
    tent_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Populate the vast Kurukshetra night valley below the ridge with tents, chariots, and fire-pots."""
    # Undulating lower battlefield plain at plaza_z
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=64, size=180.0, location=(0.0, -28.0, plaza_z))
    valley = bpy.context.active_object
    valley.name = "Kurukshetra_Camp_Valley"
    bm = bmesh.new()
    bm.from_mesh(valley.data)
    for v in bm.verts:
        dist = math.hypot(v.co.x, v.co.y + 18.0)
        rise = max(0.0, (dist - 36.0) * 0.18)
        v.co.z = rise + math.sin(v.co.x * 0.07) * math.cos(v.co.y * 0.06) * 0.85
    bm.normal_update()
    bm.to_mesh(valley.data)
    bm.free()
    valley.data.materials.append(ground_mat)
    scene_kit.link_to(valley, coll)

    # Camp tent array in curved war ranks across the valley floor
    rng = random.Random(1514)
    tent_coords = [
        (-16.0, -22.0), (-8.5, -24.0), (0.0, -25.0), (8.5, -24.0), (16.5, -21.5),
        (-21.0, -32.0), (-12.5, -34.0), (-4.0, -35.0), (4.5, -34.5), (13.0, -33.0), (21.0, -30.5),
        (-18.0, -44.0), (-9.0, -46.0), (0.0, -47.0), (9.5, -45.5), (18.5, -43.0),
    ]
    for idx, (tx, ty) in enumerate(tent_coords):
        scene_kit.import_mesh(
            "SM_krk_war_tent",
            f"Camp_Tent_{idx:02d}",
            loc=(tx, ty, plaza_z),
            rot_deg=(0.0, 0.0, rng.uniform(-25.0, 25.0)),
            target_height=rng.uniform(3.4, 4.4),
            mat=tent_mat,
            coll=coll,
        )

    # Parked war chariots & distant camp war-drums/standards
    scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "Camp_Chariot_A",
        loc=(-10.5, -18.5, plaza_z),
        rot_deg=(0.0, 0.0, 28.0),
        target_height=4.2,
        coll=coll,
    )
    scene_kit.import_mesh(
        "SM_krk_bhishma_chariot",
        "Camp_Chariot_B",
        loc=(11.0, -19.0, plaza_z),
        rot_deg=(0.0, 0.0, -32.0),
        target_height=4.4,
        coll=coll,
    )
    scene_kit.import_mesh(
        "SM_krk_war_drum_cart",
        "Camp_War_Drum",
        loc=(2.5, -21.0, plaza_z),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=3.0,
        coll=coll,
    )

    # Dense flickering fire-pot braziers carpeting the night camp
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.22)
    proto = bpy.context.active_object
    proto.data.materials.append(flame_mat)
    flame_mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    for i in range(95):
        fx = rng.uniform(-34.0, 34.0)
        fy = rng.uniform(-58.0, -14.0)
        o = bpy.data.objects.new(f"Camp_FirePot_{i:03d}", flame_mesh)
        bpy.context.scene.collection.objects.link(o)
        scene_kit.link_to(o, coll)
        o.location = (fx, fy, plaza_z + 0.35)
        s0 = rng.uniform(0.7, 1.45)
        o.scale = (s0, s0, s0 * rng.uniform(1.2, 2.0))
        o.keyframe_insert("scale", frame=1)
        o.scale = (s0 * 1.15, s0 * 1.15, s0 * rng.uniform(1.5, 2.5))
        o.keyframe_insert("scale", frame=max(2, frames // 2))
        o.scale = (s0 * 0.9, s0 * 0.9, s0 * rng.uniform(1.1, 1.8))
        o.keyframe_insert("scale", frame=frames)

    # Key warm camp glow area lights floating above tent clusters
    for idx, (lx, ly) in enumerate(((-12.0, -26.0), (0.0, -34.0), (12.0, -25.0))):
        scene_kit.add_point_light(
            f"Camp_Warm_Pool_{idx}",
            loc=(lx, ly, plaza_z + 3.2),
            energy=3400.0,
            color=(1.0, 0.45, 0.12),
            radius=2.0,
            coll=coll,
        )


def _build_fluttering_banner_cloth(
    name: str,
    mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a long tapered crimson-gold war pennant streaming from the Kapi-dhvaja mast."""
    bm = bmesh.new()
    rows, cols = 10, 4
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        x = t * 2.15
        y = math.sin(t * math.pi * 2.0) * 0.16
        z_center = -0.35 * t
        half_h = 0.65 * (1.0 - 0.62 * t)
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((x, y, z_center + u * 2.0 * half_h)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    for idx in range(7):
        f = 1 + round((idx / 6) * (frames - 1))
        obj.rotation_euler = Euler((math.radians(6.0 * math.sin(idx * 1.4)), 0.0, math.radians(14.0 * math.cos(idx * 1.2))), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=f)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.10

    col_env = scene_kit.make_collection("CON0015_Pavilion_Valley")
    col_hero = scene_kit.make_collection("CON0015_Hero_Banner")
    col_fx = scene_kit.make_collection("CON0015_Fire_Moon")
    col_lit = scene_kit.make_collection("CON0015_Cam_Lights")

    # Deep nocturnal moonlit indigo sky with subtle fiery camp glow on low horizon
    scene_kit.setup_world_sky(
        horizon_col=(0.18, 0.08, 0.06, 1.0),
        mid_col=(0.035, 0.055, 0.14, 1.0),
        zenith_col=(0.008, 0.014, 0.045, 1.0),
        strength=0.68,
        sun_dir=(-0.25, 0.85, 0.45),
        sun_col=(0.72, 0.82, 1.0, 1.0),
        sun_glow_power=28.0,
    )

    mat_stone = scene_kit.make_painterly_mat(
        "Mat_Ridge_Stone",
        dark_col=(0.035, 0.038, 0.055, 1.0),
        mid_col=(0.11, 0.10, 0.12, 1.0),
        bright_col=(0.24, 0.21, 0.20, 1.0),
        roughness=0.76,
        bump_strength=0.34,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Standard_Gold",
        dark_col=(0.20, 0.10, 0.02, 1.0),
        mid_col=(0.72, 0.48, 0.12, 1.0),
        bright_col=(1.0, 0.86, 0.40, 1.0),
        roughness=0.28,
        metallic=0.88,
    )
    mat_ground = scene_kit.make_painterly_mat(
        "Mat_Night_Camp_Ground",
        dark_col=(0.015, 0.015, 0.022, 1.0),
        mid_col=(0.045, 0.035, 0.032, 1.0),
        bright_col=(0.11, 0.065, 0.04, 1.0),
        roughness=0.90,
    )
    mat_tent = scene_kit.make_painterly_mat(
        "Mat_Camp_Tent",
        dark_col=(0.06, 0.02, 0.025, 1.0),
        mid_col=(0.24, 0.07, 0.05, 1.0),
        bright_col=(0.55, 0.22, 0.10, 1.0),
        roughness=0.68,
        emission_col=(0.95, 0.40, 0.10, 1.0),
        emission_strength=0.35,
    )
    mat_banner_cloth = scene_kit.make_painterly_mat(
        "Mat_KapiDhvaja_Cloth",
        dark_col=(0.28, 0.02, 0.02, 1.0),
        mid_col=(0.74, 0.10, 0.05, 1.0),
        bright_col=(0.98, 0.56, 0.12, 1.0),
        roughness=0.45,
    )
    mat_flame = scene_kit.make_emissive_mat("Mat_FirePot_Flame", (1.0, 0.50, 0.10, 1.0), strength=14.0)
    mat_mandala = _make_ridge_mandala_mat("Mat_Ridge_Mandala")

    # 1. Circular Sacred Pavilion & Rear Throne Hall Backdrop
    _build_sacred_pavilion(radius=10.2, stone_mat=mat_stone, gold_mat=mat_gold, floor_mat=mat_mandala, coll=col_env)
    scene_kit.import_mesh(
        "SM_throne_hall",
        "Pavilion_Sacred_Sanctum",
        loc=(0.0, 14.0, -0.4),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=14.5,
        mat=mat_stone,
        coll=col_env,
    )

    # 2. Night Camp Valley below the Ridge
    _build_night_camp_valley(plaza_z=-10.5, ground_mat=mat_ground, tent_mat=mat_tent, flame_mat=mat_flame, frames=frames, coll=col_env)

    # 3. Hero (Arjuna) + Billowing Cape + Towering Kapi-Dhvaja Banner Hoist
    hero_frame = max(1, min(frames, round(frames * 0.54)))

    hero = scene_kit.import_hero(
        "arjuna",
        "Hero_Arjuna_StandardBearer",
        loc=(-4.6, -1.8, 0.04),
        rot_deg=(0.0, 0.0, -40.0),
        target_height=1.88,
        ground=True,
        coll=col_hero,
    )
    if hero is None:
        hero = scene_kit.import_hero(
            "arjuna_bare",
            "Hero_Arjuna_Fallback",
            loc=(-4.6, -1.8, 0.04),
            rot_deg=(0.0, 0.0, -40.0),
            target_height=1.88,
            ground=True,
            coll=col_hero,
        )

    # Sprint-to-halt into powerful hoist & triumphant plant at the socket
    if hero is not None:
        sprint_keys = [
            (1,                    (-4.6, -2.0, 0.04), (12.0, 4.0, -52.0)),   # athletic sprint
            (round(frames * 0.25), (-1.4, -0.3, 0.08), (6.0, -2.0, -22.0)),   # planting stride
            (hero_frame,           (0.0,   0.45, 0.45), (-6.0, 0.0, 12.0)),   # overhead banner hoist climax
            (round(frames * 0.78), (0.3,   0.25, 0.45), (2.0,  0.0, 18.0)),   # planted defiance
            (frames,               (0.4,   0.15, 0.45), (4.0,  0.0, 24.0)),
        ]
        for f, loc, rdeg in sprint_keys:
            fc = max(1, min(frames, f))
            hero.location = loc
            hero.rotation_euler = Euler(tuple(math.radians(a) for a in rdeg), "XYZ")
            hero.keyframe_insert("location", frame=fc)
            hero.keyframe_insert("rotation_euler", frame=fc)

    # Kapi-Dhvaja war-standard (`SM_krk_ape_banner` + flowing cloth pennant) hoisted upright
    banner_root = bpy.data.objects.new("KapiDhvaja_Standard_Root", None)
    bpy.context.scene.collection.objects.link(banner_root)
    scene_kit.link_to(banner_root, col_hero)

    ape_banner = scene_kit.import_mesh(
        "SM_krk_ape_banner",
        "KapiDhvaja_Mast",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=5.4,
        ground=True,
        mat=mat_gold,
        coll=col_hero,
    )
    if ape_banner:
        ape_banner.parent = banner_root

    pennant = _build_fluttering_banner_cloth("KapiDhvaja_Pennant", mat_banner_cloth, frames, col_hero)
    pennant.parent = banner_root
    pennant.location = (0.12, 0.0, 4.35)

    # Animate banner sweeping from diagonal sprint carry -> soaring overhead hoist -> planted upright
    banner_keys = [
        (1,                    (-4.1, -1.6, 0.85), (38.0, 32.0, -35.0)),
        (round(frames * 0.25), (-1.1, -0.1, 1.35), (22.0, 18.0, -15.0)),
        (hero_frame,           (0.28,  0.60, 1.45), (-4.0, 4.0, 0.0)),
        (round(frames * 0.72), (0.25,  0.60, 0.48), (0.0, 0.0, 0.0)),
        (frames,               (0.25,  0.60, 0.48), (0.0, 0.0, 0.0)),
    ]
    for f, loc, rdeg in banner_keys:
        fc = max(1, min(frames, f))
        banner_root.location = loc
        banner_root.rotation_euler = Euler(tuple(math.radians(a) for a in rdeg), "XYZ")
        banner_root.keyframe_insert("location", frame=fc)
        banner_root.keyframe_insert("rotation_euler", frame=fc)

    # 4. Lighting: Warm fire-pot key light + Cool Moonlit Rim
    scene_kit.add_sun(
        "Silver_Moon_Rim",
        rot_deg=(58.0, -16.0, 155.0),
        energy=2.2,
        color=(0.56, 0.72, 1.0),
        angle_deg=4.5,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Moonlit_Pavilion_Rim",
        loc=(0.0, 9.5, 8.5),
        target=(0.0, 0.5, 2.2),
        energy=2600.0,
        size=7.0,
        color=(0.48, 0.68, 1.0),
        coll=col_lit,
    )
    for idx, (fx, fy, fz) in enumerate(((-4.2, 2.2, 1.35), (4.2, 2.2, 1.35), (-5.8, -3.2, 1.35), (5.8, -3.2, 1.35))):
        scene_kit.add_point_light(
            f"FirePot_Key_{idx:02d}",
            loc=(fx, fy, fz),
            energy=680.0,
            color=(1.0, 0.52, 0.14),
            radius=0.35,
            coll=col_lit,
        )
    # Warm fire-pot hero key from lower front-left brazier
    scene_kit.add_area_light(
        "Hero_FirePot_Key",
        loc=(-3.4, -3.8, 1.2),
        target=(0.1, 0.5, 2.2),
        energy=1400.0,
        size=2.4,
        color=(1.0, 0.54, 0.16),
        coll=col_lit,
    )

    # 5. Volumetric Night Smoke & Rising Camp Embers
    scene_kit.add_volumetric_box(
        name="Night_Camp_Smoke_Vol",
        loc=(0.0, -14.0, -1.5),
        scale=(64.0, 74.0, 28.0),
        density=0.005,
        color=(0.42, 0.36, 0.55, 1.0),
        anisotropy=0.62,
        coll=col_fx,
    )
    scene_kit.add_animated_particles(
        prefix="Camp_Embers",
        count=90,
        origin_box=((-16.0, 16.0), (-34.0, 4.0), (-9.0, 5.5)),
        vel_range=((-0.3, 0.3), (-0.2, 0.2), (0.9, 2.4)),
        radius=0.04,
        mat=mat_flame,
        frames=frames,
        seed=1599,
        streak_scale=(0.8, 0.8, 1.9),
        coll=col_fx,
    )

    # 6. Smooth 24mm Orbital + Pitch Crane Camera
    cam_data = bpy.data.cameras.new("Con0015_Orbit_Cam")
    cam_data.lens = 24.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2

    cam = bpy.data.objects.new("Con0015_Orbit_Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_pts = [
        Vector((-7.8, -5.8, 1.65)),   # F1: Low pavilion sweep tracking Arjuna's sprint
        Vector((-3.8, -7.2, 1.35)),   # Orbiting around balustrade mosaic
        Vector((0.8,  -7.6, 1.50)),   # Hero_frame: Low heroic orbital frame of Kapi-Dhvaja hoist
        Vector((6.8,  -5.4, 4.40)),   # Rising orbital crane sweep clearing colonnade
        Vector((7.4,  -11.8, 8.80)),  # Pitch transition over balustrade revealing glowing night camp valley
    ]
    tgt_pts = [
        Vector((-3.2, -1.2, 1.45)),
        Vector((-0.8,  0.2, 1.85)),
        Vector((0.2,   0.6, 2.65)),   # Centered on hoisted Kapi-dhvaja & Arjuna
        Vector((0.6,  -2.2, 1.15)),
        Vector((0.0, -24.0, -6.8)),   # Pitched down into the glowing camp valley below
    ]

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(cam_pts, t)
        tgt = _catmull_rom(tgt_pts, t)
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        roll_deg = -4.0 * math.sin(t * math.pi)
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.focus_distance = max(2.0, (tgt - pos).length * 0.90)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

    return hero_frame
