"""Raster vs ray-traced bench on our own frame (study 050: RT costs hardware time; low ray counts boil over frames).

  blender -b <set.blend> -P raster_vs_trace_bench.py -- --camera CAM_S02_vyasa_cu [--frames 3] [--out out/050] [--cpu]
      [--setups eevee,eevee_rt,cycles16,cycles64]
Renders a HELD shot (camera and scene untouched) for N frames per setup, times each frame, and computes flicker =
mean |frame[i] - frame[i-1]| over all pixels (0 = perfectly still). Does not save the .blend. Not run here."""
import bpy, sys, os, time, argparse, csv

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", required=True); ap.add_argument("--frames", type=int, default=3)
ap.add_argument("--out", default="out/050"); ap.add_argument("--cpu", action="store_true")
ap.add_argument("--setups", default="eevee,eevee_rt,cycles16,cycles64")
a = ap.parse_args(argv)
sc = bpy.context.scene; sc.camera = bpy.data.objects[a.camera]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 50
sc.render.image_settings.file_format = "PNG"
out = os.path.abspath(a.out); os.makedirs(out, exist_ok=True)
EEVEE = next(e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier)

def setup(name):
    if name.startswith("eevee"):
        sc.render.engine = EEVEE
        ee = sc.eevee
        if hasattr(ee, "use_raytracing"):
            ee.use_raytracing = name == "eevee_rt"                          # EEVEE Next screen-space / RT reflections
        if hasattr(ee, "taa_render_samples"):
            ee.taa_render_samples = 64
    else:
        sc.render.engine = "CYCLES"
        cy = sc.cycles; cy.samples = int(name.replace("cycles", "")); cy.use_denoising = True
        cy.denoiser = "OPENIMAGEDENOISE"; cy.use_adaptive_sampling = True
        cy.seed = 0; cy.use_animated_seed = True                            # new noise per frame, like a real sequence
        cy.device = "CPU" if a.cpu else "GPU"
        if not a.cpu:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "CUDA"; prefs.get_devices()
            for d in prefs.devices: d.use = True

def pixels(path):
    img = bpy.data.images.load(path); px = list(img.pixels); bpy.data.images.remove(img); return px

rows = []
for name in a.setups.split(","):
    setup(name); times, prev, flick = [], None, []
    for i in range(a.frames):
        sc.frame_set(sc.frame_start + i)
        path = os.path.join(out, f"{name}_{i:02d}.png"); sc.render.filepath = path
        t = time.time(); bpy.ops.render.render(write_still=True); times.append(time.time() - t)
        px = pixels(path)
        if prev is not None:
            flick.append(sum(abs(x - y) for x, y in zip(px[0::4], prev[0::4])) / (len(px) / 4))  # red channel is enough
        prev = px
    rows.append({"setup": name, "sec_per_frame": round(sum(times) / len(times), 1),
                 "flicker": round(sum(flick) / len(flick), 5) if flick else "", "frames": a.frames})
    print(rows[-1], flush=True)

with open(os.path.join(out, "bench_050.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("wrote", os.path.join(out, "bench_050.csv"))
