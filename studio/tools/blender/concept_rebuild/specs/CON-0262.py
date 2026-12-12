"""CON-0262 Drona's gurukul archery trial: extreme close-up over-the-bow profile, Gandiva grip and two brass arrowheads
pin-sharp in the foreground, young Arjuna's face soft in the background. Warm golden-hour haze rim-lighting hair and
arrow tips against soft misty mountain cliffs. Photoreal shallow-DOF anamorphic TV-promo look."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Rack-Focus on the Gandiva Grip: Gurukul Archery Trial"
CHECKLIST = [
    dict(item="Bow grip in sharp foreground (wrapped Gandiva riser)", src="description / assets", tags=["bow"], min=0.02),
    dict(item="Two metallic arrowheads in the foreground", src="description / lighting", tags=["arrowheads"], min=0.002),
    dict(item="Young Arjuna's face soft in the background", src="description", tags=["arjuna"], min=0.02),
    dict(item="Soft misty mountain cliffs behind", src="lighting", tags=["cliffs"], min=0.05),
    dict(item="Tight over-the-bow profile with shallow depth of field", src="camera", cam=dict(lens_min=35, dof=True)),
    dict(item="Warm golden-hour haze rim-lighting hair and arrow tips", src="lighting", visual=True),
    dict(item="Terracotta skin, weathered wood brown, antique brass, hazy sage/cream background", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "partial: soft warm haze, brass tips glint and Arjuna is rim-lit, but the light is flat and creamy rather than a low golden-hour backlight",
          6: "partial: weathered wood, antique brass, terracotta skin and a hazy sage/cream background all read; the background is greyer-green than golden"}


def build(k):
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.45, 0.32), horizon=(1.0, 0.78, 0.45), ground=(0.35, 0.32, 0.22), strength=1.3,
                sun_dir=Vector((0.25, 0.95, 0.2)).normalized(), sun_color=(1.0, 0.8, 0.5), sun_glow=6.0, glow_size=0.06)
    k.sun(azimuth=165, elevation=14, color=(1.0, 0.78, 0.45), strength=4.0, angle=2.0)
    g = k.ground(c1=(0.3, 0.3, 0.18), c2=(0.45, 0.42, 0.26), scale=0.5, rough=0.95, bump=0.3)
    cl = k.mountains((0, 160, 0), 400, 70, depth=60, m=k.mat_noise("cliff", (0.4, 0.36, 0.26), (0.6, 0.52, 0.38), scale=3, rough=0.9),
                     seed=3, peaks=6)
    k.tag(cl, "cliffs")
    for i, x in enumerate((-30, 25)):
        for o in k.tree((x, 70, 0), h=16, canopy_r=8, seed=i, name=f"tree{i}"):
            k.tag(o, "cliffs")
    # young Arjuna standing behind the bow, face soft
    ar = k.hero("arjuna", (0.5, 2.6, 0), face=-10, pose_name="stand", tag_name="arjuna")
    k.light("AREA", (0.6, 4.5, 2.4), color=(1.0, 0.75, 0.4), energy=900, size=1.5, target=(0.5, 2.6, 1.6))   # hair rim
    # foreground bow in profile (XZ plane) with leather grip and brass fittings
    wood = k.mat_noise("bow_wood", (0.16, 0.08, 0.035), (0.3, 0.17, 0.08), scale=30, rough=0.45, bump=0.2)
    brass = k.mat("antique_brass", (0.62, 0.42, 0.18), 0.28, metal=1.0)
    leather = k.mat_noise("grip_leather", (0.12, 0.05, 0.03), (0.22, 0.1, 0.05), scale=80, rough=0.6, bump=0.5)
    b = k.bow((0, 0, 1.42), h=1.7, m=wood, string_m=k.mat("string", (0.75, 0.7, 0.6), 0.6), name="gandiva")
    gx = -0.18 * 1.7
    grip = k.cyl("grip", 0.032, 0.2, (gx, 0, 1.32), leather, seg=16)
    f1 = k.cyl("ferrule1", 0.036, 0.025, (gx, 0, 1.52), brass, seg=16)
    f2 = k.cyl("ferrule0", 0.036, 0.025, (gx, 0, 1.3), brass, seg=16)
    for o in (b, grip, f1, f2):
        k.tag(o, "bow")
    # two arrows resting across the grip, heads pointing left
    shaft = k.mat("arrow_shaft", (0.45, 0.32, 0.18), 0.5)
    for i, (dz, dy) in enumerate(((0.0, -0.03), (0.045, 0.02))):
        a = k.cyl(f"arrow{i}", 0.006, 0.74, (0.12, dy, 1.44 + dz), shaft, seg=8, rot=(0, -90, 0))
        k.tag(a, "bow")
        hd = k.cyl(f"arrowhead{i}", 0.018, 0.09, (0, 0, 0), brass, seg=4, r2=0.0, rot=(0, -90, 0))
        hd.location = (-0.62, dy, 1.44 + dz)
        k.tag(hd, "arrowheads")
    k.light("AREA", (-0.3, 0.8, 1.9), color=(1.0, 0.8, 0.5), energy=40, size=0.4, target=(-0.5, 0, 1.45))   # tip glints
    k.motes((0, 3, 1.6), (3, 3, 1.2), n=120, r=(0.004, 0.012), color=(1.0, 0.85, 0.55), strength=3, seed=2, name="haze_motes")
    k.camera((-0.42, -0.95, 1.47), (-0.42, 0.0, 1.43), lens=40, dof_target=(gx, 0, 1.43), fstop=1.4)
    k.post(mist=(5, 150, (0.9, 0.74, 0.5), 0.5), bloom=0.5, bloom_threshold=0.9, vignette=0.3, contrast=6, saturation=0.95)
