"""Battle atmosphere layers for a shot .blend (study 127). Blender 5.x.
blender -b shot.blend -P battle_atmosphere.py -- --hits hits.json [--march 6] [--fx dir] [--soldiers soldier] [--save out.blend]"""
import bpy, json, os, sys, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--hits", default=""); ap.add_argument("--march", type=float, default=6.0)
ap.add_argument("--fx", default=""); ap.add_argument("--soldiers", default="soldier"); ap.add_argument("--save", default="")
ap.add_argument("--size", type=float, default=120.0, help="haze box edge in metres")
a = ap.parse_args(argv)
sc = bpy.context.scene; f0, f1 = sc.frame_start, sc.frame_end


def fresh(name):
    """collection that this script owns; cleared on every run"""
    col = bpy.data.collections.get(name)
    if col:
        for ob in list(col.objects):
            bpy.data.objects.remove(ob)
    else:
        col = bpy.data.collections.new(name); sc.collection.children.link(col)
    return col


def link(ob, col):
    col.objects.link(ob); return ob


def ground_z(x, y):
    hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 500)), Vector((0, 0, -1)))
    return hit[1].z if hit[0] else 0.0


def emission_mat(name, rgb, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return m


# 1 march: cyclic actions + one empty moves the squad
col = fresh("ATMOS_march")
march = link(bpy.data.objects.new("ATMOS_march", None), col)
for ob in [o for o in sc.objects if o.type == "ARMATURE" and a.soldiers in o.name.lower()]:
    act = ob.animation_data.action if ob.animation_data else None
    if act:
        for fc in getattr(act, "fcurves", []):
            if not any(m.type == "CYCLES" for m in fc.modifiers):
                fc.modifiers.new("CYCLES")
    mw = ob.matrix_world.copy(); ob.parent = march; ob.matrix_world = mw
march.keyframe_insert("location", frame=f0)
march.location.y += a.march; march.keyframe_insert("location", frame=f1)

# 2 camera noise (hand-held feel, fixed seed so renders repeat)
cam = sc.camera
if cam:
    cam.keyframe_insert("location", frame=f0); cam.keyframe_insert("rotation_euler", frame=f0)
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        if fc.data_path in ("location", "rotation_euler") and not any(m.type == "NOISE" for m in fc.modifiers):
            n = fc.modifiers.new("NOISE"); n.scale = 18; n.phase = 7 + fc.array_index * 13
            n.strength = 0.06 if fc.data_path == "location" else 0.004

# 3 haze volume: warm dust, faint blue emission for the shadow side
col = fresh("ATMOS_haze")
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, a.size * 0.2))
haze = bpy.context.object; haze.name = "ATMOS_haze"; haze.scale = (a.size, a.size, a.size * 0.4)
for c in haze.users_collection:
    c.objects.unlink(haze)
link(haze, col)
m = bpy.data.materials.new("ATMOS_haze"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
pv = nt.nodes.new("ShaderNodeVolumePrincipled")
pv.inputs["Color"].default_value = (0.86, 0.72, 0.52, 1)       # sunlit dust
pv.inputs["Density"].default_value = 0.012
pv.inputs["Emission Color"].default_value = (0.35, 0.45, 0.75, 1)  # blue shadow lift
pv.inputs["Emission Strength"].default_value = 0.02
nt.links.new(pv.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Volume"])
haze.data.materials.append(m)

# 4 embers: volume emitter, tiny emissive spheres, no gravity
col = fresh("ATMOS_embers")
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.03, location=(0, 0, -50))
ember = bpy.context.object; ember.name = "ATMOS_ember_shape"
for c in ember.users_collection:
    c.objects.unlink(ember)
link(ember, col); ember.data.materials.append(emission_mat("ATMOS_ember", (1.0, 0.55, 0.15), 12))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, a.size * 0.15, 6))
em = bpy.context.object; em.name = "ATMOS_ember_emitter"; em.scale = (a.size * 0.4, a.size * 0.3, 10)
for c in em.users_collection:
    c.objects.unlink(em)
link(em, col); em.hide_render = True; em.display_type = "WIRE"
ps = em.modifiers.new("embers", "PARTICLE_SYSTEM").particle_system.settings
ps.count = 600; ps.frame_start = f0 - 50; ps.frame_end = f1; ps.lifetime = 120; ps.emit_from = "VOLUME"
ps.normal_factor = 0; ps.factor_random = 0.4; ps.effector_weights.gravity = 0
ps.render_type = "OBJECT"; ps.instance_object = ember; ps.particle_size = 1.0; ps.size_random = 0.6

# 5 impacts: keyed light flash + FX card from the hit frame
col = fresh("ATMOS_impacts")
hits = json.load(open(a.hits))["hits"] if a.hits else []
seq = sorted(os.path.join(a.fx, f) for f in os.listdir(a.fx) if f.lower().endswith(".png")) if a.fx and os.path.isdir(a.fx) else []
for i, (fr, x, y) in enumerate(hits):
    z = ground_z(x, y)
    ld = bpy.data.lights.new(f"ATMOS_flash_{i}", "POINT"); ld.color = (1.0, 0.72, 0.3); ld.shadow_soft_size = 0.5
    lo = link(bpy.data.objects.new(ld.name, ld), col); lo.location = (x, y, z + 1.0)
    for df, e in ((-1, 0), (0, 4000), (2, 1500), (4, 0)):   # 4-frame flash
        ld.energy = e; ld.keyframe_insert("energy", frame=fr + df)
    bpy.ops.mesh.primitive_plane_add(size=4, location=(x, y, z + 2.0), rotation=(1.5708, 0, 0))
    card = bpy.context.object; card.name = f"ATMOS_card_{i}"
    for c in card.users_collection:
        c.objects.unlink(card)
    link(card, col)
    if cam:                                   # face the camera
        tc = card.constraints.new("TRACK_TO"); tc.target = cam; tc.track_axis = "TRACK_Z"; tc.up_axis = "UP_Y"
    mat = bpy.data.materials.new(card.name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); emn = nt.nodes.new("ShaderNodeEmission")
    mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    if seq:
        tex = nt.nodes.new("ShaderNodeTexImage"); img = bpy.data.images.load(seq[0]); img.source = "SEQUENCE"; tex.image = img
        tex.image_user.frame_start = fr; tex.image_user.frame_duration = len(seq); tex.image_user.use_auto_refresh = True
        nt.links.new(tex.outputs["Color"], emn.inputs[0]); nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    else:                                     # placeholder ring until our dust burst is drawn
        emn.inputs[0].default_value = (0.9, 0.75, 0.5, 1); mix.inputs[0].default_value = 0.6
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(emn.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    card.data.materials.append(mat)
    for f, hide in ((fr - 1, True), (fr, False), (fr + 24, False), (fr + 25, True)):
        card.hide_render = card.hide_viewport = hide
        card.keyframe_insert("hide_render", frame=f); card.keyframe_insert("hide_viewport", frame=f)

print("atmosphere: march, camera noise, haze, embers,", len(hits), "impacts")
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=a.save, copy=True)
