"""Layout for S2E08 sc12 'Gandiva': the bow rises from Varuna's water into gold light. Blender 5.x, headless.

Study 114 (Trimurti Cinematics, AI 'Gandiva' film, 1.2M views): the strongest image in it is object-only, the bow
resting in dark water under god-rays, with no face to drift. We rebuild that beat with our own game prop
(world/kurukshetra/game_props/KRK_Gandiva, 2.08 m) for sc12 (Ganguli 24202-24273, canon): camera starts just below the
surface looking up, the bow rises through the surface on twos, rays from above, gold key / blue water per the bible.

  blender -b -P gandiva_from_the_water.py -- --repo C:\\Users\\dharm\\MahabharatBuild\\repo [--save sc12_gandiva_layout.blend]
          [--render sc12\\f_####.png]
"""
import math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

REPO = opt("--repo", "."); SAVE, RENDER = opt("--save"), opt("--render")
SRC = os.path.join(REPO, "world", "kurukshetra", "game_props", "KRK_Gandiva", "SM_KRK_Gandiva.blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, 96      # 4 s beat
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080

# 1. the prop (append every object from the prop file and parent them to one empty)
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.objects = list(src.objects)
bow = bpy.data.objects.new("GANDIVA_CTRL", None); sc.collection.objects.link(bow)
for o in dst.objects:
    if o is None: continue
    sc.collection.objects.link(o)
    if o.parent is None: o.parent = bow
bow.rotation_euler = (math.radians(70), 0, math.radians(15))          # tilted, limbs almost vertical

# 2. water: surface plane at z=0 (glossy, slightly rough), volume below for depth haze
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); surf = bpy.context.object; surf.name = "WATER_SURFACE"
m = bpy.data.materials.new("water_surface"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.05, 0.12, 0.2, 1); b.inputs["Roughness"].default_value = 0.08
if "Transmission Weight" in b.inputs: b.inputs["Transmission Weight"].default_value = 0.9
surf.data.materials.append(m)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -6)); vol = bpy.context.object; vol.name = "WATER_VOLUME"
vol.scale = (60, 60, 12)
vm = bpy.data.materials.new("water_volume"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.clear()
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.25, 0.45, 0.75, 1)   # bible blue
pv.inputs["Density"].default_value = 0.06
o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(pv.outputs[0], o.inputs["Volume"]); vol.data.materials.append(vm)

# 3. light: gold sun from above (god-rays through the volume) + faint blue fill
sun = bpy.data.objects.new("KEY_GOLD", bpy.data.lights.new("KEY_GOLD", "SUN")); sc.collection.objects.link(sun)
sun.data.color = (1.0, 0.8, 0.45); sun.data.energy = 6; sun.rotation_euler = (math.radians(15), 0, math.radians(20))
fill = bpy.data.objects.new("FILL_BLUE", bpy.data.lights.new("FILL_BLUE", "AREA")); sc.collection.objects.link(fill)
fill.data.color = (0.45, 0.6, 1.0); fill.data.energy = 200; fill.data.size = 6; fill.location = (0, -6, -4)

# 4. motion on twos: bow rises from -3.5 m through the surface to +1.2 m with a slow turn, eases at the top
for f in range(1, 97, 2):
    t = (f - 1) / 95
    e = 1 - (1 - t) ** 3                                                  # ease out: it arrives, then is held
    bow.location = (0, 0, -3.5 + 4.7 * e); bow.rotation_euler.z = math.radians(15 + 25 * e)
    bow.keyframe_insert("location", frame=f); bow.keyframe_insert("rotation_euler", frame=f)
for fc in getattr(bow.animation_data.action, "fcurves", []):
    for k in fc.keyframe_points: k.interpolation = "CONSTANT"

# 5. camera: 24 mm just under the surface, looking up at the bow, slow push
cam = bpy.data.objects.new("CAM_E08_sc12_gandiva", bpy.data.cameras.new("CAM_E08_sc12_gandiva")); sc.collection.objects.link(cam)
cam.data.lens = 24; sc.camera = cam
for f, y in ((1, -5.5), (96, -4.2)):
    cam.location = (0.6, y, -0.6); cam.keyframe_insert("location", frame=f)
tgt = Vector((0, 0, 0.4)); cam.rotation_euler = (tgt - Vector((0.6, -5, -0.6))).to_track_quat("-Z", "Y").to_euler()

sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
print(f"sc12 layout: {len([o for o in dst.objects if o])} prop objects, 96 frames on twos, camera {cam.name}")
if RENDER:
    sc.render.resolution_percentage = 50; sc.render.filepath = RENDER; bpy.ops.render.render(animation=True)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
