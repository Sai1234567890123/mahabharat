"""CON-0066 Submerged Caustic God-Ray Reveal: steep upward low underwater angle beneath rippling river surface pierced
by overhead caustic sunbeams and bubble particles as a warrior rises from the depths. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Submerged Caustic God-Ray Reveal"
CHECKLIST = [
    dict(item="Rising warrior ascending toward the sunlit water surface", src="description / animation", tags=["warrior"], min=0.025, where="center"),
    dict(item="Rippling underwater river surface plane overhead", src="description / assets", tags=["surface"], min=0.08, where="top"),
    dict(item="Overhead caustic sunbeams piercing down into the depths", src="description / lighting", tags=["rays"], min=0.08),
    dict(item="Rising underwater bubble particles around the warrior", src="vfx", tags=["bubbles"], min=0.002),
    dict(item="Dark riverbed rocks grounding the lower frame", src="description", tags=["seabed"], min=0.04, where="bottom"),
    dict(item="Steep underwater low-angle camera", src="camera", cam=dict(lens_max=34, z_max=1.2, pitch_min=20)),
    dict(item="Teal-emerald submerged depth pierced by bright Voronoi-style caustic rays", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {
    6: "partial: bright teal ceiling webbed with Voronoi caustics, slanting translucent cel shafts and bubbles around a warrior rising dark against it, deep teal-slate depth below; the surface plane ends in a hard straight edge mid-frame and the warrior's face and gaze stay in shadow",
}
# a4 redo (14 Dec): Voronoi caustic emission ceiling (_agent4.caustic_mat), cone rays replaced by flat translucent
# ribbons, displaced boulders and kelp. A volume + gobo attempt rendered murky and was dropped.
# a2 fix pass (13 Dec): crashed before (mat_noise spec=). Rays moved back and thinned (they were solid slabs at the
# lens), surface plane shrunk into the top of frame, taller seabed rocks, warrior closer, camera pitch 24.
# Preview: auto 6/6, gate pass.


def build(k):
    import _agent1 as a1
    import _agent4 as a4
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.20, 0.24), horizon=(0.01, 0.08, 0.11), ground=(0.004, 0.02, 0.03), strength=0.8)
    k.sun(azimuth=30, elevation=72, color=(0.6, 1.0, 0.92), strength=2.2, angle=3.0)  # overhead sun through the surface

    # dark slate riverbed: displaced boulders framing the lower corners, silt floor
    rock_m = k.mat_noise("seabed_rock", (0.01, 0.035, 0.05), (0.035, 0.09, 0.11), scale=3.0, rough=0.85, bump=0.8)
    silt_m = k.mat_noise("seabed_silt", (0.02, 0.07, 0.08), (0.05, 0.14, 0.15), scale=1.5, rough=0.9, bump=0.4)
    k.tag(k.plane("seabed_floor", 80, 80, (0, 20, 0), silt_m), "seabed")
    for i, (rx, ry, sz) in enumerate(((-3.2, 3.5, (2.2, 1.6, 1.3)), (3.4, 4.0, (2.0, 1.7, 1.5)), (-1.4, 7.5, (1.4, 1.2, 0.9)),
                                      (2.0, 9.0, (1.6, 1.2, 1.1)), (-5.5, 9.0, (2.4, 2.0, 2.2)), (6.0, 10.0, (2.6, 2.0, 2.6)))):
        k.tag(a1.boulder(k, (rx, ry, 0.0), sz, rock_m, seed=660 + i, name=f"bed_rock{i}"), "seabed")
    weed_m = k.mat("kelp_m", (0.03, 0.20, 0.14), rough=0.7)
    rnd = random.Random(66)
    for j in range(8):
        x = rnd.choice((-1, 1)) * rnd.uniform(2.2, 6.0)
        k.ribbon(f"kelp{j}", [(x, 5 + j, 0), (x + 0.2, 5 + j, 1.4), (x - 0.15, 5 + j, 2.8), (x + 0.1, 5 + j, 3.8)],
                 [0.18, 0.15, 0.1, 0.03], weed_m, up=(0, 1, 0))

    # the water surface overhead: teal ceiling webbed with bright Voronoi caustics
    surf = k.plane("water_surface", 22, 18, (0, 6.5, 8.6), a4.caustic_mat("caustic_surface", deep=(0.10, 0.50, 0.52), line=(0.85, 1.0, 0.92), strength=1.8, scale=1.7, width=0.06))
    surf.visible_shadow = False
    k.tag(surf, "surface")

    # parallel caustic shafts: flat translucent ribbons facing the camera, narrow at the surface, widening down
    ray_m = k.emission("caustic_ray_m", (0.5, 1.0, 0.9), 1.4, alpha=0.22)
    for j, (x, y, w) in enumerate(((-3.2, 7.0, 0.5), (-1.6, 9.0, 0.35), (-0.6, 5.5, 0.6), (1.0, 8.0, 0.4), (2.4, 6.0, 0.55),
                                   (3.8, 9.5, 0.4), (-4.6, 10.0, 0.45), (0.3, 11.0, 0.3), (5.2, 7.0, 0.5))):
        r = k.ribbon(f"caustic_ray{j}", [(x, y, 8.55), (x - 0.5, y - 1.0, 4.5), (x - 1.0, y - 2.0, 0.3)],
                     [w * 0.3, w * 0.8, w * 1.3], ray_m, up=(0, 1, 0))
        r.visible_shadow = False
        k.tag(r, "rays")

    # the warrior rising from the depths toward the light, calm, arms lifting
    k.hero("arjuna", (0.0, 2.3, 1.3), face=0, pose_name="arms_raised", tag_name="warrior")

    # small rising bubbles
    k.tag(k.motes((0.0, 2.6, 3.0), (1.6, 1.2, 2.6), n=120, r=(0.012, 0.035), color=(0.75, 1.0, 0.96), strength=2.5,
                  seed=66, name="water_bubbles"), "bubbles")

    sp = k.light("SPOT", (0.0, 2.0, 8.0), color=(0.55, 0.96, 0.88), energy=3000, size=1.0, target=(0.0, 2.3, 2.2), spot=30)
    fill = k.light("AREA", (0.0, -1.0, 1.0), color=(0.05, 0.30, 0.38), energy=180, size=4.0, target=(0.0, 2.6, 2.5))
    for L in (sp, fill):
        L.visible_camera = False
    k.camera((0.0, -2.5, 0.65), (0.0, 4.5, 3.9), lens=26)
    k.post(mist=(8, 40, (0.03, 0.20, 0.25), 0.5), bloom=0.35, bloom_threshold=0.9, posterize=12, ink=0.8, vignette=0.35)
