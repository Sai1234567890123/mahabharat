"""Sky plate comp for one shot (study 088).

Builds a compositor tree: painted sky plate under the transparent render, light wrap on the matte edge,
gold glare, tiny edge colour offset. Blender 5.x (compositor node groups), falls back to 4.x scene.node_tree.

  blender -b scene.blend -P sky_plate_comp.py -- --plate sky.png [--wrap 0.3] [--glare 1]
"""
import argparse
import os
import sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--plate", required=True, help="painted sky image")
    p.add_argument("--wrap", type=float, default=0.3, help="light wrap strength 0..1")
    p.add_argument("--glare", type=int, default=1, help="1 = gold glare on, 0 = off")
    return p.parse_args(argv)


def get_tree(scene):
    """Return an empty compositor tree for Blender 5.x or 4.x."""
    if hasattr(scene, "compositing_node_group"):  # Blender 5.x
        tree = bpy.data.node_groups.new("SkyPlateComp", "CompositorNodeTree")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scene.compositing_node_group = tree
        out = tree.nodes.new("NodeGroupOutput")
        return tree, out, 0
    scene.use_nodes = True  # Blender 4.x
    tree = scene.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("CompositorNodeComposite")
    return tree, out, 0


def mix(tree, blend, fac):
    """Mix node that works on both the old and new compositor."""
    try:
        n = tree.nodes.new("ShaderNodeMix")  # 5.x compositor uses the shared Mix node
        n.data_type = "RGBA"
        n.blend_type = blend
        n.inputs["Factor"].default_value = fac
        return n, n.inputs[6], n.inputs[7], n.outputs[2]
    except Exception:
        n = tree.nodes.new("CompositorNodeMixRGB")
        n.blend_type = blend
        n.inputs[0].default_value = fac
        return n, n.inputs[1], n.inputs[2], n.outputs[0]


def set_blur(node, px):
    """Blur size: an input socket in 5.x, size_x/size_y properties in 4.x."""
    if "Size" in node.inputs:
        try:
            node.inputs["Size"].default_value = (px, px)
        except TypeError:
            node.inputs["Size"].default_value = px
    elif hasattr(node, "size_x"):
        node.size_x = node.size_y = px


def main():
    a = parse_args()
    scene = bpy.context.scene
    scene.render.film_transparent = True  # the sky comes from the plate, not the world
    tree, out, out_idx = get_tree(scene)
    link = tree.links.new

    rl = tree.nodes.new("CompositorNodeRLayers")
    plate = tree.nodes.new("CompositorNodeImage")
    plate.image = bpy.data.images.load(os.path.abspath(a.plate), check_existing=True)
    scale = tree.nodes.new("CompositorNodeScale")
    try:
        scale.space = "RENDER_SIZE"
        scale.frame_method = "CROP"  # fill the frame, crop the overflow
    except AttributeError:
        pass
    link(plate.outputs["Image"], scale.inputs[0])

    # 1. Render over plate (his Nuke Merge "over").
    over = tree.nodes.new("CompositorNodeAlphaOver")
    link(scale.outputs[0], over.inputs[1])
    link(rl.outputs["Image"], over.inputs[2])

    # 2. Light wrap: blurred plate, kept only on a thin band just inside the matte edge.
    blur_plate = tree.nodes.new("CompositorNodeBlur")
    set_blur(blur_plate, 40)
    link(scale.outputs[0], blur_plate.inputs[0])
    blur_a = tree.nodes.new("CompositorNodeBlur")
    set_blur(blur_a, 12)
    link(rl.outputs["Alpha"], blur_a.inputs[0])
    edge, e_a, e_b, e_out = mix(tree, "DIFFERENCE", 1.0)  # alpha minus blurred alpha = edge band
    link(rl.outputs["Alpha"], e_a)
    link(blur_a.outputs[0], e_b)
    wrapmask, w_a, w_b, w_out = mix(tree, "MULTIPLY", 1.0)
    link(blur_plate.outputs[0], w_a)
    link(e_out, w_b)
    wrap, s_a, s_b, s_out = mix(tree, "SCREEN", max(0.0, min(1.0, a.wrap)))
    link(over.outputs[0], s_a)
    link(w_out, s_b)
    last = s_out

    # 3. Gold bloom on the brightest sky (bible: gold key, blue shadow).
    if a.glare:
        glare = tree.nodes.new("CompositorNodeGlare")
        try:
            glare.glare_type = "BLOOM"
        except TypeError:
            glare.glare_type = "FOG_GLOW"
        link(last, glare.inputs[0])
        tint, t_a, t_b, t_out = mix(tree, "MULTIPLY", 0.15)
        t_b.default_value = (1.0, 0.82, 0.5, 1.0)  # warm gold
        link(glare.outputs[0], t_a)
        last = t_out

    # 4. Tiny lens colour offset at the edges (step 11 photography).
    lens = tree.nodes.new("CompositorNodeLensdist")
    try:
        lens.inputs["Dispersion"].default_value = 0.01
    except (KeyError, TypeError):
        pass
    link(last, lens.inputs[0])
    link(lens.outputs[0], out.inputs[out_idx])

    for i, n in enumerate(tree.nodes):
        n.location = (i * 220, 0)

    if bpy.data.filepath:
        path = bpy.data.filepath.replace(".blend", "_skycomp.blend")
        bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
        print("saved", path)


main()
