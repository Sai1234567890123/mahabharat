"""CON-0237 Narayana on the cosmic ocean: inverted eclipse-rimmed portrait (Dwaraka, Krishna)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Inverted Cosmic Portrait of Narayana under a Solar Eclipse"
CHECKLIST = [
    dict(item="Tight portrait of Krishna/Narayana's face and golden mukut", src="description", tags=["krishna"], min=0.12),
    dict(item="Solar eclipse corona behind the mukut, sitting below the inverted face", src="lighting / style", tags=["eclipse"], min=0.02, where="bottom"),
    dict(item="Vast void of carved obsidian waves around him", src="style atmosphere", tags=["obsidian"], min=0.15),
    dict(item="Tiny floating golden orbital rings", src="style vfx", tags=["orbit_rings"], min=0.002),
    dict(item="Faint volumetric dust rays from the eclipse", src="style vfx", tags=["rays"], min=0.005),
    dict(item="Portrait lens close-up, inverted/tilted celestial framing", src="camera", cam=dict(lens_min=50)),
    dict(item="Eclipse rim light behind the mukut, obsidian shadows across the face, skin sheen", src="lighting", visual=True),
    dict(item="Midnight indigo, antique gold, amber corona, stardust sepia palette", src="lighting palette", visual=True),
]
TARGET_CELL = (4, 3)
VISUAL = {6: "partial: hot amber eclipse rim on mukut and hair, face falls into shadow; skin sheen weak, rays wash the moon disc grey",
          7: "pass: midnight black-indigo void, amber corona, antique gold; obsidian waves read warm bronze like the reel"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.006, 0.02), horizon=(0.02, 0.015, 0.02), strength=1.0, stars=3.0,
                star_color=(1.0, 0.85, 0.6))
    kr = k.hero("krishna", (0, 0, 0), 0, "levitate")
    face = a4.head_point(kr, 0.45)
    crown = a4.head_point(kr, 0.95)
    cam = Vector((0.0, -1.55, face.z - 0.05))
    # eclipse behind and above the mukut: the 180-degree roll puts it below the face in frame
    ec = Vector((0.0, 2.4, face.z + 0.62))
    k.tag(a4.eclipse(k, ec, 0.42, cam, strength=14.0), "eclipse")
    # rim light from the eclipse onto crown, hair and cheeks; faint cold fill
    k.light("AREA", (0, 0.9, crown.z + 0.35), color=(1.0, 0.62, 0.3), energy=120, size=0.6, target=face)
    k.light("POINT", (0.45, 0.5, crown.z + 0.1), color=(1.0, 0.7, 0.35), energy=15, size=0.1)
    k.light("POINT", (-0.45, 0.5, crown.z + 0.1), color=(1.0, 0.7, 0.35), energy=15, size=0.1)
    k.light("AREA", (0.8, -1.4, face.z - 0.6), color=(0.35, 0.42, 0.9), energy=12, size=1.5, target=face)
    # obsidian sculptural waves (glossy dark bronze) filling the void behind and around
    obs = k.mat_noise("obsidian", (0.012, 0.01, 0.012), (0.09, 0.06, 0.035), scale=3.0, rough=0.25, metal=0.85, bump=0.6)
    waves = a4.obsidian_waves(k, (0, 4.8, face.z + 0.3), (3.0, 1.2, 1.8), 22, obs, r=(0.6, 1.6), seed=7)
    waves += a4.obsidian_waves(k, (0, 1.2, face.z - 0.9), (1.4, 0.5, 0.25), 8, obs, r=(0.4, 0.8), seed=31)
    for o in waves:
        k.tag(o, "obsidian")
    k.light("AREA", (0, 3.0, face.z + 2.5), color=(1.0, 0.6, 0.28), energy=700, size=4, target=(0, 5, face.z))
    # golden orbital rings, small and tilted
    gold = k.emission("orbit_gold", (1.0, 0.72, 0.35), 3.0)
    for i, (x, z, R, rx) in enumerate([(-0.4, 0.2, 0.045, 70), (0.45, -0.12, 0.035, 60), (-0.28, -0.3, 0.03, 50), (0.33, 0.3, 0.05, 75)]):
        o = k.torus(f"orbit{i}", R, R * 0.04, (x, 0.35, face.z + z), gold, rot=(rx, 15 * i, 20 * i), seg=64, minor=6)
        o.visible_shadow = False
        k.tag(o, "orbit_rings")
    for o in k.light_rays(ec, (0, -1.0, face.z - 0.3), n=7, length=3.4, spread=22, width=(0.02, 0.08),
                          color=(1.0, 0.68, 0.35), strength=0.25, seed=4):
        k.tag(o, "rays")
    k.tag(k.motes((0, 0.8, face.z), (1.2, 1.5, 0.9), n=90, r=(0.0015, 0.004), color=(1, 0.8, 0.5), strength=3, seed=2), "rays")
    k.camera(cam, (0, 0, face.z + 0.02), lens=55, roll=180 - 12, dof_target=face, fstop=4.0)
    k.post(bloom=0.8, bloom_threshold=0.8, vignette=0.45, contrast=12, saturation=0.9,
           tint=(1.0, 0.85, 0.7, 0.15))
