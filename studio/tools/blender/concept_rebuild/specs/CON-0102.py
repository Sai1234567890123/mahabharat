"""CON-0102 Kaliya: tiny Krishna, a point of cyan divine light, faces the colossal many-hooded serpent Kaliya rising out of
a churning dark river under a stormy sky. Dramatic low angle looking up at the towering hoods and crashing spray; deep
storm-teal, midnight blue, luminous cyan, dark slate water. Serpent built from primitives (no kit naga)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Tiny Krishna Before the Colossal Kaliya"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal many-hooded serpent towering over the frame", src="original_shot_description", tags=["kaliya"], min=0.12),
    dict(item="Tiny Krishna, extreme scale contrast", src="original_shot_description", tags=["krishna"], min=0.002),
    dict(item="Glowing cyan divine aura round Krishna", src="lighting_plan / story_purpose", tags=["aura"], min=0.004),
    dict(item="Churning turbulent dark river", src="vfx_requirements / required_assets", tags=["water"], min=0.12),
    dict(item="Heavy spray and crashing waves", src="vfx_requirements", tags=["spray"], min=0.03),
    dict(item="Dark stormy overcast sky", src="lighting_plan", tags=["clouds"], min=0.1),
    dict(item="Dramatic low angle looking up at the hoods", src="camera_plan", cam=dict(z_max=2.0, pitch_min=8)),
    dict(item="Deep storm-teal, midnight blue, luminous cyan, dark slate water", src="lighting_plan palette", visual=True),
]
VISUAL = {7: "pass: deep storm-teal sky, midnight-blue cloud masses, luminous cyan aura and dark slate water; partial on form: the primitive serpent necks are flat glowing ribbons and the hoods round blobs, so Kaliya reads more stylised than menacing, and the river is only lightly churned"}


def build(k):
    import bpy
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(5)
    k.render_setup(samples=20, style="3d", exposure=0.2)
    k.world_sky(zenith=(0.02, 0.05, 0.08), horizon=(0.08, 0.16, 0.2), ground=(0.02, 0.03, 0.04), strength=1.0)
    k.sun(azimuth=200, elevation=30, color=(0.6, 0.8, 1.0), strength=1.2, angle=4)
    # churning river: displaced dark slate water
    wm = k.mat("river", (0.03, 0.07, 0.09), rough=0.08, spec=0.6)
    w = k.plane("river", 300, 300, (0, 100, 0), wm)
    sub = w.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 7
    tex = bpy.data.textures.new("waves", "CLOUDS"); tex.noise_scale = 1.6; tex.noise_depth = 3
    d = w.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = 0.9
    k.tag(w, "water")
    # Kaliya: five necks rising from the river, each ending in a flared hood, dark teal scales
    sm = k.mat_noise("kaliya_m", (0.02, 0.08, 0.09), (0.05, 0.16, 0.16), scale=6, rough=0.35, bump=0.5)
    belly = k.mat("kaliya_belly", (0.2, 0.25, 0.18), rough=0.5)
    eye = k.emission("kaliya_eye", (0.4, 1.0, 0.9), 40)
    P = []
    for i, (x, hgt, lean) in enumerate(((-7, 20, -0.25), (-3.5, 25, -0.1), (0, 28, 0.0), (3.5, 25, 0.1), (7, 20, 0.25))):
        base = Vector((x * 0.6, 22, -0.5))
        top = Vector((x, 20 + abs(x) * 0.2, hgt))
        mid = (base + top) / 2 + Vector((lean * 6, -3, 0))
        pts = A.bezier(base, mid, top, n=16)
        P.append(k.ribbon(f"neck{i}", pts, [2.2 - 0.9 * j / 16 for j in range(17)], sm, up=(0, 1, 0)))
        hood = k.sphere(f"hood{i}", 1.0, tuple(top + Vector((0, -0.3, 1.0))), sm, seg=20, scale=(3.0, 0.7, 3.4))
        P.append(hood)
        P.append(k.sphere(f"hb{i}", 1.0, tuple(top + Vector((0, -0.85, 0.6))), belly, seg=16, scale=(1.6, 0.25, 2.4)))
        head = k.sphere(f"head{i}", 1.0, tuple(top + Vector((0, -1.6, -0.4))), sm, seg=16, scale=(1.0, 1.6, 0.7))
        P.append(head)
        for s in (-1, 1):
            P.append(k.sphere(f"eye{i}{s}", 0.18, tuple(top + Vector((0.55 * s, -2.4, -0.2))), eye, seg=8))
    kal = k.join(P, "kaliya"); k.tag(kal, "kaliya")
    # coils breaking the surface
    for j, (x, y) in enumerate(((-12, 18), (11, 16), (-5, 12))):
        k.tag(k.torus(f"coil{j}", 2.6, 0.9, (x, y, -0.6), sm, rot=(90, 0, rnd.uniform(-30, 30)), seg=40, minor=12), "kaliya")
    # tiny Krishna standing on the water before the serpent, ringed in cyan light
    k.hero("krishna", (0.4, 3.0, 0.25), face=180, pose_name="mudra", scale=1.0)
    aura = k.halo((0.4, 3.6, 1.2), 1.1, color=(0.3, 0.95, 1.0), strength=7, face_to=(0.5, -8, 1.2), rings=2, rays=10, name="aura")
    k.tag(aura, "aura")
    k.light("POINT", (0.4, 1.5, 1.6), color=(0.3, 0.9, 1.0), energy=4000, size=1.0)
    k.light("AREA", (0, 10, 6), color=(0.25, 0.8, 1.0), energy=5000, size=8, target=(0, 20, 18))
    # spray and crashing waves round the serpent's base and Krishna
    k.tag(A.solid_clouds((0, 18, 0.6), (14, 2.5, 0.4), n=22, r=(1.2, 2.4), c1=(0.35, 0.5, 0.55), c2=(0.7, 0.85, 0.9), seed=3, emit=0.4,
                         name="spray"), "spray")
    k.tag(k.motes((0, 10, 4), (14, 8, 4), n=500, r=(0.02, 0.06), color=(0.7, 0.95, 1.0), strength=3, seed=7, name="droplets"), "spray")
    # storm sky
    k.tag(A.solid_clouds((0, 90, 45), (80, 10, 14), n=24, r=(10, 18), c1=(0.03, 0.06, 0.08), c2=(0.1, 0.16, 0.2), seed=2, emit=0.3,
                         name="storm"), "clouds")
    k.camera((0.6, -5.0, 1.3), (0.2, 18, 8.5), lens=20)
    k.post(mist=(20, 100, (0.05, 0.12, 0.15), 0.4), bloom=0.7, saturation=1.1, contrast=10, vignette=0.35)
