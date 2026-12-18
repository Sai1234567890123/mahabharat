"""083 gradient volume fog + weighted tree scatter for S1E01 sc01 S01 (hermitage dawn wide).

From study 083 (vfx world, "This Blender Landscape Method Is Used in Hollywood"):
  * a big flat cube with Principled Volume, density driven by a Gradient Texture through a
    ColorRamp so the mist is thin near camera and thick at the back (depth layering);
  * a ground plane sculpted with a Displace modifier (Clouds texture);
  * trees scattered by a hair particle system that renders a collection, density read from a
    weight-painted vertex group (here computed from distance to the river instead of painted);
  * a hidden emission card as a soft extra key, DOF on the subject.

Opens world/hermitage/hermitage_set.blend if found and adds everything in a new collection
"MIST_083" behind / around the existing set, so the original file is never overwritten
(saves to --out). Without the set it builds a stand-in hut and river so the look can still be judged.

Blender 5.x:  blender -b -P hermitage_mist.py -- --repo C:\\Users\\dharm\\MahabharatBuild --out renders\\s1e01_S01_mist [--render] [--engine CYCLES]
"""
import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Vector

# bible palette (linear-ish approximations of the hex keys)
GOLD_KEY = (1.0, 0.76, 0.48)       # #FFC27A
AMBIENT = (0.50, 0.58, 0.72)       # #7F93B8


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default=os.getcwd())
    p.add_argument("--out", default="renders/s1e01_S01_mist")
    p.add_argument("--render", action="store_true")
    p.add_argument("--engine", default="EEVEE", choices=["EEVEE", "CYCLES"])
    p.add_argument("--density", type=float, default=0.06, help="max fog density at the far end")
    p.add_argument("--trees", type=int, default=160)
    p.add_argument("--seed", type=int, default=3)
    return p.parse_args(argv)


def new_col(name):
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    return col


