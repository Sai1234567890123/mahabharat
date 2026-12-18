"""Bespoke Blender scene module for REF-0036: Bamboo Clearing Blade Duel, Shockwave Cut & Falling Fish Gag.

Matches work/contact_sheets/REF-0036_DfuZDYEyvxv.jpg & manifest spec:
- Sunlit sage-green bamboo forest clearing with rustic wooden tea-hut, dining table,
  ceramic soup bowl, plate, and golden roasted fish.
- Stylized straw-hat grey warrior cat with gleaming katana blade calmly deflecting
  three dark ambush ninja rats with glowing red eyes.
- Instanced bamboo grove layout with two-segment sliceable bamboo stalks (fixed
  lower stump + upper stalk & foliage crown).
- Beat choreography across `frames`:
  1) Table parry deflects ambush rat and knocks roasted fish spinning skyward;
  2) Aerial bamboo clash with crimson/white crescent slash arcs;
  3) Expanding neon violet shockwave ring slices surrounding bamboo trunks at mid-height
     so upper stalks tilt & collapse inward;
  4) Cat sits calmly back at the table as the roasted fish lands cleanly back on his plate.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_sliceable_bamboo_grove(
    bamboo_mat: bpy.types.Material,
    leaf_mat: bpy.types.Material,
    frames: int,
    f_cut: int,
    coll: bpy.types.Collection,
) -> None:
    """Create an instanced clearing ring of two-part sliceable bamboo stalks that topple inward on shockwave cut."""
    rng = random.Random(3601)
    cut_z = 1.55
    f_fall_end = min(frames, f_cut + max(4, round(frames * 0.22)))

    # Arrange ~36 bamboo stalks around the sandy clearing perimeter (radius 4.4 .. 13.5)
    for i in range(36):
        ang = (i / 36.0) * math.tau + rng.uniform(-0.08, 0.08)
        dist = rng.uniform(4.4, 13.2)
        bx = math.cos(ang) * dist
        by = math.sin(ang) * dist + 1.0
        # Keep camera sightline corridor open along -Y
        if by < -2.2 and abs(bx) < 2.6:
            continue

        r_stalk = rng.uniform(0.085, 0.145)
        upper_h = rng.uniform(5.2, 8.2)

        # Fixed lower stump from z=0 to cut_z
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=10,
            radius=r_stalk,
            depth=cut_z,
            location=(bx, by, cut_z * 0.5),
        )
        stump = bpy.context.active_object
        stump.name = f"Bamboo_Stump_{i:02d}"
        stump.data.materials.append(bamboo_mat)
        scene_kit.link_to(stump, coll)

        # Sliceable upper trunk pivoted right at (bx, by, cut_z)
        pivot = bpy.data.objects.new(f"Bamboo_UpperPivot_{i:02d}", None)
        bpy.context.scene.collection.objects.link(pivot)
        scene_kit.link_to(pivot, coll)
        pivot.location = (bx, by, cut_z)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=10,
            radius=r_stalk * 0.92,
            depth=upper_h,
            location=(0.0, 0.0, upper_h * 0.5),
        )
        upper = bpy.context.active_object
        upper.name = f"Bamboo_UpperTrunk_{i:02d}"
        upper.data.materials.append(bamboo_mat)
        scene_kit.link_to(upper, coll)
        upper.parent = pivot

        # Leafy sage canopy tuft near top of upper stalk
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1,
            radius=r_stalk * 5.2,
            location=(0.0, 0.0, upper_h * 0.86),
        )
        tuft = bpy.context.active_object
        tuft.name = f"Bamboo_LeafTuft_{i:02d}"
        tuft.scale = (1.5, 1.5, 0.65)
        tuft.data.materials.append(leaf_mat)
        scene_kit.link_to(tuft, coll)
        tuft.parent = pivot

        # Inward collapse rotation perpendicular to radial direction toward clearing center
        inward_dir = Vector((-bx, -by, 0.0)).normalized()
        tilt_axis = Vector((-inward_dir.y, inward_dir.x, 0.0)).normalized()
        tilt_angle = math.radians(rng.uniform(52.0, 74.0))
        q_fall = Matrix.Rotation(tilt_angle, 3, tilt_axis).to_euler()
        delay = min(3, i % 4)
        f_start = min(frames - 2, f_cut + delay)
        f_end = min(frames, f_fall_end + delay)

        for f, loc_off, rot_eul in (
            (1, (bx, by, cut_z), Euler((0.0, 0.0, 0.0), "XYZ")),
            (f_start, (bx, by, cut_z), Euler((0.0, 0.0, 0.0), "XYZ")),
            (f_end, (bx + inward_dir.x * 0.25, by + inward_dir.y * 0.25, cut_z - 0.12), q_fall),
        ):
            pivot.location = loc_off
            pivot.rotation_euler = rot_eul
            pivot.keyframe_insert("location", frame=f)
            pivot.keyframe_insert("rotation_euler", frame=f)


def _build_tea_hut_and_table(
    wood_mat: bpy.types.Material,
    straw_mat: bpy.types.Material,
    ceramic_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build rustic wooden tea-hut pavilion & foreground dining table with soup bowl and plate."""
    # Rustic wooden tea hut behind dining table (y ~ +3.6)
    hut_root = bpy.data.objects.new("Rustic_Tea_Hut", None)
    bpy.context.scene.collection.objects.link(hut_root)
    scene_kit.link_to(hut_root, coll)
    hut_root.location = (0.0, 3.6, 0.0)

    for px in (-2.2, 2.2):
        for py in (-1.3, 1.3):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=2.6, location=(px, py, 1.3))
            post = bpy.context.active_object
            post.name = f"Hut_Post_{px:+.0f}_{py:+.0f}"
            post.data.materials.append(wood_mat)
            scene_kit.link_to(post, coll)
            post.parent = hut_root

    # Thatched gabled straw roof
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.2, radius2=0.1, depth=1.55, location=(0.0, 0.0, 3.15), rotation=(0.0, 0.0, math.radians(45.0)))
    roof = bpy.context.active_object
    roof.name = "Hut_Thatch_Roof"
    roof.scale = (1.15, 0.85, 1.0)
    roof.data.materials.append(straw_mat)
    scene_kit.link_to(roof, coll)
    roof.parent = hut_root

    # Wooden dining table at (0.0, 0.0, 0.0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.72))
    top = bpy.context.active_object
    top.name = "Dining_Table_Top"
    top.scale = (1.85, 0.95, 0.08)
    top.data.materials.append(wood_mat)
    scene_kit.link_to(top, coll)

    for lx in (-0.75, 0.75):
        for ly in (-0.36, 0.36):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, ly, 0.36))
            leg = bpy.context.active_object
            leg.name = f"Table_Leg_{lx:+.2f}_{ly:+.2f}"
            leg.scale = (0.09, 0.09, 0.72)
            leg.data.materials.append(wood_mat)
            scene_kit.link_to(leg, coll)

    # Ceramic soup bowl & empty plate waiting for the falling roasted fish
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=0.14, location=(-0.32, -0.10, 0.82))
    bowl = bpy.context.active_object
    bowl.name = "Soup_Bowl"
    bowl.scale = (1.0, 1.0, 0.55)
    bowl.data.materials.append(ceramic_mat)
    scene_kit.link_to(bowl, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.22, depth=0.025, location=(0.24, -0.08, 0.775))
    plate = bpy.context.active_object
    plate.name = "Fish_Plate"
    plate.data.materials.append(ceramic_mat)
    scene_kit.link_to(plate, coll)


