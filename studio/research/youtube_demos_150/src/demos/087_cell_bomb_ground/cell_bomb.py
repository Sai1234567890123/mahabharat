"""087 cell bombing + macro variation for large ground textures (Kurukshetra plain, forest floors).

From study 087 (Jack Sather, "I Made a Game in Unreal in 14 Days"): the floor showed grid lines and texture
repetition; tutorials on micro/macro variation did not fix it; what worked was the landscape material's
"cell bombing": every cell of a random (Voronoi) grid samples the same natural texture with its own random offset
and rotation, so the repeat disappears. It suits natural textures (earth, grass, sand), not bricks.

This script builds the same thing as a Blender node group, NG_CellBomb, for our EEVEE ground materials:
  Voronoi cells (F1) -> per-cell random offset + rotation of the UV -> sample A;
  the same with a second, shifted Voronoi -> sample B;
  blend A/B by distance to the cell edge so cell borders do not show;
  multiply by a very large, soft noise (macro variation) so the plain has broad light/dark patches,
  which also suits the bible's painted look (soft broad value shapes).

Modes:
  --demo                  builds a comparison scene: left plane plain tiling, right plane NG_CellBomb, same image,
                          seen from a low 35mm camera across 200 m; renders compare.png with --render.
  --blend F --material M  opens F, inserts NG_CellBomb between the UVs and every Image Texture of material M,
                          saves a copy next to it as <name>_cellbomb.blend (the original is not overwritten).

Blender 5.x:
  blender -b -P cell_bomb.py -- --demo --out renders/cell_bomb [--texture C:/path/earth.png] [--render]
  blender -b -P cell_bomb.py -- --blend world/kurukshetra/some_set.blend --material GROUND_redEarth
"""
import argparse
import math
import os
import random
import sys

import bpy


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--demo", action="store_true")
    p.add_argument("--blend", default="")
    p.add_argument("--material", default="")
    p.add_argument("--texture", default="", help="a natural ground texture; a generated test image if missing")
    p.add_argument("--out", default="renders/cell_bomb")
    p.add_argument("--cells", type=float, default=3.0, help="cells per texture repeat")
    p.add_argument("--macro", type=float, default=0.004, help="macro noise scale (smaller = broader patches)")
    p.add_argument("--render", action="store_true")
    return p.parse_args(argv)


