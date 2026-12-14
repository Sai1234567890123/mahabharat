"""CON-0152 Bhima vs Duryodhana gada/staff parry choreography & celestial cloud-arena lighting. UE5 photorealistic
real-time 3D action game cinematography: wide symmetrical two-shot of two armored warriors clashing gada/halberd in
a misty celestial cloud arena under cool cerulean sky with blinding white-gold lightning clash bursts."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Celestial Cloud-Arena Gada Clash Two-Shot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Left warrior wielding bronze gada in forward clash stance", src="original_shot_description / style", tags=["warrior1"], min=0.025, where="left"),
    dict(item="Right warrior in pale ice-blue robes blocking with weapon", src="original_shot_description / lighting_plan", tags=["warrior2"], min=0.025, where="right"),
    dict(item="Blinding white-gold lightning burst and sparks at weapon clash", src="style vfx_elements", tags=["clash_fx"], min=0.015),
    dict(item="Misty silver-white celestial clouds framing the sky arena", src="lighting_plan", tags=["clouds"], min=0.08),
    dict(item="Low-angle symmetrical side-profile two-shot standoff", src="camera_plan", cam=dict(lens_max=38, z_max=1.4, pitch_min=0)),
    dict(item="Cool cerulean/slate sky backlight vs antique bronze armor and incandescent white-gold lightning", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: 'pass: symmetrical low side-profile two-shot, bronze-armoured gada fighter left and his mirrored pale ice-blue rival right, both rim-lit and casting long shadows, a white-gold starburst at the crossed gadas with forked gold lightning in the cool cerulean cloud sky behind; the rival is a tinted mirror of the same hero body, not a separate design',
}

# a3 redo (14 Dec): the flat kit soldier is replaced by a mirrored, ice-blue-tinted bake of the posed hero
# (_agent3.mirror_baked; still one rig) so the two-shot is truly symmetrical; the face-on halo disc, the crescent
# smear and the rain-like falling streaks are gone: the clash is a white-gold core with radial spikes and sparks,
# lit by a hot point light that rims both fighters, with forked gold lightning in the cloud sky behind.


def build(k):
    import _agent2 as A
    import _agent3 as a3
    import bpy
    from mathutils import Vector

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.24, 0.42), horizon=(0.5, 0.62, 0.74), ground=(0.14, 0.22, 0.34), strength=1.0)
    k.sun(azimuth=175, elevation=18, color=(0.95, 0.96, 1.0), strength=3.0, angle=2.5)   # backlight: rims

    k.ground(size=300, c1=(0.06, 0.08, 0.12), c2=(0.11, 0.14, 0.2), scale=0.45, rough=0.75, bump=0.35)

    # left warrior (rigged) with bronze gada, mirrored ice-blue partner on the right
    bronze = k.mat("clash_bronze", (0.58, 0.42, 0.18), rough=0.3, metal=0.88)
    w1 = k.hero("karna", (-1.3, 0.6, 0.0), face=80, pose_name="sword_draw", scale=1.0, tag_name="warrior1")
    hp1, _ = A.hand_pos(w1, "R")
    clash = Vector((0.0, 0.5, 1.9))
    mc1 = A.mace(hp1, tuple(clash + Vector((0.05, 0, 0))), bronze, name="bhima_gada")
    k.tag(mc1, "warrior1")
    meshes = A.bake_hero(w1)
    W2 = a3.mirror_baked(meshes, (1.3, 0.6, 0.0), name="duryodhana", tint=(0.55, 0.75, 0.95), fac=0.55)
    hp2 = Vector((-hp1.x, hp1.y, hp1.z))
    mc2 = A.mace(hp2, tuple(clash + Vector((-0.05, 0, 0))), bronze, name="dury_gada")
    for o in W2 + [mc2]:
        k.tag(o, "warrior2")

    # white-gold clash: small hot core, radial spikes, sparks thrown outward
    cam = (0.0, -5.6, 1.0)
    core_m = k.emission("clash_core_m", (1.0, 0.95, 0.8), 6.0)
    spike_m = k.emission("clash_spike_m", (1.0, 0.86, 0.45), 4.0)
    FX = [k.sphere("clash_core", 0.15, tuple(clash), core_m, seg=14),
          a3.starburst(k, tuple(clash), 22, r=(0.45, 1.5), w=0.08, m=spike_m, cam=cam, seed=152, name="clash_spikes"),
          A.embers(tuple(clash), (0.7, 0.3, 0.6), n=70, color=(1.0, 0.85, 0.4), strength=6, seed=152)]
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "clash_fx")

    # forked gold-white lightning in the sky behind the duel
    for j, (p0, p1) in enumerate((((-6.0, 16.0, 11.0), (-4.2, 15.0, 4.5)), ((5.5, 17.0, 12.0), (3.6, 16.0, 5.0)))):
        A.bolt(p0, p1, n=12, amp=0.5, width=0.12, color=(1.0, 0.92, 0.7), strength=8, seed=1520 + j, name=f"sky_bolt{j}", branches=3)

    # celestial cloud-arena banks surrounding the fighters
    cl1 = A.solid_clouds((-5.5, 8.0, 2.2), (4.5, 2.5, 1.2), n=10, r=(1.4, 2.8), c1=(0.38, 0.48, 0.62),
                         c2=(0.80, 0.86, 0.94), seed=1, emit=0.55, name="arena_cloudsL")
    cl2 = A.solid_clouds((5.5, 8.0, 2.2), (4.5, 2.5, 1.2), n=10, r=(1.4, 2.8), c1=(0.38, 0.48, 0.62),
                         c2=(0.80, 0.86, 0.94), seed=2, emit=0.55, name="arena_cloudsR")
    for o in (cl1, cl2):
        k.tag(o, "clouds")

    hot = k.light("POINT", tuple(clash + Vector((0, -0.2, 0))), color=(1.0, 0.88, 0.55), energy=120, size=0.2)
    fill = k.light("AREA", (0.0, -4.0, 2.5), color=(0.65, 0.8, 1.0), energy=120, size=3.5, target=(0, 0.6, 1.3))
    for L in (hot, fill):
        L.visible_camera = False

    k.camera(cam, (0.0, 0.8, 1.45), lens=32)
    k.post(mist=(14, 85, (0.5, 0.62, 0.76), 0.25), bloom=0.5, bloom_threshold=0.9, contrast=10, saturation=1.08, vignette=0.22)
