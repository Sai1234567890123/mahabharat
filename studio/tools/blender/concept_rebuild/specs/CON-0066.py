"""CON-0066 Submerged Caustic God-Ray Reveal: steep upward low underwater angle beneath rippling river surface pierced
by overhead caustic sunbeams and bubble particles as a warrior rises from the depths. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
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
    6: "partial: teal-emerald depth with dark rocks and bubbles, posterized cel look; the caustic rays merge into one pale cone rather than Voronoi-style shafts, and the surface overhead reads as a dark band, not a bright rippling ceiling",
}
# a2 fix pass (13 Dec): crashed before (mat_noise spec=). Rays moved back and thinned (they were solid slabs at the
# lens), surface plane shrunk into the top of frame, taller seabed rocks, warrior closer, camera pitch 24.
# Preview: auto 6/6, gate pass.


def build(k):
    import _agent1 as a1
    import _w19_A as w
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.28, 0.34), horizon=(0.02, 0.14, 0.18), ground=(0.008, 0.04, 0.06), strength=0.85)

    # Dark seabed rocks below
    rock_m = k.mat_noise("seabed_rock", (0.015, 0.05, 0.07), (0.04, 0.11, 0.14), scale=3.0, rough=0.85, bump=0.6)
    bed_m = w.caustic_mat("seabed_caustics", base=(0.02, 0.07, 0.09), line=(0.3, 0.75, 0.7), scale=1.2, width=0.05, strength=0.8,
                          base_emit=0.0, rough=0.9)    # caustic light pattern dancing on the riverbed
    k.tag(k.plane("seabed_floor", 60, 60, (0, 10, 0), bed_m), "seabed")
    for i, (rx, ry, rr) in enumerate(((-3.0, 4.0, 2.0), (3.2, 4.5, 2.1), (-0.8, 7.5, 1.8), (1.6, 6.5, 1.6))):
        k.tag(k.sphere(f"bed_rock{i}", rr, (rx, ry, 0.3), rock_m, seg=12, scale=(1.4, 1.2, 1.0)), "seabed")   # a2: taller so they reach the frame bottom

    # Rippling sunlit river/ocean surface plane overhead
    surf_m = w.caustic_mat("caustic_surface", base=(0.12, 0.5, 0.52), line=(0.8, 1.0, 0.92), scale=1.6, width=0.08, strength=2.2,
                           base_emit=0.5)      # bright rippling ceiling with a Voronoi caustic net
    surf = k.plane("water_surface", 24, 22, (0, 5.0, 8.6), surf_m)   # a2: smaller so the surface sits in the top of frame
    k.displace(surf, 0.25, 1.4, seed=66)
    k.tag(surf, "surface")

    # Overhead caustic god-ray sunbeams piercing down
    # separate shafts falling from several bright caustic knots (one cone read as a pale pyramid)
    for j, (ax, ay) in enumerate(((-2.2, 7.0), (0.4, 8.5), (2.6, 6.5), (-0.6, 5.2))):
        for o in a1.open_rays(k, (ax, ay, 8.4), (ax * 0.7, ay - 1.5, 0.0), n=3, length=9.0, spread=5.0, width=(0.12, 0.45),
                              color=(0.5, 0.95, 0.88), strength=0.55, seed=66 + j, name=f"caustic_rays{j}"):
            k.tag(o, "rays")

    # Warrior rising from the submerged depths
    k.hero("arjuna", (0.0, 2.3, 1.5), face=0, pose_name="arms_raised", tag_name="warrior")

    # Bubble particles rising around warrior
    bub_m = k.motes((0.0, 2.2, 2.6), (2.0, 1.5, 2.0), n=95, r=(0.018, 0.055), color=(0.72, 0.98, 0.98), strength=8.0, seed=66, name="water_bubbles")
    k.tag(bub_m, "bubbles")

    k.light("SPOT", (0.0, 4.0, 8.4), color=(0.55, 0.96, 0.88), energy=6000, size=1.0, target=(0.0, 2.3, 2.2), spot=50)
    k.light("AREA", (0.0, 0.0, 1.5), color=(0.06, 0.30, 0.38), energy=220, size=5.0, target=(0.0, 4.5, 3.0))

    k.camera((0.0, -2.5, 0.65), (0.0, 4.5, 3.8), lens=26)
    k.post(mist=(6, 32, (0.04, 0.22, 0.28), 0.55), bloom=0.85, bloom_threshold=0.84, posterize=10, ink=0.85, vignette=0.35)