# ----------------------------------------------------------------------------- node group
def cell_bomb_group():
    if "NG_CellBomb" in bpy.data.node_groups:
        return bpy.data.node_groups["NG_CellBomb"]
    ng = bpy.data.node_groups.new("NG_CellBomb", "ShaderNodeTree")
    io = ng.interface
    io.new_socket("UV", in_out="INPUT", socket_type="NodeSocketVector")
    s = io.new_socket("Cells", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 3.0
    s = io.new_socket("Rotation", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = 1.0
    io.new_socket("UV A", in_out="OUTPUT", socket_type="NodeSocketVector")
    io.new_socket("UV B", in_out="OUTPUT", socket_type="NodeSocketVector")
    io.new_socket("Blend", in_out="OUTPUT", socket_type="NodeSocketFloat")
    N, L = ng.nodes, ng.links.new
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")

    def bombed(shift):
        add = N.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        add.inputs[1].default_value = shift
        L(gi.outputs["UV"], add.inputs[0])
        vor = N.new("ShaderNodeTexVoronoi")
        vor.feature = "F1"
        vor.voronoi_dimensions = "2D"
        L(add.outputs[0], vor.inputs["Vector"])
        L(gi.outputs["Cells"], vor.inputs["Scale"])
        # per-cell random: Voronoi "Color" is a random colour per cell -> offset (rg) and angle (b)
        sep = N.new("ShaderNodeSeparateColor")
        L(vor.outputs["Color"], sep.inputs[0])
        off = N.new("ShaderNodeCombineXYZ")
        L(sep.outputs[0], off.inputs[0])
        L(sep.outputs[1], off.inputs[1])
        ang = N.new("ShaderNodeMath")
        ang.operation = "MULTIPLY"
        ang.inputs[1].default_value = 2 * math.pi
        L(sep.outputs[2], ang.inputs[0])
        ang2 = N.new("ShaderNodeMath")
        ang2.operation = "MULTIPLY"
        L(ang.outputs[0], ang2.inputs[0])
        L(gi.outputs["Rotation"], ang2.inputs[1])
        rot = N.new("ShaderNodeVectorRotate")
        rot.rotation_type = "Z_AXIS"
        L(gi.outputs["UV"], rot.inputs["Vector"])
        L(ang2.outputs[0], rot.inputs["Angle"])
        moved = N.new("ShaderNodeVectorMath")
        moved.operation = "ADD"
        L(rot.outputs[0], moved.inputs[0])
        L(off.outputs[0], moved.inputs[1])
        edge = N.new("ShaderNodeTexVoronoi")
        edge.feature = "DISTANCE_TO_EDGE"
        edge.voronoi_dimensions = "2D"
        L(add.outputs[0], edge.inputs["Vector"])
        L(gi.outputs["Cells"], edge.inputs["Scale"])
        return moved, edge

    a, edge_a = bombed((0.0, 0.0, 0.0))
    b, _ = bombed((0.37, 0.71, 0.0))
    # near a border of A's cells use B: smoothstep on A's edge distance
    ramp = N.new("ShaderNodeMapRange")
    ramp.interpolation_type = "SMOOTHSTEP"
    ramp.inputs["From Min"].default_value = 0.0
    ramp.inputs["From Max"].default_value = 0.12
    ramp.inputs["To Min"].default_value = 1.0
    ramp.inputs["To Max"].default_value = 0.0
    L(edge_a.outputs["Distance"], ramp.inputs["Value"])
    L(a.outputs[0], go.inputs["UV A"])
    L(b.outputs[0], go.inputs["UV B"])
    L(ramp.outputs[0], go.inputs["Blend"])
    return ng


def wire_material(mat, cells, macro):
    """Insert NG_CellBomb in front of every Image Texture in mat; add the macro variation on Base Color."""
    nt = mat.node_tree
    ng = cell_bomb_group()
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    done = 0
    for tex in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        src = tex.inputs["Vector"].links[0].from_socket if tex.inputs["Vector"].is_linked else None
        if src is None:
            uv = nt.nodes.new("ShaderNodeTexCoord")
            src = uv.outputs["UV"]
        grp = nt.nodes.new("ShaderNodeGroup")
        grp.node_tree = ng
        grp.inputs["Cells"].default_value = cells
        nt.links.new(src, grp.inputs["UV"])
        tex_b = nt.nodes.new("ShaderNodeTexImage")
        tex_b.image = tex.image
        tex_b.interpolation = tex.interpolation
        nt.links.new(grp.outputs["UV A"], tex.inputs["Vector"])
        nt.links.new(grp.outputs["UV B"], tex_b.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(grp.outputs["Blend"], mix.inputs["Factor"])
        nt.links.new(tex.outputs["Color"], mix.inputs["A"])
        nt.links.new(tex_b.outputs["Color"], mix.inputs["B"])
        for link in list(tex.outputs["Color"].links):
            if link.to_node is not mix:
                nt.links.new(mix.outputs["Result"], link.to_socket)
        done += 1
    if bsdf and bsdf.inputs["Base Color"].is_linked:
        last = bsdf.inputs["Base Color"].links[0].from_socket
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = macro * 100
        noise.inputs["Detail"].default_value = 1.0
        nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 0.75
        mr.inputs["To Max"].default_value = 1.15
        nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(last, mul.inputs["A"])
        comb = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(mr.outputs[0], comb.inputs[i])
        nt.links.new(comb.outputs[0], mul.inputs["B"])
        nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])
    return done


# ----------------------------------------------------------------------------- demo
def test_image(path):
    if path and os.path.exists(path):
        return bpy.data.images.load(path)
    # generated earth-like noise with one dark blob and one pale stone: repetition is easy to spot
    n = 256
    img = bpy.data.images.new("TEST_earth", n, n)
    rng = random.Random(7)
    px = [0.0] * (n * n * 4)
    for y in range(n):
        for x in range(n):
            v = 0.55 + 0.12 * math.sin(x * 0.21 + y * 0.05) * math.sin(y * 0.17) + 0.08 * rng.random()
            if (x - 70) ** 2 + (y - 180) ** 2 < 22 ** 2:
                v *= 0.45
            if (x - 190) ** 2 + (y - 60) ** 2 < 10 ** 2:
                v = 0.95
            i = 4 * (y * n + x)
            px[i:i + 4] = [0.45 * v, 0.2 * v, 0.12 * v, 1.0]
    img.pixels = px
    return img


def ground(name, img, x, bombed, a):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 100, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (60, 200, 1)
    bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new(name + "_m")
    m.use_nodes = True
    nt = m.node_tree
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (30, 100, 1)      # one repeat every 2 m, like a typical ground tile
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(mp.outputs[0], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    if bombed:
        wire_material(m, a.cells, a.macro)
    o.data.materials.append(m)
    return o


def demo(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    img = test_image(a.texture)
    ground("GROUND_plain", img, -31, False, a)
    ground("GROUND_cellbomb", img, 31, True, a)
    bpy.ops.object.camera_add(location=(0, -6, 1.7), rotation=(math.radians(84), 0, 0))
    cam = bpy.context.object
    cam.data.lens = 35
    bpy.context.scene.camera = cam
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(60), 0, math.radians(30)))
    bpy.context.object.data.color = (1.0, 0.76, 0.48)
    bpy.context.object.data.energy = 4
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.50, 0.58, 0.72, 1)
    bpy.context.scene.world = w
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "cell_bomb_demo.blend"))
    if a.render:
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in \
            {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = 1280, 540
        sc.render.filepath = os.path.join(out, "compare.png")
        bpy.ops.render.render(write_still=True)


def main():
    a = args()
    if a.demo:
        demo(a)
        return
    if not (a.blend and a.material):
        raise SystemExit("give --demo, or --blend and --material")
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    m = bpy.data.materials.get(a.material)
    if not m or not m.use_nodes:
        raise SystemExit(f"material {a.material} not found or has no nodes")
    n = wire_material(m, a.cells, a.macro)
    base, ext = os.path.splitext(a.blend)
    bpy.ops.wm.save_as_mainfile(filepath=base + "_cellbomb" + ext, copy=True)
    print(f"{n} image textures cell-bombed in {a.material}")


if __name__ == "__main__":
    main()
