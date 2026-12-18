"""Per-character rim and key lights with light linking, and a key whose glossy hit is moved off the face. Blender 5.x.

Study 103 (Trevor Carlee, 26:02-28:34): 1) start from a dim, low-contrast world so nothing flickers; 2) give each
character its own rim light linked only to that character, so the rim does not reflect on the person in front when
the reverse angle cuts in; 3) turn the key light's specular off (no bright rectangle over eyes and mouth) and add a
second, weaker specular-only copy off to the side so the skin still reads glossy. Colours follow studio/bible.md:
gold key, blue shadow side.

  blender -b <scene.blend> -P linked_character_lights.py -- --chars Vyasa_Standin,Ganesha_Standin [--save out.blend]
"""
import math, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

CHARS = [bpy.data.objects[n] for n in opt("--chars").split(",")]
SAVE = opt("--save")
GOLD, BLUE = (1.0, 0.78, 0.48), (0.45, 0.6, 1.0)
sc = bpy.context.scene

# 1. dim, low-contrast world: the house with every window shut
w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (*BLUE, 1); bg.inputs["Strength"].default_value = 0.08

def area(name, color, power, size, at, aim):
    L = bpy.data.lights.new(name, "AREA"); L.color = color; L.energy = power; L.size = size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = at
    o.rotation_euler = (aim - at).to_track_quat("-Z", "Y").to_euler()
    return o

def link_only(light, target):
    coll = bpy.data.collections.new(f"LL_{light.name}"); coll.objects.link(target)
    light.light_linking.receiver_collection = coll   # Blender 4.0+ light linking
    return coll

for ch in CHARS:
    c = ch.matrix_world.translation; h = max(ch.dimensions.z, 0.5)
    head = c + Vector((0, 0, h * 0.85))
    rim = area(f"RIM_{ch.name}", BLUE, 80 * h, h * 0.6, head + Vector((0, 2.2 * h, 0.4 * h)), head)
    link_only(rim, ch)
    key = area(f"KEY_{ch.name}", GOLD, 120 * h, h * 0.8, head + Vector((-1.4 * h, -1.6 * h, 0.6 * h)), head)
    key.data.specular_factor = 0.0                   # no glossy rectangle on eyes / mouth
    link_only(key, ch)
    gl = area(f"KEY_GLOSS_{ch.name}", GOLD, 40 * h, h * 0.8, head + Vector((-2.4 * h, -0.4 * h, 0.6 * h)), head)
    gl.data.diffuse_factor = 0.0                     # specular-only copy, off to the side
    link_only(gl, ch)
    print(f"{ch.name}: RIM (blue, linked), KEY (gold, no spec, linked), KEY_GLOSS (spec only, linked)")

if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
