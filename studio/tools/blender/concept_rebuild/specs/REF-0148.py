"""REF-0148 Maya Sabha temple over the green pond: a vermilion tiered temple stands dead centre on the far bank of a
mossy green pond, red steps leading up to its dark doorway, coconut palms and jungle behind, flat overcast tropical
sky (start/middle beats, the symmetric temple-axis frames). TARGET_CELL (4, 3)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Maya Sabha: the Vermilion Temple across the Green Pond"
TARGET_CELL = (4, 3)
CHECKLIST = [
    dict(item="Vermilion tiered temple on the central axis", src="start_beats / palette", tags=["temple"], min=0.2),
    dict(item="Mossy green pond in the foreground", src="start_beats / middle_beats", tags=["pond"], min=0.08),
    dict(item="Crimson steps up to the sanctum door", src="middle_beats", tags=["steps"], min=0.01),
    dict(item="Banyan / palm jungle framing the temple", src="start_beats", tags=["palms"], min=0.08),
    dict(item="Weathered sandstone walls and moss", src="palette", tags=["walls"], min=0.03),
    dict(item="Eye-level symmetrical central axis", src="camera_angle", cam=dict(z_max=4.0, pitch_min=-6, pitch_max=10)),
    dict(item="Overcast tropical daylight; vermilion, mossy green, sandstone; photoreal AI-epic look", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: overcast white sky, vermilion tiered temple on the axis, palms and green pond match the cell; temple is plain blocky massing without the carved detail and moss, steps read only as a thin red strip"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    cam = Vector((0, -21, 2.4))
    k.world_sky(zenith=(0.75, 0.78, 0.8), horizon=(0.92, 0.92, 0.9), ground=(0.3, 0.32, 0.25), strength=1.6)
    k.ground(c1=(0.18, 0.2, 0.08), c2=(0.3, 0.28, 0.14), scale=0.5)
    red = k.mat_noise("vermilion", (0.45, 0.05, 0.03), (0.65, 0.12, 0.06), scale=3, rough=0.6)
    roof = k.mat_noise("roof_red", (0.35, 0.04, 0.03), (0.55, 0.1, 0.05), scale=6, rough=0.5)
    T = [_s5.kerala_temple(k, (0, 6, 0.4), w=11, m=red, roof_m=roof, tiers=5, h=18, name="temple"),
         _s5.kerala_temple(k, (-11, 10, 0.4), w=6, m=red, roof_m=roof, tiers=3, h=10, name="templeL"),
         _s5.kerala_temple(k, (11, 10, 0.4), w=6, m=red, roof_m=roof, tiers=3, h=10, name="templeR")]
    _s5.tag_all(k, T, "temple")
    stone = k.mat_noise("sandstone", (0.35, 0.28, 0.18), (0.25, 0.3, 0.15), scale=4, rough=0.9)
    Wl = [k.box("bankwall", (40, 1.6, 1.4), (0, -0.6, 0.2), stone), k.box("bankwall2", (40, 4, 0.9), (0, 2.0, 0.45), stone), k.box("wallL", (10, 1.2, 2.5), (-16, 4, 1.25), stone),
          k.box("wallR", (10, 1.2, 2.5), (16, 4, 1.25), stone)]
    _s5.tag_all(k, Wl, "walls")
    st = []
    for i in range(9):
        st.append(k.box(f"step{i}", (4.5 - i * 0.12, 0.6, 0.3), (0, -2.0 + i * 0.55, -0.05 + i * 0.25), roof))
    _s5.tag_all(k, st, "steps")
    water = k.mat("pond", (0.1, 0.22, 0.05), 0.25, spec=0.4)
    k.tag(k.plane("pond", 40, 24, (0, -12, 0.05), water), "pond")
    trunk = k.mat("palm_trunk", (0.2, 0.15, 0.1), 0.9)
    leaf = k.mat_noise("palm_leaf", (0.06, 0.16, 0.03), (0.15, 0.3, 0.06), scale=8, rough=0.7)
    rnd = random.Random(4)
    P = []
    for i in range(24):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(3, 20)
        P.append(_s5.palm(k, (x, rnd.uniform(12, 26), 0), h=rnd.uniform(16, 26), trunk_m=trunk, leaf_m=leaf,
                          lean=(side * rnd.uniform(0.0, 0.15), 0), seed=i, name=f"palm{i}"))
    for i in range(6):
        P.append(k.tree((rnd.uniform(-20, 20), rnd.uniform(30, 40), 0), h=18, trunk_r=0.8, canopy_r=9, bark=trunk, leaf=leaf,
                        seed=20 + i, name=f"jungle{i}", canopy_blobs=8))
    _s5.tag_all(k, P, "palms")
    k.sun(160, 50, color=(1.0, 0.97, 0.92), strength=1.5)
    k.camera(tuple(cam), (0, 6, 7.0), lens=26)
    k.post(bloom=0.3, vignette=0.2, saturation=1.25, contrast=12)
