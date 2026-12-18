"""Hero wardrobe: rigid ornaments on one bone, outfit slots with drivers, body masks, hand props (study 126). Blender 5.x.
blender -b <hero.blend> -P wardrobe.py -- --wardrobe wardrobe_arjuna.json --save <out.blend>"""
import bpy, json, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--wardrobe", required=True); ap.add_argument("--save", default="")
a = ap.parse_args(argv)
W = json.load(open(a.wardrobe))
O = bpy.data.objects


def get(name):
    ob = O.get(name)
    if ob is None:
        print("MISSING object", name)
    return ob


rig = get(W["rig"]) or next(o for o in O if o.type == "ARMATURE")
body = get(W["body"])


def ensure_armature_mod(ob):
    if not any(m.type == "ARMATURE" for m in ob.modifiers):
        m = ob.modifiers.new("Armature", "ARMATURE"); m.object = rig


# 1 rigid ornaments: one group, weight 1, everything else removed
for name, bone in W.get("rigid", {}).items():
    ob = get(name)
    if not ob or ob.type != "MESH":
        continue
    for g in list(ob.vertex_groups):
        if g.name != bone:
            ob.vertex_groups.remove(g)
    g = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)
    g.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    ensure_armature_mod(ob)
    print("rigid", name, "->", bone)


def add_driver(owner, path, slot, index):
    """owner.path is True (hidden) unless rig['outfit_<slot>'] == index"""
    fc = owner.driver_add(path); d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "o"; v.targets[0].id = rig; v.targets[0].data_path = f'["outfit_{slot}"]'
    d.expression = f"o != {index}"


# 2 + 3 slots and body masks
root = bpy.data.collections.get("WARDROBE") or bpy.data.collections.new("WARDROBE")
if root.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(root)
for slot, outfits in W.get("slots", {}).items():
    rig[f"outfit_{slot}"] = 0
    rig.id_properties_ui(f"outfit_{slot}").update(min=0, max=len(outfits) - 1,
                                                 description=", ".join(f"{i}={o['name']}" for i, o in enumerate(outfits)))
    for i, outfit in enumerate(outfits):
        col = bpy.data.collections.new(f"{slot}_{outfit['name']}"); root.children.link(col)
        for name in outfit["objects"]:
            ob = get(name)
            if not ob:
                continue
            if ob.name not in col.objects:
                col.objects.link(ob)
            add_driver(ob, "hide_viewport", slot, i); add_driver(ob, "hide_render", slot, i)
        if outfit.get("hides") and body:
            if outfit["hides"] not in body.vertex_groups:
                print("MISSING vertex group", outfit["hides"], "on", body.name, "(paint it, then re-run)")
                continue
            m = body.modifiers.new(f"MASK_{slot}_{outfit['name']}", "MASK")
            m.vertex_group = outfit["hides"]; m.invert_vertex_group = True
            # mask is active only while this outfit is worn
            for path in ("show_viewport", "show_render"):
                fc = m.driver_add(path); d = fc.driver; d.type = "SCRIPTED"
                v = d.variables.new(); v.name = "o"; v.targets[0].id = rig; v.targets[0].data_path = f'["outfit_{slot}"]'
                d.expression = f"o == {i}"
            # keep masks before the Armature modifier so masking follows the rest pose groups
            bpy.context.view_layer.objects.active = body
            while body.modifiers.find(m.name) > 0:
                bpy.ops.object.modifier_move_up(modifier=m.name)

# 4 holdables on the hand bone (as bows.py does for the bows)
for name, bone in W.get("holdables", {}).items():
    ob = get(name)
    if ob and bone in rig.data.bones:
        mw = ob.matrix_world.copy()
        ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone; ob.matrix_world = mw
        print("holdable", name, "->", bone)

if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save, copy=True)
    print("saved", a.save)
