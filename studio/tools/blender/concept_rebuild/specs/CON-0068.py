"""CON-0068 Overhead Maw Vault Scale Shot: 90-degree top-down birds-eye camera looking straight down as an agile
hero vaults cleanly above giant tusked Rakshasa jaws and lunging claws on the forest floor. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Overhead Maw Vault Scale Shot"
CHECKLIST = [
    dict(item="Agile hero vaulting mid-air high above the forest floor", src="description / animation", tags=["hero"], min=0.025, where="center"),
    dict(item="Flowing speed-smear cloth trail behind the vaulting hero", src="vfx", tags=["cloth"], min=0.005),
    dict(item="Giant tusked Rakshasa maw & lunging claws below", src="description / assets", tags=["maw"], min=0.14),
    dict(item="Lush jungle forest floor & ferns beneath", src="description / assets", tags=["floor"], min=0.25),
    dict(item="90-degree top-down birds-eye tracking camera", src="camera", cam=dict(lens_max=34, z_min=8.0, pitch_max=-75)),
    dict(item="Canopy rim light & vertiginous vertical scale gap", src="lighting / story", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: straight-down view with the hero high over the creature reads, but light is flat bright daylight with no canopy rim, the floor is a uniform lime field and the maw reads as a rounded head with tusks rather than open jaws, so the vertical gap feels small",
}


def vault_leap(h):
    """Dynamic mid-air athletic vault pose with trailing arms and tucked legs."""
    import moves
    h.turn("torso", "X", 78)
    h.move("foot_ik.L", (0.18, 0.28, 0.25)); h.move("foot_ik.R", (-0.18, 0.15, 0.10))
    moves.arm(h, "L", (0.65, -0.45, 0.25), (0.7, -0.5, 0.4), (0.75, -0.5, 0.5))
    moves.arm(h, "R", (0.55, 0.35, -0.4), (0.65, 0.45, -0.3), (0.7, 0.5, -0.25))


def build(k):
    import random
    import _agent1 as a1
    import _w19_A as w
    k.POSES["vault_leap"] = vault_leap
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.2, 0.1), horizon=(0.28, 0.38, 0.18), ground=(0.05, 0.08, 0.03), strength=0.6)
    # low warm sun slanting through a canopy gap: rims the hero and throws his shadow far down onto the jaws
    k.sun(azimuth=120, elevation=40, color=(1.0, 0.86, 0.6), strength=3.6)

    # jungle floor: dark loam, grass tufts and standing fern clumps
    floor_m = k.mat_noise("jungle_floor", (0.03, 0.045, 0.02), (0.09, 0.13, 0.05), scale=0.6, rough=0.92, bump=0.5)
    fern_m = k.mat("floor_fern_m", (0.06, 0.18, 0.04), rough=0.75)
    k.tag(k.plane("forest_floor", 60, 60, (0, 0, 0), floor_m), "floor")
    k.tag(k.grass((0, 0), (14, 10), n=2500, h=(0.3, 0.8), m=fern_m, seed=68), "floor")
    rnd = random.Random(68)
    fern2 = k.mat("floor_fern_lit", (0.1, 0.26, 0.05), rough=0.7)
    for i in range(26):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-6, 6)
        if abs(x) < 4.6 and abs(y) < 3.6:
            continue
        k.tag(k.fern_card((x, y, 0.0), size=rnd.uniform(1.2, 2.2), m=fern2 if i % 2 else fern_m, rot=(0, 0, rnd.uniform(0, 360)),
                          seed=680 + i, name=f"floor_fern{i}"), "floor")

    # giant rakshasa head below, jaws gaping straight up, claws lunging
    skin = k.mat_noise("rakshasa_jungle_skin", (0.05, 0.2, 0.13), (0.12, 0.34, 0.2), scale=3.5, rough=0.58, bump=0.5)
    gum = k.mat_noise("rakshasa_gum", (0.35, 0.05, 0.08), (0.5, 0.1, 0.12), scale=6.0, rough=0.4, bump=0.3)
    throat = k.mat("rakshasa_throat", (0.06, 0.005, 0.01), rough=0.5)
    tooth = k.mat("ivory_tusk", (0.86, 0.8, 0.64), rough=0.35)
    hair = k.mat("magenta_mane", (0.55, 0.06, 0.36), rough=0.68)
    eye = k.emission("maw_eye", (1.0, 0.7, 0.15), 6.0)
    k.tag(w.maw_up(k, (0.0, 0.4, 0.6), 1.35, skin, gum, throat, tooth, hair, eye, name="giant_maw", seed=68), "maw")

    # agile hero vaulting high above the jaws + flowing speed-smear sash
    k.hero("arjuna", (0.0, -0.25, 7.2), face=0, pose_name="vault_leap", tag_name="hero")
    cloth_m = k.glow_falloff("vault_sash_m", (0.96, 0.6, 0.18), 1.6, 1.2)
    sash = k.ribbon("vault_cloth", [(0.1, -0.2, 7.2), (0.4, -0.9, 7.15), (0.85, -1.6, 7.0), (1.3, -2.2, 6.8)],
                    [0.24, 0.2, 0.12, 0.03], cloth_m, up=(0, 0, 1))
    sash.visible_shadow = False
    k.tag(sash, "cloth")

    # canopy rim: dark leaf masses hanging into the frame corners below the lens, and a cool fill from the canopy
    leaf_dark = k.mat("canopy_dark", (0.02, 0.06, 0.02), rough=0.8)
    for i, (x, y, z, r) in enumerate(((-6.6, 3.6, 8.6, 2.2), (6.8, -3.4, 8.4, 2.4), (-6.2, -3.8, 8.9, 1.8), (6.4, 3.9, 8.7, 1.9))):
        c = k.sphere(f"canopy_edge{i}", r, (x, y, z), leaf_dark, seg=16, scale=(1.4, 1.0, 0.4))
        k.displace(c, 0.5, 0.6, seed=68 + i)
    k.light("AREA", (-3.0, 2.0, 6.0), color=(0.45, 0.8, 0.5), energy=500, size=5.0, target=(0.0, 0.3, 1.2))
    rim = k.light("SPOT", (4.0, -3.0, 9.5), color=(1.0, 0.85, 0.55), energy=1500, size=0.3, target=(0.0, -0.25, 7.2), spot=12, blend=0.5)
    rim.visible_camera = False

    # 90-degree straight-down birds-eye camera
    k.camera((0.0, -0.5, 11.4), (0.0, 0.2, 0.0), lens=26)
    k.post(mist=(8, 30, (0.12, 0.2, 0.1), 0.2), bloom=0.4, bloom_threshold=0.9, vignette=0.4, contrast=12)
