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
    import _agent1 as a1
    k.POSES["vault_leap"] = vault_leap
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.14, 0.22, 0.12), horizon=(0.32, 0.42, 0.22), ground=(0.06, 0.10, 0.04), strength=0.85)
    k.sun(azimuth=155, elevation=58, color=(1.0, 0.92, 0.70), strength=2.6)

    # Lush jungle forest floor & ferns below
    floor_m = k.mat_noise("jungle_floor", (0.06, 0.10, 0.04), (0.14, 0.22, 0.07), scale=0.8, rough=0.9, bump=0.5)
    fern_m = k.mat("floor_fern_m", (0.12, 0.26, 0.07), rough=0.75)
    k.tag(k.plane("forest_floor", 40, 40, (0, 0, 0), floor_m), "floor")
    k.tag(k.grass((0, 0), (10, 10), n=3000, h=(0.4, 1.0), m=fern_m, seed=68), "floor")

    # Giant tusked Rakshasa maw & lunging claws looking straight upward
    r_skin = k.mat_noise("rakshasa_jungle_skin", (0.08, 0.26, 0.16), (0.16, 0.42, 0.24), scale=3.5, rough=0.58, bump=0.45)
    r_tusk = k.mat("ivory_tusk", (0.94, 0.90, 0.78), rough=0.28)
    r_horn = k.mat("magenta_mane", (0.62, 0.10, 0.42), rough=0.68)
    maw = a1.rakshasa_maw_claws(k, (0.0, 0.5, 0.2), r_skin, r_tusk, r_horn, scale=1.85, rot=(-72, 0, 0), name="giant_maw")
    k.tag(maw, "maw")

    # Agile hero vaulting mid-air cleanly above the jaws + flowing speed-smear sash
    k.hero("arjuna", (0.0, -0.25, 7.2), face=0, pose_name="vault_leap", tag_name="hero")
    cloth_m = k.glow_falloff("vault_sash_m", (0.96, 0.68, 0.22), 2.4, 1.2)
    sash = k.ribbon("vault_cloth", [(0.1, -0.2, 7.2), (0.35, -0.9, 7.1), (0.75, -1.7, 6.9)], [0.22, 0.18, 0.06], cloth_m, up=(0, 0, 1))
    sash.visible_shadow = False
    k.tag(sash, "cloth")

    k.light("AREA", (2.5, -2.5, 9.5), color=(1.0, 0.90, 0.62), energy=2200, size=4.0, target=(0.0, 0.0, 4.5))
    k.light("AREA", (-3.0, 2.0, 6.0), color=(0.45, 0.85, 0.55), energy=900, size=5.0, target=(0.0, 0.3, 1.2))

    # 90-degree straight-down birds-eye camera
    k.camera((0.0, -0.5, 11.4), (0.0, 0.2, 0.0), lens=26)
    k.post(mist=(6, 28, (0.18, 0.28, 0.16), 0.32), bloom=0.5, bloom_threshold=0.88, vignette=0.35, contrast=10)
