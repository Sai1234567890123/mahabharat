"""CON-0171 Rakshasa claw insert (STAGING): extreme close-up of a pale clawed hand with crimson-tipped talons tearing
across forest bark, a black ink-crack rift splitting the bark behind it, lime-gold bioluminescent motes, emerald
forest haze; flat graphic 2D fills with atmospheric compositing (Hidimba / rakshasa transformation reference)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Rakshasa Claw Across the Bark"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Clawed pale hand reaching across frame (extreme close-up insert)", src="description / shot_scale", tags=["hand"], min=0.08),
    dict(item="Blood-crimson claw tips", src="palette", tags=["claws"], min=0.004),
    dict(item="Forest bark surface filling the background", src="description", tags=["bark"], min=0.3),
    dict(item="Dark obsidian rift / black ink-crack gash behind the hand", src="description / vfx", tags=["rift"], min=0.02),
    dict(item="Luminous green-gold particles / petal shards", src="vfx_elements / atmosphere", tags=["particles"], min=0.002),
    dict(item="Tight eye-level slightly Dutch insert framing", src="camera_plan", cam=dict(z_min=0.8, z_max=2.2, lens_min=35)),
    dict(item="Sage-green bounce wrapping the forearm, claws into moody dark-crimson shadow, emerald rim", src="lighting", visual=True),
    dict(item="Flat graphic 2D fills with ink lines and misty atmospheric composite; sage/celadon, pine charcoal, off-white, crimson", src="art_style / palette", visual=True),
]
VISUAL = {6: "partial: sage-green wash on the forearm and crimson talons hooked down into shadow, emerald rim; the talons read stiff, more mannequin than expressive tie-down anatomy",
          7: "partial: flat posterized fills, ink edges and green haze give a graphic 2D read in sage/pine/off-white/crimson, but the bark posterizes into abstract green islands rather than readable bark grain"}
CAM = (0.05, -1.7, 1.5)


def hand(k, skin, claw, s=1.0, blush=None):
    """pale hand + forearm reaching toward -X, fingers curled toward +Y (into the bark); returns (hand parts, claws)"""
    H = [k.cyl("forearm", 0.075 * s, 1.0 * s, (0, 0, 0), skin, seg=16, r2=0.06 * s, rot=(0, -90, 0)),
         k.sphere("palm", 0.1 * s, (-1.05 * s, 0, 0), skin, seg=16, scale=(1.1, 0.55, 1.0))]
    C = []
    for i, (dz, spread, L) in enumerate(((0.075, 12, 1.0), (0.025, 4, 1.1), (-0.025, -4, 1.05), (-0.07, -12, 0.85))):
        a = math.radians(180 + spread)
        p = [-1.12 * s, 0.0, dz * s]
        for j, (seg, curl) in enumerate(((0.07, 18), (0.055, 50), (0.05, 72))):
            d = (math.cos(a), 0.15, -math.sin(math.radians(curl)) * 0.9 + math.sin(a) * 0.3)
            n = math.sqrt(sum(c * c for c in d))
            d = tuple(c / n for c in d)
            q = [p[t] + d[t] * seg * L * s for t in range(3)]
            mid = [(p[t] + q[t]) / 2 for t in range(3)]
            o = k.cyl(f"finger{i}_{j}", (0.02 - j * 0.003) * s, seg * L * s, (0, 0, 0), (skin, blush or skin, claw)[j], seg=8)
            o.location = mid
            o.location.z -= seg * L * s / 2 * 0
            from mathutils import Vector
            o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
            o.location = [mid[t] - d[t] * seg * L * s / 2 for t in range(3)]
            (H if j < 2 else C).append(o)
            p = q
        tip = k.cyl(f"claw{i}", 0.02 * s, 0.12 * s, (0, 0, 0), claw, seg=8, r2=0.001)
        from mathutils import Vector
        dd = Vector((math.cos(a) * 0.4, 0.2, -0.9)).normalized()
        tip.rotation_euler = dd.to_track_quat("Z", "Y").to_euler()
        tip.location = p
        C.append(tip)
    th = k.cyl("thumb", 0.024 * s, 0.13 * s, (-1.0 * s, -0.02 * s, -0.08 * s), skin, seg=8, rot=(30, -120, 0))
    H.append(th)
    C.append(k.cyl("thumb_claw", 0.014 * s, 0.06 * s, (-1.08 * s, 0.0, -0.14 * s), claw, seg=8, r2=0.001, rot=(40, -140, 0)))
    return H, C


def build(k):
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.04, 0.12, 0.08), horizon=(0.25, 0.4, 0.3), ground=(0.04, 0.08, 0.05), strength=1.0)
    k.sun(azimuth=150, elevation=40, color=(0.6, 0.85, 0.65), strength=3.5, angle=8)        # overcast sage wash
    bark = k.mat_noise("pine_bark", (0.1, 0.13, 0.09), (0.24, 0.29, 0.2), scale=1.2, rough=0.9, bump=1.0, detail=3)
    trunk = k.cyl("trunk", 2.0, 8.0, (0, 2.35, -2), bark, seg=48)
    k.tag(trunk, "bark")
    k.tag(k.cyl("trunk_b", 1.4, 8.0, (-3.6, 7.0, -2), bark, seg=32), "bark")
    k.tag(k.cyl("trunk_c", 1.2, 8.0, (3.4, 9.0, -2), bark, seg=32), "bark")
    # black ink-crack rift splitting the bark (jagged ribbon just above the surface)
    ink = k.emission("obsidian_ink", (0.0, 0.0, 0.0), 0.0)
    rift = k.mat("rift", (0.005, 0.004, 0.006), 0.4)
    R = [k.ribbon("rift_main", [(-0.55, 0.32, 2.15), (-0.3, 0.32, 1.85), (-0.38, 0.32, 1.6), (-0.1, 0.32, 1.35),
                                (-0.2, 0.32, 1.05), (0.05, 0.32, 0.8)], [0.02, 0.09, 0.14, 0.12, 0.08, 0.02], rift, up=(0, -1, 0))]
    for i, pts in enumerate(([(-0.38, 0.33, 1.6), (-0.6, 0.33, 1.5), (-0.75, 0.33, 1.55)],
                             [(-0.1, 0.33, 1.35), (0.15, 0.33, 1.42), (0.3, 0.33, 1.38)],
                             [(-0.2, 0.33, 1.05), (-0.45, 0.33, 0.95)])):
        R.append(k.ribbon(f"rift_branch{i}", pts, [0.04, 0.02, 0.004], rift, up=(0, -1, 0)))
    for o in R:
        k.tag(o, "rift")
    # the clawed hand, reaching from right to left across the bark, claws hooked into it
    skin = k.mat("pale_skin", (0.85, 0.82, 0.76), 0.55)
    claw = k.mat("crimson_claw", (0.45, 0.01, 0.02), 0.3, spec=0.7)
    H, C = hand(k, skin, claw, s=1.05, blush=k.mat("blush", (0.75, 0.32, 0.3), 0.5))
    hr = k.join(H, "hand")
    cr = k.join(C, "claws")
    for o in (hr, cr):
        o.location = (1.2, 0.12, 1.55)
        o.rotation_euler = (0, math.radians(-12), math.radians(-8))
    k.tag(hr, "hand")
    k.tag(cr, "claws")
    # lime-gold bioluminescent motes and crimson petal shards bursting off the tear
    P = [k.motes((-0.25, 0.1, 1.5), (0.6, 0.15, 0.6), n=50, r=(0.003, 0.008), color=(0.7, 1.0, 0.25), strength=14, seed=2,
                 name="biolum"),
         k.motes((-0.3, 0.05, 1.6), (0.35, 0.1, 0.35), n=10, r=(0.006, 0.01), color=(0.9, 0.08, 0.06), strength=3, seed=7,
                 name="shards")]
    for o in P:
        k.tag(o, "particles")
    k.light("AREA", (-0.6, -0.8, 0.6), color=(0.55, 0.8, 0.6), energy=40, size=1.5, target=(0.3, 0.1, 1.4))    # sage bounce
    k.light("AREA", (0.8, 1.0, 2.6), color=(0.2, 1.0, 0.5), energy=60, size=0.6, target=(0.2, 0.1, 1.5))      # emerald rim
    k.light("POINT", (-0.25, 0.25, 1.5), color=(0.6, 1.0, 0.3), energy=4, size=0.1)                          # rift glow
    k.camera(CAM, (0.05, 0.3, 1.5), lens=40, roll=8)
    k.post(mist=(3, 12, (0.25, 0.42, 0.32), 0.5), bloom=0.7, bloom_threshold=0.8, posterize=12, ink=0.8,
           ink_color=(0.02, 0.04, 0.03), vignette=0.35, saturation=1.1, contrast=8)
