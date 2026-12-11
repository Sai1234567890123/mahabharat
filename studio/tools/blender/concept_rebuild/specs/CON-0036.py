"""CON-0036 Monochrome Rim Look-Dev Pass: high-contrast black-and-white bust turntable with hard 2-point rim lights on
pitch black to verify armor edge and shoulder silhouette reads. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Monochrome Rim Look-Dev Pass"
CHECKLIST = [
    dict(item="Armored hero bust centered for silhouette look-dev", src="description / assets", tags=["bust"], min=0.14, where="center"),
    dict(item="Turntable plinth grounding the bust in dark studio", src="set", tags=["plinth"], min=0.01),
    dict(item="Locked 50 mm bust turntable camera", src="camera", cam=dict(lens_min=40, lens_max=65)),
    dict(item="Hard 2-point rim lights carving armor edges on pitch black", src="lighting", visual=True),
    dict(item="High-contrast monochrome look-dev silhouette readability", src="style / palette", visual=True),
]
TARGET_CELL = (2, 4)
VISUAL = {
    3: "pending: ready for L4 render",
    4: "pending: ready for L4 render",
}


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.002, 0.002, 0.002), horizon=(0.006, 0.006, 0.006), ground=(0.002, 0.002, 0.002), strength=0.35)

    dark_floor = k.mat("studio_floor", (0.01, 0.01, 0.012), rough=0.35, spec=0.4)
    k.tag(k.cyl("turntable_plinth", 0.9, 0.9, (0.0, 0.0, 0.0), dark_floor, seg=32), "plinth")
    k.tag(k.plane("studio_ground", 30, 30, (0, 0, 0), dark_floor), "plinth")

    # Hero armor bust in dark metallic clay/gunmetal look-dev shader
    lookdev_m = k.mat("armor_lookdev_clay", (0.06, 0.06, 0.065), rough=0.28, metal=0.55, spec=0.85)
    k.hero("karna", (0.0, 0.0, 0.0), face=18, pose_name="stand", tag_name="bust", silhouette=lookdev_m)

    # Sharp shoulder pauldron & collar edge accents to verify armor silhouette read
    for sx in (-1, 1):
        p = k.sphere(f"pauldron{sx}", 0.14, (sx * 0.25, 0.0, 1.44), lookdev_m, seg=18, scale=(1.1, 0.95, 0.72))
        r = k.torus(f"pauldron_rim{sx}", 0.125, 0.015, (sx * 0.25, 0.0, 1.42), lookdev_m, rot=(15, 22 * sx, 0), seg=28, minor=6)
        k.tag(p, "bust"); k.tag(r, "bust")
    k.tag(k.torus("collar_rim", 0.15, 0.018, (0.0, -0.02, 1.48), lookdev_m, rot=(16, 0, 0), seg=32, minor=6), "bust")

    # Hard 2-point rim lights from behind-left and behind-right on pitch black
    k.light("AREA", (-1.55, 1.35, 2.05), color=(1.0, 1.0, 1.0), energy=1200, size=0.35, target=(0.0, 0.0, 1.46))
    k.light("AREA", (1.55, 1.35, 2.00), color=(1.0, 1.0, 1.0), energy=1100, size=0.35, target=(0.0, 0.0, 1.46))
    # Subtle soft front kick so facial planes stay softly legible without washing out black silhouette contrast
    k.light("AREA", (0.2, -2.5, 1.6), color=(0.85, 0.88, 0.95), energy=22, size=1.8, target=(0.0, 0.0, 1.52))

    k.camera((0.0, -2.05, 1.44), (0.0, 0.0, 1.44), lens=50)
    k.post(bloom=0.35, bloom_threshold=0.95, vignette=0.45, contrast=20, saturation=0.0)
