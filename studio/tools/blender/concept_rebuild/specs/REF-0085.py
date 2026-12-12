"""REF-0085 Vanaparva night camp beneath a colossal full moon (reel 9:16): the exiled brothers sit round a crackling
campfire on a rocky ledge above a valley of glowing village lights; Krishna, warm-lit from below, points up at the dark
mark on the moon while the others listen in silhouette. Warm fire key from below vs cool slate-blue moon rim.
Companions are primitive figures (one rig per scene). Original staging, no copy of the reel's characters."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Exile campfire beneath the giant moon"
TARGET_CELL = (0, 0)
CHECKLIST = [
    dict(item="Giant silver-white full moon filling the upper frame", src="start_beats / palette", tags=["moon"], min=0.12, where="upper_half"),
    dict(item="Crackling campfire with ember glow", src="vfx_elements / lighting", tags=["campfire"], min=0.01),
    dict(item="Hero lit by the fire, pointing up at the moon", src="start_beats", tags=["krishna"], min=0.02),
    dict(item="Camp group gathered round the fire", src="start_beats / shot_scale", tags=["group"], min=0.03),
    dict(item="Distant valley settlements glowing below", src="atmosphere", tags=["valley"], min=0.01),
    dict(item="Eye-level wide campfire establishing", src="camera_angle / shot_scale", cam=dict(pitch_min=-5, pitch_max=15, lens_max=50)),
    dict(item="Warm orange fire key from below vs cool slate-blue moonlight rim", src="lighting", visual=True),
    dict(item="Palette: midnight blue, campfire amber, silver-white moon, bronze skin", src="palette", visual=True),
]
VISUAL = {6: "pass: hot orange fire key from below on the group and Krishna, cool slate-blue moonlit night and rim behind",
          7: "partial: midnight blue, amber fire, silver-white moon read; companions are crude primitive pegs (no ochre fur cloak or blue sash detail) and Krishna is small in the wide"}


def build(k):
    import _s1 as S
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.018, 0.04), horizon=(0.03, 0.05, 0.09), ground=(0.01, 0.012, 0.02), strength=1.0, stars=0.3)
    cam = (0.5, -5.2, 1.2)
    # moon far behind, high
    S.tag_all(S.moon((-8, 220, 58), 42, strength=2.4, c1=(0.3, 0.31, 0.35), scale=1.6), "moon")
    k.sun(170, 25, (0.5, 0.62, 0.9), 0.6)                       # cool moon rim from behind
    # rocky ledge and valley
    rock = k.mat_noise("ledge", (0.04, 0.035, 0.035), (0.1, 0.08, 0.07), scale=1.5, rough=0.95, bump=0.6)
    led = k.sphere("ledge", 1.0, (0, 0.5, -0.6), rock, seg=32, scale=(7, 3.5, 0.65))
    k.displace(led, 0.25, 1.5, seed=3)
    hm = k.mat("hills", (0.02, 0.03, 0.05), rough=1)
    for i, (x, y, r) in enumerate(((-140, 320, 60), (30, 360, 80), (170, 300, 55))):
        k.sphere(f"hill{i}", 1, (x, y, -12), hm, seg=24, scale=(r * 1.6, r * 0.6, r * 0.3))
    V = [S.lights_field((0, 150, -6), (160, 100, 0.3), n=500, color=(1.0, 0.55, 0.18), strength=25, r=(0.08, 0.2), seed=5,
                        name="village_lights"),
         k.plane("valley_floor", 400, 160, (0, 150, -6.5), k.mat("valley_m", (0.015, 0.02, 0.03), rough=1))]
    S.tag_all(V, "valley")
    fire = S.campfire((0, 0, 0), size=0.9, strength=18, light=600, seed=1)
    S.tag_all([o for o in fire if o.type == "MESH"], "campfire")
    # Krishna right of the fire, turned toward the group, pointing up
    kr = k.hero("krishna", (1.2, 0.2, 0), 50, "point_up")
    # companions: primitive seated figures, fire-lit fronts, dark backs
    skin = k.mat("bronze_skin", (0.4, 0.2, 0.1), rough=0.55)
    G = [S.figure((-1.6, 0.2, 0), -60, 1.9, seated=True, skin=skin, cloth=k.mat("ochre_fur", (0.55, 0.3, 0.08), rough=1), name="fig_fur"),
         S.figure((-1.1, 1.6, 0), -140, 1.8, seated=True, skin=skin, cloth=k.mat("blue_sash", (0.05, 0.1, 0.5), rough=0.7), name="fig_blue"),
         S.figure((0.6, 1.9, 0), 165, 1.75, seated=True, skin=skin, name="fig_archer"),
         S.figure((-2.6, -1.0, 0), -50, 1.8, seated=True, skin=k.silhouette_mat("sil_front"), cloth=k.silhouette_mat("sil_front2"),
                  name="fig_fg")]
    S.tag_all(G, "group")
    k.light("AREA", (4, 4, 4), (0.45, 0.6, 1.0), 300, 3, target=(0, 0, 1))      # moon rim
    k.camera(cam, (0.0, 3, 1.55), lens=30)
    k.post(bloom=0.5, bloom_threshold=0.9, mist=(20, 150, (0.05, 0.08, 0.14), 0.4), contrast=8, saturation=1.1, vignette=0.3)
