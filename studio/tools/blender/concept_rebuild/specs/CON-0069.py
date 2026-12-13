"""CON-0069 Mossy Fallen-Log Chase Diagonal: low Dutch-angle lateral dolly sliding alongside a huge mossy fallen log
separating a runner on top from giant Rakshasa danger prowling below. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Mossy Fallen-Log Chase Diagonal"
CHECKLIST = [
    dict(item="Huge mossy fallen tree trunk dividing the diagonal frame", src="description / assets", tags=["log"], min=0.16),
    dict(item="Agile runner sprinting along top of the fallen log", src="description / animation", tags=["runner"], min=0.025, where="upper_half"),
    dict(item="Giant Rakshasa monster lurking beneath the fallen log", src="description", tags=["monster"], min=0.05),
    dict(item="Jungle ferns & dappled sunbeam shafts in the undergrowth", src="description / lighting", tags=["ferns", "sunbeams"], min=0.04),
    dict(item="Low Dutch-angle lateral dolly camera", src="camera", cam=dict(lens_max=34, z_max=2.2)),
    dict(item="Dappled forest sunbeam gobo scatter & breathless pursuit", src="lighting / story", visual=True),
]
TARGET_CELL = (4, 0)
VISUAL = {
    5: "pending: ready for L4 render",
}


def run_stride(h):
    """Dynamic running sprint stride along the top of the fallen log."""
    import moves
    moves.run(h, 0.16)


def build(k):
    import _agent1 as a1
    k.POSES["run_stride"] = run_stride
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.22, 0.12), horizon=(0.45, 0.56, 0.28), ground=(0.06, 0.10, 0.04), strength=0.85)
    k.sun(azimuth=145, elevation=34, color=(1.0, 0.92, 0.68), strength=4.0)
    k.ground(c1=(0.06, 0.09, 0.04), c2=(0.14, 0.20, 0.07), scale=0.5)

    # Huge mossy fallen tree trunk spanning diagonally across the jungle floor
    bark_m = k.mat_noise("fallen_log_bark", (0.10, 0.07, 0.04), (0.20, 0.14, 0.08), scale=3.0, rough=0.9, bump=0.75)
    moss_m = k.mat_noise("log_moss", (0.12, 0.26, 0.07), (0.22, 0.42, 0.11), scale=4.0, rough=0.85, bump=0.55)
    log_parts = [k.cyl("fallen_trunk", 0.92, 22.0, (0.0, -4.0, 1.95), bark_m, seg=20, r2=0.72, rot=(-90, 0, 0))]
    for i in range(8):
        log_parts.append(k.sphere(f"log_moss_{i}", 0.65, (0.1, -1.5 + i * 2.2, 2.55), moss_m, seg=12, scale=(1.1, 1.8, 0.45)))
    log = k.join(log_parts, "mossy_fallen_log")
    k.tag(log, "log")

    # Agile runner sprinting along top of the log
    k.hero("arjuna", (0.0, 3.2, 2.75), face=180, pose_name="run_stride", tag_name="runner")

    # Giant prowling Rakshasa monster below the fallen log
    r_skin = k.mat_noise("prowl_skin", (0.08, 0.26, 0.16), (0.16, 0.42, 0.24), scale=3.5, rough=0.58, bump=0.45)
    r_tusk = k.mat("prowl_tusk", (0.94, 0.90, 0.78), rough=0.28)
    r_horn = k.mat("prowl_mane", (0.62, 0.10, 0.42), rough=0.68)
    mon = a1.rakshasa_maw_claws(k, (-1.1, 4.8, 0.1), r_skin, r_tusk, r_horn, scale=1.25, rot=(8, 0, -48), name="prowling_rakshasa")
    k.tag(mon, "monster")

    # Jungle ferns & dappled sunbeams
    fern_m = k.mat("chase_fern_m", (0.10, 0.24, 0.06), rough=0.78)
    k.tag(k.grass((0.0, 3.0, 0.0), (10, 10), n=3200, h=(0.4, 1.1), m=fern_m, seed=69), "ferns")
    k.tag(k.fern_card((2.2, -1.5, -0.1), size=2.4, m=fern_m, rot=(85, 0, 22), seed=69, name="fg_chase_fern"), "ferns")
    for o in a1.open_rays(k, (-3.0, 6.0, 9.5), (1.0, 2.0, 0.0), n=8, length=13.0, spread=12.0, width=(0.35, 1.6),
                          color=(0.98, 0.92, 0.52), strength=0.85, seed=69, name="dappled_beams"):
        k.tag(o, "sunbeams")

    k.camera((3.8, -3.5, 1.55), (-0.2, 4.5, 2.25), lens=28, roll=-18)
    k.post(mist=(10, 45, (0.28, 0.38, 0.22), 0.38), bloom=0.55, bloom_threshold=0.88, vignette=0.35)
