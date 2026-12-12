"""CON-0071 Noise-Driven Bounce Light Sync: Karna crouched low in a frost-dusted night lane of the Kurukshetra camp,
Vijaya's energy discharging as jagged neon-green lightning cards from his raised hand, a green point light at the grip
washing his armour, drifting snow/ash cards in the dark. Low-angle locked hero shot."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Noise-Driven Bounce Light Sync"
TARGET_CELL = (2, 0)
CHECKLIST = [
    dict(item="Hero rig crouched centre frame (Karna)", src="required_assets / shot_scale", tags=["karna"], min=0.05),
    dict(item="Jagged neon-green lightning energy cards from the grip", src="animation / vfx", tags=["lightning"], min=0.01),
    dict(item="Drifting snow / spark video cards", src="animation / vfx", tags=["snow"], min=0.0015),
    dict(item="Night camp lane set behind (tents, cart, wall)", src="atmosphere", tags=["set"], min=0.08),
    dict(item="Low-angle locked hero shot", src="camera_plan / camera_angle", cam=dict(z_max=1.0, pitch_min=3, lens_max=40)),
    dict(item="Scene lit almost entirely by the green emissive light wrapping onto armour", src="lighting", visual=True),
    dict(item="Charcoal / slate / snow-white / neon-green palette, heavy green bloom", src="palette / vfx", visual=True),
]
VISUAL = {5: "pass: dark lane lit mostly by the green grip light; armour and face catch green wrap", 6: "partial: charcoal/slate/green with bloom and snow flecks; ground reads slate not snow-white, no real snow drifts"}


def build(k):
    import _s1 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.025, 0.035), horizon=(0.08, 0.09, 0.1), ground=(0.03, 0.03, 0.03), strength=0.6)
    snowg = k.mat_noise("snow_ground", (0.35, 0.37, 0.4), (0.12, 0.13, 0.15), scale=1.5, rough=0.8, bump=0.5)
    g = k.plane("Ground", 200, 200, (0, 0, 0), snowg)
    k.tag(g, "ground")
    # lane set: tents left/right, a cart, a stone wall at the back
    slate = k.mat_noise("slate", (0.08, 0.085, 0.09), (0.16, 0.16, 0.17), scale=2, rough=0.9, bump=0.4)
    set_objs = [k.kit("krk_war_tent", (-7.5, 9, 0), face=30, scale=1.0, m=slate),
                k.kit("krk_war_tent", (8.0, 10, 0), face=-30, scale=1.0, m=slate),
                k.kit("krk_war_drum_cart", (3.2, 3.5, 0), face=-70, scale=1.0, m=slate),
                k.box("wall", (30, 0.8, 4.5), (0, 14, 2.25), slate)]
    for i, x in enumerate((-3, 0.5, 4)):
        set_objs.append(k.pillar((x, 12.5, 0), h=6.5, r=0.18, m=slate, bands=2, name=f"post{i}"))
    for o in set_objs:
        S.tag_all(o, "set")
    # hero: Karna crouched, right hand raised charging
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="crouch_power")
    from moves import arm
    arm(h, "R", (0.6, -0.2, 0.75), (0.5, -0.2, 0.85), (0.4, -0.2, 0.9)); import bpy; h.key_all(bpy.context.scene.frame_current)
    hp = S.hand_pos(h, "R")
    green = (0.25, 1.0, 0.25)
    k.light("POINT", tuple(hp + Vector((0, -0.25, 0.1))), color=green, energy=220, size=0.2)
    k.light("POINT", (0.3, -1.2, 0.3), color=green, energy=60, size=0.5)
    k.light("AREA", (-3, 4, 5), color=(0.5, 0.6, 0.75), energy=300, size=4, target=(0, 0, 1))   # cool rim
    # lightning: from the hand up into the sky and sideways
    bolts = []
    bolts += S.glow_bolt(hp, hp + Vector((1.6, 0.6, 3.6)), color=green, strength=25, width=0.05, amp=0.35, seed=1, name="bolt0")
    bolts += S.glow_bolt(hp, hp + Vector((-2.2, 0.8, 2.4)), color=green, strength=25, width=0.04, amp=0.3, seed=2, name="bolt1")
    bolts += S.glow_bolt(hp + Vector((0, 0, 0.1)), hp + Vector((0.4, 1.5, 4.5)), color=green, strength=22, width=0.04, amp=0.4,
                         seed=3, name="bolt2")
    glow = k.sphere("grip_glow", 0.13, tuple(hp), k.glow_falloff("grip_glow_m", (0.5, 1.0, 0.4), 12, 1.2))
    bolts.append(glow)
    S.tag_all(bolts, "lightning")
    sparks = S.streaks(tuple(hp), (0.6, 0.4, 0.6), n=40, dirn=(0.3, -0.5, 0.6), length=(0.05, 0.25), width=(0.01, 0.02),
                       color=(0.6, 1.0, 0.5), strength=30, seed=4, name="sparks")
    k.tag(sparks, "lightning")
    snow = S.streaks((0, 1.5, 2.2), (4, 3, 2.2), n=260, dirn=(0.15, 0, -1), length=(0.03, 0.09), width=(0.006, 0.012),
                     color=(0.9, 0.95, 1.0), strength=1.5, seed=5, name="snow")
    k.tag(snow, "snow")
    k.camera((0.35, -3.6, 0.55), (0, 0.5, 1.35), lens=30)
    k.post(bloom=1.0, bloom_threshold=0.7, vignette=0.35, contrast=8, saturation=1.1)
