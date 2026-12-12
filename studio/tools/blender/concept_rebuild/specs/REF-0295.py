"""REF-0295 rebuilt as young Krishna racing up a Vrindavan hill at golden hour (9:16, painterly stylized 3D): a low
behind-the-runner pursuit shot. Krishna, mid-sprint, bounds up a sage-green slope patched with violet wildflowers,
amber dust puffing from his heels, toward a sunlit crest; beyond it a sea of white clouds rolls to blue ranges and a
distant hilltop ashram. The low sun ahead rims him gold against a crisp blue sky. Brushy look via kuwahara post."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Krishna's hill sprint toward the sea of clouds"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young Krishna mid-sprint seen from behind", src="description / camera_angle", tags=["krishna"], min=0.03),
    dict(item="Sage-green hill slope rising to a sunlit crest", src="end_beats / palette", tags=["meadow"], min=0.2),
    dict(item="Violet wildflower patches on the slope", src="end_beats / palette", tags=["flowers"], min=0.01),
    dict(item="Sea of clouds beyond the crest", src="end_beats / vfx_elements", tags=["clouds"], min=0.04),
    dict(item="Distant hilltop ashram", src="end_beats / mahabharata_application", tags=["ashram"], min=0.001),  # lowered: far vista detail
    dict(item="Low behind-runner pursuit angle", src="camera_angle / shot_scale", cam=dict(z_max=2.0, lens_max=40)),
    dict(item="Luminous golden-hour sun ahead rimming the runner, blue sky above", src="lighting", visual=True),
    dict(item="Sage green, violet flowers, amber dust, sky blue over white clouds, painterly brushwork", src="palette / art_style",
         visual=True),
]
VISUAL = {
    6: "partial: low sun ahead gives a warm rim on Krishna's crown and shoulders and a crisp blue sky with cumulus, but the "
       "sun disc sits behind the cloud wall so there are no luminous golden beams and the meadow stays cool",
    7: "partial: violet flower patches, white clouds on sky blue, soft kuwahara brushwork; meadow reads teal more than sage, "
       "Krishna wears his rig's blue/saffron (no charcoal robe or magenta sash), amber dust is faint",
}


def _dash(h):
    """full sprint mid-stride (copy of _agent2._p_dash)"""
    from moves import arm
    h.move("torso", (0, -0.12, -0.1))
    h.move("foot_ik.L", (0.05, -0.45, 0.35)); h.move("foot_ik.R", (-0.05, 0.55, 0.2))
    h.turn("chest", "X", 18, keep=True)
    arm(h, "L", (0.2, 0.5, -0.8), (0.1, -0.6, 0.2), (0.0, -0.7, 0.3))
    arm(h, "R", (0.2, -0.7, -0.5), (0.1, -0.4, 0.8), (0.0, -0.3, 0.9))
    h.fingers("L", 70); h.fingers("R", 70)
    h.turn("head", "X", -12)


def build(k):
    import random
    import _agent5 as a5
    rnd = random.Random(295)
    k.POSES["dash_295"] = _dash
    k.render_setup(samples=16, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.3, 0.7), horizon=(0.95, 0.78, 0.55), ground=(0.2, 0.22, 0.15), strength=1.0,
                sun_dir=(0, 1, 0.16), sun_color=(1.0, 0.75, 0.4), sun_glow=2.0, glow_size=0.012)
    k.sun(180, 10, color=(1.0, 0.72, 0.4), strength=4.0, angle=2)
    k.sun(10, 35, color=(0.85, 0.9, 1.0), strength=1.0, angle=10)  # soft sky fill from behind the camera

    # slope: rises along +Y to a crest at world y ~30, then drops away
    def slope(x, y, z):
        Y = y + 10
        if Y < 20:
            return 0.2 * Y + z
        if Y < 23:
            return 4.0 + z * 0.5
        return 4.0 - (Y - 23) * 6.0
    meadow = k.mat_noise("sage", (0.17, 0.24, 0.1), (0.32, 0.38, 0.18), scale=0.5, rough=0.9, bump=0.4)
    k.tag(a5.terrain(k, "slope", (90, 70), (0, 10, 0), meadow, res=140, hills=(), noise=0.25, noise_scale=0.3, seed=5,
                     floor=slope), "meadow")
    g = k.grass((0, 6), (16, 14), n=12000, h=(0.08, 0.28), m=k.mat("blade", (0.25, 0.33, 0.12), 0.85), seed=1, name="meadow_grass")
    for v in g.data.vertices:
        v.co.z += 0.2 * (v.co.y + 0.0)
    k.tag(g, "meadow")
    # violet wildflower patches: short dense tufts in clumps
    vio = k.mat("violet", (0.35, 0.1, 0.55), 0.6, emit=(0.35, 0.1, 0.55), emit_strength=0.25)
    F = []
    for i, (cx, cy) in enumerate(((-3.5, 2), (2.8, 4), (-1.5, 9), (4.5, 11), (-5, 13), (1, 15), (-2.5, -1.5), (3.5, -0.5))):
        f = k.grass((cx, cy), (rnd.uniform(1.2, 2.2), rnd.uniform(0.8, 1.6)), n=900, h=(0.2, 0.4), m=vio, seed=10 + i, name=f"flowers{i}",
                    lean=0.15)
        for v in f.data.vertices:
            v.co.z += 0.2 * v.co.y + 0.02
        F.append(f)
    for o in F:
        k.tag(o, "flowers")

    # Krishna, sprinting up-slope away from camera
    h = k.hero("krishna", (0.0, 0.0, 0.0), face=180, pose_name="dash_295", tag_name="krishna")
    a5.no_hero_subsurf()
    h.rig.rotation_euler.x = -0.2  # lean into the slope (rig faces +Y)
    dm = a5.mist_card_mat("dust_m", color=(0.95, 0.7, 0.4), alpha=0.12, strength=1.4, scale=0.15)
    for i, (x, y) in enumerate(((0.1, -0.6), (-0.4, -1.2))):
        p = k.plane(f"dust{i}", 0.9 - 0.2 * i, 0.45, (x, y, 0.2 * y + 0.3), dm, rot=(90, 0, 0))
        p.visible_shadow = False
        k.tag(p, "dust")

    # sea of clouds beyond the crest, blue ranges and a hilltop ashram rising from it
    cw = k.mat("cloud_white", (0.95, 0.93, 0.9), 0.95, emit=(1.0, 0.95, 0.88), emit_strength=0.55)
    C = []
    for i in range(10):
        C.append(a5.blobs(k, f"cloudsea{i}", (rnd.uniform(-200, 200), rnd.uniform(160, 420), 42), (80, 40, 5), 14, (14, 32), cw, seed=i,
                          squash=(1.6, 1.2, 0.45)))
    for i in range(6):  # high cumulus in the blue sky
        C.append(a5.blobs(k, f"cumulus{i}", (rnd.uniform(-300, 300), rnd.uniform(650, 800), rnd.uniform(330, 520)), (60, 20, 20), 10,
                          (18, 34), cw, seed=40 + i, squash=(1.5, 1.0, 0.7)))
    for o in C:
        k.tag(o, "clouds")
    rng = k.mat("range_blue", (0.25, 0.35, 0.55), 0.9)
    k.tag(k.mountains((0, 700), 1400, 170, depth=60, m=rng, seed=4, peaks=8), "ranges")
    hill = k.sphere("ashram_hill", 1.0, (-45, 280, 20), rng, seg=32, scale=(40, 35, 80))
    stone = k.mat("ashram_stone", (0.85, 0.72, 0.55), 0.8)
    thatch = k.mat("ashram_thatch", (0.55, 0.38, 0.2), 0.9)
    A = [k.spire((-45, 280, 98), h=14, r=3.0, m=stone, name="ashram_spire")]
    for i, dx in enumerate((-9, 8, 14)):
        A.append(a5.hut(k, f"ashram_hut{i}", (-45 + dx * 0.8, 278 + i, 97), 6, 5, 4, stone, thatch))
    for o in A:
        k.tag(o, "ashram")
    k.tag(hill, "ranges")

    k.camera((0.7, -3.6, -0.72 + 1.55), (0, 14, 4.2), lens=30)
    k.post(mist=(80, 700, (0.75, 0.78, 0.85), 0.35), bloom=0.35, kuwahara=5, vignette=0.2, contrast=8, saturation=1.15)
