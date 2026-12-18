"""Study 054 demo: many small lights, Cycles light tree on/off, equal-sample comparison.
blender -b hermitage_set.blend -P many_lights_test.py -- [--embers 60] [--out DIR] [--camera CAM_S11_the_lamp]"""
import bpy, sys, os, time, argparse, random, math

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--embers", type=int, default=60)
ap.add_argument("--out", default="lights_test")
ap.add_argument("--camera", default="CAM_S11_the_lamp")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
random.seed(54)

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 480, 270, 100
sc.cycles.use_denoising = False          # keep noise visible for the comparison
sc.cycles.max_bounces = 4
sc.camera = bpy.data.objects[a.camera]

coll = bpy.data.collections.new("EMBERS_TEST")
sc.collection.children.link(coll)

def point(name, loc, watts, colour, radius=0.01):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color = watts, colour
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    coll.objects.link(ob)
    return ob

# Homa kunda at (0, 0.35, 0) per sc01/set_cameras.md: embers in a 0.35 m ring, 0.05-0.4 m up.
for i in range(a.embers):
    ang, r = random.uniform(0, 2 * math.pi), random.uniform(0.05, 0.35)
    z = random.uniform(0.05, 0.4)
    warm = (1.0, random.uniform(0.35, 0.6), random.uniform(0.05, 0.15))
    point(f"ember_{i:03d}", (r * math.cos(ang), 0.35 + r * math.sin(ang), z), random.uniform(0.3, 2.0), warm)
# Diya flame at (+0.48, -0.68, 0) with a small lift for the wick.
point("diya_flame", (0.48, -0.68, 0.06), 6.0, (1.0, 0.62, 0.25), radius=0.005)

results = []
for tree in (False, True):
    sc.cycles.use_light_tree = tree      # Cycles many-light sampling (exists since Blender 3.5)
    for spp in (16, 64):
        sc.cycles.samples = spp
        path = os.path.join(a.out, f"many_lights_tree{'ON' if tree else 'OFF'}_{spp}spp.png")
        sc.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        results.append((tree, spp, time.time() - t))

print("light_tree  samples  seconds")
for tree, spp, s in results:
    print(f"{'on ' if tree else 'off'}         {spp:<7d}  {s:.1f}")
