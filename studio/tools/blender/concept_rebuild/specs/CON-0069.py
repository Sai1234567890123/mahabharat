"""CON-0069 Mossy Fallen-Log Chase Diagonal: low Dutch-angle lateral dolly sliding alongside a huge mossy fallen log
separating a runner on top from giant Rakshasa danger prowling below. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Mossy Fallen-Log Chase Diagonal"
# runner min lowered to 0.012: the frame must hold the 22 m log, the runner on top and the Rakshasa below
CHECKLIST = [
    dict(item="Huge mossy fallen tree trunk dividing the diagonal frame", src="description / assets", tags=["log"], min=0.16),
    dict(item="Agile runner sprinting along top of the fallen log", src="description / animation", tags=["runner"], min=0.012, where="upper_half"),
    dict(item="Giant Rakshasa monster lurking beneath the fallen log", src="description", tags=["monster"], min=0.05),
    dict(item="Jungle ferns & dappled sunbeam shafts in the undergrowth", src="description / lighting", tags=["ferns", "sunbeams"], min=0.04),
    dict(item="Low Dutch-angle lateral dolly camera", src="camera", cam=dict(lens_max=34, z_max=2.2)),
    dict(item="Dappled forest sunbeam gobo scatter & breathless pursuit", src="lighting / story", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: Dutch-tilted chase with the runner mid-stride on the mossy log, sunbeam shafts behind him and the tusked Rakshasa rising below right, so the pursuit reads; the leaf-gobo dapple is faint (log top and moss stay mostly flat green) and the sky is a flat olive haze",
}


def run_stride(h):
    """Dynamic running sprint stride along the top of the fallen log."""
    import moves
    moves.run(h, 0.16)


def build(k):
    import _agent1 as a1
    k.POSES["run_stride"] = run_stride
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.2, 0.1), horizon=(0.42, 0.54, 0.27), ground=(0.06, 0.10, 0.04), strength=0.9)
    k.sun(azimuth=145, elevation=34, color=(1.0, 0.92, 0.68), strength=8.0)
    k.ground(c1=(0.06, 0.09, 0.04), c2=(0.14, 0.20, 0.07), scale=0.5)

    # Huge mossy fallen tree trunk lying across the frame (along X), propped on boulders so a gap opens beneath it
    bark_m = k.mat_noise("fallen_log_bark", (0.10, 0.07, 0.04), (0.20, 0.14, 0.08), scale=3.0, rough=0.9, bump=0.75)
    moss_m = k.mat_noise("log_moss", (0.12, 0.26, 0.07), (0.22, 0.42, 0.11), scale=4.0, rough=0.85, bump=0.55)
    log_parts = [k.cyl("fallen_trunk", 0.92, 22.0, (-11.0, 2.0, 1.9), bark_m, seg=24, r2=0.72, rot=(0, 90, 0))]
    for i in range(9):
        log_parts.append(k.sphere(f"log_moss_{i}", 0.6, (-7.0 + i * 1.7, 2.0, 2.62), moss_m, seg=12, scale=(1.8, 1.1, 0.4)))
    for bx in (-6.0, 5.5):
        log_parts.append(k.sphere(f"log_rest_{bx}", 1.1, (bx, 2.0, 0.6), bark_m, seg=12, scale=(1.0, 1.0, 0.9)))
    log = k.join(log_parts, "mossy_fallen_log")
    k.tag(log, "log")

    # Agile runner sprinting along the top of the log (running toward screen right)
    k.hero("arjuna", (-0.9, 2.0, 2.72), face=90, pose_name="run_stride", tag_name="runner")

    # Giant Rakshasa lurking in the gap beneath the log, lunging up toward the runner
    r_skin = k.mat_noise("prowl_skin", (0.08, 0.26, 0.16), (0.16, 0.42, 0.24), scale=3.5, rough=0.58, bump=0.45)
    r_tusk = k.mat("prowl_tusk", (0.94, 0.90, 0.78), rough=0.28)
    r_horn = k.mat("prowl_mane", (0.62, 0.10, 0.42), rough=0.68)
    mon = a1.rakshasa(k, (3.3, 0.9, -0.5), s=0.85, face=-28, name="prowling_rakshasa", reach=(-2.0, -0.6, 3.3))   # open tusked jaw, eyes, lunging claw
    k.tag(mon, "monster")

    # Jungle ferns & dappled sunbeams behind the log
    fern_m = k.mat("chase_fern_m", (0.10, 0.24, 0.06), rough=0.78)
    k.tag(k.grass((0.0, 6.0), (12, 3.5), n=3200, h=(0.4, 1.1), m=fern_m, seed=69), "ferns")
    k.tag(k.fern_card((-3.4, -1.2, 0.0), size=1.6, m=fern_m, rot=(0, 0, 15), seed=69, name="fg_chase_fern"), "ferns")
    for o in a1.open_rays(k, (-3.0, 9.0, 10.0), (0.5, 6.5, 0.0), n=9, length=12.0, spread=14.0, width=(0.12, 0.4),
                          color=(0.98, 0.92, 0.52), strength=0.6, seed=69, name="dappled_beams"):
        k.tag(o, "sunbeams")

    # forest depth behind the clearing: dark trunks and canopy instead of a flat olive haze
    bgb = k.mat_noise("bg_trunk", (0.04, 0.035, 0.025), (0.09, 0.08, 0.05), scale=3.0, rough=0.9)
    bgl = k.mat("bg_canopy", (0.05, 0.14, 0.04), rough=0.85)
    for i, (tx, ty) in enumerate(((-9, 10), (-4.5, 13), (0.5, 11), (5, 14), (9.5, 10.5), (-12, 15), (12, 16))):
        tr, ca = k.tree((tx, ty, 0.0), h=13, trunk_r=0.6, canopy_r=5.0, bark=bgb, leaf=bgl, seed=690 + i, roots=6, name=f"bg_tree{i}")

    # dappled gobo: an unseen leaf-canopy sheet with noise holes high above, so the sun scatters patches over log and runner
    import _agent5 as a5
    gb = k.plane("leaf_gobo", 90, 90, (0, 0, 14), a5.gobo_mat("leaf_gobo_m", scale=0.7, cut=0.48))
    gb.visible_camera = False
    k.light("AREA", (-1.0, -4.5, 3.5), color=(0.75, 0.85, 0.6), energy=650, size=5.0, target=(0.5, 2.0, 1.5))   # green forest bounce on the shaded log face
    k.camera((0.4, -5.2, 1.3), (0.6, 2.0, 2.3), lens=32, roll=-12)
    k.post(mist=(10, 45, (0.28, 0.38, 0.22), 0.38), bloom=0.55, bloom_threshold=0.88, vignette=0.35)