def _build_strawhat_cat(
    fur_mat: bpy.types.Material,
    straw_mat: bpy.types.Material,
    eye_mat: bpy.types.Material,
    blade_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build the calm straw-hat grey warrior cat with glowing emerald eyes and gleaming blade."""
    root = bpy.data.objects.new("StrawHat_Warrior_Cat", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    # Torso & head
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.24, location=(0.0, 0.0, 0.42))
    body = bpy.context.active_object
    body.name = "Cat_Body"
    body.scale = (0.95, 0.85, 1.35)
    body.data.materials.append(fur_mat)
    scene_kit.link_to(body, coll)
    body.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.21, location=(0.0, -0.02, 0.84))
    head = bpy.context.active_object
    head.name = "Cat_Head"
    head.scale = (1.12, 0.98, 0.95)
    head.data.materials.append(fur_mat)
    scene_kit.link_to(head, coll)
    head.parent = root

    # Pointed cat ears & glowing green eyes
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cone_add(
            vertices=6,
            radius1=0.075,
            radius2=0.01,
            depth=0.18,
            location=(side * 0.14, 0.0, 1.04),
            rotation=(0.0, math.radians(-18.0 * side), 0.0),
        )
        ear = bpy.context.active_object
        ear.name = f"Cat_Ear_{side:+.0f}"
        ear.data.materials.append(fur_mat)
        scene_kit.link_to(ear, coll)
        ear.parent = root

        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.036, location=(side * 0.085, -0.19, 0.85))
        eye = bpy.context.active_object
        eye.name = f"Cat_Eye_{side:+.0f}"
        eye.data.materials.append(eye_mat)
        scene_kit.link_to(eye, coll)
        eye.parent = root

    # Wide woven conical straw hat perched atop cat ears
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.48, radius2=0.04, depth=0.24, location=(0.0, 0.0, 1.06))
    hat = bpy.context.active_object
    hat.name = "Cat_StrawHat"
    hat.data.materials.append(straw_mat)
    scene_kit.link_to(hat, coll)
    hat.parent = root

    # Gleaming cel-shaded katana blade extending cleanly from right paw
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.56, -0.18, 0.62),
        rotation=(0.0, math.radians(-22.0), math.radians(-18.0)),
    )
    blade = bpy.context.active_object
    blade.name = "Cat_Katana_Blade"
    blade.scale = (1.15, 0.025, 0.075)
    blade.data.materials.append(blade_mat)
    scene_kit.link_to(blade, coll)
    blade.parent = root

    return root


def _build_ninja_rat(
    name: str,
    dark_mat: bpy.types.Material,
    red_eye_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an ambush ninja rat silhouette with round ears and glowing red eyes."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.22, location=(0.0, 0.0, 0.36))
    body = bpy.context.active_object
    body.name = f"{name}_Body"
    body.scale = (1.0, 0.9, 1.25)
    body.data.materials.append(dark_mat)
    scene_kit.link_to(body, coll)
    body.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.17, location=(0.0, -0.06, 0.72))
    head = bpy.context.active_object
    head.name = f"{name}_Head"
    head.scale = (0.95, 1.25, 0.90)
    head.data.materials.append(dark_mat)
    scene_kit.link_to(head, coll)
    head.parent = root

    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=14,
            radius=0.095,
            depth=0.03,
            location=(side * 0.14, 0.0, 0.88),
            rotation=(math.radians(90.0), 0.0, math.radians(-16.0 * side)),
        )
        ear = bpy.context.active_object
        ear.name = f"{name}_Ear_{side:+.0f}"
        ear.data.materials.append(dark_mat)
        scene_kit.link_to(ear, coll)
        ear.parent = root

        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.028, location=(side * 0.065, -0.21, 0.74))
        eye = bpy.context.active_object
        eye.name = f"{name}_RedEye_{side:+.0f}"
        eye.data.materials.append(red_eye_mat)
        scene_kit.link_to(eye, coll)
        eye.parent = root

    return root


def _build_roasted_fish(fish_mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    """Sculpt the golden-brown roasted fish tossed skyward and landing back on the plate."""
    root = bpy.data.objects.new("Roasted_Fish", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.13, location=(0.0, 0.0, 0.0))
    body = bpy.context.active_object
    body.name = "Fish_Body"
    body.scale = (1.65, 0.65, 0.38)
    body.data.materials.append(fish_mat)
    scene_kit.link_to(body, coll)
    body.parent = root

    bpy.ops.mesh.primitive_cone_add(
        vertices=6,
        radius1=0.09,
        radius2=0.01,
        depth=0.14,
        location=(0.24, 0.0, 0.0),
        rotation=(0.0, math.radians(-90.0), 0.0),
    )
    tail = bpy.context.active_object
    tail.name = "Fish_Tail"
    tail.scale = (1.0, 0.35, 1.0)
    tail.data.materials.append(fish_mat)
    scene_kit.link_to(tail, coll)
    tail.parent = root
    return root


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -0.85
    col_env = scene_kit.make_collection("REF0036_BambooClearing")
    col_cast = scene_kit.make_collection("REF0036_CatAndRats")
    col_vfx = scene_kit.make_collection("REF0036_ShockwaveSlash")
    col_lit = scene_kit.make_collection("REF0036_CamLights")

    f_toss = max(4, round(frames * 0.25))
    f_apex = max(f_toss + 4, round(frames * 0.48))
    f_cut = max(f_apex + 3, round(frames * 0.62))
    f_land = max(f_cut + 5, round(frames * 0.86))
    hero_frame = min(frames, f_cut + 2)

    # Airy sunlit sage-blue daylight sky
    scene_kit.setup_world_sky(
        horizon_col=(0.62, 0.72, 0.54, 1.0),
        mid_col=(0.42, 0.62, 0.72, 1.0),
        zenith_col=(0.24, 0.44, 0.66, 1.0),
        strength=0.75,
        sun_dir=(0.35, 0.45, 0.82),
        sun_col=(1.0, 0.94, 0.78, 1.0),
        sun_glow_power=16.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_Clearing_SandyEarth",
        (0.24, 0.18, 0.12, 1.0),
        (0.46, 0.36, 0.24, 1.0),
        (0.68, 0.56, 0.38, 1.0),
        roughness=0.88,
        bump_strength=0.22,
    )
    mat_bamboo = scene_kit.make_painterly_mat(
        "Mat_Sage_Bamboo",
        (0.09, 0.20, 0.08, 1.0),
        (0.22, 0.40, 0.16, 1.0),
        (0.42, 0.60, 0.26, 1.0),
        roughness=0.45,
        bump_strength=0.14,
    )
    mat_leaf = scene_kit.make_painterly_mat(
        "Mat_Bamboo_Leaves",
        (0.06, 0.16, 0.06, 1.0),
        (0.16, 0.34, 0.12, 1.0),
        (0.34, 0.54, 0.20, 1.0),
        roughness=0.72,
    )
    mat_wood = scene_kit.make_painterly_mat(
        "Mat_TeaHut_Wood",
        (0.14, 0.08, 0.04, 1.0),
        (0.34, 0.20, 0.10, 1.0),
        (0.52, 0.34, 0.18, 1.0),
        roughness=0.68,
    )
    mat_straw = scene_kit.make_painterly_mat(
        "Mat_Straw_Ochre",
        (0.32, 0.22, 0.08, 1.0),
        (0.66, 0.52, 0.22, 1.0),
        (0.88, 0.76, 0.38, 1.0),
        roughness=0.78,
    )
    mat_fur = scene_kit.make_painterly_mat(
        "Mat_Cat_CoolGreyFur",
        (0.16, 0.18, 0.22, 1.0),
        (0.34, 0.38, 0.44, 1.0),
        (0.56, 0.60, 0.68, 1.0),
        roughness=0.62,
    )
    mat_rat_dark = scene_kit.make_painterly_mat(
        "Mat_NinjaRat_Dark",
        (0.03, 0.03, 0.04, 1.0),
        (0.08, 0.08, 0.11, 1.0),
        (0.18, 0.18, 0.24, 1.0),
        roughness=0.58,
    )
    mat_ceramic = scene_kit.make_flat_mat("Mat_Tea_Ceramic", (0.76, 0.78, 0.70, 1.0), roughness=0.25)
    mat_fish = scene_kit.make_painterly_mat(
        "Mat_Roasted_Fish",
        (0.28, 0.12, 0.03, 1.0),
        (0.68, 0.36, 0.10, 1.0),
        (0.92, 0.62, 0.22, 1.0),
        roughness=0.40,
    )
    mat_blade = scene_kit.make_emissive_mat("Mat_Gleaming_Blade", (0.76, 0.92, 1.0, 1.0), strength=2.2)
    mat_green_eye = scene_kit.make_emissive_mat("Mat_Cat_GreenEye", (0.14, 0.92, 0.38, 1.0), strength=2.4)
    mat_red_eye = scene_kit.make_emissive_mat("Mat_Rat_RedEye", (1.0, 0.08, 0.08, 1.0), strength=5.0)
    mat_crimson_slash = scene_kit.make_emissive_mat("Mat_Crimson_Slash", (1.0, 0.08, 0.16, 1.0), strength=8.0)
    mat_violet_ring = scene_kit.make_emissive_mat("Mat_Violet_Shockwave", (0.62, 0.14, 1.0, 1.0), strength=6.5)

    scene_kit.add_terrain("Bamboo_Clearing_Ground", size=90.0, subdivisions=40, hill_amp=0.45, seed=36, mat=mat_earth, coll=col_env)
    _build_sliceable_bamboo_grove(mat_bamboo, mat_leaf, frames=frames, f_cut=f_cut, coll=col_env)
    _build_tea_hut_and_table(mat_wood, mat_straw, mat_ceramic, col_env)

    # Straw-hat cat: seated at table -> leaps/dives from treetops -> unleashes shockwave -> sits back calmly
    cat = _build_strawhat_cat(mat_fur, mat_straw, mat_green_eye, mat_blade, col_cast)
    cat_keys = [
        (1,      (0.0, 0.58, 0.38), (0.0, 0.0, 0.0)),
        (f_toss, (0.0, 0.58, 0.45), (0.0, 0.0, 28.0)),
        (f_apex, (-0.3, 0.10, 4.4), (24.0, 0.0, -24.0)),
        (f_cut,  (0.0, -0.35, 1.45), (14.0, 0.0, 18.0)),
        (f_land, (0.0, 0.58, 0.38), (0.0, 0.0, 0.0)),
        (frames, (0.0, 0.58, 0.38), (0.0, 0.0, 0.0)),
    ]
    for f, pos, rot_d in cat_keys:
        fc = max(1, min(frames, f))
        cat.location = pos
        cat.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        cat.keyframe_insert("location", frame=fc)
        cat.keyframe_insert("rotation_euler", frame=fc)

    # Roasted fish tossed skyward on parry & landing right back on the plate
    fish = _build_roasted_fish(mat_fish, col_cast)
    fish_keys = [
        (1,      (0.24, -0.08, 0.83), (0.0, 0.0, 0.0)),
        (f_toss, (0.24, -0.08, 0.95), (25.0, 40.0, 60.0)),
        (f_apex, (0.24, -0.08, 6.20), (180.0, 280.0, 320.0)),
        (f_cut,  (0.24, -0.08, 4.80), (260.0, 420.0, 500.0)),
        (f_land, (0.24, -0.08, 0.83), (360.0, 720.0, 720.0)),
        (frames, (0.24, -0.08, 0.83), (360.0, 720.0, 720.0)),
    ]
    for f, pos, rot_d in fish_keys:
        fc = max(1, min(frames, f))
        fish.location = pos
        fish.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        fish.keyframe_insert("location", frame=fc)
        fish.keyframe_insert("rotation_euler", frame=fc)

    # Three ambush ninja rats deflected into comedic tumbles
    for idx, (rx0, ry0, rx1, ry1) in enumerate((
        (-1.45, -0.25, -3.8, -1.8),
        (1.55, -0.15, 4.1, -1.2),
        (0.15, -1.65, 1.4, -4.2),
    )):
        rat = _build_ninja_rat(f"Ambush_NinjaRat_{idx}", mat_rat_dark, mat_red_eye, col_cast)
        scene_kit.key_transform(
            rat,
            1,
            f_cut,
            loc_start=(rx0, ry0, 0.0),
            loc_end=(rx1, ry1, 1.65),
            rot_start_deg=(0.0, 0.0, idx * 40.0),
            rot_end_deg=(240.0, 180.0, idx * 40.0 + 320.0),
        )

    # Aerial crimson & white crescent slash arcs
    slash_root = bpy.data.objects.new("Aerial_Slash_Arcs", None)
    bpy.context.scene.collection.objects.link(slash_root)
    scene_kit.link_to(slash_root, col_vfx)
    for j, (p0, p1, lift, mat_u) in enumerate((
        ((-1.2, 0.0, 2.8), (1.4, 0.2, 4.2), 0.75, mat_crimson_slash),
        ((1.3, -0.1, 3.6), (-1.3, 0.3, 2.2), -0.65, mat_blade),
    )):
        arc = scene_kit.add_energy_trail(
            f"Slash_Crescent_{j}", p0, p1, arc_lift=lift, radius=0.055, mat=mat_u, coll=col_vfx
        )
        arc.parent = slash_root
    for f, sc in ((1, 0.001), (f_toss, 0.001), (f_apex, 1.15), (f_cut, 0.001)):
        slash_root.scale = (sc, sc, sc)
        slash_root.keyframe_insert("scale", frame=max(1, min(frames, f)))

    # Expanding neon purple/violet shockwave ring slicing the bamboo grove at z=1.55
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.0,
        minor_radius=0.085,
        major_segments=64,
        minor_segments=10,
        location=(0.0, 0.0, 1.55),
    )
    shock_ring = bpy.context.active_object
    shock_ring.name = "Violet_Shockwave_Ring"
    shock_ring.visible_shadow = False
    shock_ring.data.materials.append(mat_violet_ring)
    scene_kit.link_to(shock_ring, col_vfx)

    for f, rad_sc in (
        (1, 0.001),
        (max(2, f_cut - 1), 0.001),
        (f_cut, 2.4),
        (hero_frame, 6.2),
        (min(frames, f_cut + 6), 12.5),
        (frames, 0.001),
    ):
        shock_ring.scale = (rad_sc, rad_sc, 1.0 if rad_sc > 0.1 else 0.001)
        shock_ring.keyframe_insert("scale", frame=max(1, min(frames, f)))

    # Sunlight + soft sage bounce + sunlit bamboo dust puffs
    scene_kit.add_sun(
        "Bamboo_Clear_Sun",
        rot_deg=(38.0, 18.0, -30.0),
        energy=3.2,
        color=(1.0, 0.94, 0.80),
        angle_deg=3.0,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Clearing_Sage_Bounce",
        loc=(0.0, -4.5, 4.5),
        target=(0.0, 0.5, 1.2),
        energy=160.0,
        size=7.0,
        color=(0.76, 0.94, 0.72),
        coll=col_lit,
    )

    scene_kit.add_animated_particles(
        "Bamboo_Leaf_Dust",
        count=40,
        origin_box=((-4.5, 4.5), (-2.5, 4.5), (0.3, 3.8)),
        vel_range=((-0.25, 0.25), (-0.15, 0.15), (-0.25, 0.35)),
        radius=0.022,
        mat=mat_leaf,
        frames=frames,
        seed=36,
        streak_scale=(1.4, 0.7, 0.35),
        coll=col_vfx,
    )

    # Dynamic multi-beat camera: table staging -> upward fish tilt -> wide shockwave lock-off -> calm table return
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0036")
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0
    cam = bpy.data.objects.new("Hero_Cam_REF0036", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_beats = [
        (1,         Vector((0.35, -3.8, 1.35)),  Vector((0.0, 0.2, 0.95)), 38.0),
        (f_toss,    Vector((-0.45, -4.2, 1.45)), Vector((0.0, 0.1, 1.35)), 34.0),
        (f_apex,    Vector((0.8, -6.2, 1.65)),   Vector((0.0, 0.2, 3.60)), 28.0),
        (hero_frame,Vector((0.0, -10.4, 2.35)),  Vector((0.0, 0.6, 1.75)), 24.0),
        (f_land,    Vector((0.45, -3.5, 1.48)),  Vector((0.1, 0.0, 0.88)), 40.0),
        (frames,    Vector((0.25, -3.3, 1.42)),  Vector((0.1, 0.0, 0.86)), 42.0),
    ]
    for f, pos, tgt, lens_mm in cam_beats:
        fc = max(1, min(frames, f))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens_mm
        cam_data.dof.focus_distance = max(0.5, (tgt - pos).length)
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    return hero_frame
