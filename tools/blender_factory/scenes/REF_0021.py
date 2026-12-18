"""Bespoke scene module for REF-0021: Royal Feminine Lotus Pond Look-Dev Carousel.

Matches REF-0021_Dfe9rttDryj.jpg & manifest spec:
- Stylized painterly royal Indian feminine figure seated inside a giant blooming
  rose-pink lotus shell amidst pearlescent pond mist.
- Vermilion crimson silk saree with antique-gold zari border contrasting against
  emerald-green choli & stacked emerald-gold wrist bangles.
- Golden tiered mukuta crown with ruby cabochon, pearl nath (nose ring), bindi,
  layered gold necklaces, and warm peach subsurface skin radiance.
- Slide 3 prop kit: pleated crimson silk bolster (takia) with gold tassels,
  hammered pearl thali, brass kalash & Urli, and sculpted lotus petals.
- Animated translucent rose-orange fish swimming through upper-right pond mist,
  and a 3-beat gallery inspection camera (S1 Medium Portrait -> S2 Tight Facial
  Study -> S3 Lower Prop Study).
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_subsurface_skin_mat(name: str = "Mat_Royal_Skin") -> bpy.types.Material:
    m = scene_kit.make_painterly_mat(
        name,
        dark_col=(0.32, 0.16, 0.11, 1.0),
        mid_col=(0.66, 0.40, 0.28, 1.0),
        bright_col=(0.88, 0.64, 0.48, 1.0),
        roughness=0.44,
        bump_strength=0.06,
        noise_scale=18.0,
    )
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        scene_kit._set_bsdf(bsdf, "Subsurface Weight", 0.28)
        scene_kit._set_bsdf(bsdf, "Subsurface Scale", 0.035)
        scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.48)
    return m


def _make_silk_mat(
    name: str,
    dark_col: tuple[float, float, float, float],
    mid_col: tuple[float, float, float, float],
    bright_col: tuple[float, float, float, float],
    roughness: float = 0.36,
    sheen: float = 0.65,
) -> bpy.types.Material:
    m = scene_kit.make_painterly_mat(
        name,
        dark_col=dark_col,
        mid_col=mid_col,
        bright_col=bright_col,
        roughness=roughness,
        bump_strength=0.14,
        noise_scale=14.0,
    )
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        scene_kit._set_bsdf(bsdf, "Sheen Weight", sheen)
    return m


def _build_lotus_petal(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    length: float,
    width: float,
    cup_depth: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=10, y_subdivisions=16, size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        u = v.co.x * 2.0  # -1..1 across width
        t = v.co.y + 0.5  # 0..1 base to tip
        taper = math.sin(max(0.02, min(0.99, t)) * math.pi) ** 0.72
        if t > 0.78:
            taper *= max(0.05, 1.0 - (t - 0.78) * 3.6)
        x = u * width * 0.5 * taper
        y = t * length
        cup = (1.0 - u * u) * math.sin(t * math.pi) * cup_depth
        arch = math.sin(t * math.pi * 0.85) * length * 0.16 - cup
        v.co = Vector((x, y, arch))
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()

    bpy.ops.object.shade_smooth()
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    obj.data.materials.append(mat)
    return obj


def _build_lotus_shell_throne(
    mat_outer: bpy.types.Material,
    mat_inner: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    root = bpy.data.objects.new("Lotus_Shell_Throne", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Giant curved clam-like lotus shell backdrop behind the royal figure
    backdrop_angles = [-68, -46, -24, -4, 16, 38, 60]
    for idx, az in enumerate(backdrop_angles):
        p = _build_lotus_petal(
            f"Lotus_Backdrop_Petal_{idx:02d}",
            loc=(math.sin(math.radians(az)) * 0.25, 0.55, 0.18),
            rot_deg=(76.0 + (idx % 2) * 5.0, 0.0, az),
            length=2.15 + (1.0 - abs(az) / 85.0) * 0.45,
            width=0.92,
            cup_depth=0.22,
            mat=mat_outer if idx % 2 == 0 else mat_inner,
            coll=coll,
        )
        p.parent = root

    # Lower seating cushion petals & rim cradling props
    seat_angles = [-155, -130, -105, -80, -55, -30, 0, 30, 60, 95, 130, 165]
    for idx, az in enumerate(seat_angles):
        p = _build_lotus_petal(
            f"Lotus_Seat_Petal_{idx:02d}",
            loc=(0.0, 0.0, 0.16),
            rot_deg=(12.0 + (idx % 3) * 4.0, 0.0, az),
            length=1.45,
            width=0.68,
            cup_depth=0.14,
            mat=mat_inner if idx % 2 == 0 else mat_outer,
            coll=coll,
        )
        p.parent = root

    return root


def _build_royal_figure(
    skin_mat: bpy.types.Material,
    saree_mat: bpy.types.Material,
    zari_mat: bpy.types.Material,
    choli_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    pearl_mat: bpy.types.Material,
    ruby_mat: bpy.types.Material,
    hair_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object, bpy.types.Object]:
    """Build seated royal feminine figure with raised bangle arm, mukuta, pearl nath & saree."""
    root = bpy.data.objects.new("Royal_Goddess_Hero", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (-0.18, 0.08, 0.24)
    root.rotation_euler = Euler((0.0, 0.0, math.radians(-16.0)), "XYZ")

    def _add_part(mesh_fn, name, loc, rot_deg=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=root):
        mesh_fn()
        o = bpy.context.active_object
        o.name = name
        o.location = loc
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        o.scale = scale
        bpy.ops.object.shade_smooth()
        if mat:
            o.data.materials.append(mat)
        scene_kit.link_to(o, coll)
        o.parent = parent
        return o

    # Seated draped saree lower body & knee folds (diagonal lower-left mass)
    _add_part(
        lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.36),
        "Saree_Seated_Lap",
        loc=(-0.10, -0.06, 0.16),
        rot_deg=(10.0, -8.0, 22.0),
        scale=(1.35, 1.05, 0.58),
        mat=saree_mat,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.14, depth=0.68),
        "Saree_Cross_Leg",
        loc=(-0.22, -0.24, 0.11),
        rot_deg=(78.0, 12.0, -34.0),
        scale=(1.0, 0.85, 1.0),
        mat=saree_mat,
    )
    # Gold zari lower saree border sweep
    _add_part(
        lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.024, major_segments=32, minor_segments=8),
        "Saree_Zari_LapBorder",
        loc=(-0.14, -0.10, 0.18),
        rot_deg=(72.0, 14.0, 28.0),
        scale=(1.15, 0.9, 1.0),
        mat=zari_mat,
    )

    # Torso & emerald silk choli blouse
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.165, depth=0.44),
        "Torso_Choli",
        loc=(0.0, 0.0, 0.46),
        rot_deg=(6.0, -4.0, 0.0),
        scale=(1.12, 0.78, 1.0),
        mat=choli_mat,
    )
    # Saree pallu draped diagonally from lower-left waist across chest & left shoulder
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.175, depth=0.48),
        "Saree_Pallu_Drape",
        loc=(0.04, -0.02, 0.48),
        rot_deg=(12.0, -34.0, 14.0),
        scale=(1.08, 0.76, 1.0),
        mat=saree_mat,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.022, major_segments=32, minor_segments=8),
        "Saree_Pallu_Zari",
        loc=(0.03, -0.05, 0.50),
        rot_deg=(62.0, -38.0, 12.0),
        scale=(1.0, 0.75, 1.0),
        mat=zari_mat,
    )

    # Neck & head pivot (animated gently)
    head_pivot = bpy.data.objects.new("Hero_Head_Pivot", None)
    bpy.context.scene.collection.objects.link(head_pivot)
    scene_kit.link_to(head_pivot, coll)
    head_pivot.parent = root
    head_pivot.location = (0.0, 0.0, 0.68)

    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.056, depth=0.14),
        "Neck_Skin",
        loc=(0.0, 0.0, 0.05),
        mat=skin_mat,
        parent=head_pivot,
    )
    # Sculpted ovoid head
    _add_part(
        lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=20, radius=0.115),
        "Head_Face",
        loc=(0.0, -0.01, 0.21),
        rot_deg=(-6.0, 0.0, 0.0),
        scale=(0.86, 0.94, 1.12),
        mat=skin_mat,
        parent=head_pivot,
    )
    # Delicate nose bridge + brow ridge
    _add_part(
        lambda: bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.016, radius2=0.007, depth=0.055),
        "Face_Nose",
        loc=(0.0, -0.115, 0.205),
        rot_deg=(-72.0, 0.0, 0.0),
        mat=skin_mat,
        parent=head_pivot,
    )
    # Crimson bindi
    _add_part(
        lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.008),
        "Face_Bindi",
        loc=(0.0, -0.109, 0.248),
        scale=(1.0, 0.4, 1.0),
        mat=ruby_mat,
        parent=head_pivot,
    )
    # Pearl Nath (nose ring) on left nostril
    _add_part(
        lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.0032, major_segments=24, minor_segments=8),
        "Nath_GoldRing",
        loc=(-0.022, -0.115, 0.192),
        rot_deg=(24.0, 75.0, 10.0),
        mat=gold_mat,
        parent=head_pivot,
    )
    for p_idx, ang in enumerate((-35, 0, 35, 70)):
        rad = math.radians(ang)
        _add_part(
            lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.0052),
            f"Nath_Pearl_{p_idx}",
            loc=(-0.024 - math.sin(rad) * 0.021, -0.115 - math.cos(rad) * 0.016, 0.190 - math.sin(rad) * 0.014),
            mat=pearl_mat,
            parent=head_pivot,
        )

    # Cascading dark waves of hair
    for h_idx, (hx, hy, hz, sx, sy, sz) in enumerate([
        (-0.08, 0.05, 0.15, 0.9, 1.1, 1.6),
        (0.08, 0.05, 0.15, 0.9, 1.1, 1.6),
        (-0.14, 0.09, -0.02, 1.1, 1.2, 1.8),
        (0.02, 0.08, 0.22, 1.1, 1.0, 1.2),
    ]):
        _add_part(
            lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.10),
            f"Hair_Lock_{h_idx}",
            loc=(hx, hy, hz),
            scale=(sx, sy, sz),
            mat=hair_mat,
            parent=head_pivot,
        )

    # Ornate Tiered Golden Mukuta Crown + Ruby Cabochon
    _add_part(
        lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.108, minor_radius=0.018, major_segments=28, minor_segments=10),
        "Mukuta_BaseBand",
        loc=(0.0, 0.005, 0.295),
        rot_deg=(-10.0, 0.0, 0.0),
        mat=gold_mat,
        parent=head_pivot,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_cone_add(vertices=18, radius1=0.098, radius2=0.024, depth=0.22),
        "Mukuta_Spire",
        loc=(0.0, 0.018, 0.405),
        rot_deg=(-10.0, 0.0, 0.0),
        mat=gold_mat,
        parent=head_pivot,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.024),
        "Mukuta_KalashTip",
        loc=(0.0, 0.036, 0.52),
        mat=gold_mat,
        parent=head_pivot,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.015),
        "Mukuta_RubyGem",
        loc=(0.0, -0.104, 0.315),
        scale=(0.8, 0.5, 1.25),
        mat=ruby_mat,
        parent=head_pivot,
    )

    # Layered golden necklaces & jhumka earrings
    for n_idx, (nz, nr, tr) in enumerate([(0.66, 0.088, 0.012), (0.60, 0.128, 0.015), (0.53, 0.162, 0.011)]):
        _add_part(
            lambda: bpy.ops.mesh.primitive_torus_add(major_radius=nr, minor_radius=tr, major_segments=28, minor_segments=8),
            f"Gold_Necklace_{n_idx}",
            loc=(0.0, -0.02, nz),
            rot_deg=(24.0, 0.0, 0.0),
            mat=gold_mat,
        )
    for side in (-1.0, 1.0):
        _add_part(
            lambda: bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.022, radius2=0.005, depth=0.045),
            f"Jhumka_{side:+.0f}",
            loc=(side * 0.105, -0.01, 0.145),
            rot_deg=(180.0, 0.0, 0.0),
            mat=gold_mat,
            parent=head_pivot,
        )

    # Left Arm (viewer's right, raised gracefully toward swimming fish with emerald & gold bangles)
    raised_arm = bpy.data.objects.new("Raised_Arm_Pivot", None)
    bpy.context.scene.collection.objects.link(raised_arm)
    scene_kit.link_to(raised_arm, coll)
    raised_arm.parent = root
    raised_arm.location = (0.21, 0.0, 0.58)

    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.056, depth=0.14),
        "L_Choli_Sleeve",
        loc=(0.06, -0.02, -0.04),
        rot_deg=(18.0, 52.0, 10.0),
        mat=choli_mat,
        parent=raised_arm,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.042, depth=0.22),
        "L_Upper_Arm",
        loc=(0.14, -0.04, -0.10),
        rot_deg=(22.0, 58.0, 12.0),
        mat=skin_mat,
        parent=raised_arm,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.036, depth=0.24),
        "L_Forearm_Raised",
        loc=(0.24, -0.10, 0.05),
        rot_deg=(12.0, -16.0, 0.0),
        mat=skin_mat,
        parent=raised_arm,
    )
    # Stacked emerald green & antique gold bangles on raised wrist
    for b_idx in range(6):
        b_mat = choli_mat if b_idx % 2 == 0 else gold_mat
        _add_part(
            lambda: bpy.ops.mesh.primitive_torus_add(major_radius=0.041, minor_radius=0.0065, major_segments=24, minor_segments=8),
            f"Wrist_Bangle_{b_idx}",
            loc=(0.26, -0.11, 0.085 + b_idx * 0.015),
            rot_deg=(12.0, -16.0, 0.0),
            mat=b_mat,
            parent=raised_arm,
        )
    # Delicate poised hand & fingers
    _add_part(
        lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.032),
        "L_Hand_Palm",
        loc=(0.275, -0.125, 0.20),
        scale=(0.8, 0.55, 1.35),
        mat=skin_mat,
        parent=raised_arm,
    )
    for f_idx, (fx, fz, ang) in enumerate([(-0.015, 0.045, 14), (-0.004, 0.055, 6), (0.008, 0.052, -4), (0.018, 0.042, -16)]):
        _add_part(
            lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0055, depth=0.055),
            f"L_Finger_{f_idx}",
            loc=(0.275 + fx, -0.13, 0.22 + fz),
            rot_deg=(18.0, ang, 0.0),
            mat=skin_mat,
            parent=raised_arm,
        )

    # Right Arm resting softly toward lap/thali
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.042, depth=0.25),
        "R_Upper_Arm",
        loc=(-0.22, -0.02, 0.45),
        rot_deg=(18.0, -24.0, 0.0),
        mat=skin_mat,
    )
    _add_part(
        lambda: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.036, depth=0.24),
        "R_Forearm",
        loc=(-0.18, -0.14, 0.30),
        rot_deg=(68.0, 12.0, -24.0),
        mat=skin_mat,
    )

    return root, head_pivot, raised_arm


def _build_slide3_props(
    bolster_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    brass_mat: bpy.types.Material,
    pearl_mat: bpy.types.Material,
    petal_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build Slide 3 prop study: crimson silk takia bolster, pearl thali, brass kalash & Urli."""
    # 1. Pleated Round Crimson Silk Bolster (Takia) at lower-right side of seat
    takia_root = bpy.data.objects.new("Prop_Crimson_Takia", None)
    bpy.context.scene.collection.objects.link(takia_root)
    scene_kit.link_to(takia_root, coll)
    takia_root.location = (0.34, -0.16, 0.34)
    takia_root.rotation_euler = Euler((math.radians(16.0), math.radians(-12.0), math.radians(-38.0)), "XYZ")

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.145, depth=0.46)
    bolster = bpy.context.active_object
    bolster.name = "Takia_Body"
    scene_kit.link_to(bolster, coll)
    bm = bmesh.new()
    bm.from_mesh(bolster.data)
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        pleat = 1.0 + 0.06 * math.cos(ang * 14.0) * (abs(v.co.z) / 0.23)
        pinch = 1.0 - 0.35 * ((abs(v.co.z) / 0.23) ** 2.2)
        v.co.x *= pleat * pinch
        v.co.y *= pleat * pinch
    bm.normal_update()
    bm.to_mesh(bolster.data)
    bm.free()
    bpy.ops.object.shade_smooth()
    bolster.data.materials.append(bolster_mat)
    bolster.parent = takia_root

    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.095,
            minor_radius=0.012,
            location=(0.0, 0.0, side * 0.20),
        )
        cord = bpy.context.active_object
        cord.name = f"Takia_GoldCord_{side:+.0f}"
        cord.data.materials.append(gold_mat)
        scene_kit.link_to(cord, coll)
        cord.parent = takia_root

    # 2. Hammered Pearl Thali (ceremonial plate) in front-left foreground
    thali_loc = (-0.28, -0.44, 0.26)
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.22, depth=0.022, location=thali_loc)
    thali = bpy.context.active_object
    thali.name = "Prop_Pearl_Thali"
    thali.rotation_euler = Euler((math.radians(8.0), math.radians(-6.0), 0.0), "XYZ")
    bpy.ops.object.shade_smooth()
    thali.data.materials.append(brass_mat)
    scene_kit.link_to(thali, coll)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.22,
        minor_radius=0.014,
        location=thali_loc,
        rotation=(math.radians(8.0), math.radians(-6.0), 0.0),
    )
    rim = bpy.context.active_object
    rim.name = "Prop_Thali_Rim"
    rim.data.materials.append(gold_mat)
    scene_kit.link_to(rim, coll)

    rng = random.Random(21)
    for i in range(18):
        ang = rng.uniform(0.0, math.tau)
        rr = rng.uniform(0.02, 0.16)
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10,
            ring_count=8,
            radius=rng.uniform(0.009, 0.015),
            location=(thali_loc[0] + math.cos(ang) * rr, thali_loc[1] + math.sin(ang) * rr, thali_loc[2] + 0.016),
        )
        prl = bpy.context.active_object
        prl.name = f"Thali_Pearl_{i:02d}"
        prl.data.materials.append(pearl_mat)
        scene_kit.link_to(prl, coll)

    # 3. Brass Kalash Pot + Lotus Petals + Urli
    kal_loc = (0.14, -0.52, 0.21)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.095, location=(kal_loc[0], kal_loc[1], kal_loc[2] + 0.08))
    kal = bpy.context.active_object
    kal.name = "Prop_Brass_Kalash"
    kal.scale = (1.0, 1.0, 0.92)
    bpy.ops.object.shade_smooth()
    kal.data.materials.append(brass_mat)
    scene_kit.link_to(kal, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.048, depth=0.06, location=(kal_loc[0], kal_loc[1], kal_loc[2] + 0.175))
    neck = bpy.context.active_object
    neck.name = "Prop_Kalash_Neck"
    neck.data.materials.append(gold_mat)
    scene_kit.link_to(neck, coll)

    scene_kit.import_mesh(
        "Urli",
        "Prop_Lotus_Urli",
        loc=(0.56, -0.45, 0.14),
        rot_deg=(0, 0, 25),
        target_height=0.22,
        mat=brass_mat,
        coll=coll,
    )

    for i in range(6):
        p = _build_lotus_petal(
            f"Prop_Loose_LotusPetal_{i}",
            loc=(-0.10 + i * 0.11, -0.56 + (i % 2) * 0.08, 0.20),
            rot_deg=(6.0, 0.0, -40.0 + i * 24.0),
            length=0.24,
            width=0.14,
            cup_depth=0.04,
            mat=petal_mat,
            coll=coll,
        )


