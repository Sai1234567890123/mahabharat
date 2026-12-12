"""CON-0025 Sunset Yamuna Stone Causeway: low gentle 35 mm dolly behind young Krishna and his spotted calf walking a
narrow weathered stone walkway across mirror-still sunset water reflecting violet-gold clouds. Golden-hour backlight +
water reflection. Stylised 3D feature-animation look."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sunset Yamuna Stone Causeway"
CHECKLIST = [
    dict(item="Walker (young Krishna) seen from behind", src="description / camera", tags=["krishna"], min=0.01),
    dict(item="Calf walking alongside", src="style palette / beats", tags=["calf"], min=0.003),
    dict(item="Narrow weathered stone walkway cutting across the water", src="description / assets", tags=["causeway"], min=0.05),
    dict(item="Mirror-still river plane", src="description / assets", tags=["water"], min=0.15),
    dict(item="Violet-gold sunset clouds", src="description / lighting", tags=["clouds"], min=0.05),
    dict(item="Low gentle 35 mm dolly behind the walkers", src="camera", cam=dict(lens_min=32, lens_max=38, z_max=1.4)),
    dict(item="Golden-hour light with violet-gold water reflection", src="lighting / palette", visual=True),
    dict(item="Warm nostalgic serenity (before the curse)", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: low amber sun ahead, violet-gold cloud banks reflected in the still river, long shadows down the causeway", 7: "partial: warm serene mood reads, but the sun glow is a big pale disc that flattens the sky, the far banks read as blobby dark islands, and the primitive calf is crude (no calf rig)"}


def build(k):
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.4)
    S = A.sunset_causeway(k, seed=1)
    for key, objs in S.items():
        for o in objs:
            k.tag(o, key)
    k.hero("krishna", (0.15, 3.0, 0.42), face=182, pose_name="stand", scale=0.8, tag_name="krishna")
    k.tag(A.calf(k, (-0.4, 3.6, 0.42), face=178, scale=0.9), "calf")
    k.camera((0.25, -2.5, 1.05), (0.0, 20.0, 1.6), lens=35)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.25, saturation=1.1, contrast=6)
