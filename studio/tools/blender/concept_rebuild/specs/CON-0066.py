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
    dict(item="Dark riverbed rocks grounding the lower frame", src="set", tags=["seabed"], min=0.04, where="bottom"),
    dict(item="Steep underwater low-angle camera", src="camera", cam=dict(lens_max=34, z_max=1.2, pitch_min=20)),
    dict(item="Teal-emerald submerged depth pierced by bright Voronoi-style caustic rays", src="lighting / style", visual=True),
]
TARGET_CELL = (9, 6)
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.28, 0.34), horizon=(0.02, 0.14, 0.18), ground=(0.008, 0.04, 0.06), strength=0.85)

    # Dark seabed rocks below
    rock_m = k.mat_noise("seabed_rock", (0.015, 0.05, 0.07), (0.04, 0.11, 0.14), scale=3.0, rough=0.85, bump=0.6)
    k.tag(k.plane("seabed_floor", 60, 60, (0, 10, 0), rock_m), "seabed")
    for i, (rx, ry, rr) in enumerate(((-3.2, 2.5, 1.4), (3.4, 3.0, 1.5), (-1.5, 6.5, 1.6), (2.2, 7.2, 1.4))):
        k.tag(k.sphere(f"bed_rock{i}", rr, (rx, ry, 0.3), rock_m, seg=12, scale=(1.4, 1.2, 0.6)), "seabed")

    # Rippling sunlit river/ocean surface plane overhead
    surf_m = k.mat_noise("caustic_surface", (0.18, 0.62, 0.64), (0.75, 0.96, 0.88), scale=5.0, rough=0.2, spec=0.9)
    surf = k.plane("water_surface", 50, 50, (0, 12, 8.6), surf_m)
    k.displace(surf, 0.25, 1.4, seed=66)
    k.tag(surf, "surface")

    # Overhead caustic god-ray sunbeams piercing down
    for o in a1.open_rays(k, (0.0, 5.5, 9.0), (0.0, 3.5, 0.0), n=16, length=10.5, spread=24.0, width=(0.45, 2.2),
                          color=(0.45, 0.94, 0.88), strength=1.1, seed=66, name="caustic_rays"):
        k.tag(o, "rays")

    # Warrior rising from the submerged depths
    k.hero("arjuna", (0.0, 4.5, 2.1), face=0, pose_name="arms_raised", tag_name="warrior")

    # Bubble particles rising around warrior
    bub_m = k.motes((0.0, 4.2, 3.2), (2.6, 1.8, 2.4), n=95, r=(0.018, 0.055), color=(0.72, 0.98, 0.98), strength=8.0, seed=66, name="water_bubbles")
    k.tag(bub_m, "bubbles")

    k.light("SPOT", (0.0, 5.5, 9.2), color=(0.55, 0.96, 0.88), energy=9500, size=1.0, target=(0.0, 4.5, 2.5), spot=62)
    k.light("AREA", (0.0, 0.0, 1.5), color=(0.06, 0.30, 0.38), energy=220, size=5.0, target=(0.0, 4.5, 3.0))

    k.camera((0.0, -2.5, 0.65), (0.0, 4.5, 4.8), lens=26)
    k.post(mist=(6, 32, (0.04, 0.22, 0.28), 0.55), bloom=0.85, bloom_threshold=0.84, posterize=10, ink=0.85, vignette=0.35)
