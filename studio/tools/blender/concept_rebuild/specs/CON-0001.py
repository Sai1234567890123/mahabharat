"""CON-0001 Low-Angle Horse Chariot Surge Behind Wheel (EP01 A05/A16, Kurukshetra)."""
import math
TITLE = "Low-Angle Horse Chariot Surge Behind Wheel"
CHECKLIST = [
    dict(item="Spoked gold chariot wheel looming in the near foreground", src="description", tags=["chariot"], min=0.12, where="right"),
    dict(item="Surging horse team ahead of the chariot", src="description / animation", tags=["horses"], min=0.02),
    dict(item="Braced warrior (charioteer + archer) on the chariot", src="description / animation", tags=["warriors"], min=0.01),
    dict(item="Ground-level 18 mm camera tilted up into the sky", src="camera", cam=dict(lens_max=20, z_max=0.8, pitch_min=8)),
    dict(item="Bright dusty sky fills the upper frame", src="description", visual=True),
    dict(item="Warm low-sun backlight with blue shadow fill", src="lighting", visual=True),
    dict(item="2D dust kick and wood-splinter streaks", src="vfx", tags=["dust", "splinters"], min=0.003),
]
TARGET_CELL = None
VISUAL = {4: "partial: warm dusty sky fills the upper half, but pale; the low sun still reads as a soft flat disc", 5: "partial: warm low backlight rims horses, wheel and Karna; blue shadow fill is weak"}
# a2 fix pass (13 Dec): camera moved to (4, 2, 0.75) so Karna and Shalya clear the deck rail (warriors 0.007 -> 0.014),
# smaller sun glow. Preview: auto 5/5, gate pass.


def build(k):
    import horse_gaits, karna_chariot
    from mathutils import Vector
    sc = k.render_setup(samples=20, style="3d", exposure=0.0)
    ch, shalya, team, karna, bow = karna_chariot.build(rigged=True, reins_on=True, coat="white", with_bow=True)
    for i, n in enumerate(team["rigs"]):
        import bpy
        horse_gaits.pose(bpy.data.objects[n], "gallop", 0.18, phase=0.07 * i)
    k.tag(ch, "chariot")
    import bpy
    for n in team["rigs"]:
        k.tag(bpy.data.objects[n], "horses")
    k.tag(shalya.rig, "warriors"); k.tag(karna.rig, "warriors")
    if bow:
        k.tag(bow.obj, "warriors")
    k.ground(c1=(0.42, 0.3, 0.18), c2=(0.62, 0.47, 0.3), scale=0.8)
    # sky: bright dusty, sun low behind the team (backlight)
    sun_dir = Vector((0.1, -1.0, 0.18)).normalized()
    k.world_sky(zenith=(0.18, 0.3, 0.55), horizon=(0.95, 0.66, 0.38), ground=(0.4, 0.3, 0.2), strength=0.8,
                sun_dir=sun_dir, sun_color=(1.0, 0.75, 0.4), sun_glow=12.0, glow_size=0.003)
    k.sun(azimuth=180 + 6, elevation=10, color=(1.0, 0.72, 0.42), strength=5.0)
    k.light("AREA", (6, 6, 3), color=(0.45, 0.6, 1.0), energy=1500, size=8, target=(0, -2, 1.5))   # blue fill
    dust = k.dust_kick((-0.5, -5.0, 0.5), (2.2, 1.6, 0.4), n=22, color=(0.85, 0.66, 0.45), density=1.2, seed=3)
    for o in dust:
        k.tag(o, "dust")
    wood_l = k.emission("splinter", (1.0, 0.8, 0.5), 3.0)
    sp = []
    import random
    rnd = random.Random(5)
    for i in range(30):
        p0 = Vector((rnd.uniform(0.5, 2.4), rnd.uniform(-2.5, 0.5), rnd.uniform(0.2, 1.6)))
        p1 = p0 + Vector((rnd.uniform(0.15, 0.4), rnd.uniform(0.1, 0.35), rnd.uniform(-0.05, 0.25)))
        sp.append(k.ribbon(f"splinter{i}", [p0, p1], [0.05, 0.0], wood_l, up=(1, 1, 0)))
    for o in sp:
        k.tag(o, "splinters")
    k.camera((4.0, 2.0, 0.75), (-0.5, -5.0, 3.0), lens=18)   # a2: wider/higher so Karna + Shalya clear the deck rail
    k.post(mist=(10, 120, (0.95, 0.7, 0.45), 0.22), bloom=0.6, bloom_threshold=0.9, vignette=0.35)
