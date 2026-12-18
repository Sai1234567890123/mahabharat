"""Deep focus + 'every layer alive' pass for the hermitage set (study 036: perceptual realism = dense, living layers,
everything readable, not a blurred background hiding an unfinished world).
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P living_layers.py -- [--cams S01,S03,S06,S10] [--render] [--save copy.blend]
1 Deep focus: for each chosen CAM_Sxx, computes the hyperfocal distance for its lens and sets focus distance and
  f-stop so everything from the near subject to the far tree line is acceptably sharp (circle of confusion 0.03 mm).
2 Living layers, one small motion per depth band, all procedural and cheap on the GTX 1650:
  - far: a few birds (V-shaped cards) drifting on a slow circle above the river line (+Y), like the birds in the film
  - mid: river mist band, a scrolling noise volume on a thin box over the Malini (Y 4.6 to 8 m)
  - near: dust motes / embers rising from the homa altar (particle system, 1-3 cm, gold emissive)
3 Prints a per-camera table: lens, focus distance, f-stop, near/far sharp limits, and which bands are in frame.
Not run in the study container (no Blender there)."""
import bpy, sys, math, argparse
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--cams", default="S01,S03,S06,S10")
ap.add_argument("--render", action="store_true")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)
sc = bpy.context.scene
GOLD = (1.0, 0.761, 0.478, 1.0)
COC = 0.03   # mm, full-frame-ish acceptable blur
ALTAR = Vector((0.0, 0.35, 0.0))
FAR_Y = 30.0 # far tree line distance used for the deep-focus target

coll = bpy.data.collections.get("LIVING_LAYERS") or bpy.data.collections.new("LIVING_LAYERS")
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
for ob in list(coll.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

def link(ob):
    coll.objects.link(ob); return ob

# ---- far band: birds -------------------------------------------------------------------------------
bird_me = bpy.data.meshes.new("BIRD_V")
bird_me.from_pydata([(-0.35, 0.05, 0.06), (0, 0, 0), (0.35, 0.05, 0.06), (0, -0.12, 0)], [], [(0, 1, 3), (1, 2, 3)])
bm = bpy.data.materials.new("M_bird"); bm.use_nodes = True
bm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.09, 0.12, 1)
bird_me.materials.append(bm)
pivot = link(bpy.data.objects.new("BIRDS_pivot", None)); pivot.location = (2.0, 14.0, 9.0)
for i in range(5):
    b = link(bpy.data.objects.new(f"BIRD_{i}", bird_me))
    b.parent = pivot
    ang = i * 0.5
    b.location = (6 * math.cos(ang) + (i % 2) * 0.8, 6 * math.sin(ang), (i % 3) * 0.5)
    b.rotation_euler = (0, 0, ang + math.pi / 2)
    # wing flap: Z scale wobble via noise modifier on a keyed value
    b.keyframe_insert("scale", index=2, frame=sc.frame_start)
pivot.rotation_euler = (0, 0, 0); pivot.keyframe_insert("rotation_euler", index=2, frame=sc.frame_start)
pivot.rotation_euler = (0, 0, math.radians(25)); pivot.keyframe_insert("rotation_euler", index=2, frame=sc.frame_start + 144)

# ---- mid band: river mist ----------------------------------------------------------------------------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 6.3, 0.35))
mist = bpy.context.active_object; mist.name = "MIST_river"
for c in mist.users_collection: c.objects.unlink(mist)
link(mist); mist.scale = (30, 3.4, 0.7)
mm = bpy.data.materials.new("M_mist"); mm.use_nodes = True
nt = mm.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.78, 0.84, 0.92, 1)
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs["From Min"].default_value = 0.45; ramp.inputs["To Max"].default_value = 0.6
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], ramp.inputs["Value"]); nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
nt.links.new(vol.outputs[0], out.inputs["Volume"])
d = mp.inputs["Location"].driver_add("default_value", 0); d.driver.expression = "frame*0.002"   # slow drift along the river
mist.data.materials.append(mm); mist.visible_shadow = False

# ---- near band: embers from the altar ------------------------------------------------------------------
bpy.ops.mesh.primitive_circle_add(radius=0.25, fill_type="NGON", location=ALTAR + Vector((0, 0, 0.45)))
emit = bpy.context.active_object; emit.name = "EMBERS_emitter"
for c in emit.users_collection: c.objects.unlink(emit)
link(emit); emit.hide_render = True
ps = emit.modifiers.new("embers", "PARTICLE_SYSTEM").particle_system
s = ps.settings
s.count, s.frame_start, s.frame_end, s.lifetime = 240, sc.frame_start - 48, sc.frame_end, 60   # pre-roll (study 035)
s.normal_factor, s.factor_random = 0.4, 0.3
s.effector_weights.gravity = -0.05                   # slight lift
s.brownian_factor = 0.15
s.render_type = "OBJECT"
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.01, subdivisions=1)
mote = bpy.context.active_object; mote.name = "EMBER_mote"
for c in mote.users_collection: c.objects.unlink(mote)
link(mote); mote.hide_render = True; mote.location = (0, 0, -50)
em = bpy.data.materials.new("M_ember"); em.use_nodes = True
en = em.node_tree; en.nodes.clear()
eo = en.nodes.new("ShaderNodeOutputMaterial"); ee = en.nodes.new("ShaderNodeEmission")
ee.inputs["Color"].default_value = GOLD; ee.inputs["Strength"].default_value = 8
en.links.new(ee.outputs[0], eo.inputs["Surface"]); mote.data.materials.append(em)
s.instance_object = mote; s.particle_size, s.size_random = 1.0, 0.6

# ---- deep focus per camera --------------------------------------------------------------------------------
bands = {"near (embers)": ALTAR + Vector((0, 0, 0.8)), "mid (mist)": Vector((0, 6.3, 0.4)), "far (birds)": Vector((2, 14, 9))}
print("[036] cam | lens | focus m | f-stop | sharp from-to m | bands in frame")
for key in a.cams.split(","):
    cam = next((o for o in sc.objects if o.type == "CAMERA" and o.name.startswith(f"CAM_{key}")), None)
    if cam is None:
        continue
    f = cam.data.lens                                         # mm
    near_subject = (ALTAR - cam.location).length * 0.6        # nearest thing that matters, rough
    far_subject = abs(FAR_Y - cam.location.y)
    # choose the f-stop so the hyperfocal distance <= 2 * near subject, capped at f/16
    N = min(16.0, max(2.8, (f * f) / (2 * near_subject * 1000 * COC)))
    H = (f * f) / (N * COC) / 1000.0                          # metres
    focus = min(H, (2 * near_subject * far_subject) / (near_subject + far_subject))
    dn = (H * focus) / (H + focus); dfar = (H * focus) / (H - focus) if focus < H else float("inf")
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = focus
    cam.data.dof.aperture_fstop = N
    seen = [n for n, p in bands.items() if 0 <= world_to_camera_view(sc, cam, p).x <= 1 and 0 <= world_to_camera_view(sc, cam, p).y <= 1]
    print(f"[036] {cam.name} | {f:.0f}mm | {focus:.2f} | f/{N:.1f} | {dn:.2f}-{'inf' if dfar == float('inf') else f'{dfar:.1f}'} | {', '.join(seen) or 'none'}")
    if a.render:
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.frame_set(sc.frame_start + 24)
        sc.render.filepath = f"//living_layers/{cam.name}.png"
        bpy.ops.render.render(write_still=True)

if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
