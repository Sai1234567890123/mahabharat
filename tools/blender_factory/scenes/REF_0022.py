"""Bespoke scene module for REF-0022: Aerial Arrow / Shiva Tripundra / Underwater Caustics.

Matches REF-0022_DgCqAwmutAK.jpg & manifest spec:
- 2D Anime / Cel-Shaded Sakuga aesthetic using Cycles-safe LayerWeight graphic
  rim & stepped color ramps across 3 distinct mythic choreography beats:
  * F1 (1..14): Sweeping aerial high-diagonal glide past a close foreground
    red-feathered arrow tail framing three tiny warriors descending through
    sunlit golden-peach sunrise clouds above the ocean.
  * F2 (15..32, hero_frame): Locked symmetrical eye-level close-up portrait of
    Shiva — teal-slate skin, flowing dark hair, luminous emissive white
    Tripundra, crescent moon, Rudraksha mala, and sculpted golden cobra.
  * F3 (33..48): Steep underwater low-angle reveal of a crowned dark-skinned
    warrior below undulating waves, pierced by overhead volumetric Voronoi
    caustic god-ray cones and rising bubbles.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_anime_cel_mat(
    name: str,
    shadow_col: tuple[float, float, float, float],
    base_col: tuple[float, float, float, float],
    rim_col: tuple[float, float, float, float],
    roughness: float = 0.45,
    metallic: float = 0.0,
    rim_power: float = 0.65,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    """Cycles-compatible graphic anime shader using Fresnel rim + crisp Base Color."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", roughness)
    scene_kit._set_bsdf(bsdf, "Metallic", metallic)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.35)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = rim_power

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = base_col
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = rim_col
    sh_el = ramp.color_ramp.elements.new(0.42)
    sh_el.color = shadow_col

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        scene_kit._set_bsdf(bsdf, "Emission Strength", emission_strength)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_voronoi_caustic_mat(name: str = "Mat_Voronoi_Caustic_Cone") -> bpy.types.Material:
    """Additive/translucent Voronoi caustic god-ray material for underwater cones."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.55, 0.92, 1.0, 1.0)
    em.inputs["Strength"].default_value = 3.2

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 7.5
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Highlight bright thin caustic web lines & fade near bottom
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.38, 0.38, 0.38, 1.0)
    ramp.color_ramp.elements[1].position = 0.22
    ramp.color_ramp.elements[1].color = (0.04, 0.04, 0.04, 1.0)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])

    nt.links.new(ramp.outputs["Color"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _build_feathered_arrow_card(
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build close foreground red-feathered arrow tail slashing diagonally across F1."""
    root = bpy.data.objects.new("FG_Red_Feathered_Arrow", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    mat_shaft = _make_anime_cel_mat("Mat_Arrow_Shaft", (0.14, 0.06, 0.03, 1.0), (0.34, 0.16, 0.06, 1.0), (0.72, 0.44, 0.20, 1.0))
    mat_feather = _make_anime_cel_mat("Mat_Arrow_RedFeather", (0.28, 0.01, 0.015, 1.0), (0.78, 0.05, 0.06, 1.0), (1.0, 0.35, 0.18, 1.0), emission_strength=0.18)
    mat_gold = _make_anime_cel_mat("Mat_Arrow_GoldNock", (0.32, 0.18, 0.02, 1.0), (0.86, 0.62, 0.14, 1.0), (1.0, 0.90, 0.45, 1.0), metallic=0.85)

    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.016, depth=1.65)
    shaft = bpy.context.active_object
    shaft.name = "Arrow_FG_Shaft"
    shaft.data.materials.append(mat_shaft)
    scene_kit.link_to(shaft, coll)
    shaft.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.026, location=(0.0, 0.0, -0.84))
    nock = bpy.context.active_object
    nock.name = "Arrow_FG_Nock"
    nock.scale = (1.0, 1.0, 1.5)
    nock.data.materials.append(mat_gold)
    scene_kit.link_to(nock, coll)
    nock.parent = root

    # Three crisp red fletching vanes near tail
    for v_idx in range(3):
        ang = v_idx * (math.tau / 3.0)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang) * 0.048, math.sin(ang) * 0.048, -0.62))
        vane = bpy.context.active_object
        vane.name = f"Arrow_FG_Fletch_{v_idx}"
        vane.scale = (0.095, 0.008, 0.34)
        vane.rotation_euler = Euler((0.0, math.radians(-12.0), ang), "XYZ")
        vane.data.materials.append(mat_feather)
        scene_kit.link_to(vane, coll)
        vane.parent = root

    return root


