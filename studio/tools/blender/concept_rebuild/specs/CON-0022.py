"""CON-0022 Divyastra Radial God-Ray Detonation (Kurukshetra): locked wide climax as a golden divyastra detonates inside
black illusion clouds, throwing crisp golden god-rays past silhouetted warriors in the foreground. Blinding centre
point light, misty air. 3D lookdev (no hero rig: warriors are kit soldier silhouettes)."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Divyastra Radial God-Ray Detonation"
CHECKLIST = [
    dict(item="Golden astra detonation core, centre", src="description / lighting", tags=["blast"], min=0.01, where="center"),
    dict(item="Crisp golden god-rays radiating out", src="description", tags=["rays"], min=0.05),
    dict(item="Black illusion storm clouds around the blast", src="description / assets", tags=["clouds"], min=0.15),
    dict(item="Silhouetted warriors in the foreground", src="description", tags=["warriors"], min=0.03, where="bottom"),
    dict(item="Locked wide static frame", src="camera", cam=dict(lens_max=30)),
    dict(item="Blinding centre light in misty dark air", src="lighting", visual=True),
    dict(item="Apocalyptic mythic climax, heroic defiance vs impossible scale", src="story / vfx", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "pass: blinding gold-white core at centre with crisp radial god-rays slicing through dark misty air", 6: "partial: a rank of black warrior silhouettes against the radial blast reads as defiance vs impossible scale; the illusion clouds still read sepia-brown puffballs rather than black storm, and the rays light the ground into a pale sheet"}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.005, 0.008), horizon=(0.06, 0.04, 0.02), ground=(0.01, 0.01, 0.01), strength=1.0)
    k.ground(c1=(0.06, 0.045, 0.03), c2=(0.12, 0.09, 0.06), scale=0.5)
    c = (0, 60, 22)
    core = k.sphere("astra_core", 5.0, c, k.emission("core_m", (1.0, 0.85, 0.5), 60), seg=24)
    core.visible_shadow = False
    k.tag(core, "blast")
    # halo removed: its see-through disc hid the core in the ID pass
    k.light("POINT", c, color=(1.0, 0.75, 0.35), energy=2e5, size=3)
    for o in a1.open_rays(k, (0, 64, 22), (0, -20, 0), n=22, length=75, spread=32, width=(0.8, 6.0), color=(1.0, 0.75, 0.3),
                          strength=0.45, seed=3, name="godrays"):
        k.tag(o, "rays")
    cm = k.mat_noise("illusion_cloud", (0.01, 0.009, 0.01), (0.035, 0.028, 0.025), scale=0.5, rough=1.0, bump=0.3)
    rnd = random.Random(5)
    for i in range(36):
        p = (rnd.uniform(-70, 70), rnd.uniform(70, 110), rnd.uniform(5, 60))
        if abs(p[0]) < 14 and abs(p[2] - 22) < 12:
            continue
        s = k.sphere(f"cloud{i}", 1.0, p, cm, seg=24, scale=(rnd.uniform(12, 22), 8, rnd.uniform(8, 14)))
        k.displace(s, 4.0, 6.0, seed=i)
        s.visible_shadow = False
        k.tag(s, "clouds")
    sil = k.silhouette_mat("warrior_sil", (0.01, 0.008, 0.006))
    k.soldier_line(-9, 9, 4, 9, kind="krk_pandava_archer", m=sil, seed=2, face=180, jitter=0.8, scale=1.0, tag_name="warriors")
    k.soldier_line(-16, 16, 9, 14, kind="krk_kaurava_soldier", m=sil, seed=3, face=180, jitter=1.2, scale=1.0, tag_name="warriors")
    k.camera((0, -8, 1.6), (0, 60, 16), lens=24)
    k.post(mist=(20, 90, (0.2, 0.15, 0.08), 0.3), bloom=1.0, bloom_threshold=0.8, vignette=0.4, contrast=12, saturation=1.1)
