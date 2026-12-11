"""CON-0348 Night duel: Karna against the descending Ghatotkacha (3D lookdev, gritty realistic): low-angle behind-hero
over-the-shoulder on a wet stone field at midnight; Karna (seen from behind, foreground left) charges a molten-orange
fire in his raised right hand while his left holds a pale-violet glowing sword trailing sparks; high in the icy cyan fog
the winged rakshasa Ghatotkacha descends in the negative space; a lingering fire wall burns across the far field and a
pale wind ripple rings Karna's feet. (Ghatotkacha built from primitives: no rig exists.)"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna charges fire as Ghatotkacha descends from the night fog"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero seen from behind in the foreground", src="camera_plan / story_purpose", tags=["karna"], min=0.03),
    dict(item="Orange fire charge in his hand and pale-violet sword glow", src="description / vfx", tags=["fire", "sword"], min=0.002),
    dict(item="Winged foe descending high in the cyan fog", src="description / camera_plan", tags=["foe"], min=0.01, where="upper_half"),
    dict(item="Lingering fire wall and wind shockwave ripple", src="vfx", tags=["firewall", "ripple"], min=0.004),
    dict(item="Wet dark stone battlefield floor", src="art_style", tags=["ground"], min=0.12, where="bottom"),
    dict(item="Low-angle behind-hero framing, foe high in negative space", src="camera_plan", cam=dict(z_max=1.7, pitch_min=6)),
    dict(item="Cold cyan-indigo moonlight and violet sword glow overtaken by warm orange-white firelight", src="lighting", visual=True),
    dict(item="Abyssal blue-black, icy cyan fog, pale violet, molten orange; oppressive midnight duel", src="palette / atmosphere",
         visual=True),
]
VISUAL = {6: "partial: cold cyan-indigo night sky with the foe rim-lit in cyan, warm orange firelight on Karna's back and the fire charge glowing in his hand; the violet sword glow is faint and the fire wall reads as pale peach candle-tongues rather than molten orange-white",
          7: "partial: blue-black/teal sky, molten orange fire and a dark winged foe read as an oppressive midnight duel; fog is a flat mist gradient (no volumetrics), wet-stone speculars are weak and the floor rocks read as round pebbles"}


def build(k):
    import math
    import bpy
    from mathutils import Vector
    import _agent5 as A
    k.render_setup(samples=20, style="3d", exposure=-0.3)
    k.world_sky(zenith=(0.005, 0.01, 0.03), horizon=(0.08, 0.22, 0.3), ground=(0.01, 0.02, 0.03), strength=0.7)
    k.sun(azimuth=165, elevation=28, color=(0.5, 0.75, 1.0), strength=1.2)
    k.tag(k.ground(c1=(0.015, 0.02, 0.03), c2=(0.05, 0.06, 0.08), scale=1.2, rough=0.18, bump=0.5), "ground")
    stone = k.mat_noise("wet_stone", (0.02, 0.025, 0.035), (0.08, 0.09, 0.11), scale=1.5, rough=0.25, bump=0.4)
    for i, o in enumerate(A.rocks(k, (0, 14, 0), (14, 6, 0), 8, r=(0.6, 1.4), m=stone, seed=3, name="slab")):
        k.tag(o, "ground")

    def fire_charge(h):
        from moves import arm
        h.move("foot_ik.L", (0.2, -0.2, 0)); h.move("foot_ik.R", (-0.2, 0.25, 0))
        h.move("torso", (0, 0, -0.1))
        arm(h, "R", (0.35, -0.75, 0.25), (0.15, -0.85, 0.45), (0.1, -0.8, 0.55))
        arm(h, "L", (0.4, 0.05, -0.9), (0.35, -0.35, -0.85), (0.3, -0.45, -0.85))
        h.fingers("R", 30, spread=10); h.fingers("L", 85)
        h.turn("head", "X", -12)
    k.POSES["fire_charge"] = fire_charge
    h = k.hero("karna", (0, 0, 0), face=180, pose_name="fire_charge", tag_name="karna")
    A.no_hero_subsurf()
    bpy.context.view_layer.update()
    pR, pL = A.hand(h, "R"), A.hand(h, "L")
    # molten fire charge at the right hand
    fc = pR + Vector((0, 0.15, 0.1))
    k.tag(k.sphere("fire_core", 0.16, tuple(fc), k.emission("fire_core_m", (1.0, 0.85, 0.5), 12.0), seg=16), "fire")
    k.tag(k.sphere("fire_glow", 0.55, tuple(fc), k.glow_falloff("fire_glow_m", (1.0, 0.45, 0.08), 1.5, 1.6), seg=24), "fireglow")
    k.tag(k.motes(tuple(fc), (0.6, 0.6, 0.7), n=40, r=(0.01, 0.03), color=(1.0, 0.5, 0.1), strength=12, seed=2, name="embers"), "fire")
    k.light("POINT", tuple(fc + Vector((0, -0.4, 0.2))), color=(1.0, 0.55, 0.2), energy=900, size=0.3)
    # pale-violet glowing sword angled down from the left hand, with a spark trail
    vm = k.emission("violet_steel", (0.75, 0.6, 1.0), 4.0)
    tip = pL + Vector((-0.35, 0.55, -0.75))
    k.tag(A.beam(k, "sword", tuple(pL), tuple(pL + (tip - pL) * 1.25), 0.06, 0.015, vm, seg=6), "sword")
    k.tag(k.smear(tuple(pL), 1.1, 200, 290, width=0.28, color=(0.7, 0.55, 1.0), strength=2.0, plane_rot=(90, 0, 160),
                  name="sword_trail"), "sword")
    k.light("POINT", tuple(pL + Vector((0, 0.3, 0))), color=(0.7, 0.55, 1.0), energy=120, size=0.2)
    # Ghatotkacha descending: huge dark rakshasa with tattered cloak-wings, high in the fog
    dark = k.mat("rakshasa", (0.02, 0.022, 0.03), 0.6)
    G = [k.sphere("g_torso", 1.3, (0, 0, 0), dark, seg=16, scale=(1.0, 0.7, 1.4)),
         k.sphere("g_head", 0.6, (0, 0, 2.2), dark, seg=16),
         A.beam(k, "g_armL", (-1.0, 0, 1.0), (-2.6, -0.4, -0.6), 0.35, 0.25, dark),
         A.beam(k, "g_armR", (1.0, 0, 1.0), (2.4, -0.6, 2.8), 0.35, 0.25, dark),
         A.beam(k, "g_legL", (-0.5, 0, -1.4), (-0.9, 0.3, -4.0), 0.45, 0.3, dark),
         A.beam(k, "g_legR", (0.5, 0, -1.4), (1.1, -0.5, -3.6), 0.45, 0.3, dark)]
    for s in (-1, 1):
        pts = [(s * 0.8, 0.3, 1.6), (s * 3.5, 0.6, 3.2), (s * 6.5, 0.9, 2.4), (s * 8.5, 1.0, 0.4)]
        G.append(k.ribbon(f"g_wing{s}", pts, [1.8, 3.2, 2.6, 1.0], dark, up=(0, 1, 0)))
        G.append(k.sphere(f"g_eye{s}", 0.09, (s * 0.22, -0.55, 2.3), k.emission("eye_m", (0.8, 0.55, 1.0), 20.0), seg=8))
    g = k.join(G, "ghatotkacha")
    g.location = (5.0, 34.0, 15.0)
    g.rotation_euler = (math.radians(-12), 0, math.radians(-20))
    k.tag(g, "foe")
    k.light("POINT", (6.0, 40.0, 17.0), color=(0.4, 0.85, 1.0), energy=60000, size=4.0)   # cyan fog rim behind the foe
    # lingering fire wall across the far field
    fm = k.mat("flame_m", (1.0, 0.4, 0.05), 1.0, emit=(1.0, 0.38, 0.05), emit_strength=2.2)
    for i in range(3):
        k.tag(A.blobs(k, f"firewall{i}", (-14 + i * 14, 26, 1.4), (6.5, 1.0, 1.0), 26, (0.35, 0.9), fm, seed=20 + i,
                      squash=(0.5, 0.5, 2.6)), "firewall")
        k.light("POINT", (-14 + i * 14, 24, 3), color=(1.0, 0.45, 0.12), energy=6000, size=3)
    # pale wind ripple around his feet
    for o in k.shock_rings((0, 0.5, 0.05), (2.2, 3.6), color=(0.7, 0.9, 1.0), strength=2.5, thick=0.03, squash=1.0, name="ripple"):
        k.tag(o, "ripple")
    k.camera((-1.1, -3.4, 1.15), (1.6, 20.0, 6.0), lens=26)
    k.post(mist=(8, 50, (0.12, 0.3, 0.38), 0.55), bloom=0.5, bloom_threshold=1.0, vignette=0.4, contrast=10, saturation=1.1)
