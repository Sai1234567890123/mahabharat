"""Bespoke Blender scene module for CON-0038: Ink-Wash Parva Title Sequence (S1E01 Prologue Cards).

Matches work/contact_sheets/REF-0013_Df4IwpEiCe6.jpg & manifest spec:
- 2D/3D hybrid parchment & watercolor motion-graphic sequence framing Rishi Vyasa /
  Ganga's river blessing in authentic Ajanta-revival classical Indian aesthetic.
- Multi-plane 2.5D parallax paper & watercolor wash layers stacked in depth (ink-wash
  mountain horizon, aged fibrous parchment sheet, Ganga river wash waves, and foreground
  lotus blossom scroll frame).
- Rishi/Divine figure (`krishna` styled in sepia-ink & gold-leaf shader) in graceful
  tribhanga stance extending a blessing hand toward glowing warm golden aura brush
  strokes sweeping dynamically across the parchment.
- Slow 2.5D lateral pan over layered paper texture (`55mm` lens).
"""

from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _make_ink_parchment_mat(name: str = "Mat_Aged_Parchment_Wash") -> bpy.types.Material:
    """Create an aged fibrous parchment watercolor paper shader with warm ochre stains."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.92)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns1 = nt.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 3.5
    ns1.inputs["Detail"].default_value = 8.0
    ns1.inputs["Roughness"].default_value = 0.65

    ns2 = nt.nodes.new("ShaderNodeTexNoise")
    ns2.inputs["Scale"].default_value = 42.0
    ns2.inputs["Detail"].default_value = 4.0

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.22
    rmp.color_ramp.elements[0].color = (0.70, 0.54, 0.36, 1.0)
    rmp.color_ramp.elements[1].position = 0.84
    rmp.color_ramp.elements[1].color = (0.95, 0.87, 0.72, 1.0)
    mid = rmp.color_ramp.elements.new(0.54)
    mid.color = (0.86, 0.74, 0.56, 1.0)

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18

    nt.links.new(tc.outputs["Object"], ns1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns2.inputs["Vector"])
    nt.links.new(ns1.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(ns2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_ink_wash_figure_mat(name: str = "Mat_Sepia_Ink_Figure") -> bpy.types.Material:
    """Create a classical sepia-ink contour + warm ivory wash shader for 2.5D Ajanta figures."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.68)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.38
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.15
    rmp.color_ramp.elements[0].color = (0.94, 0.84, 0.68, 1.0)
    rmp.color_ramp.elements[1].position = 0.78
    rmp.color_ramp.elements[1].color = (0.14, 0.08, 0.05, 1.0)  # dark sepia ink outline rim

    nt.links.new(lw.outputs["Facing"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_ink_river_waves(
    wave_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create layered 2.5D watercolor Ganga river wash ribbons with gentle horizontal drift."""
    for idx, (y_pos, z_base, amp, freq, mat_u) in enumerate((
        (0.55, 0.18, 0.10, 1.8, wave_mat),
        (0.15, 0.10, 0.12, 2.2, gold_mat),
        (-0.35, 0.04, 0.09, 2.6, wave_mat),
    )):
        bm = bmesh.new()
        steps = 40
        top_v = []
        bot_v = []
        for s in range(steps + 1):
            x = -4.8 + (s / steps) * 9.6
            z_wave = z_base + amp * math.sin(x * freq + idx * 1.4)
            top_v.append(bm.verts.new((x, y_pos, z_wave + 0.18)))
            bot_v.append(bm.verts.new((x, y_pos, -0.35)))
        for s in range(steps):
            bm.faces.new((bot_v[s], bot_v[s + 1], top_v[s + 1], top_v[s]))
        bm.normal_update()
        mesh = bpy.data.meshes.new(f"River_Wash_Layer_{idx}_Mesh")
        bm.to_mesh(mesh)
        bm.free()

        obj = bpy.data.objects.new(f"River_Wash_Layer_{idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat_u)
        scene_kit.link_to(obj, coll)
        shift = 0.35 if idx % 2 == 0 else -0.28
        scene_kit.key_transform(obj, 1, frames, loc_start=(-shift * 0.5, 0.0, 0.0), loc_end=(shift * 0.5, 0.0, 0.0))


def _build_golden_brush_strokes(
    gold_glow_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create sweeping calligraphic golden aura brush stroke curves across the parchment."""
    strokes = [
        ((-1.4, 1.05, 0.95), (1.35, 1.05, 1.95), 0.72, 0.055),
        ((-1.1, 0.92, 1.55), (1.65, 0.92, 1.18), 0.45, 0.038),
        ((-0.4, 1.15, 0.45), (1.85, 1.15, 0.78), 0.32, 0.032),
    ]
    for idx, (p0, p1, lift, rad) in enumerate(strokes):
        curve = scene_kit.add_energy_trail(
            f"Golden_Brush_Stroke_{idx}",
            p0=p0,
            p1=p1,
            arc_lift=lift,
            radius=rad,
            mat=gold_glow_mat,
            coll=coll,
        )
        curve.visible_shadow = False
        scene_kit.key_transform(
            curve,
            1,
            frames,
            loc_start=(-0.18, 0.0, -0.04),
            loc_end=(0.18, 0.0, 0.05),
        )


def _build_parva_scroll_cartouche(
    parchment_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    ink_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build an ornamental Indian palm-leaf / Parva title scroll cartouche on the right."""
    root = bpy.data.objects.new("Parva_Title_Cartouche", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (1.10, 0.35, 1.32)

    # Main rectangular manuscript tablet
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    card = bpy.context.active_object
    card.name = "Parva_Scroll_Card"
    card.scale = (1.65, 0.03, 0.78)
    card.data.materials.append(parchment_mat)
    scene_kit.link_to(card, coll)
    card.parent = root

    # Turned wooden/gold scroll rollers at left & right ends
    for sx in (-0.86, 0.86):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.045, depth=0.92, location=(sx, -0.01, 0.0))
        rod = bpy.context.active_object
        rod.name = f"Scroll_Roller_{sx:+.2f}"
        rod.data.materials.append(gold_mat)
        scene_kit.link_to(rod, coll)
        rod.parent = root

    # Carved calligraphic ink-line bars representing Parva prologue script
    for row_i, (z_off, w) in enumerate(((0.16, 1.15), (0.02, 0.92), (-0.12, 1.05))):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.022, z_off))
        bar = bpy.context.active_object
        bar.name = f"Parva_Script_Stroke_{row_i}"
        bar.scale = (w, 0.012, 0.045)
        bar.data.materials.append(ink_mat)
        scene_kit.link_to(bar, coll)
        bar.parent = root


def build(spec: dict, frames: int = 48) -> int:
    bpy.context.scene.view_settings.exposure = -1.10

    col_layers = scene_kit.make_collection("CON0038_ParallaxLayers")
    col_hero = scene_kit.make_collection("CON0038_RiverBlessing")
    col_vfx = scene_kit.make_collection("CON0038_InkBrushVFX")
    col_lit = scene_kit.make_collection("CON0038_Lights")

    scene_kit.setup_world_sky(
        horizon_col=(0.82, 0.68, 0.48, 1.0),
        mid_col=(0.86, 0.74, 0.56, 1.0),
        zenith_col=(0.76, 0.62, 0.44, 1.0),
        strength=0.42,
    )

    mat_parchment = _make_ink_parchment_mat()
    mat_ink_fig = _make_ink_wash_figure_mat()
    mat_river = scene_kit.make_painterly_mat(
        "Mat_Ganga_InkWash",
        (0.18, 0.34, 0.42, 1.0),
        (0.42, 0.62, 0.68, 1.0),
        (0.78, 0.84, 0.82, 1.0),
        roughness=0.52,
        bump_strength=0.16,
    )
    mat_gold_leaf = scene_kit.make_painterly_mat(
        "Mat_Gold_Leaf_Ink",
        (0.42, 0.24, 0.04, 1.0),
        (0.88, 0.62, 0.16, 1.0),
        (1.0, 0.88, 0.45, 1.0),
        roughness=0.28,
        metallic=0.80,
    )
    mat_gold_glow = scene_kit.make_emissive_mat("Mat_Golden_Brush_Aura", (1.0, 0.72, 0.24, 1.0), strength=2.6)
    mat_sepia_ink = scene_kit.make_flat_mat("Mat_Calligraphy_Sepia", (0.12, 0.07, 0.04, 1.0), roughness=0.85)

    # Stacked 2.5D parchment & watercolor backdrop planes
    for idx, (y_d, z_c, w, h) in enumerate((
        (3.2, 1.6, 14.0, 8.5),
        (1.9, 1.5, 11.5, 7.0),
    )):
        bpy.ops.mesh.primitive_plane_add(
            size=1.0,
            location=(0.0, y_d, z_c),
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        p = bpy.context.active_object
        p.name = f"Parchment_Backdrop_Layer_{idx}"
        p.scale = (w, h, 1.0)
        p.data.materials.append(mat_parchment)
        scene_kit.link_to(p, col_layers)

    # Foreground parchment ground plane
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, -0.02))
    gnd = bpy.context.active_object
    gnd.name = "Parchment_Ground"
    gnd.data.materials.append(mat_parchment)
    scene_kit.link_to(gnd, col_layers)

    # Layered ink-wash Ganga river waves
    _build_ink_river_waves(mat_river, mat_gold_leaf, frames, col_layers)

    # Sweeping golden aura brush strokes
    _build_golden_brush_strokes(mat_gold_glow, frames, col_vfx)

    # Parva prologue scroll cartouche on the right side
    _build_parva_scroll_cartouche(mat_parchment, mat_gold_leaf, mat_sepia_ink, col_layers)

    # Rishi Vyasa / Divine Ganga Blessing figure on the left in tribhanga stance
    blessing_root = bpy.data.objects.new("Blessing_Figure_Root", None)
    bpy.context.scene.collection.objects.link(blessing_root)
    scene_kit.link_to(blessing_root, col_hero)
    blessing_root.location = (-1.15, 0.45, 0.12)

    figure = scene_kit.import_hero(
        "krishna",
        "InkWash_Blessing_Figure",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, -28.0),
        target_height=2.05,
        ground=True,
        mat=mat_ink_fig,
        coll=col_hero,
    )
    if figure:
        figure.parent = blessing_root

    # Lotus pedestal beneath figure
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.45, depth=0.14, location=(0.0, 0.0, 0.05))
    lotus_base = bpy.context.active_object
    lotus_base.name = "Ink_Lotus_Seat"
    lotus_base.data.materials.append(mat_gold_leaf)
    scene_kit.link_to(lotus_base, col_hero)
    lotus_base.parent = blessing_root

    scene_kit.key_transform(
        blessing_root,
        1,
        frames,
        rot_start_deg=(0.0, -2.0, -4.0),
        rot_end_deg=(0.0, 2.0, 5.0),
    )

    # Floating golden ink-wash aura motes
    scene_kit.add_animated_particles(
        "Gold_Ink_Mote",
        count=36,
        origin_box=((-2.4, 2.4), (0.0, 1.5), (0.2, 2.5)),
        vel_range=((0.15, 0.42), (-0.05, 0.05), (0.12, 0.35)),
        radius=0.022,
        mat=mat_gold_glow,
        frames=frames,
        seed=38,
        coll=col_vfx,
    )

    # Warm golden aura key + gentle ivory parchment fill
    scene_kit.add_area_light(
        "Warm_Golden_Brush_Key",
        loc=(-2.2, -3.5, 2.8),
        target=(0.0, 0.5, 1.3),
        energy=320.0,
        size=4.5,
        color=(1.0, 0.84, 0.52),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Parchment_Ambient_Fill",
        loc=(2.8, -3.8, 2.2),
        target=(0.0, 0.5, 1.2),
        energy=220.0,
        size=6.0,
        color=(0.98, 0.92, 0.80),
        coll=col_lit,
    )

    # Slow 2.5D lateral parallax pan across layered paper textures
    scene_kit.add_animated_camera(
        "Parallax_Pan_Cam_CON0038",
        loc_start=(-0.75, -5.05, 1.35),
        loc_end=(0.65, -4.95, 1.38),
        target_start=(-0.25, 0.55, 1.25),
        target_end=(0.25, 0.55, 1.28),
        lens_mm=45.0,
        frames=frames,
        fstop=5.6,
        coll=col_lit,
    )

    return max(1, round(frames * 0.54))
