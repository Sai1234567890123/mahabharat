"""Per-hero key lights via light linking, self-shadows off, ground drop shadows from shadow-only duplicates.
Blender 4.2+/5.x: blender -b <shot.blend> -P hero_light_rig.py -- --heroes arjuna,karna [--ground Ground]
                  [--aim "arjuna:35,30;karna:-40,25"] [--render out.png]
Not run in the study container (no Blender here)."""
import bpy, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--heroes", required=True, help="comma list of mesh-name prefixes")
ap.add_argument("--ground", default="")
ap.add_argument("--aim", default="", help="hero:azimuth,elevation;... in degrees, azimuth 0 = from camera")
ap.add_argument("--render", default="")
a = ap.parse_args(argv)
sc = bpy.context.scene
GOLD, BLUE = (1.0, 0.761, 0.478), (0.243, 0.353, 0.525)
aims = {k.strip().lower(): tuple(float(x) for x in v.split(",")) for k, v in
        (p.split(":") for p in a.aim.split(";") if ":" in p)}

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c

def sun(name, color, energy, shadow, az=0.0, el=35.0):
    ob = bpy.data.objects.get(name)
    if not ob:
        ob = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN")); coll("LIGHT_RIG").objects.link(ob)
    ob.data.color, ob.data.energy, ob.data.use_shadow = color, energy, shadow
    cam = sc.camera
    base = cam.matrix_world.to_euler().z if cam else 0.0      # azimuth relative to the camera's heading
    ob.rotation_euler = (math.radians(90 - el), 0, base + math.radians(az))
    return ob

# ground
ground = bpy.data.objects.get(a.ground) if a.ground else None
if not ground:
    flats = [o for o in bpy.data.objects if o.type == "MESH" and o.dimensions.z < 0.05 * max(o.dimensions.x, o.dimensions.y, 1e-3)]
    ground = max(flats, key=lambda o: o.dimensions.x * o.dimensions.y, default=None)
g_coll = coll("LL_ground")
if ground and ground.name not in g_coll.objects: g_coll.objects.link(ground)

shadow_coll = coll("SHADOW_PROXIES")
hero_colls = []
for h in [x.strip().lower() for x in a.heroes.split(",") if x.strip()]:
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.lower().startswith(h)
              and not o.name.startswith("SHD_")]
    if not meshes:
        print(f"hero_light_rig: no meshes for '{h}'"); continue
    hc = coll(f"LL_{h}"); hero_colls.append(hc)
    for o in meshes:
        if o.name not in hc.objects: hc.objects.link(o)        # linked into a second collection, not moved
        o.visible_shadow = False                               # no self-shadow, no shadow from the key rig
        dup = bpy.data.objects.get("SHD_" + o.name) or o.copy() # linked data: follows the rig's deformation
        dup.name = "SHD_" + o.name
        if dup.name not in shadow_coll.objects: shadow_coll.objects.link(dup)
        dup.visible_camera = dup.visible_diffuse = dup.visible_glossy = False
        dup.visible_transmission = dup.visible_volume_scatter = False
        dup.visible_shadow = True                              # shadow-only twin
    az, el = aims.get(h, (30.0, 30.0))
    key = sun(f"KEY_{h}", GOLD, 4.0, False, az, el)
    key.light_linking.receiver_collection = hc                 # this key lights only this hero

fill = sun("FILL_blue", BLUE, 0.8, False, 180, 20)             # blue fill on everyone (bible shadow colour)
shadow_sun = sun("SHADOW_SUN", GOLD, 3.0, True, 30, 35)        # the only shadow-casting light
shadow_sun.light_linking.receiver_collection = g_coll          # lights only the ground ...
shadow_sun.light_linking.blocker_collection = shadow_coll      # ... and only the twins block it
print(f"hero_light_rig: {len(hero_colls)} heroes, ground={ground.name if ground else None}")

if a.render:
    sc.render.filepath = bpy.path.abspath(a.render); bpy.ops.render.render(write_still=True)
else:
    p = bpy.data.filepath.replace(".blend", "_lightrig.blend") or "//lightrig.blend"
    bpy.ops.wm.save_as_mainfile(filepath=p, copy=True); print("saved", p)
