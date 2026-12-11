"""REF-0118 reel rebuild (framing/light/palette only): Bhima vs Jarasandha intimidation beat. Worm's-eye view from the
dust of a desert-town arena: the giant's sandalled legs tower in the near frame, Bhima crouched beyond with cyan-glowing
eyes, rolling grey stone spheres, red ground fire and billowing dust plumes, harsh coral-orange backfire and a lightning
streak in the smoke. Bhima is the Arjuna rig re-skinned charcoal (no Bhima rig); the giant is a scaled kit soldier."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bhima Beneath Jarasandha: Worm's-Eye Intimidation"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Looming giant's legs and sandalled feet in the near frame", src="middle_beats / camera_angle", tags=["giant"], min=0.12),
    dict(item="Crouched warrior (Bhima) with glowing eyes", src="middle_beats", tags=["bhima"], min=0.01),
    dict(item="Rolling grey stone spheres", src="end_beats / vfx_elements", tags=["spheres"], min=0.01),
    dict(item="Glowing red ground fire", src="vfx_elements", tags=["fire"], min=0.005),
    dict(item="Billowing dust plumes / smoke", src="vfx_elements / atmosphere", tags=["dust"], min=0.08),
    dict(item="Low worm's-eye angle looking up", src="camera_angle", cam=dict(z_max=0.8, pitch_min=8)),
    dict(item="Harsh coral-orange backfire with charcoal and pale cyan eye-glow", src="lighting / palette", visual=True),
    dict(item="Grey-toned cel shading over a minimal desert-town layout", src="art_style", visual=True),
]
VISUAL = {6: "partial: coral-orange backfire, charcoal giant and a pale-cyan eye glow are there, but the posterized ground band reads muddy pink-grey and the cyan glow is a small white dot", 7: "partial: worm's-eye on the towering giant (kit soldier at 4x) with a crouched Bhima stand-in (Arjuna rig re-skinned charcoal, no Bhima rig), grey stone spheres, red fire, dust plumes and a lightning streak; cel look is ink-posterized 3D, not a rough pencil tie-down"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(3)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.1, 0.1), horizon=(0.95, 0.45, 0.28), ground=(0.2, 0.15, 0.12), strength=1.0)
    k.ground(size=300, c1=(0.35, 0.3, 0.26), c2=(0.5, 0.44, 0.36), scale=0.6, bump=0.5)
    # desert town backdrop
    tm = k.mat_noise("town_m", (0.45, 0.38, 0.32), (0.6, 0.52, 0.42), scale=0.5)
    k.city_blocks((0, 40), (40, 12), n=70, h=(4, 10), m=tm, seed=2, name="town")
    # the giant (Jarasandha): kit soldier at 4x, charcoal, legs straddling the near frame
    gm = k.mat_noise("giant_m", (0.05, 0.045, 0.05), (0.14, 0.12, 0.12), scale=3.0)
    g = k.kit("krk_kaurava_soldier", (1.3, 0.2, 0), 160, 4.0, m=gm)
    k.tag(g, "giant")
    # floating beads around the giant's ankles
    k.motes((1.3, 0.0, 1.2), (2.0, 1.0, 1.0), n=26, r=(0.04, 0.08), color=(1.0, 0.5, 0.3), strength=6, seed=4, name="beads")
    # Bhima crouched beyond, eyes glowing cyan
    sil = k.silhouette_mat("bhima_sil", (0.03, 0.028, 0.03))
    h = k.hero("arjuna", (-1.0, 3.0, 0), face=15, pose_name="crouch_roar", scale=1.3, tag_name="bhima", silhouette=sil)
    A.reskin_hero(h, sil)
    bpy.context.view_layer.update()
    hd = h.rig.matrix_world @ h.pb["head"].head
    ey = k.emission("eye_m", (0.5, 0.95, 1.0), 60)
    for sx in (-1, 1):
        k.tag(k.sphere(f"eye{sx}", 0.03, (hd.x + sx * 0.04, hd.y - 0.12, hd.z + 0.12), ey, seg=8), "bhima")
    k.tag(k.halo((hd.x, hd.y - 0.15, hd.z + 0.12), 0.25, color=(0.5, 0.95, 1.0), strength=6, face_to=(0, -6, 0.3), name="eyeglow"), "eye_glow")
    # rolling grey spheres (stone maces' heads) crossing the foreground
    sm = k.mat_noise("sphere_m", (0.35, 0.36, 0.38), (0.55, 0.56, 0.58), scale=4.0, bump=0.3)
    for i, (x, y, r) in enumerate(((-1.0, -3.2, 0.45), (2.6, 2.5, 0.8), (-3.4, 5.5, 0.7))):
        k.tag(k.sphere(f"rollsphere{i}", r, (x, y, r), sm, seg=24), "spheres")
    # red ground fire
    for i in range(7):
        x, y = rnd.uniform(-4, 4), rnd.uniform(6, 12)
        for o in A.flame_ribbon(A.jitter([(x + 0.05 * j, y, 0.15 * j) for j in range(7)], 0.12, seed=i, axis=(1, 0, 0)), rnd.uniform(0.5, 1.0),
                                layers=((1.0, 0.7, 0.4, 25, 0.35), (1.0, 0.3, 0.1, 14, 0.7), (0.8, 0.08, 0.03, 8, 1.0)),
                                name=f"fire{i}", up=(0, 1, 0)):
            k.tag(o, "fire")
    # billowing dust plumes / red smoke behind
    dm = k.mat_noise("dust_m", (0.55, 0.42, 0.36), (0.8, 0.6, 0.48), scale=1.0, rough=1.0)
    k.tag(A.cloud_bank((0, 16, 5), (14, 3, 4), n=20, r=(2.5, 5), m=dm, seed=5, name="plume", disp=1.2), "dust")
    k.tag(A.cloud_bank((-6, 10, 1.0), (3, 2, 0.6), n=8, r=(0.8, 1.8), m=dm, seed=6, name="plume_low", disp=0.5), "dust")
    # lightning streak in the smoke
    A.bolt((-6, 25, 28), (-2, 20, 9), n=14, amp=1.2, width=0.35, color=(0.85, 0.95, 1.0), strength=30, seed=2, name="bolt")
    # harsh coral-orange backfire, cool fill
    k.light("AREA", (0, 14, 3), color=(1.0, 0.4, 0.2), energy=2.5e4, size=8, target=(0, 0, 3))
    k.light("AREA", (-3, 9, 1), color=(1.0, 0.3, 0.1), energy=3000, size=3, target=(-1.0, 3.0, 1))
    k.light("AREA", (2, -8, 2), color=(0.55, 0.65, 0.8), energy=600, size=4, target=(0, 2, 2))
    k.camera((0.0, -5.5, 0.3), (-0.2, 4.0, 2.8), lens=22)
    k.post(mist=(10, 60, (0.85, 0.5, 0.38), 0.4), bloom=0.4, posterize=9, ink=0.9, saturation=0.9, contrast=12, vignette=0.3)