def _build_f1_aerial_stage(
    center: tuple[float, float, float],
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build F1: sunlit sunrise clouds, ocean horizon, 3 descending figures & FG arrow."""
    cx, cy, cz = center
    stage = bpy.data.objects.new("Stage_F1_Aerial", None)
    bpy.context.scene.collection.objects.link(stage)
    scene_kit.link_to(stage, coll)
    stage.location = center

    mat_ocean = _make_anime_cel_mat("Mat_F1_Ocean", (0.02, 0.06, 0.12, 1.0), (0.06, 0.16, 0.24, 1.0), (0.95, 0.65, 0.42, 1.0), roughness=0.22)
    mat_cloud = _make_anime_cel_mat("Mat_F1_SunriseCloud", (0.38, 0.24, 0.26, 1.0), (0.92, 0.66, 0.48, 1.0), (1.0, 0.90, 0.72, 1.0), roughness=0.92, emission_strength=0.25)
    mat_skycard = scene_kit.make_emissive_mat("Mat_F1_SunriseSky", (1.0, 0.78, 0.56, 1.0), strength=1.6)
    mat_hero_sil = _make_anime_cel_mat("Mat_F1_Warrior", (0.04, 0.03, 0.05, 1.0), (0.18, 0.12, 0.10, 1.0), (1.0, 0.72, 0.32, 1.0))

    # Sunrise sky dome behind F1
    bpy.ops.mesh.primitive_plane_add(size=140.0, location=(0.0, 52.0, 4.0), rotation=(math.radians(90.0), 0.0, 0.0))
    sky = bpy.context.active_object
    sky.name = "F1_Sunrise_Backdrop"
    sky.data.materials.append(mat_skycard)
    scene_kit.link_to(sky, coll)
    sky.parent = stage

    # Ocean plane far below clouds
    bpy.ops.mesh.primitive_plane_add(size=160.0, location=(0.0, 20.0, -24.0))
    sea = bpy.context.active_object
    sea.name = "F1_Ocean_Surface"
    sea.data.materials.append(mat_ocean)
    scene_kit.link_to(sea, coll)
    sea.parent = stage

    # Sunlit sunrise cloud deck banks
    rng = random.Random(221)
    for i in range(14):
        px = rng.uniform(-22.0, 22.0)
        py = rng.uniform(6.0, 34.0)
        pz = rng.uniform(-14.0, -2.5)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(2.8, 5.2), location=(px, py, pz))
        c = bpy.context.active_object
        c.name = f"F1_SunriseCloud_{i:02d}"
        c.scale = (1.9, 1.3, 0.42)
        bpy.ops.object.shade_smooth()
        c.data.materials.append(mat_cloud)
        scene_kit.link_to(c, coll)
        c.parent = stage

    # Three tiny warriors descending in V-formation through sunrise clouds
    warriors: list[bpy.types.Object] = []
    for idx, (hk, wx, wy, wz) in enumerate([
        ("krishna", 0.0, 14.0, -1.2),
        ("arjuna_bare", -2.2, 16.5, -0.4),
        ("karna", 2.4, 17.2, -0.6),
    ]):
        w = scene_kit.import_hero(hk, f"F1_SkyWarrior_{idx}", loc=(cx + wx, cy + wy, cz + wz), rot_deg=(28.0, 0.0, 180.0), target_height=1.25, mat=mat_hero_sil, coll=coll)
        if w:
            scene_kit.key_transform(
                w,
                1,
                max(2, round(frames * 0.30)),
                loc_start=(cx + wx, cy + wy, cz + wz + 2.4),
                loc_end=(cx + wx * 0.85, cy + wy + 2.2, cz + wz - 3.6),
                rot_start_deg=(30.0, -6.0, 180.0),
                rot_end_deg=(22.0, 4.0, 180.0),
            )
            warriors.append(w)

    # Foreground red-feathered arrow tail placed near F1 camera frustum
    arrow = _build_feathered_arrow_card(
        loc=(cx - 0.55, cy - 2.35, cz + 1.55),
        rot_deg=(-52.0, 18.0, -42.0),
        coll=coll,
    )
    scene_kit.key_transform(
        arrow,
        1,
        max(2, round(frames * 0.30)),
        loc_start=(cx - 0.62, cy - 2.25, cz + 1.62),
        loc_end=(cx - 0.38, cy - 1.95, cz + 1.38),
        rot_start_deg=(-54.0, 20.0, -44.0),
        rot_end_deg=(-48.0, 14.0, -38.0),
    )

    scene_kit.add_area_light("F1_Sunrise_Key", loc=(cx + 8.0, cy + 36.0, cz + 6.0), target=(cx, cy + 12.0, cz - 1.0), energy=4500.0, size=14.0, color=(1.0, 0.72, 0.44), coll=coll)
    return stage


def _build_f2_shiva_portrait(
    center: tuple[float, float, float],
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build F2: Symmetrical portrait of Shiva w/ teal-slate skin, emissive Tripundra, crescent moon & golden cobra."""
    cx, cy, cz = center
    root = bpy.data.objects.new("Hero_Shiva_Portrait", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    mat_skin = _make_anime_cel_mat("Mat_Shiva_TealSkin", (0.08, 0.18, 0.22, 1.0), (0.20, 0.42, 0.46, 1.0), (0.58, 0.76, 0.78, 1.0), roughness=0.42, rim_power=0.60)
    mat_hair = _make_anime_cel_mat("Mat_Shiva_Hair", (0.01, 0.015, 0.025, 1.0), (0.04, 0.06, 0.10, 1.0), (0.22, 0.32, 0.46, 1.0), roughness=0.45)
    mat_tripundra = scene_kit.make_emissive_mat("Mat_Shiva_Tripundra", (0.94, 0.98, 1.0, 1.0), strength=4.2)
    mat_moon = scene_kit.make_emissive_mat("Mat_Shiva_CrescentMoon", (0.92, 0.96, 1.0, 1.0), strength=3.4)
    mat_cobra = _make_anime_cel_mat("Mat_Shiva_GoldCobra", (0.24, 0.13, 0.02, 1.0), (0.76, 0.50, 0.12, 1.0), (1.0, 0.88, 0.40, 1.0), roughness=0.26, metallic=0.84)
    mat_rudraksha = _make_anime_cel_mat("Mat_Shiva_Rudraksha", (0.12, 0.04, 0.015, 1.0), (0.34, 0.14, 0.05, 1.0), (0.62, 0.32, 0.12, 1.0), roughness=0.68)
    mat_twilight_bg = _make_anime_cel_mat("Mat_Shiva_TwilightBG", (0.02, 0.04, 0.10, 1.0), (0.06, 0.12, 0.22, 1.0), (0.14, 0.24, 0.34, 1.0), emission_strength=0.6)

    def _part(fn, name, loc, rot_deg=(0, 0, 0), scale=(1, 1, 1), mat=mat_skin):
        fn()
        o = bpy.context.active_object
        o.name = name
        o.location = loc
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        o.scale = scale
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        scene_kit.link_to(o, coll)
        o.parent = root
        return o

    # Backdrop twilight plane behind Shiva portrait
    _part(lambda: bpy.ops.mesh.primitive_plane_add(size=18.0), "F2_Twilight_Backdrop", (0.0, 4.5, 1.2), (90.0, 0.0, 0.0), mat=mat_twilight_bg)

    # Broad divine shoulders, chest & muscular neck
    _part(lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.22, depth=0.45), "Shiva_Torso", (0.0, 0.0, 0.20), scale=(1.55, 0.72, 1.0))
    _part(lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.072, depth=0.18), "Shiva_Neck", (0.0, 0.0, 0.50))

    # Sculpted anime facial structure
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=20, radius=0.125), "Shiva_Head", (0.0, -0.01, 0.68), scale=(0.86, 0.94, 1.18))
    _part(lambda: bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.018, radius2=0.008, depth=0.06), "Shiva_Nose", (0.0, -0.125, 0.675), (-72.0, 0.0, 0.0))

    # Luminous white 3-bar Tripundra + third-eye tilak on forehead
    for bar_idx, bz in enumerate((0.722, 0.742, 0.762)):
        _part(
            lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0052, depth=0.105),
            f"Shiva_Tripundra_Bar_{bar_idx}",
            (0.0, -0.118, bz),
            (0.0, 90.0, 0.0),
            mat=mat_tripundra,
        )
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.009), "Shiva_ThirdEye_Bindu", (0.0, -0.123, 0.742), scale=(0.75, 0.4, 1.45), mat=mat_tripundra)

    # Flowing dark hair & topknot jata + glowing Crescent Moon
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.075), "Shiva_Jata_Topknot", (0.0, 0.02, 0.86), scale=(1.0, 1.0, 1.35), mat=mat_hair)
    for hx, hy, hz, sx, sy, sz in [
        (-0.11, 0.04, 0.62, 0.75, 0.9, 1.8),
        (0.11, 0.04, 0.62, 0.75, 0.9, 1.8),
        (-0.16, 0.08, 0.46, 0.7, 0.85, 1.9),
        (0.16, 0.08, 0.46, 0.7, 0.85, 1.9),
        (0.0, 0.07, 0.74, 1.2, 0.9, 1.1),
    ]:
        _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.10), f"Shiva_HairLock_{hx:+.2f}", (hx, hy, hz), scale=(sx, sy, sz), mat=mat_hair)

    # Crescent Moon built via curve/torus arc on left side of topknot
    _part(lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.058, minor_radius=0.011, major_segments=28, minor_segments=8), "Shiva_CrescentMoon", (-0.068, -0.055, 0.845), (12.0, -28.0, 0.0), scale=(1.0, 0.6, 1.15), mat=mat_moon)

    # Rudraksha beads around neck
    for b_idx in range(16):
        ang = (math.tau * b_idx) / 16.0
        _part(
            lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.014),
            f"Shiva_Rudraksha_{b_idx:02d}",
            (math.cos(ang) * 0.115, math.sin(ang) * 0.095 - 0.01, 0.42 - math.cos(ang * 0.5) * 0.03),
            mat=mat_rudraksha,
        )

    # Coiled Golden Cobra around Shiva's neck & flared hood over right shoulder
    _part(lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.155, minor_radius=0.026, major_segments=32, minor_segments=10), "Cobra_Neck_Coil", (0.02, -0.01, 0.43), (12.0, -8.0, 0.0), mat=mat_cobra)
    _part(lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.024, depth=0.28), "Cobra_Neck_Rise", (0.20, -0.04, 0.56), (8.0, -22.0, 0.0), mat=mat_cobra)
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.072), "Cobra_Flared_Hood", (0.24, -0.06, 0.70), (14.0, -14.0, -18.0), scale=(1.15, 0.35, 1.45), mat=mat_cobra)
    _part(lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.028), "Cobra_Head", (0.22, -0.10, 0.75), scale=(0.8, 1.3, 0.7), mat=mat_cobra)

    # Subtle poised breathing/head gaze
    f2_s = max(2, round(frames * 0.31))
    f2_e = max(f2_s + 1, round(frames * 0.67))
    scene_kit.key_transform(root, f2_s, f2_e, loc_start=(cx, cy, cz), loc_end=(cx, cy, cz + 0.02), rot_start_deg=(0.0, 0.0, -2.0), rot_end_deg=(-1.0, 0.0, 3.0))

    scene_kit.add_area_light("F2_Shiva_Key", loc=(cx - 1.5, cy - 2.2, cz + 1.4), target=(cx, cy, cz + 0.65), energy=180.0, size=2.0, color=(0.88, 0.94, 1.0), coll=coll)
    scene_kit.add_area_light("F2_Shiva_GoldRim", loc=(cx + 1.8, cy + 1.4, cz + 1.1), target=(cx, cy, cz + 0.6), energy=260.0, size=1.8, color=(1.0, 0.74, 0.34), coll=coll)
    return root


