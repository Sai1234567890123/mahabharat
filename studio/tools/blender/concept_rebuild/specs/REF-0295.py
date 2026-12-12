"""REF-0295 Exile trek to Badarikashram: Arjuna crests a sunlit grassy cliff edge in the Himalayan foothills, looking
over a sea of clouds toward a distant hilltop ashram tower, golden-hour sun raking the slope, blue sky and white cloud
banks, a prayer-flag pole on the ridge (end beats 067-100: summit over the sea of clouds). The reel is landscape;
TARGET_CELL (2, 4) is a 9:16 strip of stacked summit/yak-slope frames, so its score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Crests the Ridge above the Sea of Clouds (Gandhamadana Trek)"
TARGET_CELL = (2, 4)
CHECKLIST = [
    dict(item="Hero cresting the sunlit cliff edge", src="end_beats", tags=["arjuna"], min=0.01),
    dict(item="Volumetric sea of clouds below", src="end_beats / vfx", tags=["cloud_sea"], min=0.15),
    dict(item="Distant hilltop monastery / ashram", src="end_beats", tags=["ashram"], min=0.005),
    dict(item="Sunlit sage-green grassy slope with rocks", src="palette", tags=["slope"], min=0.2),
    dict(item="Crisp blue sky with white cloud banks", src="palette", tags=["sky_clouds"], min=0.03),
    dict(item="Prayer-flag pole on the ridge", src="middle_beats", tags=["flags"], min=0.001),
    dict(item="Scenic side-tracking vista angle", src="camera_angle", cam=dict(pitch_min=-15, pitch_max=10)),
    dict(item="Golden-hour sunbeams + blue-sky rim; sage green, amber, violet, sky blue, white clouds", src="lighting / palette", visual=True),
]
VISUAL = {7: "pending"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    cam = Vector((-1.0, -2.5, 2.6))
    k.world_sky(zenith=(0.1, 0.25, 0.65), horizon=(0.75, 0.7, 0.65), ground=(0.6, 0.6, 0.65), strength=1.3)
    grass = k.mat_noise("alpine_grass", (0.18, 0.22, 0.07), (0.45, 0.4, 0.12), scale=3, rough=0.9)
    sl = k.sphere("slope", 1.0, (-4, 4, -10), grass, seg=48, scale=(16, 14, 11.5))
    k.displace(sl, strength=0.6, size=1.5, seed=2)
    rock = k.mat_noise("rock", (0.25, 0.24, 0.22), (0.45, 0.43, 0.4), scale=4)
    _s5.tag_all(k, [sl, _s5.rocks(k, (-4, 2, 1.0), (6, 5), 14, r=(0.3, 0.9), m=rock, seed=4)], "slope")
    flower = k.mat("violet", (0.4, 0.15, 0.5), 0.8)
    _s5.rocks(k, (-7, 0, 1.2), (4, 3), 20, r=(0.2, 0.5), m=flower, seed=9, name="flowers")
    h = k.hero("arjuna", (1.8, 3.2, 1.3), face=-140, pose_name="stand")
    k.tag(h.rig, "arjuna")
    pole = k.mat("pole", (0.3, 0.2, 0.1), 0.6)
    fl = k.mat("prayer_flag", (0.95, 0.92, 0.85), 0.8)
    k.tag(_s5.banner(k, (-1.0, 5.5, 1.3), h=5, w=0.5, flag_h=1.8, pole_m=pole, flag_m=fl, seed=1), "flags")
    cw = k.mat("cloud_white", (0.95, 0.95, 1.0), 1.0, emit=(1.0, 0.95, 0.9), emit_strength=0.25)
    rnd = random.Random(5)
    CS = [k.sphere(f"cs{i}", rnd.uniform(6, 14), (rnd.uniform(-20, 120), rnd.uniform(18, 160), rnd.uniform(-10, -3)), cw, seg=14,
                   scale=(1.6, 1.2, 0.5)) for i in range(90)]
    _s5.tag_all(k, CS, "cloud_sea")
    tw = k.mat("ashram_white", (0.85, 0.82, 0.75), 0.7)
    rf = k.mat("ashram_roof", (0.5, 0.12, 0.06), 0.6)
    hill = k.sphere("ashram_hill", 1.0, (38, 70, -8), rock, seg=24, scale=(14, 12, 16))
    A = [hill, k.box("ashram_tower", (4, 4, 8), (38, 70, 12), tw), k.cyl("ashram_roof", 3.4, 2.5, (38, 70, 16), rf, seg=4, r2=0.3,
         rot=(0, 0, 45), smooth=False), k.box("ashram_wing", (9, 4, 4), (34, 72, 9), tw)]
    _s5.tag_all(k, A, "ashram")
    C = [k.sphere(f"cb{i}", rnd.uniform(10, 20), (rnd.uniform(20, 160), rnd.uniform(180, 220), rnd.uniform(15, 50)), cw, seg=14,
                  scale=(1.8, 1.0, 0.8)) for i in range(10)]
    _s5.tag_all(k, C, "sky_clouds")
    k.sun(60, 12, color=(1.0, 0.8, 0.55), strength=5)
    k.camera(tuple(cam), (8, 30, -1.0), lens=26)
    k.post(mist=(30, 200, (0.75, 0.8, 0.9), 0.35), bloom=0.4, vignette=0.2, saturation=1.15, contrast=10)
