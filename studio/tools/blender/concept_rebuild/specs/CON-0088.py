"""CON-0088 Two-Frame Solid-Gold Impact Silhouette (Kurukshetra, Karna vs Arjuna). Gold impact frame, REF-0030."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Two-Frame Solid-Gold Impact Silhouette"
TARGET_CELL = (4, 7)
CHECKLIST = [
    dict(item="Hero flashed into pure flat gold emission (silhouette)", src="description / assets", tags=["karna"], min=0.03,
         where="center"),
    dict(item="Sharp spark shards around the hero", src="description / vfx", tags=["shards"], min=0.005),
    dict(item="Pitch-black foreground debris", src="description", tags=["debris"], min=0.04),
    dict(item="Starburst impact rays / golden aura flash", src="vfx / palette", tags=["burst"], min=0.12),
    dict(item="Locked medium-low impact camera", src="camera / style", cam=dict(z_max=1.6, pitch_min=-8, lens_min=28, lens_max=50)),
    dict(item="Pure 2-colour graphic gold/black compositor look", src="lighting", visual=True),
    dict(item="Deep crimson-black arena behind the gold flash", src="palette / style", visual=True),
]
VISUAL = {
    5: "partial: gold/black graphic read with posterize, but the gold figure keeps ink detail lines and the rays carry pale cream, not a strict 2-colour override",
    6: "pass: crimson-black arena shows in the gaps between the gold rays and in the dark foreground debris",
}


def build(k):
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.005, 0.005), horizon=(0.12, 0.02, 0.015), ground=(0.02, 0.005, 0.005), strength=1.0)
    arena = k.mat_noise("arena", (0.12, 0.025, 0.02), (0.05, 0.01, 0.01), scale=0.5, rough=0.7, bump=0.3)
    k.ground(c1=(0.08, 0.015, 0.012), c2=(0.03, 0.006, 0.005), scale=0.3)
    wall = k.cyl("arena_wall", 18, 9, (0, 4, 4.5), arena, seg=64)
    wall.scale = (1, 0.6, 1)
    k.tag(wall, "arena")
    gold = k.emission("gold", (1.0, 0.68, 0.12), 2.2)
    k.hero("karna", (0, 0, 0), face=0, pose_name="arms_raised", scale=1.0, silhouette=gold)
    c = (0, 0.6, 1.45)
    k.tag(A.starburst(c, n=9, r0=0.4, length=(5, 9), width=(1.4, 2.6), color=(1, 0.78, 0.2), strength=2.6, seed=2), "burst")
    k.tag(A.starburst((0, 0.5, 1.45), n=6, r0=0.2, length=(2, 5), width=(0.1, 0.3), color=(1, 0.92, 0.55), strength=4, seed=5,
                      name="burst_core"), "burst")
    k.tag(k.halo((0, 0.4, 1.45), 0.8, color=(1, 0.75, 0.25), strength=4, face_to=(0, -6, 1.0), rings=1), "burst")
    k.tag(k.plane("flare_h", 14, 0.04, (0, 0.3, 1.45), k.emission("flare_m", (1, 0.95, 0.8), 5), rot=(90, 0, 0)), "burst")
    k.tag(A.shards((0, -0.2, 1.3), n=70, r=(0.6, 3.0), size=(0.04, 0.16), seed=3, depth=0.4), "shards")
    k.motes((0, 0, 1.5), (3, 1, 2), n=120, color=(1, 0.7, 0.2), strength=4, seed=4)
    black = k.silhouette_mat("debris_black", (0.005, 0.003, 0.003))
    k.tag(A.rubble((-1.05, -3.5, 0.35), (0.3, 0.2, 0.2), n=6, size=(0.15, 0.35), m=black, seed=1), "debris")
    k.tag(A.rubble((1.05, -3.5, 0.3), (0.3, 0.2, 0.2), n=6, size=(0.15, 0.32), m=black, seed=2), "debris")
    k.tag(A.rubble((0.0, -3.4, 1.6), (1.2, 0.2, 0.15), n=6, size=(0.03, 0.08), m=black, seed=6, name="debris_air"), "debris")
    k.camera((0, -6, 1.0), (0, 0, 1.35), lens=35)
    k.post(bloom=0.4, posterize=8, ink=0.6, saturation=1.2, contrast=10)