def put(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def mat(name, color, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def far_terrain(col, rng):
    """Displaced back-bank terrain (video 1:00-3:04: subdivided plane + Clouds displace)."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=80, size=1, location=(0, 70, 0))
    t = put(bpy.context.object, col)
    t.name = "MIST_FarBank"
    t.scale = (220, 110, 1)
    bpy.ops.object.transform_apply(scale=True)
    tex = bpy.data.textures.new("MIST_Clouds", "CLOUDS")
    tex.noise_scale = 18
    d = t.modifiers.new("Displace", "DISPLACE")
    d.texture = tex
    d.strength = 9
    d.texture_coords = "GLOBAL"
    t.data.materials.append(mat("MIST_Bank", (0.16, 0.20, 0.12)))
    # tree density: weight from distance to the river edge (y~25) and to the camera axis,
    # inverted like the video so the clearing stays open (video 14:43 + 17:09).
    vg = t.vertex_groups.new(name="tree_density")
    for v in t.data.vertices:
        y = v.co.y + 70
        w = max(0.0, min(1.0, (y - 30) / 25))           # none on the near bank strip
        w *= 0.6 + 0.4 * rng.random()                    # break the edge
        if abs(v.co.x) < 12 and y < 60:                  # keep the sightline over the hut open
            w *= 0.25
        vg.add([v.index], w, "REPLACE")
    return t


def tree_kit(rng):
    """Three low-poly tree variants in a hidden collection (stand-ins for the CC0 kit)."""
    kit = new_col("MIST_TreeKit")
    kit.hide_render = True
    kit.hide_viewport = True
    trunk_m = mat("MIST_Trunk", (0.12, 0.08, 0.05))
    leaf_m = mat("MIST_Leaf", (0.10, 0.20, 0.09))
    for i in range(3):
        h = 9 + 4 * i
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.35, depth=h * 0.5, location=(0, 0, h * 0.25))
        tr = bpy.context.object
        tr.data.materials.append(trunk_m)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=h * 0.32, location=(0, 0, h * 0.62))
        cr = bpy.context.object
        cr.scale.z = 0.8 + 0.15 * i
        cr.data.materials.append(leaf_m)
        bpy.ops.object.select_all(action="DESELECT")
        tr.select_set(True)
        cr.select_set(True)
        bpy.context.view_layer.objects.active = tr
        bpy.ops.object.join()
        tr.name = f"MIST_Tree_{i}"
        put(tr, kit)
    return kit


def scatter(terrain, kit, count, seed):
    """Hair particles rendering the kit collection, density from the vertex group (video 17:09)."""
    ps = terrain.modifiers.new("Trees", "PARTICLE_SYSTEM").particle_system
    s = ps.settings
    s.type = "HAIR"
    s.use_advanced_hair = True
    s.count = count
    s.hair_length = 1.0
    s.render_type = "COLLECTION"
    s.instance_collection = kit
    s.use_collection_pick_random = True
    s.particle_size = 1.0
    s.size_random = 0.45
    s.use_rotations = True
    s.rotation_mode = "NONE"
    s.use_emit_random = True
    s.display_method = "NONE"          # video 8:52: off in the viewport, on in render
    ps.vertex_group_density = "tree_density"
    ps.seed = seed


def fog_volume(col, density):
    """Large flat box, Principled Volume, gradient density near->far (video 20:28)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 45, 6))
    f = put(bpy.context.object, col)
    f.name = "MIST_FogBox"
    f.scale = (200, 110, 14)
    m = bpy.data.materials.new("MIST_GradientFog")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*AMBIENT, 1)       # blue-grey dawn mist, not white
    vol.inputs["Anisotropy"].default_value = 0.6           # forward scatter: glows toward the sun rim
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    # depth gradient along +Y (away from camera), plus a height falloff so mist hugs the river
    ramp_d = nt.nodes.new("ShaderNodeValToRGB")
    ramp_d.color_ramp.interpolation = "B_SPLINE"
    ramp_d.color_ramp.elements[0].position = 0.30           # "move the black": clear foreground
    ramp_d.color_ramp.elements[1].position = 0.95
    ramp_h = nt.nodes.new("ShaderNodeValToRGB")
    ramp_h.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp_h.color_ramp.elements[1].color = (0, 0, 0, 1)
    ramp_h.color_ramp.elements[0].position = 0.25
    ramp_h.color_ramp.elements[1].position = 0.9
    to01_y = nt.nodes.new("ShaderNodeMapRange")    # generated coords are 0..1 already; keep explicit
    to01_z = nt.nodes.new("ShaderNodeMapRange")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    scale = nt.nodes.new("ShaderNodeMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = density
    L = nt.links.new
    L(tc.outputs["Generated"], sep.inputs[0])
    L(sep.outputs["Y"], to01_y.inputs["Value"])
    L(sep.outputs["Z"], to01_z.inputs["Value"])
    L(to01_y.outputs[0], ramp_d.inputs["Fac"])
    L(to01_z.outputs[0], ramp_h.inputs["Fac"])
    L(ramp_d.outputs["Color"], mul.inputs[0])
    L(ramp_h.outputs["Color"], mul.inputs[1])
    L(mul.outputs[0], scale.inputs[0])
    L(scale.outputs[0], vol.inputs["Density"])
    L(vol.outputs["Volume"], out.inputs["Volume"])
    f.data.materials.append(m)
    f.visible_shadow = False
    return f


def rim_card(col):
    """Hidden emission card behind the bank: the soft gold dawn rim (video 26:09 fake key)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-40, 120, 18), rotation=(math.radians(80), 0, math.radians(20)))
    c = put(bpy.context.object, col)
    c.name = "MIST_DawnCard"
    c.scale = (60, 20, 1)
    m = bpy.data.materials.new("MIST_DawnCardEm")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*GOLD_KEY, 1)
    e.inputs["Strength"].default_value = 6
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    c.data.materials.append(m)
    c.visible_camera = False
    return c


def stand_in_set(col):
    """Only used when hermitage_set.blend is missing."""
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    put(bpy.context.object, col).data.materials.append(mat("MIST_NearBank", (0.20, 0.17, 0.12)))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 22, 0.05))
    r = put(bpy.context.object, col)
    r.scale = (200, 10, 1)
    r.data.materials.append(mat("MIST_River", (0.25, 0.32, 0.40), rough=0.08))
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=3.2, depth=3, location=(-6, 6, 3.4))
    put(bpy.context.object, col).data.materials.append(mat("MIST_Thatch", (0.45, 0.36, 0.22)))
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=2.6, depth=2, location=(-6, 6, 1))
    put(bpy.context.object, col).data.materials.append(mat("MIST_Mud", (0.38, 0.27, 0.18)))
    bpy.ops.object.camera_add(location=(0, -24, 3.2), rotation=(math.radians(86), 0, 0))
    cam = bpy.context.object
    cam.name = "CAM_S01"
    cam.data.lens = 24
    return cam


def main():
    a = args()
    rng = random.Random(a.seed)
    blend = os.path.join(a.repo, "world", "hermitage", "hermitage_set.blend")
    if os.path.exists(blend):
        bpy.ops.wm.open_mainfile(filepath=blend)
        print("opened", blend)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        print("hermitage_set.blend not found, building a stand-in")
    sc = bpy.context.scene
    col = new_col("MIST_083")
    cam = bpy.data.objects.get("CAM_S01") or stand_in_set(col)
    sc.camera = cam

    terrain = far_terrain(col, rng)
    scatter(terrain, tree_kit(rng), a.trees, a.seed)
    fog_volume(col, a.density)
    rim_card(col)

    # DOF on the hut, f/2.8 at 24mm keeps the wide readable (video used f/1 on a 50mm-ish lens)
    hut = bpy.data.objects.get("Ashram_KusaHut_Root")
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.8
    if hut:
        cam.data.dof.focus_object = hut
    else:
        cam.data.dof.focus_distance = 30

    sc.render.engine = "BLENDER_EEVEE_NEXT" if a.engine == "EEVEE" and "BLENDER_EEVEE_NEXT" in \
        {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else \
        ("BLENDER_EEVEE" if a.engine == "EEVEE" else "CYCLES")
    if sc.render.engine.startswith("BLENDER_EEVEE"):
        ee = sc.eevee
        for attr, val in (("volumetric_tile_size", "4"), ("volumetric_end", 260.0), ("volumetric_samples", 96)):
            if hasattr(ee, attr):
                setattr(ee, attr, val)
    else:
        sc.cycles.samples = 128
        sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    if hasattr(sc.view_settings, "look"):
        try:
            sc.view_settings.look = "AgX - Medium High Contrast"
        except TypeError:
            pass

    out = os.path.join(a.repo, a.out)
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "S01_mist.blend"), copy=True)
    if a.render:
        sc.render.filepath = os.path.join(out, "S01_mist.png")
        bpy.ops.render.render(write_still=True)
    print("done:", out)


if __name__ == "__main__":
    main()
