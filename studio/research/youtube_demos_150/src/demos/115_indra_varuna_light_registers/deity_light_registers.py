"""Two light 'registers' for the gods of S2E08 Khandava: Indra the storm king (sc14) and Varuna the still judge (sc12).
Blender 5.x, headless.

Study 115 (India in Pixels, "The Forgotten King of Rigved"): the Rigveda's Indra is an active, confident storm god and
dragon-slayer; Varuna is the calm, older keeper of cosmic order (rta) who watches every fault. Later texts mock Indra.
Our S2E08 shows both gods and should give each his own visual register, with Indra kept dignified even in defeat:

  INDRA  (sc14 "Indra's Rain"): cold blue-grey ambient, hard white-gold rim from high behind, lightning flashes keyed
          on ONES (2-frame white-gold, bible impact rule), a wind-driven key that never sits still.
  VARUNA (sc12 "Gandiva"): soft teal top light, a slow rippling caustic pattern on the key (noise-driven gobo), no hard
          rim, nothing flickers: stillness is his power.

  blender -b <scene.blend> -P deity_light_registers.py -- --register indra --target Indra_Standin [--frames 1-120] [--save out.blend]
  blender -b <scene.blend> -P deity_light_registers.py -- --register varuna --target Varuna_Standin [--save out.blend]
"""
import math, random, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

REG = opt("--register", "indra"); tgt = bpy.data.objects[opt("--target")]
a, b = (int(x) for x in opt("--frames", "1-120").split("-")); SAVE = opt("--save")
sc = bpy.context.scene; random.seed(115)
c = tgt.matrix_world.translation; h = max(tgt.dimensions.z, 1.8); head = c + Vector((0, 0, h * 0.85))

def light(name, kind, color, energy, at, aim=None, size=1.0):
    L = bpy.data.lights.new(name, kind); L.color = color; L.energy = energy
    if kind == "AREA": L.size = size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = at
    if aim is not None: o.rotation_euler = (aim - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o

def world(color, strength):
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*color, 1); bg.inputs["Strength"].default_value = strength

if REG == "indra":
    world((0.32, 0.38, 0.5), 0.25)                                     # storm ambient, blue-grey
    rim = light("INDRA_RIM", "AREA", (1.0, 0.92, 0.75), 900, head + Vector((0, 3.0, 3.5)), head, size=1.2)
    key = light("INDRA_KEY", "AREA", (0.95, 0.88, 0.8), 350, head + Vector((-2.5, -2.5, 1.5)), head, size=2.0)
    flash = light("INDRA_LIGHTNING", "SUN", (1.0, 0.95, 0.78), 0.0, Vector((0, 0, 30)))
    flash.rotation_euler = (math.radians(20), 0, math.radians(-30))
    # key light sways with the wind: small position drift keyed on twos
    for f in range(a, b + 1, 2):
        key.location = head + Vector((-2.5 + 0.15 * math.sin(f * 0.21), -2.5, 1.5 + 0.1 * math.sin(f * 0.37)))
        key.keyframe_insert("location", frame=f)
    # lightning: 2-frame flashes on ones at irregular intervals (never on a regular beat)
    f = a + 10
    while f < b:
        for ff, e in ((f - 1, 0.0), (f, 12.0), (f + 1, 8.0), (f + 2, 0.0)):
            flash.data.energy = e; flash.data.keyframe_insert("energy", frame=ff)
        f += random.randint(18, 40)
    if flash.data.animation_data and flash.data.animation_data.action:
        for fc in getattr(flash.data.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    print(f"INDRA register on {tgt.name}: storm ambient, white-gold rim, wind-drifted key, lightning on ones")

elif REG == "varuna":
    world((0.12, 0.28, 0.32), 0.35)                                    # deep teal water-light ambient
    top = bpy.data.lights.new("VARUNA_TOP", "SPOT"); top.color = (0.55, 0.85, 0.85); top.energy = 1500
    top.spot_size = math.radians(55); top.spot_blend = 0.6
    o = bpy.data.objects.new("VARUNA_TOP", top); sc.collection.objects.link(o); o.location = head + Vector((0, -0.5, 4.0))
    o.rotation_euler = (head - o.location).to_track_quat("-Z", "Y").to_euler()
    # caustic gobo: light node tree with a slowly moving noise multiplying the emission (Cycles honours light nodes)
    top.use_nodes = True; nt = top.node_tree
    em = nt.nodes["Emission"]; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.62
    nt.links.new(tc.outputs["Normal"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], em.inputs["Strength"])
    for f, z in ((a, 0.0), (b, 0.6)):                                  # slow drift = rippling water, never a flicker
        mp.inputs["Location"].default_value[2] = z; mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    light("VARUNA_FILL", "AREA", (0.35, 0.6, 0.75), 120, head + Vector((2.0, -2.5, 0.5)), head, size=3.0)
    print(f"VARUNA register on {tgt.name}: teal top light with slow caustic gobo, soft fill, no rim, no flicker")

if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
