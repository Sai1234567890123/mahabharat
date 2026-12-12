"""REF-0271 Badarikashrama prologue: low-angle photoreal 9:16 frame under the carved stone eaves of a Kedarnath-style
Himalayan temple, a row of brass bells hanging from the eave in the upper foreground, the grey stone shikhara rising
at left, massive snow peaks behind lit by crisp golden-hour sun, low valley mist drifting across dark forest slopes,
a white-bearded saffron-robed sadhu standing before the temple door, cool cyan shade and teal-orange grade."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Temple Bells under the Snow Peaks (Badarikashrama)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Carved stone temple eaves and shikhara", src="blender_tasks / start_beats", tags=["temple"], min=0.12),
    dict(item="Hanging brass temple bells", src="start_beats / blender_tasks", tags=["bells"], min=0.01),
    dict(item="Massive snow peaks behind", src="start_beats / end_beats", tags=["mountains"], min=0.1),
    dict(item="Low-lying valley mist drifting across the slopes", src="vfx_elements / atmosphere", tags=["mist"], min=0.03),
    dict(item="White-bearded saffron sadhu before the stone temple", src="start_beats", tags=["sadhu"], min=0.004),
    dict(item="Low-angle temple-bell framing against the peaks", src="camera_angle", cam=dict(pitch_min=8)),
    dict(item="Crisp golden-hour rim light with cool cyan shadows, teal-orange grade", src="lighting / art_style", visual=True),
    dict(item="Slate grey, snow white, saffron orange, dark forest green palette", src="palette", visual=True),
]
VISUAL = {
    6: "partial: warm low sun catches the brass bells and the sadhu's saffron robe with cool blue shade on the stone, but the golden-hour rim on the peaks is weak and the teal-orange grade is mild",
    7: "pass: slate-grey stone, snow-white peak, saffron robe, dark forest-green slopes and white valley mist all read",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent4 as A4
    import _agent5 as A5
    rnd = random.Random(271)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.32, 0.6), horizon=(0.6, 0.72, 0.8), ground=(0.1, 0.12, 0.12), strength=1.0)
    k.ground(size=300, c1=(0.12, 0.12, 0.11), c2=(0.2, 0.19, 0.17), scale=0.8, bump=0.4)
    stone = k.mat_noise("temple_stone", (0.16, 0.16, 0.16), (0.3, 0.29, 0.27), scale=3.0, rough=0.85, bump=0.6)
    dark_stone = k.mat_noise("temple_stone_dk", (0.08, 0.08, 0.085), (0.16, 0.16, 0.16), scale=4.0, rough=0.9, bump=0.5)
    T = []
    # temple: plinth, sanctum block, stepped carved cornice eaves, shikhara
    T.append(k.box("plinth", (9, 9, 0.8), (-2.5, 6.0, 0.4), dark_stone))
    T.append(k.box("sanctum", (7, 7, 5.0), (-2.5, 6.0, 3.3), stone))
    T.append(k.box("door", (1.6, 0.2, 2.6), (-1.2, 2.45, 2.1), k.mat("door_dark", (0.02, 0.018, 0.015), 0.9)))
    for i in range(4):          # stepped eave cornices overhanging toward the camera
        w = 9.4 - i * 0.7
        T.append(k.box(f"eave{i}", (w, w, 0.32), (-2.5, 6.0 - 0.0, 5.95 + i * 0.34), stone if i % 2 == 0 else dark_stone))
    for j in range(14):         # carved bracket teeth under the lowest eave (front face)
        x = -6.8 + j * 0.66
        T.append(k.box(f"bracket{j}", (0.22, 0.5, 0.4), (x, 1.5, 5.6), dark_stone))
    sp = k.spire((-2.5, 6.0, 7.3), h=11.0, r=2.6, m=stone, tiers=10, name="shikhara")
    T.append(sp)
    for o in T:
        k.tag(o, "temple")
    # brass bells hanging from the eave front, in a row reaching into the near upper foreground
    brass = k.mat("brass", (0.75, 0.52, 0.2), 0.3, metal=1.0)
    chain = k.mat("chain", (0.3, 0.25, 0.15), 0.4, metal=1.0)
    B = []
    for j in range(7):
        x = -5.6 + j * 1.1
        y = 1.45
        L = 0.6 + 0.25 * (j % 3)
        z = 5.6 - L
        B.append(k.cyl(f"chain{j}", 0.012, L, (x, y, z), chain, seg=6))
        bs = 0.22 + 0.04 * (j % 2)
        B.append(k.cyl(f"bell{j}", bs, bs * 1.4, (x, y, z - bs * 1.3), brass, seg=24, r2=bs * 0.45))
        B.append(k.sphere(f"bell_top{j}", bs * 0.46, (x, y, z + 0.05), brass, seg=16, scale=(1, 1, 0.7)))
        B.append(k.torus(f"bell_lip{j}", bs, 0.03, (x, y, z - bs * 1.3), brass, seg=32, minor=6))
    k.tag(k.join(B, "bells"), "bells")
    # snow peaks: displaced dense rock masses, height-graded rock -> snow (half sunk below the ground)
    snow = A4.ramp_mat("peak_snow", [(0.0, (0.1, 0.1, 0.11)), (0.62, (0.22, 0.22, 0.24)), (0.72, (0.86, 0.88, 0.91)),
                                     (1.0, (0.97, 0.97, 0.98))], axis="Z", emit=0.0, rough=0.7)
    for i, (c, sc) in enumerate((((30, 170, 0), (55, 35, 120)), ((70, 190, 0), (45, 30, 95)), ((-10, 200, 0), (50, 30, 85)),
                                 ((95, 150, 0), (30, 25, 70)))):
        k.tag(A4.rock_mass(k, f"peak{i}", c, sc, snow, disp=9.0, size=25.0, seed=i, seg=64), "mountains")
    forest = k.mat_noise("forest_slope", (0.02, 0.05, 0.03), (0.05, 0.09, 0.05), scale=0.3, rough=0.95, bump=0.5)
    for i, (c, sc) in enumerate((((0, 80, -6), (40, 14, 22)), ((45, 90, -6), (35, 14, 28)), ((85, 75, -6), (30, 12, 20)))):
        k.tag(A4.rock_mass(k, f"ridge{i}", c, sc, forest, disp=3.0, size=10.0, seed=10 + i, seg=48), "mountains")
    # valley mist cards drifting across the forest slopes (kept as separate objects so each card fades at its own edges)
    for i in range(7):
        mm = A5.mist_card_mat(f"mist{i}", color=(0.88, 0.92, 0.96), alpha=0.45, strength=1.0, scale=0.05)
        p = k.plane(f"mist{i}", rnd.uniform(60, 100), rnd.uniform(8, 14), (rnd.uniform(0, 60), 62 + i * 5, 4 + i * 1.3), mm,
                    rot=(90, 0, rnd.uniform(-6, 6)))
        p.visible_shadow = False
        k.tag(p, "mist")
    # near bell beam across the top of frame: carved stone lintel on posts with more bells against the sky
    beam = [k.box("bell_beam", (9.0, 0.45, 0.45), (4.0, -0.6, 4.6), dark_stone),
            k.box("bell_post", (0.45, 0.45, 4.6), (8.3, -0.6, 2.3), dark_stone)]
    for o in beam:
        k.tag(o, "temple")
    NB = []
    for j in range(6):
        x = 1.0 + j * 1.05
        L = 0.5 + 0.3 * ((j * 2) % 3)
        z = 4.38 - L
        NB.append(k.cyl(f"nchain{j}", 0.014, L, (x, -0.6, z), chain, seg=6))
        bs = 0.2 + 0.05 * (j % 2)
        NB.append(k.cyl(f"nbell{j}", bs, bs * 1.4, (x, -0.6, z - bs * 1.3), brass, seg=24, r2=bs * 0.45))
        NB.append(k.sphere(f"nbell_top{j}", bs * 0.46, (x, -0.6, z + 0.05), brass, seg=16, scale=(1, 1, 0.7)))
        NB.append(k.torus(f"nbell_lip{j}", bs, 0.03, (x, -0.6, z - bs * 1.3), brass, seg=32, minor=6))
    k.tag(k.join(NB, "near_bells"), "bells")
    # sadhu before the door: white beard, saffron robe
    saffron = k.mat("saffron", (0.95, 0.42, 0.06), 0.8)
    sd = A4.sage(k, (0.6, 1.6, 0.8), face=10, seated=False, cloth=saffron, beard=True, look_up=10, palms=True, scale=1.0,
                 name="sadhu")
    k.tag(sd, "sadhu")
    # golden-hour sun from the camera's right, cool sky fill
    k.sun(azimuth=-60, elevation=12, color=(1.0, 0.72, 0.42), strength=4.0, angle=1.0)
    k.camera((3.2, -5.4, 1.4), (3.2, 6.0, 7.4), lens=22)
    k.post(bloom=0.15, contrast=8, saturation=1.1, vignette=0.2, tint=(0.95, 1.0, 1.03, 0.15),
           mist=(80, 250, (0.75, 0.82, 0.9), 0.15))
# one frame of a documentary montage: the low-angle temple-bell-against-snow-peaks beat; the sadhu is primitive
