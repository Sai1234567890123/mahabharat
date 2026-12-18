"""Bespoke Blender scene module for CON-0019: Hastinapur Sabha Cosmic Reveal (S5E10).

Matches REF-0007_Dc1BUYGPC9V.jpg & manifest spec:
- Dim indigo carved-pillar Sabha court (`SM_Dwaraka_palace_0`, `SM_Dwaraka_gold_shikhara_0`,
  `Urli` lotus bowls, and procedural fluted Indian Sabha colonnade pillars) dissolving
  behind the dais into a deep cosmic starfield.
- Krishna Vishwaroopa (`krishna`) rising from grounded predatory court tension into
  weightless divine levitation (`z` lift across frames).
- Blazing procedural solar halo & spinning Sudarshana Chakra wheel behind Krishna,
  flanked by hovering radiant `SM_krk_conch` and `SM_krk_gada` silhouettes.
- Animated lighting shift from cool indigo hall shadows to blinding golden cosmic
  backlight, paired with a slow steady low push-in camera.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Builders (Sabha Pillar, Lotus Dais, Solar Halo & Sudarshana Chakra)
# ---------------------------------------------------------------------------

def _build_sabha_pillar(
    name: str,
    loc: tuple[float, float, float],
    height: float,
    stone_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a carved octagonal Indian Sabha court pillar with golden capital band."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Stepped square plinth base
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.35))
    base = bpy.context.active_object
    base.name = f"{name}_Base"
    base.scale = (1.15, 1.15, 0.70)
    base.data.materials.append(stone_mat)
    scene_kit.link_to(base, coll)
    base.parent = root

    # Octagonal carved shaft
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8, radius=0.42, depth=height - 1.4, location=(0.0, 0.0, 0.70 + (height - 1.4) * 0.5)
    )
    shaft = bpy.context.active_object
    shaft.name = f"{name}_Shaft"
    shaft.data.materials.append(stone_mat)
    scene_kit.link_to(shaft, coll)
    shaft.parent = root

    # Gold ornate collar & bracket capital
    for z_ring, r_ring in ((height * 0.28, 0.46), (height - 0.85, 0.48), (height - 0.55, 0.58)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_ring, minor_radius=0.06, major_segments=24, minor_segments=8,
            location=(0.0, 0.0, z_ring),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_Band_{z_ring:.1f}"
        ring.data.materials.append(gold_mat)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, height - 0.28))
    cap = bpy.context.active_object
    cap.name = f"{name}_Capital"
    cap.scale = (1.35, 1.35, 0.56)
    cap.data.materials.append(stone_mat)
    scene_kit.link_to(cap, coll)
    cap.parent = root

    return root


def _build_sudarshana_solar_halo(
    loc: tuple[float, float, float],
    gold_mat: bpy.types.Material,
    solar_emissive_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build a multi-ringed spinning Sudarshana Chakra & blazing cosmic solar ray halo."""
    halo_root = bpy.data.objects.new("Cosmic_Solar_Halo_Root", None)
    bpy.context.scene.collection.objects.link(halo_root)
    scene_kit.link_to(halo_root, coll)
    halo_root.location = loc

    # Spinning Chakra wheel
    chakra_root = bpy.data.objects.new("Sudarshana_Chakra_Wheel", None)
    bpy.context.scene.collection.objects.link(chakra_root)
    scene_kit.link_to(chakra_root, coll)
    chakra_root.parent = halo_root

    for rad, minor_r, segs, m_use, tag in (
        (0.75, 0.04, 36, solar_emissive_mat, "InnerRing"),
        (1.32, 0.055, 48, gold_mat, "OuterRim"),
        (2.05, 0.032, 64, solar_emissive_mat, "CosmicAuraRing"),
    ):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad, minor_radius=minor_r,
            major_segments=segs, minor_segments=10,
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Chakra_{tag}"
        ring.data.materials.append(m_use)
        scene_kit.link_to(ring, coll)
        ring.parent = chakra_root

    # Serrated Sudarshana teeth + radial solar rays
    num_teeth = 16
    for i in range(num_teeth):
        ang = (2.0 * math.pi * i) / num_teeth
        tx = math.cos(ang) * 1.48
        tz = math.sin(ang) * 1.48
        bpy.ops.mesh.primitive_cone_add(
            vertices=4, radius1=0.11, radius2=0.008, depth=0.38,
            location=(tx, 0.0, tz),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        tooth = bpy.context.active_object
        tooth.name = f"Chakra_Tooth_{i:02d}"
        tooth.data.materials.append(solar_emissive_mat if i % 2 == 0 else gold_mat)
        scene_kit.link_to(tooth, coll)
        tooth.parent = chakra_root

    # Long blazing solar halo rays radiating outward behind Krishna
    num_rays = 24
    for i in range(num_rays):
        ang = (2.0 * math.pi * i) / num_rays
        r_len = 2.6 if i % 2 == 0 else 1.85
        rx = math.cos(ang) * (1.2 + r_len * 0.5)
        rz = math.sin(ang) * (1.2 + r_len * 0.5)
        bpy.ops.mesh.primitive_cone_add(
            vertices=4, radius1=0.065, radius2=0.004, depth=r_len,
            location=(rx, 0.14, rz),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        ray = bpy.context.active_object
        ray.name = f"Solar_Halo_Ray_{i:02d}"
        ray.data.materials.append(solar_emissive_mat)
        scene_kit.link_to(ray, coll)
        ray.parent = halo_root

    return halo_root, chakra_root


def _build_cosmic_starfield(
    star_mat: bpy.types.Material,
    gold_star_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Populate a curving cosmic starfield dome behind the Sabha dais."""
    rng = random.Random(1907)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.045)
    proto_w = bpy.context.active_object
    proto_w.data.materials.append(star_mat)
    mesh_w = proto_w.data
    bpy.data.objects.remove(proto_w, do_unlink=True)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.06)
    proto_g = bpy.context.active_object
    proto_g.data.materials.append(gold_star_mat)
    mesh_g = proto_g.data
    bpy.data.objects.remove(proto_g, do_unlink=True)

    for i in range(180):
        ang = rng.uniform(-math.pi * 0.42, math.pi * 0.42)
        dist = rng.uniform(11.0, 26.0)
        sx = math.sin(ang) * dist
        sy = 4.0 + math.cos(ang) * dist
        sz = rng.uniform(0.6, 14.5)
        m_data = mesh_g if i % 3 == 0 else mesh_w
        star = bpy.data.objects.new(f"Cosmic_Star_{i:03d}", m_data)
        bpy.context.scene.collection.objects.link(star)
        scene_kit.link_to(star, coll)
        star.location = (sx, sy, sz)
        s = rng.uniform(0.45, 1.5)
        star.scale = (s, s, s)


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build CON-0019: Hastinapur Sabha Cosmic Reveal."""
    col_arch = scene_kit.make_collection("CON0019_Sabha_Court")
    col_hero = scene_kit.make_collection("CON0019_Krishna_Vishwaroopa")
    col_vfx = scene_kit.make_collection("CON0019_Cosmic_VFX")
    col_lit = scene_kit.make_collection("CON0019_Lights_Cam")

    # Deep nocturnal indigo dissolving into cosmic amber-gold horizon glow
    scene_kit.setup_world_sky(
        horizon_col=(0.08, 0.045, 0.14, 1.0),
        mid_col=(0.015, 0.022, 0.085, 1.0),
        zenith_col=(0.004, 0.006, 0.028, 1.0),
        strength=0.48,
        sun_dir=(0.0, 0.96, 0.22),
        sun_col=(1.0, 0.72, 0.24, 1.0),
        sun_glow_power=20.0,
    )

    mat_indigo_marble = scene_kit.make_painterly_mat(
        "Mat_Sabha_Indigo_Marble",
        (0.008, 0.014, 0.045, 1.0),
        (0.024, 0.042, 0.115, 1.0),
        (0.055, 0.095, 0.220, 1.0),
        roughness=0.22,
        bump_strength=0.14,
        noise_scale=6.0,
    )
    mat_pillar_stone = scene_kit.make_painterly_mat(
        "Mat_Sabha_Carved_Stone",
        (0.012, 0.018, 0.055, 1.0),
        (0.035, 0.052, 0.135, 1.0),
        (0.095, 0.125, 0.250, 1.0),
        roughness=0.58,
        bump_strength=0.32,
        noise_scale=9.0,
    )
    mat_burnished_gold = scene_kit.make_painterly_mat(
        "Mat_Divine_Gold",
        (0.28, 0.14, 0.02, 1.0),
        (0.82, 0.56, 0.12, 1.0),
        (1.0, 0.88, 0.42, 1.0),
        roughness=0.22,
        metallic=0.92,
        bump_strength=0.14,
    )
    mat_solar_glow = scene_kit.make_emissive_mat("Mat_Blazing_Solar_Halo", (1.0, 0.68, 0.16, 1.0), strength=7.5)
    mat_star_white = scene_kit.make_emissive_mat("Mat_Cosmic_Star_White", (0.78, 0.88, 1.0, 1.0), strength=8.0)
    mat_star_gold = scene_kit.make_emissive_mat("Mat_Cosmic_Star_Gold", (1.0, 0.78, 0.28, 1.0), strength=9.0)
    mat_nebula = scene_kit.make_emissive_mat("Mat_Cosmic_Nebula_Arc", (1.0, 0.56, 0.14, 1.0), strength=4.5)

    # 1. Polished indigo marble court floor & raised central dais
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=32, y_subdivisions=32, size=64.0, location=(0.0, 2.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Sabha_Marble_Floor"
    floor.data.materials.append(mat_indigo_marble)
    scene_kit.link_to(floor, col_arch)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.6, depth=0.38, location=(0.0, 3.2, 0.19))
    dais = bpy.context.active_object
    dais.name = "Sabha_Lotus_Dais"
    dais.data.materials.append(mat_burnished_gold)
    scene_kit.link_to(dais, col_arch)

    # 2. Fluted carved Sabha colonnade aisle + Dwaraka palace backdrop + Urlis
    for side, sx in (("L", -1.0), ("R", 1.0)):
        for row_idx, py in enumerate((-4.5, -0.8, 2.8, 6.4)):
            _build_sabha_pillar(
                f"Sabha_Pillar_{side}_{row_idx}",
                (sx * 4.4, py, 0.0),
                height=7.8,
                stone_mat=mat_pillar_stone,
                gold_mat=mat_burnished_gold,
                coll=col_arch,
            )
        for u_idx, uy in enumerate((-2.6, 1.0)):
            scene_kit.import_mesh(
                "Urli",
                f"Sabha_Lotus_Urli_{side}_{u_idx}",
                loc=(sx * 2.9, uy, 0.0),
                rot_deg=(0, 0, 0),
                target_height=0.58,
                mat=mat_burnished_gold,
                coll=col_arch,
            )
            scene_kit.add_point_light(
                f"Urli_Flame_{side}_{u_idx}",
                loc=(sx * 2.9, uy, 0.72),
                energy=85.0,
                color=(1.0, 0.56, 0.18),
                radius=0.22,
                coll=col_lit,
            )

    # Distant palace arch silhouette framing cosmic void
    for side, sx in (("L", -1.0), ("R", 1.0)):
        scene_kit.import_mesh(
            "SM_Dwaraka_palace_0",
            f"Sabha_Arch_Wing_{side}",
            loc=(sx * 8.2, 10.5, 0.0),
            rot_deg=(0, 0, sx * -15.0),
            target_height=11.0,
            mat=mat_pillar_stone,
            coll=col_arch,
        )
        scene_kit.import_mesh(
            "SM_Dwaraka_gold_shikhara_0",
            f"Sabha_Crown_Shikhara_{side}",
            loc=(sx * 6.5, 9.2, 7.6),
            rot_deg=(0, 0, 0),
            target_height=4.8,
            ground=False,
            mat=mat_burnished_gold,
            coll=col_arch,
        )

    # 3. Krishna Vishwaroopa Hero Rig + Levitation + Blazing Solar Halo & Chakra/Gada/Conch
    krishna_root = bpy.data.objects.new("Krishna_Vishwaroopa_Root", None)
    bpy.context.scene.collection.objects.link(krishna_root)
    scene_kit.link_to(krishna_root, col_hero)

    krishna = scene_kit.import_hero(
        "krishna",
        "Krishna_Vishwaroopa",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.96,
        ground=True,
        coll=col_hero,
    )
    if krishna:
        krishna.parent = krishna_root

    # Low grounded predatory stalk/tension -> weightless divine levitation
    scene_kit.key_transform(
        krishna_root,
        1,
        frames,
        loc_start=(0.0, 3.6, 0.38),
        loc_end=(0.0, 3.1, 1.08),
        rot_start_deg=(4.0, 0.0, 0.0),
        rot_end_deg=(-2.0, 0.0, 0.0),
    )

    halo_root, chakra = _build_sudarshana_solar_halo((0.0, 0.35, 1.48), mat_burnished_gold, mat_solar_glow, col_hero)
    halo_root.parent = krishna_root
    scene_kit.key_transform(
        chakra,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(0.0, 180.0, 0.0),
    )

    # Radiant Gada & Conch floating beside Krishna
    gada = scene_kit.import_mesh(
        "SM_krk_gada",
        "Vishwaroopa_Radiant_Gada",
        loc=(-1.05, -0.05, 1.35),
        rot_deg=(12.0, -18.0, 10.0),
        target_size=1.20,
        ground=False,
        mat=mat_burnished_gold,
        coll=col_hero,
    )
    if gada:
        gada.parent = krishna_root
        scene_kit.key_transform(
            gada,
            1,
            frames,
            loc_start=(-1.05, -0.05, 1.10),
            loc_end=(-1.12, -0.10, 1.52),
            rot_start_deg=(12.0, -18.0, 10.0),
            rot_end_deg=(4.0, -12.0, 28.0),
        )

    conch = scene_kit.import_mesh(
        "SM_krk_conch",
        "Vishwaroopa_Radiant_Conch",
        loc=(1.05, -0.05, 1.38),
        rot_deg=(-10.0, 15.0, -25.0),
        target_size=0.58,
        ground=False,
        mat=mat_burnished_gold,
        coll=col_hero,
    )
    if conch:
        conch.parent = krishna_root
        scene_kit.key_transform(
            conch,
            1,
            frames,
            loc_start=(1.05, -0.05, 1.15),
            loc_end=(1.12, -0.10, 1.55),
            rot_start_deg=(-10.0, 15.0, -25.0),
            rot_end_deg=(-4.0, 10.0, -5.0),
        )

    # 4. Cosmic Starfield Dome + Golden Nebula Energy Arcs + Floating Cosmic Sparks
    _build_cosmic_starfield(mat_star_white, mat_star_gold, col_vfx)

    for idx, (p0, p1, lift) in enumerate([
        ((-4.2, 6.5, 0.8), (4.2, 6.5, 5.2), 1.8),
        ((4.5, 7.2, 0.9), (-4.5, 7.2, 5.0), 2.1),
        ((-2.6, 5.4, 3.8), (2.6, 5.4, 1.2), -1.4),
    ]):
        scene_kit.add_energy_trail(
            f"Cosmic_Nebula_Arc_{idx}",
            p0=p0,
            p1=p1,
            arc_lift=lift,
            radius=0.032,
            mat=mat_nebula,
            coll=col_vfx,
        )

    scene_kit.add_animated_particles(
        prefix="Cosmic_Gold_Mote",
        count=110,
        origin_box=((-5.5, 5.5), (1.0, 9.5), (0.3, 6.8)),
        vel_range=((-0.25, 0.25), (-0.25, 0.25), (0.35, 1.15)),
        radius=0.014,
        mat=mat_star_gold,
        frames=frames,
        seed=1909,
        coll=col_vfx,
    )

    # 5. Lighting Shift: Cool Sabha Blue Fill -> Blinding Golden Cosmic Backlight
    scene_kit.add_area_light(
        "Sabha_Indigo_Fill_L",
        loc=(-6.0, -3.5, 4.2),
        target=(0.0, 2.0, 1.8),
        energy=450.0,
        size=6.0,
        color=(0.14, 0.28, 0.88),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Sabha_Indigo_Fill_R",
        loc=(6.0, -3.5, 4.2),
        target=(0.0, 2.0, 1.8),
        energy=450.0,
        size=6.0,
        color=(0.16, 0.24, 0.82),
        coll=col_lit,
    )
    # Subtle front key on Krishna so his silhouette/face/ornaments read in front of the golden halo
    scene_kit.add_area_light(
        "Krishna_Front_Key",
        loc=(-1.5, -2.2, 2.4),
        target=(0.0, 3.2, 1.9),
        energy=320.0,
        size=3.0,
        color=(0.45, 0.65, 1.0),
        coll=col_lit,
    )

    # Animated golden cosmic backlight ramping up dramatically
    cosmic_back = scene_kit.add_area_light(
        "Blinding_Cosmic_Backlight",
        loc=(0.0, 6.2, 2.85),
        target=(0.0, 1.2, 1.6),
        energy=650.0,
        size=3.8,
        color=(1.0, 0.72, 0.22),
        coll=col_lit,
    )
    cosmic_lt = cosmic_back.data
    cosmic_lt.energy = 450.0
    cosmic_lt.keyframe_insert("energy", frame=1)
    cosmic_lt.energy = 2600.0
    cosmic_lt.keyframe_insert("energy", frame=max(2, int(round(frames * 0.75))))
    cosmic_lt.energy = 3400.0
    cosmic_lt.keyframe_insert("energy", frame=frames)

    # Overhead warm golden rim catching Krishna's crown & peacock feather silhouette
    scene_kit.add_point_light(
        "Solar_Halo_Core_Light",
        loc=(0.0, 3.85, 2.75),
        energy=650.0,
        color=(1.0, 0.76, 0.24),
        radius=0.65,
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        name="Sabha_Cosmic_Dust",
        loc=(0.0, 4.0, 3.6),
        scale=(24.0, 28.0, 14.0),
        density=0.008,
        color=(0.95, 0.72, 0.35, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )

    # 6. Slow Steady Low Push-In Camera
    scene_kit.add_animated_camera(
        name="CON0019_Sabha_Cam",
        loc_start=(0.0, -9.8, 1.05),
        loc_end=(0.0, -5.2, 1.42),
        target_start=(0.0, 3.4, 1.85),
        target_end=(0.0, 3.1, 2.32),
        lens_mm=26.0,
        frames=frames,
        fstop=2.8,
        coll=col_lit,
    )

    hero_frame = max(1, min(frames, int(round(frames * 0.75))))
    return hero_frame
