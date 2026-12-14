"""CON-0145 Elemental astra clash (Varunastra tidal wave vs Parvatastra/Bhumiastra earth-giant) & colossal-vs-human
scale. Photorealistic dark-fantasy CGI: extreme wide bird's-eye clash of a colossal sandstone earth-giant fist
slamming from left into a swirling abyssal ocean whirlpool vortex on right with a golden-shielded warrior at center."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Elemental Astra Clash: Earth Colossus Fist vs Ocean Vortex"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal sandstone earth-giant fist and forearm slamming in from the left", src="original_shot_description / style", tags=["earth_giant"], min=0.10, where="left"),
    dict(item="Swirling abyssal ocean whirlpool vortex and helical cyan water waves on right", src="original_shot_description / vfx_elements", tags=["ocean_vortex"], min=0.14, where="right"),
    dict(item="Human-scale warrior with glowing golden rune shield at impact center", src="story_purpose / vfx_elements", tags=["hero"], min=0.004),
    dict(item="Desert sandstone floor colliding with abyssal ocean waters", src="style palette / lighting", tags=["ground"], min=0.10),
    dict(item="Extreme wide top-down bird's-eye aerial clash framing", src="camera_plan / original_shot_description", cam=dict(lens_max=30, z_min=12.0, pitch_max=-35.0)),
    dict(item="Split-temperature lighting: warm desert sandstone gold vs abyssal navy and electric cyan", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: 'partial: the split reads at thumbnail size: hard warm sun and long monument shadows on an ochre carved plaza (left) against an abyssal navy whirlpool with cyan and white foam spirals (right), a lumpy sandstone colossus forearm and fist striking the vortex edge, the warrior a tiny figure in a gold rune circle; the vortex spirals are too regular (graphic rings), its core shows a soft cyan glow blob, the sand is more saturated yellow than sandstone, and the paving grid is very even',
}


def build(k):
    import random
    import bpy
    from mathutils import Matrix, Vector
    import _agent2 as A
    import _agent5 as a5
    rnd = random.Random(145)

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.1, 0.2, 0.32), horizon=(0.4, 0.46, 0.52), ground=(0.06, 0.1, 0.14), strength=0.6)
    k.sun(azimuth=-80, elevation=30, color=(1.0, 0.82, 0.55), strength=3.4, angle=1.2)

    # carved sandstone desert floor (left) ending in a cliff edge over the ocean at x = 1
    sand_m = k.mat_noise("desert_stone", (0.46, 0.3, 0.13), (0.66, 0.46, 0.22), scale=0.25, rough=0.85, bump=0.5)
    floor = k.box("sand_floor", (60.0, 90.0, 6.0), (-29.0, 5.0, -3.0), sand_m)
    k.tag(floor, "ground")
    seam_m = k.mat("paving_seam", (0.3, 0.19, 0.08), rough=0.9)
    for i in range(9):                 # carved paving grooves of a buried plaza
        k.tag(k.box(f"seam_x{i}", (0.18, 22.0, 0.04), (-21.0 + i * 2.6, -4.0, 0.01), seam_m), "ground")
        k.tag(k.box(f"seam_y{i}", (21.0, 0.18, 0.04), (-11.0, -14.0 + i * 2.6, 0.01), seam_m), "ground")
    ruin_m = k.mat_noise("ruin_stone", (0.4, 0.27, 0.13), (0.58, 0.41, 0.21), scale=0.8, rough=0.85, bump=0.6)
    for i, (x, y) in enumerate([(-14, -6), (-9, -11), (-19, 2), (-4, -9), (-16, -13), (-6, 12), (-12, 16)]):
        o = a5.monolith(k, f"ruin{i}", (x, y, -0.2), rnd.uniform(1.5, 4.5), rnd.uniform(0.9, 1.6), ruin_m, seed=300 + i,
                        sides=4, taper=0.85, rings=3, jitter=0.08, disp=0)
        o.rotation_euler.z = math.radians(rnd.uniform(0, 90))
        k.tag(o, "ground")

    # abyssal ocean whirlpool (right): one funnel mesh, foam and cyan spirals riding it
    VC, R, D = (15.0, 3.0, -0.5), 30.0, 9.0
    abyss_m = k.mat_noise("abyss_ocean", (0.006, 0.03, 0.07), (0.02, 0.11, 0.19), scale=0.25, rough=0.1, bump=0.35)
    OV = [a5.whirlpool(k, "vortex", VC, R, D, abyss_m, rings=48, segs=120, twist=3.0, seed=145)]
    foam_m = k.emission("sea_foam", (0.8, 0.92, 0.98), 0.9)
    cyan_m = k.emission("cyan_current", (0.12, 0.75, 1.0), 2.0)
    for w in range(5):
        pts = a5.spiral_pts(VC, 17.0 - w * 0.8, D * (17.0 - w * 0.8) / R * 1.6, turns=1.3 + 0.15 * w, n=44, phase=w * 0.9,
                            r_in=1.0, lift=0.2, twist=3.0)
        n = len(pts)
        wid = [(1.3 if w % 2 else 0.35) * (1 - i / n) * rnd.uniform(0.4, 1.3) + 0.05 for i in range(n)]
        OV.append(k.ribbon(f"helix_{w}", pts, wid, cyan_m if w % 2 else foam_m, up=(0, 0, 1)))
    foam_line = [(1.2 + rnd.uniform(0, 0.6), y, -0.35) for y in range(-20, 26, 2)]
    OV.append(k.ribbon("shore_foam", foam_line, [rnd.uniform(0.6, 1.2) for _ in foam_line], foam_m, up=(0, 0, 1)))
    for o in OV:
        o.visible_shadow = o.name == "vortex"
        k.tag(o, "ocean_vortex")
    core = k.light("POINT", (VC[0], VC[1], VC[2] - D + 1.0), color=(0.15, 0.8, 1.0), energy=2500, size=2.0)
    core.visible_camera = False
    k.light("POINT", (16.0, 2.0, 5.0), color=(0.2, 0.7, 1.0), energy=1800, size=3.0).visible_camera = False

    # colossal sandstone earth-giant forearm rising out of the sand, fist slamming into the vortex edge
    rock_m = k.mat_noise("earth_colossus", (0.24, 0.15, 0.07), (0.52, 0.36, 0.17), scale=0.9, rough=0.9, bump=1.0)

    def lump(name, r, loc, sc, seed):
        o = k.sphere(name, r, (0, 0, 0), rock_m, seg=18)
        o.data.transform(Matrix.Diagonal((*sc, 1.0)))
        o.location = loc
        k.displace(o, r * 0.18, r * 0.5, seed)
        return o
    EG = []
    base, wrist = Vector((-30.0, 16.0, -2.0)), Vector((-1.5, 7.0, 3.2))
    arm_o = a5.monolith(k, "giant_forearm", (0, 0, 0), (wrist - base).length, 3.6, rock_m, seed=145, sides=9, taper=0.72,
                        rings=9, jitter=0.2, disp=0.12)
    arm_o.rotation_mode = "QUATERNION"
    arm_o.rotation_quaternion = (wrist - base).to_track_quat("Z", "Y")
    arm_o.location = base
    EG.append(arm_o)
    for i in range(9):                 # boulder plates and broken slabs crusting the forearm
        t = 0.15 + 0.09 * i
        p = base.lerp(wrist, t) + Vector((rnd.uniform(-1.2, 1.2), rnd.uniform(-1.6, 1.6), 2.6 * (1 - 0.3 * t)))
        EG.append(lump(f"arm_plate{i}", rnd.uniform(1.1, 1.8), p, (1.3, 1.0, 0.55), 40 + i))
    fc = Vector((1.6, 6.2, 2.6))
    EG.append(lump("giant_fist", 2.9, fc, (1.15, 1.0, 0.85), 1))
    for f in range(4):                 # knuckle row along the leading edge, thumb wrapped underneath
        EG.append(lump(f"knuckle_{f}", 1.05, (fc.x + 2.4, fc.y - 2.1 + f * 1.4, fc.z + 0.6), (1.0, 0.85, 0.9), 10 + f))
    EG.append(lump("thumb", 0.95, (fc.x + 1.0, fc.y - 2.9, fc.z - 0.6), (1.6, 0.8, 0.8), 20))
    plume = A.solid_clouds((-2.0, 8.0, 0.6), (4.5, 3.5, 0.8), n=12, r=(1.0, 2.4), c1=(0.5, 0.36, 0.18), c2=(0.72, 0.55, 0.32),
                           seed=145, emit=0.12, name="sand_plume")
    EG.append(plume)
    for o in EG:
        k.tag(o, "earth_giant")
    spray = A.solid_clouds((5.2, 6.0, 0.8), (2.2, 3.4, 0.9), n=11, r=(0.6, 1.5), c1=(0.62, 0.78, 0.86), c2=(0.9, 0.97, 1.0),
                           seed=146, emit=0.35, name="impact_spray")
    k.tag(spray, "ocean_vortex")

    # human-scale warrior braced between the two forces inside a golden rune circle
    HP = (-1.6, -3.0, 0.0)
    h = k.hero("arjuna", HP, face=90, pose_name="braced", scale=1.0, tag_name="hero")
    gold_m = k.emission("rune_gold", (1.0, 0.72, 0.25), 2.6)
    RS = [k.torus("rune_outer", 3.2, 0.1, (HP[0], HP[1], 0.06), gold_m, seg=72, minor=6),
          k.torus("rune_inner", 2.4, 0.06, (HP[0], HP[1], 0.06), gold_m, seg=72, minor=6)]
    for i in range(16):
        a = 2 * math.pi * i / 16
        RS.append(k.box(f"rune_tick{i}", (0.6, 0.12, 0.03), (HP[0] + 2.8 * math.cos(a), HP[1] + 2.8 * math.sin(a), 0.05), gold_m,
                        rot=(0, 0, math.degrees(a))))
    for o in RS:
        o.visible_shadow = False
        k.tag(o, "hero")
    k.light("POINT", (HP[0], HP[1], 2.5), color=(1.0, 0.75, 0.3), energy=400, size=0.6).visible_camera = False

    k.camera((0.5, -17.0, 34.0), (2.0, 3.0, 0.0), lens=28)
    k.post(bloom=0.35, contrast=10, saturation=1.1, vignette=0.25)
