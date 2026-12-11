"""CON-0114 Arjuna/Karna 3D Character Sculpt & Blender #noai Lookdev Showcase: Close/medium-close sculptural
study of warrior torso, draped yajnopavita (sacred thread), and luminous molten-gold Gandiva bow against deep
obsidian chiaroscuro darkness with star-flare sparkles."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "3D Character Sculpt and Sacred-Thread Chiaroscuro Lookdev"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sculpted warrior torso and anatomy in chiaroscuro bronze-amber light", src="description / style", tags=["hero"], min=0.06),
    dict(item="Draped yajnopavita (sacred thread) across chest", src="animation_requirements / story_purpose", tags=["sacred_thread"], min=0.002),
    dict(item="Luminous molten-gold bow arc and arrow", src="style vfx_elements", tags=["bow"], min=0.006),
    dict(item="Bright star-flare golden sparkles near bow and torso", src="style vfx_elements", tags=["sparkles"], min=0.001),
    dict(item="Dark basalt turntable plinth grounding the sculpt", src="camera_plan", tags=["plinth"], min=0.03),
    dict(item="Medium-close portrait/torso framing", src="camera_angle", cam=dict(lens_min=38, z_min=1.0, z_max=1.7)),
    dict(item="Sculptural warm bronze-amber key/rim light on deep obsidian dark background", src="lighting / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.15)
    k.world_sky(zenith=(0.02, 0.018, 0.022), horizon=(0.055, 0.035, 0.024), ground=(0.015, 0.012, 0.015), strength=0.8)

    k.ground(size=100, c1=(0.025, 0.022, 0.024), c2=(0.045, 0.038, 0.035), scale=0.4, rough=0.6, bump=0.15)

    # Dark basalt turntable pedestal
    plinth_m = k.mat_noise("basalt_plinth", (0.04, 0.035, 0.038), (0.09, 0.08, 0.082), scale=1.2, rough=0.35, bump=0.2)
    pl1 = k.cyl("plinth_base", 1.35, 0.35, (0, 0, -0.35), plinth_m, seg=48)
    pl2 = k.cyl("plinth_top", 1.15, 0.12, (0, 0, -0.06), plinth_m, seg=48)
    for o in (pl1, pl2):
        k.tag(o, "plinth")

    # Hero in three-quarter bow-draw torso reveal
    h = k.hero("arjuna", (0.0, 0.0, 0.06), face=-45, pose_name="bow_full_draw", scale=1.0, tag_name="hero")

    # Sacred thread (yajnopavita) draped across chest from left shoulder to right hip
    thread_m = k.mat("yajnopavita", (0.94, 0.88, 0.72), rough=0.35, emit=(1.0, 0.86, 0.55), emit_strength=0.6)
    yt = k.ribbon("sacred_thread",
                  [(-0.08, -0.14, 1.54), (-0.11, -0.17, 1.38), (-0.14, -0.15, 1.22), (-0.16, -0.05, 1.05)],
                  [0.022, 0.024, 0.022, 0.018], thread_m, up=(0, 1, 0))
    k.tag(yt, "sacred_thread")

    # Luminous molten-gold Gandiva bow & arrow
    L, _ = A.hand_pos(h, "L")
    R, _ = A.hand_pos(h, "R")
    d = (L - R).normalized()
    yaw = math.degrees(math.atan2(-d.y, -d.x))
    gold_glow = k.mat("molten_bow", (1.0, 0.75, 0.22), rough=0.2, metal=0.9, emit=(1.0, 0.72, 0.18), emit_strength=5.5)
    str_glow = k.emission("bowstring_glow", (1.0, 0.9, 0.5), 10.0)
    bw = k.bow(tuple(L), h=1.65, m=gold_glow, string_m=str_glow, rot=(0, 0, yaw),
               draw=max(0.1, (R - L).length - 0.1), name="molten_gandiva")
    arr = k.arrow(tuple(R), tuple(L + d * 0.35), r=0.012, m=gold_glow, head_m=str_glow, name="gold_arrow")
    for o in (bw, arr):
        k.tag(o, "bow")

    # Star-flare golden sparkles around bow & arrow shaft
    sp = k.motes(tuple(L), (0.55, 0.45, 0.75), n=85, r=(0.008, 0.02), color=(1.0, 0.86, 0.38), strength=18, seed=114, name="sparkles")
    k.tag(sp, "sparkles")

    # Sculptural chiaroscuro rim & key lighting
    k.light("SPOT", (2.2, 1.8, 2.4), color=(1.0, 0.68, 0.26), energy=1400, size=0.4, target=(0, 0, 1.38), spot=40)
    k.light("AREA", (-2.0, -1.8, 2.0), color=(1.0, 0.8, 0.52), energy=190, size=1.3, target=(0, 0, 1.35))
    k.light("AREA", (2.4, -1.4, 1.3), color=(0.35, 0.48, 0.75), energy=40, size=1.5, target=(0, 0, 1.3))

    k.camera((-0.75, -2.65, 1.32), (0.05, 0.0, 1.36), lens=45)
    k.post(bloom=0.75, contrast=10, saturation=1.08, vignette=0.3)