def _build_f3_underwater_stage(
    center: tuple[float, float, float],
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build F3: Underwater low-angle reveal of crowned warrior under Voronoi caustic god-rays."""
    cx, cy, cz = center
    stage = bpy.data.objects.new("Stage_F3_Underwater", None)
    bpy.context.scene.collection.objects.link(stage)
    scene_kit.link_to(stage, coll)
    stage.location = center

    mat_seabed = _make_anime_cel_mat("Mat_F3_Seabed", (0.01, 0.03, 0.06, 1.0), (0.03, 0.08, 0.14, 1.0), (0.08, 0.22, 0.32, 1.0), roughness=0.85)
    mat_surface = scene_kit.make_emissive_mat("Mat_F3_OceanSurface", (0.35, 0.85, 0.96, 1.0), strength=2.6)
    mat_caustic = _make_voronoi_caustic_mat("Mat_F3_Caustics")
    mat_warrior = _make_anime_cel_mat("Mat_F3_CrownedWarrior", (0.04, 0.08, 0.14, 1.0), (0.14, 0.22, 0.28, 1.0), (0.55, 0.88, 0.96, 1.0), roughness=0.38)
    mat_crown = _make_anime_cel_mat("Mat_F3_GoldCrown", (0.28, 0.18, 0.04, 1.0), (0.82, 0.58, 0.18, 1.0), (1.0, 0.92, 0.58, 1.0), roughness=0.22, metallic=0.88)
    mat_bubble = scene_kit.make_emissive_mat("Mat_F3_Bubble", (0.72, 0.96, 1.0, 1.0), strength=2.4)

    # Seabed + underwater rock slabs
    bpy.ops.mesh.primitive_plane_add(size=40.0, location=(0.0, 0.0, -1.6))
    bed = bpy.context.active_object
    bed.name = "F3_Seabed"
    bed.data.materials.append(mat_seabed)
    scene_kit.link_to(bed, coll)
    bed.parent = stage

    # Undulating overhead ocean surface at z = +5.2m
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=24, size=34.0, location=(0.0, 0.0, 5.2))
    surf = bpy.context.active_object
    surf.name = "F3_WaterSurface"
    bm = bmesh.new()
    bm.from_mesh(surf.data)
    for v in bm.verts:
        v.co.z += 0.18 * math.sin(v.co.x * 0.8) * math.cos(v.co.y * 0.7)
    bm.normal_update()
    bm.to_mesh(surf.data)
    bm.free()
    bpy.ops.object.shade_smooth()
    surf.data.materials.append(mat_surface)
    scene_kit.link_to(surf, coll)
    surf.parent = stage

    # Overhead volumetric Voronoi caustic god-ray cones
    for idx, (rx, ry, r1, r2) in enumerate([(-0.6, 0.2, 0.65, 3.6), (0.5, -0.3, 0.55, 3.1), (0.0, 0.6, 0.8, 4.2)]):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r2, radius2=r1, depth=6.6, location=(rx, ry, 2.0))
        cone = bpy.context.active_object
        cone.name = f"F3_Caustic_Cone_{idx}"
        cone.rotation_euler = Euler((math.radians(6.0 - idx * 3.0), math.radians(-8.0 + idx * 5.0), 0.0), "XYZ")
        cone.data.materials.append(mat_caustic)
        scene_kit.link_to(cone, coll)
        cone.parent = stage

    # Submerged crowned dark-skinned warrior (`karna`) facing camera under caustic rays
    sub_hero = scene_kit.import_hero("karna", "F3_Submerged_Warrior", loc=(cx, cy, cz - 0.8), rot_deg=(-8.0, 0.0, 0.0), target_height=1.95, mat=mat_warrior, coll=coll)
    if sub_hero:
        f3_s = max(2, round(frames * 0.68))
        scene_kit.key_transform(
            sub_hero,
            f3_s,
            frames,
            loc_start=(cx, cy, cz - 0.85),
            loc_end=(cx + 0.05, cy, cz - 0.55),
            rot_start_deg=(-8.0, 0.0, -4.0),
            rot_end_deg=(-12.0, 2.0, 6.0),
        )

    # Sunken golden crown silhouette resting on foreground seabed rock
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.035, location=(cx - 0.72, cy - 1.35, cz - 1.38), rotation=(math.radians(22.0), math.radians(-18.0), 0.0))
    crown = bpy.context.active_object
    crown.name = "F3_Sunken_Crown"
    crown.data.materials.append(mat_crown)
    scene_kit.link_to(crown, coll)

    scene_kit.add_volumetric_box("F3_Ocean_WaterVolume", loc=(cx, cy, cz + 1.8), scale=(24.0, 24.0, 9.0), density=0.022, color=(0.12, 0.44, 0.58, 1.0), anisotropy=0.72, coll=coll)
    scene_kit.add_area_light("F3_Surface_GodRay_Key", loc=(cx, cy - 0.4, cz + 5.6), target=(cx, cy, cz + 0.2), energy=2600.0, size=3.6, color=(0.56, 0.92, 1.0), coll=coll)
    scene_kit.add_animated_particles("F3_Ocean_Bubbles", count=42, origin_box=((cx - 2.4, cx + 2.4), (cy - 2.0, cy + 2.0), (cz - 1.2, cz + 2.5)), vel_range=((-0.05, 0.05), (-0.05, 0.05), (0.35, 0.95)), radius=0.018, mat=mat_bubble, frames=frames, seed=223, coll=coll)

    return stage


def build(spec: dict, frames: int = 48) -> int:
    col_f1 = scene_kit.make_collection("REF0022_F1_Aerial")
    col_f2 = scene_kit.make_collection("REF0022_F2_ShivaPortrait")
    col_f3 = scene_kit.make_collection("REF0022_F3_Underwater")
    col_cam = scene_kit.make_collection("REF0022_Camera")

    scene_kit.setup_world_sky(
        horizon_col=(0.45, 0.32, 0.28, 1.0),
        mid_col=(0.08, 0.16, 0.26, 1.0),
        zenith_col=(0.02, 0.05, 0.12, 1.0),
        strength=0.95,
        sun_dir=(0.0, 0.82, 0.56),
        sun_col=(1.0, 0.82, 0.55, 1.0),
        sun_glow_power=22.0,
    )

    f1_center = (-60.0, 0.0, 28.0)
    f2_center = (0.0, 0.0, 0.0)
    f3_center = (60.0, 0.0, -10.0)

    _build_f1_aerial_stage(f1_center, frames, col_f1)
    _build_f2_shiva_portrait(f2_center, frames, col_f2)
    _build_f3_underwater_stage(f3_center, frames, col_f3)

    # 3-Beat Sakuga Camera cutting cleanly between staging zones:
    # F1 (1..14) -> F2 Shiva Portrait (15..32) -> F3 Underwater Reveal (33..48)
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0022")
    cam_data.lens = 35.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("Hero_Cam_REF0022", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_cam)
    bpy.context.scene.camera = cam

    f1_end = max(2, round(frames * 0.29))
    f2_start = min(frames, f1_end + 1)
    f2_end = max(f2_start + 1, round(frames * 0.67))
    f3_start = min(frames, f2_end + 1)

    beats = [
        # F1: High diagonal aerial glide looking past close FG red-feathered arrow into 3 tiny figures
        (1,        Vector((f1_center[0] - 1.2, f1_center[1] - 4.0, f1_center[2] + 2.4)), Vector((f1_center[0] + 0.2, f1_center[1] + 15.0, f1_center[2] - 2.2)), 26.0, -10.0),
        (f1_end,   Vector((f1_center[0] - 0.8, f1_center[1] - 3.2, f1_center[2] + 1.8)), Vector((f1_center[0] + 0.1, f1_center[1] + 16.0, f1_center[2] - 3.6)), 28.0, -8.0),
        # F2: Locked symmetrical eye-level anime portrait of Shiva
        (f2_start, Vector((0.0, -1.25, 0.66)), Vector((0.0, 0.0, 0.64)), 62.0, 0.0),
        (f2_end,   Vector((0.0, -1.18, 0.66)), Vector((0.0, 0.0, 0.65)), 64.0, 0.0),
        # F3: Steep underwater low-angle reveal looking up through caustic god-rays
        (f3_start, Vector((f3_center[0] - 0.35, f3_center[1] - 3.2, f3_center[2] - 1.1)), Vector((f3_center[0], f3_center[1] + 0.4, f3_center[2] + 1.3)), 28.0, -3.0),
        (frames,   Vector((f3_center[0] + 0.15, f3_center[1] - 2.9, f3_center[2] - 0.9)), Vector((f3_center[0], f3_center[1] + 0.3, f3_center[2] + 1.6)), 30.0, 2.0),
    ]

    for fc, pos, tgt, lens, roll_deg in beats:
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = max(0.8, (tgt - pos).length)
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    # Hero frame right on the crisp Shiva Tripundra/Cobra portrait (F2)
    return max(1, round(frames * 0.48))