def _build_animated_fish(
    fish_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create translucent rose-orange fish swimming gently in upper-right pond mist."""
    fish_specs = [
        ((0.46, -0.20, 1.18), (0.86, 0.12, 1.30), 0.068, 12.0),
        ((0.72, 0.10, 1.02), (0.50, -0.05, 1.12), 0.052, -165.0),
        ((0.60, 0.28, 1.38), (0.94, 0.05, 1.46), 0.058, 18.0),
        ((0.88, -0.15, 0.78), (0.64, 0.08, 0.90), 0.046, -155.0),
    ]
    for idx, (p0, p1, sz, yaw) in enumerate(fish_specs):
        root = bpy.data.objects.new(f"Pond_Fish_{idx:02d}", None)
        bpy.context.scene.collection.objects.link(root)
        scene_kit.link_to(root, coll)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=sz)
        body = bpy.context.active_object
        body.name = f"Pond_Fish_Body_{idx:02d}"
        body.scale = (1.9, 0.55, 0.75)
        bpy.ops.object.shade_smooth()
        body.data.materials.append(fish_mat)
        scene_kit.link_to(body, coll)
        body.parent = root

        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=sz * 0.78, radius2=0.002, depth=sz * 1.4, location=(-sz * 1.85, 0.0, 0.0), rotation=(0.0, math.radians(-90.0), 0.0))
        tail = bpy.context.active_object
        tail.name = f"Pond_Fish_Tail_{idx:02d}"
        tail.scale = (0.35, 1.0, 1.2)
        tail.data.materials.append(fish_mat)
        scene_kit.link_to(tail, coll)
        tail.parent = root

        scene_kit.key_transform(
            root,
            1,
            frames,
            loc_start=p0,
            loc_end=p1,
            rot_start_deg=(4.0, -6.0, yaw),
            rot_end_deg=(-3.0, 5.0, yaw + 12.0),
        )


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0021_LotusGrotto")
    col_hero = scene_kit.make_collection("REF0021_RoyalHero")
    col_prop = scene_kit.make_collection("REF0021_PropKit")
    col_vfx = scene_kit.make_collection("REF0021_PondMist")
    col_lit = scene_kit.make_collection("REF0021_Lights")

    # Warm pearlescent pond mist transitioning into deep espresso-indigo aquatic shadows
    scene_kit.setup_world_sky(
        horizon_col=(0.48, 0.36, 0.38, 1.0),
        mid_col=(0.24, 0.28, 0.36, 1.0),
        zenith_col=(0.05, 0.09, 0.16, 1.0),
        strength=1.05,
        sun_dir=(-0.65, -0.42, 0.55),
        sun_col=(1.0, 0.82, 0.58, 1.0),
        sun_glow_power=16.0,
    )

    mat_skin = _make_subsurface_skin_mat()
    mat_saree = _make_silk_mat("Mat_Crimson_Saree", (0.18, 0.015, 0.015, 1.0), (0.62, 0.045, 0.035, 1.0), (0.88, 0.16, 0.09, 1.0), roughness=0.38)
    mat_zari = scene_kit.make_painterly_mat("Mat_Zari_Gold", (0.28, 0.14, 0.02, 1.0), (0.76, 0.52, 0.14, 1.0), (1.0, 0.86, 0.42, 1.0), roughness=0.26, metallic=0.88)
    mat_choli = _make_silk_mat("Mat_Emerald_Silk", (0.015, 0.08, 0.04, 1.0), (0.04, 0.28, 0.14, 1.0), (0.10, 0.48, 0.24, 1.0), roughness=0.34)
    mat_gold = scene_kit.make_painterly_mat("Mat_Antique_Gold", (0.26, 0.14, 0.03, 1.0), (0.74, 0.50, 0.14, 1.0), (1.0, 0.85, 0.40, 1.0), roughness=0.22, metallic=0.92)
    mat_brass = scene_kit.make_painterly_mat("Mat_Hammered_Brass", (0.18, 0.11, 0.04, 1.0), (0.58, 0.42, 0.18, 1.0), (0.90, 0.76, 0.44, 1.0), roughness=0.30, metallic=0.84, bump_strength=0.26, noise_scale=28.0)
    mat_pearl = scene_kit.make_painterly_mat("Mat_Lustrous_Pearl", (0.68, 0.64, 0.62, 1.0), (0.90, 0.86, 0.84, 1.0), (1.0, 0.98, 0.96, 1.0), roughness=0.18, metallic=0.05)
    mat_ruby = scene_kit.make_painterly_mat("Mat_Crown_Ruby", (0.18, 0.008, 0.015, 1.0), (0.58, 0.02, 0.04, 1.0), (0.92, 0.08, 0.12, 1.0), roughness=0.14, emission_col=(0.9, 0.08, 0.1, 1.0), emission_strength=0.6)
    mat_hair = scene_kit.make_painterly_mat("Mat_Espresso_Hair", (0.015, 0.010, 0.010, 1.0), (0.045, 0.030, 0.028, 1.0), (0.12, 0.08, 0.07, 1.0), roughness=0.48)
    mat_lotus_outer = _make_silk_mat("Mat_Lotus_Outer", (0.28, 0.10, 0.14, 1.0), (0.68, 0.34, 0.42, 1.0), (0.92, 0.72, 0.76, 1.0), roughness=0.45, sheen=0.75)
    mat_lotus_inner = _make_silk_mat("Mat_Lotus_Inner", (0.48, 0.24, 0.28, 1.0), (0.86, 0.56, 0.62, 1.0), (0.98, 0.86, 0.86, 1.0), roughness=0.38, sheen=0.85)
    mat_bolster = _make_silk_mat("Mat_Takia_Bolster", (0.26, 0.06, 0.08, 1.0), (0.68, 0.24, 0.26, 1.0), (0.90, 0.52, 0.48, 1.0), roughness=0.36, sheen=0.8)
    mat_pond = scene_kit.make_painterly_mat("Mat_Pond_Water", (0.02, 0.04, 0.08, 1.0), (0.05, 0.12, 0.18, 1.0), (0.16, 0.26, 0.32, 1.0), roughness=0.12, metallic=0.1)
    mat_fish = scene_kit.make_emissive_mat("Mat_Pink_Fish", (1.0, 0.42, 0.28, 1.0), strength=2.6)
    mat_mist_mote = scene_kit.make_emissive_mat("Mat_Mist_Pearl", (1.0, 0.86, 0.74, 1.0), strength=3.2)

    # Dark misty pond floor + lotus shell throne
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=18.0, depth=0.3, location=(0.0, 0.0, -0.05))
    pond = bpy.context.active_object
    pond.name = "Pond_Mirror_Surface"
    pond.data.materials.append(mat_pond)
    scene_kit.link_to(pond, col_env)

    _build_lotus_shell_throne(mat_lotus_outer, mat_lotus_inner, col_env)
    hero_root, head_pivot, raised_arm = _build_royal_figure(
        mat_skin, mat_saree, mat_zari, mat_choli, mat_gold, mat_pearl, mat_ruby, mat_hair, col_hero
    )
    _build_slide3_props(mat_bolster, mat_gold, mat_brass, mat_pearl, mat_lotus_inner, col_prop)
    _build_animated_fish(mat_fish, frames, col_vfx)

    # Subtle gentle turn & lingering gaze across frames
    scene_kit.key_transform(
        head_pivot,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, 8.0),
        rot_end_deg=(-3.0, 4.0, -14.0),
    )
    scene_kit.key_transform(
        raised_arm,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(-4.0, 5.0, -6.0),
    )

    # Luminous soft golden side-key casting warm peach skin radiance + subtle crown gold bounce
    scene_kit.add_area_light(
        "Golden_Portrait_SideKey",
        loc=(-1.6, -1.8, 1.75),
        target=(-0.15, 0.0, 0.95),
        energy=145.0,
        size=1.8,
        color=(1.0, 0.78, 0.52),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Crown_Gold_Bounce",
        loc=(-0.2, -0.65, 1.55),
        target=(-0.18, 0.05, 1.15),
        energy=22.0,
        size=0.45,
        color=(1.0, 0.84, 0.45),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Aquatic_Mist_Rim",
        loc=(2.2, 1.8, 1.9),
        target=(-0.1, 0.0, 0.85),
        energy=85.0,
        size=2.8,
        color=(0.45, 0.72, 1.0),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        "Pearlescent_Pond_Mist",
        loc=(0.2, 0.4, 1.2),
        scale=(8.0, 8.0, 4.2),
        density=0.018,
        color=(0.92, 0.80, 0.76, 1.0),
        anisotropy=0.58,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Lotus_Mist_Motes",
        count=36,
        origin_box=((-0.8, 1.4), (-0.8, 1.0), (0.2, 1.8)),
        vel_range=((-0.12, 0.16), (-0.08, 0.08), (0.08, 0.28)),
        radius=0.010,
        mat=mat_mist_mote,
        frames=frames,
        seed=21,
        coll=col_vfx,
    )

    # 3-Slide Gallery Inspection Camera:
    # S1 (f 1..18): Medium Portrait diagonal w/ raised bangles & swimming fish
    # S2 (f 19..33): Tight golden-lit facial study w/ pearl nath & crown reflection
    # S3 (f 34..48): Lower prop study w/ round crimson bolster, brass kalash & pearl thali
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0021")
    cam_data.lens = 55.0
    cam_data.clip_start = 0.08
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.4
    cam = bpy.data.objects.new("Hero_Cam_REF0021", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    f1 = 1
    f1_end = max(2, round(frames * 0.36))
    f2_start = min(frames, f1_end + 1)
    f2_end = max(f2_start + 1, round(frames * 0.68))
    f3_start = min(frames, f2_end + 1)

    cam_beats = [
        (f1,       Vector((-0.02, -2.15, 0.92)), Vector((0.08, 0.04, 0.88)), 52.0),
        (f1_end,   Vector((0.02,  -2.05, 0.94)), Vector((0.06, 0.04, 0.90)), 54.0),
        (f2_start, Vector((-0.24, -1.05, 1.18)), Vector((-0.17, 0.02, 1.14)), 75.0),
        (f2_end,   Vector((-0.20, -1.00, 1.18)), Vector((-0.17, 0.02, 1.13)), 78.0),
        (f3_start, Vector((0.04,  -1.48, 0.56)), Vector((0.04, -0.25, 0.28)), 56.0),
        (frames,   Vector((0.08,  -1.42, 0.52)), Vector((0.08, -0.26, 0.26)), 58.0),
    ]
    for fc, pos, tgt, lens in cam_beats:
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.dof.focus_distance = (tgt - pos).length
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    # Hero frame right in Slide 1's luminous medium portrait diagonal
    return max(1, round(frames * 0.20))
