"""CON-0235 Extreme wide architectural establishing shot: royal sandstone temple complex framed through foreground scalloped arch."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Royal Temple Complex Framed Through Scalloped Arch"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Immediate foreground scalloped stone archway framing left, right, and top", src="description / camera_plan", tags=["arch"], min=0.18, where="edges"),
    dict(item="Grand royal temple shikhara spires and colonnade pavilions beyond", src="story_purpose / lighting_plan", tags=["temple"], min=0.16, where="center"),
    dict(item="Cream-pink sandstone courtyard plaza and turquoise reflecting pool", src="story_purpose / lighting_plan", tags=["pool"], min=0.18, where="bottom"),
    dict(item="Eye-level symmetric axial framing looking through the archway", src="camera_plan", cam=dict(lens_max=34)),
    dict(item="Crisp high-key midday sunlight casting clean courtyard shadows vs dark arch frame", src="lighting_plan", visual=True),
    dict(item="Monumental sunlit sandstone ivory-pink against clear cobalt sky", src="lighting_plan / style", visual=True),
]
VISUAL = {
    4: "partial: even bright daylight and a clear courtyard, but shadows are weak and soft, and the arch frame (two columns, no visible scallop) is lit grey-pink rather than dark",
    5: "partial: monumental tiered towers and a pale cobalt-grey sky, but the stone is washed pale grey-pink rather than warm sandstone and the sky is not a clear cobalt",
}


def build(k):
    import bpy
    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.10, 0.30, 0.72), horizon=(0.45, 0.68, 0.92), ground=(0.48, 0.36, 0.30), strength=1.0)

    # Cream-pink sandstone, dark foreground arch stone, turquoise reflecting pool
    sand_pk = k.mat_noise("sandstone_pink", (0.64, 0.44, 0.38), (0.80, 0.60, 0.50), scale=2.2, rough=0.72, bump=0.25)
    dark_arch = k.mat_noise("arch_teak", (0.14, 0.09, 0.08), (0.24, 0.16, 0.14), scale=2.0, rough=0.8, bump=0.3)
    pool_m = k.mat("turquoise_pool", (0.06, 0.42, 0.46), rough=0.05, spec=0.95)
    gold_m = k.mat("temple_gold", (0.82, 0.58, 0.14), rough=0.22, metal=0.92)

    # Immediate foreground scalloped arch framing the view
    fg_arch = [
        k.box("fg_wall_L", (3.5, 1.2, 8.0), (-3.8, -0.5, 4.0), dark_arch),
        k.box("fg_wall_R", (3.5, 1.2, 8.0), (3.8, -0.5, 4.0), dark_arch),
        k.box("fg_lintel", (11.0, 1.2, 3.0), (0.0, -0.5, 6.2), dark_arch),
        k.arch((-2.15, -0.5, 3.1), (2.15, -0.5, 3.1), 1.65, 0.95, dark_arch, name="scallop_arch", pointed=1.2),
        k.pillar((-2.15, -0.5, 0.0), h=2.8, r=0.28, m=dark_arch, bands=4, name="fg_pil_L"),
        k.pillar((2.15, -0.5, 0.0), h=2.8, r=0.28, m=dark_arch, bands=4, name="fg_pil_R"),
    ]
    for o in fg_arch:
        k.tag(o, "arch")

    # Cream-pink sandstone plaza & axial turquoise reflecting pool
    plaza_objs = [
        k.plane("plaza_floor", 120, 120, (0, 28, 0), sand_pk),
        k.box("pool_rim_L", (0.4, 18.0, 0.25), (-2.2, 11.5, 0.125), sand_pk),
        k.box("pool_rim_R", (0.4, 18.0, 0.25), (2.2, 11.5, 0.125), sand_pk),
        k.plane("reflect_pool", 4.0, 17.6, (0.0, 11.5, 0.04), pool_m),
    ]
    for o in plaza_objs:
        k.tag(o, "pool")

    # Grand royal temple complex with nagara shikhara spires & colonnade pavilions
    tp_objs = [
        k.box("temple_plinth", (22, 14, 1.8), (0, 26, 0.9), sand_pk),
        k.spire((0.0, 28.0, 1.8), h=16.5, r=3.6, m=sand_pk, tiers=8, name="main_shikhara"),
        k.spire((-5.8, 26.0, 1.8), h=10.5, r=2.2, m=sand_pk, tiers=6, name="sub_shikhara_L"),
        k.spire((5.8, 26.0, 1.8), h=10.5, r=2.2, m=sand_pk, tiers=6, name="sub_shikhara_R"),
        k.cyl("gold_finial", 0.25, 1.4, (0.0, 28.0, 18.0), gold_m, seg=12, r2=0.02),
    ]
    for px in (-8, -4, 4, 8):
        tp_objs.append(k.pillar((px, 20.5, 1.8), h=4.5, r=0.35, m=sand_pk, bands=4, name=f"mand_pil_{px}"))
    for o in tp_objs:
        k.tag(o, "temple")

    # Crisp midday sunlight casting geometric courtyard shadows
    k.sun(azimuth=-48, elevation=54, color=(1.0, 0.96, 0.88), strength=4.2, angle=1.5)
    k.light("AREA", (0, -2, 3.0), color=(0.75, 0.85, 1.0), energy=120, size=3.0, target=(0, 8, 2))

    k.camera((0.0, -4.5, 1.6), (0.0, 16.0, 2.2), lens=28)
    k.post(mist=(26, 130, (0.62, 0.74, 0.90), 0.28), bloom=0.3, bloom_threshold=0.92, contrast=6, vignette=0.22)
