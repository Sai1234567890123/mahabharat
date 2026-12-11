"""CON-0165 Agneyastra launch over the misty river valley: Arjuna on a shore rock looses a blazing golden astra that
streaks diagonally up the canted frame into a colossal aerial starburst over the river (stylized 3D, cool teal-slate
mist vs white-hot gold)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna's Agneyastra Streaks Across the Misty River Valley"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna at full bow draw on the shore rocks", src="story_purpose / camera_angle", tags=["arjuna"], min=0.01),
    dict(item="Blazing golden projectile streak hurtling diagonally across frame", src="description / vfx", tags=["astra"], min=0.01),
    dict(item="Radial starburst energy burst in the sky", src="vfx_elements", tags=["burst"], min=0.02),
    dict(item="Ember sparks trailing the astra", src="lighting / vfx", tags=["embers"], min=0.0008),
    dict(item="River valley: teal water and slate rock cliffs/mountains", src="art_style / atmosphere", tags=["river", "mountains"], min=0.05),
    dict(item="Canted dynamic action framing", src="camera_plan", visual=True),
    dict(item="Cool teal-slate mist pierced by white-hot gold-amber light", src="lighting / palette", visual=True),
]
VISUAL = {5: "pass: -11 deg roll, astra streak climbs diagonally lower-left to upper-right into the burst",
          6: "partial: teal-slate mist valley vs white-hot gold streak/starburst and ember rain read; hills are smooth domes rather than jagged slate cliffs, river spray reads as a glowing curtain"}
CAM = (-0.5, -12.0, 1.3)


def build(k):
    import bpy
    import moves
    import _agent3
    from bows import Bow
    k.render_setup(samples=20, style="3d", exposure=-0.6)
    k.world_sky(zenith=(0.12, 0.2, 0.24), horizon=(0.42, 0.55, 0.56), ground=(0.2, 0.28, 0.3), strength=1.0)
    k.sun(azimuth=-30, elevation=35, color=(0.75, 0.88, 0.95), strength=1.6, angle=8)    # overcast
    river = k.plane("river", 400, 400, (0, 0, 0), k.mat_noise("river_m", (0.02, 0.12, 0.13), (0.07, 0.25, 0.25), scale=1.2,
                                                             rough=0.12, bump=0.35, detail=4))
    k.tag(river, "river")
    slate = k.mat_noise("slate", (0.1, 0.12, 0.13), (0.26, 0.3, 0.31), scale=2.5, rough=0.8, bump=0.5)
    far = k.mat_noise("far_slate", (0.2, 0.28, 0.3), (0.32, 0.4, 0.42), scale=1.5, rough=0.9, bump=0.3)
    M = (_agent3.rocks(k, (0, 150, -12), (160, 15), 9, r=(30, 50), m=far, seed=2, name="mountains_far", flat=1.3)
         + _agent3.rocks(k, (-55, 75, -8), (25, 20), 4, r=(18, 30), m=slate, seed=5, name="mountains_l", flat=1.0)
         + _agent3.rocks(k, (70, 80, -8), (25, 20), 4, r=(18, 30), m=slate, seed=7, name="mountains_r", flat=1.0))
    for o in M:
        k.tag(o, "mountains")
    for o in _agent3.rocks(k, (-2.6, -4.8, 0), (2.2, 1.3), 8, r=(0.6, 1.4), m=slate, seed=3, name="shore"):
        k.tag(o, "mountains")
    # Arjuna on the shore rock, drawing toward +X/+Y (his left) where the astra climbs
    f = bpy.context.scene.frame_current
    ar = k.hero("arjuna", (-2.2, -5.5, 0.8), face=20, pose_name="stand")
    ar.reset(); moves.bow_draw(ar, 1.6); ar.key_all(f)
    bow = Bow.gandiva(); bow.attach(ar); bow.draw_to(moves.bow_string_point(ar), f)
    k.tag(bow.obj, "arjuna")
    _agent3.no_hero_subsurf()
    # the astra: white-hot head with a gold streak from the bow up into the burst
    B = (17.0, 55.0, 21.0)
    pts = [(-1.5, -5.2, 2.3), (1.0, 1.0, 4.4), (4.5, 10.0, 7.4), (9.0, 22.0, 11.6), (14.0, 40.0, 16.8)]
    A = [_agent3.streak(k, "astra_core", pts, [0.03, 0.15, 0.3, 0.45, 0.5], k.emission("astra_core_m", (1.0, 0.85, 0.55), 30), CAM),
         _agent3.streak(k, "astra_glow", pts, [0.1, 0.6, 1.3, 2.0, 2.4], k.glow_falloff("astra_glow_m", (1.0, 0.55, 0.12), 10, 1.4), CAM),
         k.sphere("astra_head", 0.5, pts[-1], k.emission("astra_head_m", (1.0, 0.95, 0.8), 60), seg=16)]
    for o in A:
        k.tag(o, "astra")
    # colossal aerial starburst dome over the river + shock rings + golden sparks raining
    bu = [k.halo(B, 8.0, color=(1.0, 0.7, 0.25), strength=14, face_to=CAM, rings=2, rays=16, name="burst_halo"),
          k.sphere("burst_dome", 4.0, B, k.glow_falloff("burst_dome_m", (1.0, 0.8, 0.4), 12, 1.6), seg=24)]
    bu += k.shock_rings((B[0], B[1], 0.1), (12, 19), color=(1.0, 0.7, 0.3), strength=8, thick=0.3, name="burst_shock")
    for o in bu:
        k.tag(o, "burst")
    k.light("POINT", B, color=(1.0, 0.65, 0.25), energy=4.0e5, size=4)
    k.light("POINT", pts[2], color=(1.0, 0.7, 0.3), energy=3000, size=1)
    em = [k.motes((6, 18, 10), (8, 18, 5), n=260, r=(0.03, 0.09), color=(1.0, 0.55, 0.12), strength=25, seed=2, name="embers_trail"),
          k.motes((B[0], B[1], 8), (14, 8, 8), n=300, r=(0.06, 0.15), color=(1.0, 0.75, 0.3), strength=30, seed=6, name="embers_rain")]
    for o in em:
        k.tag(o, "embers")
    spray = k.motes((B[0], B[1] - 4, 1.0), (12, 4, 1.2), n=500, r=(0.05, 0.14), color=(0.85, 0.95, 0.95), strength=3, seed=9,
                    name="spray")
    k.tag(spray, "river")
    k.camera(CAM, (1.5, 8.0, 4.8), lens=28, roll=-11)
    k.post(mist=(15, 160, (0.3, 0.42, 0.45), 0.55), bloom=0.9, bloom_threshold=0.9, vignette=0.3, saturation=1.1, contrast=10)
