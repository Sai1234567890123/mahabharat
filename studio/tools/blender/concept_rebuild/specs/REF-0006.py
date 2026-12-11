"""REF-0006 Vasavi Shakti hover reveal (reel 9:16): Karna hovers above the crimson ash wasteland of Kurukshetra, the
crystalline Vasavi Shakti spear blazing magenta-cyan on a diagonal in his grip, dead trees, drifting embers and a fog
floor under a backlit crimson sky. Slight low full-body showcase. Original Mahabharata scene keeping only the reel's
palette, fog floor, ember layer and full-body hover beat (no game characters, UI or designs)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna Hovers with the Vasavi Shakti over the Crimson Waste"
CHECKLIST = [
    dict(item="Full-body hero hovering, centre frame", src="end beats / shot_scale", tags=["karna"], min=0.03, where="center"),
    dict(item="Glowing crystalline energy spear on a diagonal", src="end beats / composition", tags=["spear"], min=0.006),
    dict(item="Crimson wasteland with twisted dead trees", src="end beats", tags=["waste"], min=0.08),
    dict(item="Drifting embers / red ash", src="vfx_elements", tags=["embers"], min=0.006),
    dict(item="Volumetric fog floor", src="lighting", tags=["fog"], min=0.06),
    dict(item="Slight low hero showcase angle", src="camera_angle", cam=dict(z_max=1.5, pitch_min=0, lens_max=40)),
    dict(item="Backlit crimson sky, abyssal black, neon magenta/cyan accents", src="lighting / palette", visual=True),
    dict(item="Menacing grandeur, dark-mythic omen, clean polish", src="atmosphere / emotion", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: backlit crimson sky and red sun glow over a near-black waste, magenta spear with a cyan-white tip and cyan rim on the hero", 7: "partial: full-body Karna with the Vasavi Shakti on a strong diagonal among dead trees, wreck and drifting red ash reads as a menacing reveal; he stands rather than visibly hovering, the embers read as big streaks, and the lower third is a dark empty fog floor"}


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.004, 0.01), horizon=(0.7, 0.08, 0.05), ground=(0.05, 0.01, 0.01), strength=1.0,
                sun_dir=Vector((0.0, 1.0, 0.08)).normalized(), sun_color=(1.0, 0.25, 0.12), sun_glow=2.5, glow_size=0.05)
    k.sun(azimuth=180, elevation=8, color=(1.0, 0.25, 0.12), strength=3.0)
    k.ground(c1=(0.12, 0.03, 0.02), c2=(0.22, 0.06, 0.04), scale=0.5, bump=0.8)
    k.tag(k.plane("waste_floor", 60, 60, (0, 20, 0.01), k.mat_noise("ash_floor", (0.1, 0.025, 0.02), (0.25, 0.07, 0.05), scale=2, rough=0.95, bump=0.6)), "waste")
    # hovering Karna, full body
    k.hero("karna", (0, 0, 0.6), face=10, pose_name="levitate", tag_name="karna")
    # Vasavi Shakti: crystalline spear on a diagonal across his body
    sp_m = k.mat("shakti_crystal", (0.9, 0.3, 1.0), 0.1, metal=0.3, emit=(1.0, 0.25, 0.9), emit_strength=12)
    d = Vector((0.55, -0.15, 0.82)).normalized()
    c = Vector((0.45, -0.3, 1.6))
    shaft = k.cyl("shakti_shaft", 0.025, 2.6, (0, 0, 0), sp_m, seg=8)
    shaft.location = c - d * 1.3
    shaft.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    blade = k.cyl("shakti_blade", 0.09, 0.55, (0, 0, 0), k.emission("shakti_tip", (0.5, 0.95, 1.0), 25), seg=4, r2=0.0)
    blade.location = c + d * 1.3
    blade.rotation_euler = shaft.rotation_euler
    for o in (shaft, blade):
        k.tag(o, "spear")
    k.light("POINT", tuple(c + d * 0.8 + Vector((0, -0.4, 0))), color=(1.0, 0.3, 0.9), energy=150, size=0.3)
    k.light("AREA", (1.5, -2.5, 1.0), color=(0.3, 0.8, 1.0), energy=120, size=1.5, target=(0, 0, 1.6))   # cyan rim
    # twisted dead trees and broken wheels across the waste
    dark = k.silhouette_mat("waste_sil", (0.02, 0.006, 0.005))
    rnd = random.Random(2)
    for i, (x, y, h) in enumerate(((-3.2, 6, 4.5), (3.6, 9, 5.5), (-6, 15, 6), (6.5, 18, 5), (-1.5, 22, 4))):
        P = [k.cyl(f"trunk{i}", 0.18, h, (x, y, 0), dark, seg=7, r2=0.04)]
        P[0].rotation_euler = (math.radians(rnd.uniform(-8, 8)), math.radians(rnd.uniform(-10, 10)), 0)
        for j in range(3):
            P.append(k.cyl(f"br{i}_{j}", 0.06, rnd.uniform(1.2, 2.2), (x, y, h * rnd.uniform(0.5, 0.85)), dark, seg=5, r2=0.01,
                           rot=(rnd.uniform(-30, 30), rnd.choice((-1, 1)) * rnd.uniform(35, 70), 0)))
        k.tag(k.join(P, f"dead_tree{i}"), "waste")
    k.tag(a1.broken_wheel(k, (-2.0, 4.0, 0.7), r=0.8, face=60, tilt=(20, 0, 0), m=dark, seed=3), "waste")
    k.tag(k.mountains((0, 70, 0), 160, 16, depth=20, m=dark, seed=6, name="far_ridge", peaks=9), "waste")
    # embers / red ash
    k.tag(a1.embers(k, (0, 1, 2.0), (3.5, 4, 2.8), n=260, color=(1.0, 0.3, 0.08), strength=20, seed=7, name="red_ash",
                    length=(0.08, 0.22), width=(0.02, 0.045)), "embers")
    # fog floor
    for i, (x, y, sx) in enumerate(((-2, 2, 4), (2.5, 3, 4), (0, 8, 8), (-5, 12, 6), (5, 12, 6))):
        f = k.sphere(f"fog{i}", 1.0, (x, y, 0.1), k.glow_falloff(f"fog_m{i}", (0.7, 0.2, 0.18), 0.6, 2.2), seg=24, scale=(sx, 2.0, 0.5))
        f.visible_shadow = False
        k.tag(f, "fog")
    k.camera((0.2, -5.0, 1.1), (0.0, 2.0, 1.9), lens=30)
    k.post(mist=(10, 60, (0.35, 0.06, 0.05), 0.3), bloom=0.9, bloom_threshold=0.8, vignette=0.4, contrast=12, saturation=1.15)
