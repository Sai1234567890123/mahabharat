"""REF-0148 Ashwatthama's night Shiva shrine / Maya-Sabha corridor (reel rebuild, original Mahabharata scene):
dead-centre symmetrical push up crimson steps across a mossy green pond into a tiered vermilion Kerala temple; a
receding tunnel of glowing concentric arch rings frames the axis and leads to a fire-lit sanctum alcove where a dark
stone idol sits amid amber fire and rising incense smoke; palms and banyan crowd both sides (mirror-split symmetry)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Crimson Steps to the Firelit Sanctum"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tiered Kerala temple with vermilion paint and mossy stone", src="blender_tasks / start_beats", tags=["temple"], min=0.12),
    dict(item="Crimson steps rising across green pond water on the central axis", src="middle_beats", tags=["steps"], min=0.04),
    dict(item="Mossy green pond flanking the steps", src="middle_beats / palette", tags=["pond"], min=0.05, where="lower_third"),
    dict(item="Tunnel of glowing concentric arch rings (mirror corridor)", src="vfx_elements / blender_tasks", tags=["arches"], min=0.03),
    dict(item="Fire-lit sanctum idol alcove with fire and incense smoke", src="end_beats / vfx_elements", tags=["sanctum", "fire"], min=0.004),
    dict(item="Eye-level symmetrical central-axis camera", src="camera_angle", cam=dict(z_min=1.2, z_max=2.4, pitch_min=-6, pitch_max=8)),
    dict(item="Vermilion, mossy green, sandstone and gold with deep sanctum black; overcast-to-firelit mood", src="palette / lighting", visual=True),
    dict(item="Bilateral mirror symmetry / kaleidoscope feel", src="art_style / camera_movement", visual=True),
]
VISUAL = {6: "pass: vermilion temple and steps, mossy green pond, sandstone pillars, gold rings and a black firelit sanctum all read; daylight is a flat overcast grey", 7: "partial: the set is built mirror-symmetric on the central axis with receding arch rings, but there is no true kaleidoscope fold or radial zoom blur; the incense smoke reads as two pale horn-shaped tongues"}
CAM = (0.0, -16.0, 1.7)


def build(k):
    import bpy
    import _agent1, _agent2 as A2, _agent3 as A3, _agent4 as A4
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.36, 0.38), horizon=(0.6, 0.62, 0.6), ground=(0.1, 0.12, 0.08), strength=0.8)
    k.sun(azimuth=10, elevation=35, color=(0.9, 0.92, 0.95), strength=1.2)
    verm = k.mat_noise("vermilion", (0.55, 0.06, 0.03), (0.75, 0.15, 0.06), scale=3, rough=0.8, bump=0.3)
    moss = k.mat_noise("moss_stone", (0.16, 0.2, 0.1), (0.4, 0.38, 0.3), scale=1.2, rough=0.9, bump=0.5)
    sand = k.mat_noise("sandstone", (0.5, 0.38, 0.25), (0.65, 0.52, 0.36), scale=2, rough=0.85, bump=0.4)
    gold = k.mat("gold", (1.0, 0.68, 0.25), 0.3, metal=1.0)
    roof = k.mat_noise("roof_tile", (0.3, 0.06, 0.03), (0.45, 0.12, 0.05), scale=4, rough=0.8, bump=0.3)
    # pond
    water = k.mat_noise("green_pond", (0.05, 0.2, 0.1), (0.1, 0.3, 0.14), scale=0.6, rough=0.25, bump=0.05)
    k.tag(k.plane("pond", 40, 30, (0, -6, 0.0), water), "pond")
    for sx in (-1, 1):
        k.tag(k.box(f"bank{sx}", (8, 30, 0.6), (sx * 10.5, -6, 0.2), moss), "set")
    # crimson steps on the axis
    for i in range(14):
        k.tag(k.box(f"step{i}", (2.6, 1.0, 0.25 + i * 0.18), (0, -11 + i * 0.75, (0.25 + i * 0.18) / 2), verm), "steps")
    # tiered temple at the top
    k.tag(k.box("plinth", (12, 6, 2.6), (0, 2.6, 1.3), moss), "temple")
    k.tag(_agent1.hip_roof(k, (0, 3.2, 2.6), 9, 5, 4.5, 3.0, verm, roof, name="tier1"), "temple")
    k.tag(_agent1.hip_roof(k, (0, 3.2, 10.1), 5.5, 3.5, 1.4, 3.2, verm, roof, name="tier2"), "temple")
    k.tag(k.cyl("finial", 0.18, 1.4, (0, 3.2, 14.6), gold, seg=12, r2=0.02), "temple")
    # dark sanctum doorway, idol, fire
    k.tag(k.box("door_dark", (2.2, 0.3, 3.2), (0, 0.55, 4.2), k.mat("sanctum_black", (0.005, 0.004, 0.004), 1.0)), "sanctum")
    stone = k.mat("idol_stone", (0.03, 0.03, 0.03), 0.35)
    J = dict(pelvis=(0, 0, 0.55), chest=(0, 0, 0.95), head=(0, 0, 1.25), sL=(0.2, 0, 1.05), eL=(0.35, -0.05, 0.8), hL=(0.3, -0.15, 0.6),
             sR=(-0.2, 0, 1.05), eR=(-0.35, -0.05, 0.8), hR=(-0.3, -0.15, 0.6), pL=(0.12, 0, 0.5), kL=(0.35, -0.2, 0.35),
             fL=(-0.1, -0.25, 0.3), pR=(-0.12, 0, 0.5), kR=(-0.35, -0.2, 0.35), fR=(0.1, -0.25, 0.3))
    idol = A4.figure(k, J, stone, name="idol", s=0.95)
    idol.location = (0, 0.3, 2.65)
    k.tag(idol, "sanctum")
    k.tag(A3.sigil(k, (0, 0.38, 4.25), 0.75, k.emission("idol_halo", (1.0, 0.6, 0.15), 4), face_to=CAM, spokes=16, name="idol_halo"), "sanctum")
    fire_a = k.emission("fire_a", (1.0, 0.45, 0.06), 10)
    fire_b = k.emission("fire_b", (1.0, 0.8, 0.3), 14)
    for i, (x, h) in enumerate([(-1.35, 1.9), (1.35, 1.9), (-0.8, 1.2), (0.8, 1.2)]):
        f = A3.flame_shape(k, f"fire{i}", (0, 0), h, h * 0.4, fire_a if i < 2 else fire_b, phase=i)
        f.location = (x, -0.25, 2.62)
        k.tag(f, "fire")
    k.light("POINT", (0, -0.2, 3.4), color=(1.0, 0.4, 0.08), energy=400, size=0.4)
    k.light("SPOT", (0, -6, 1.2), color=(1.0, 0.35, 0.08), energy=1800, target=(0, 1, 4.5), spot=30)
    # incense smoke
    for i, x in enumerate((-1.3, 1.3)):
        sm = A3.flame_shape(k, f"incense{i}", (0, 0), 3.0, 0.7, k.emission(f"smoke_m{i}", (0.6, 0.55, 0.52), 1.0, alpha=0.6), sway=0.5, phase=i * 2)
        sm.location = (x, -0.3, 4.4)
        sm.visible_shadow = False
        k.tag(sm, "sanctum")
    # concentric glowing arch rings receding down the axis (mirror corridor)
    ring_m = k.emission("arch_ring", (1.0, 0.45, 0.12), 1.8)
    for i in range(6):
        y = -9.0 + i * 1.8
        R = 5.2 - i * 0.35
        k.tag(k.torus(f"ring{i}", R, 0.06, (0, y, 1.0 + i * 0.6), ring_m, rot=(90, 0, 0), seg=96, minor=6), "arches")
        for sx in (-1, 1):
            k.tag(k.pillar((sx * (R - 0.1), y, 0.0), h=1.0 + i * 0.6, r=0.2, m=sand, bands=2, name=f"ap{i}{sx}"), "set")
    # mirrored palms and banyan
    leaf = k.mat("palm_leaf", (0.08, 0.2, 0.06), 0.7)
    for sx in (-1, 1):
        for j, (x, y) in enumerate([(8.5, -9), (10, -3), (9, 2)]):
            A4.palm(k, (sx * x, y, 0.5), h=11 + j, m=leaf, lean=-sx * 6, seed=j, name=f"palm{sx}{j}")
        k.tree((sx * 13, 8, 0), h=14, trunk_r=1.2, canopy_r=8, bark=k.mat("bark", (0.08, 0.06, 0.04), 0.9), leaf=leaf, seed=2, name=f"banyan{sx}")
    k.camera(CAM, (0, 0, 2.6), lens=24)
    k.post(bloom=0.6, vignette=0.35, saturation=1.1, contrast=12)
