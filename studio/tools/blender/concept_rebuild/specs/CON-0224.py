"""CON-0224 Dynamic Dutch-angled airborne lunge: scarlet-rimmed Karna plunging toward camera past an out-of-focus right silhouette,
night fortress courtyard of Kurukshetra camp against a teal sky."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dutch-Angled Scarlet Airborne Lunge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Airborne warrior plunging forward with splayed hand reaching toward lens", src="description / camera_plan", tags=["warrior"], min=0.05),
    dict(item="Out-of-focus dark foreground silhouette framing right edge", src="description", tags=["foreground_sil"], min=0.04, where="right"),
    dict(item="Halated scarlet-crimson rim/hand glow and cyan-teal back streaks", src="lighting_plan / style", tags=["fx"], min=0.01),
    dict(item="Dark midnight-teal urban/courtyard arena backdrop", src="lighting_plan / style", tags=["arena"], min=0.25),
    dict(item="Steep Dutch-angled shallow-focus action framing", src="camera_plan", cam=dict(lens_max=34, dof=True)),
    dict(item="Deep obsidian shadows punctured by scarlet-crimson bloom and cyan-teal depth", src="lighting_plan", visual=True),
    dict(item="Arcane-adjacent French 2D/3D hybrid brushwork and chromatic energy look", src="style / palette", visual=True),
]
VISUAL = {
    5: "pass: near-black colonnade and foreground soldier masses, Karna rim-lit hard scarlet with a small hot palm core and crimson arc, teal-cyan sky and slate depth behind; no glow discs",
    6: "partial: Dutch-tilted posterized cel look with ink lines, chromatic crimson/cyan slash arcs and halation read graphic-novel, but there is no painted brush texture and the reaching hand points up-left more than into the lens",
}


def build(k):
    import bpy
    import moves
    import _agent2  # noqa: F401  registers the dash pose
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.0)
    # midnight-blue zenith, teal-cyan horizon glow behind the leap
    k.world_sky(zenith=(0.03, 0.08, 0.2), horizon=(0.12, 0.6, 0.65), ground=(0.01, 0.02, 0.03), strength=1.6)

    slate = k.mat_noise("midnight_slate", (0.015, 0.03, 0.045), (0.05, 0.08, 0.1), scale=1.5, rough=0.5, bump=0.3)
    wet = k.mat_noise("wet_flags", (0.01, 0.02, 0.03), (0.04, 0.07, 0.08), scale=0.8, rough=0.25, bump=0.2)
    arena = [k.plane("court_floor", 60, 60, (0, 10, -0.02), wet)]
    # fortress courtyard: pillar colonnades left and right receding, gate towers at the back
    for i in range(5):
        y = 3 + i * 4.0
        arena.append(k.pillar((-4.2, y, 0), h=5.5, r=0.38, m=slate, bands=3, name=f"colL{i}"))
        arena.append(k.pillar((4.6, y, 0), h=5.5, r=0.38, m=slate, bands=3, name=f"colR{i}"))
    arena.append(k.box("beamL", (0.9, 22, 0.7), (-4.2, 11, 6.6), slate))
    arena.append(k.box("beamR", (0.9, 22, 0.7), (4.6, 11, 6.6), slate))
    arena.append(k.box("towerL", (4, 4, 10), (-6.5, 24, 5), slate))
    arena.append(k.box("towerR", (4, 4, 9), (7, 23, 4.5), slate))
    arena.append(k.arch((-4.5, 24, 6.5), (5, 24, 6.5), 3.0, 1.0, slate, name="gate_arch", pointed=0.6))
    for o in arena:
        k.tag(o, "arena")
    blocks = k.city_blocks((0, 60), (70, 10), n=40, h=(3, 10), m=slate, seed=4)
    k.tag(blocks, "arena")

    # Karna mid-air, pitched toward the lens, right hand splayed into lens space
    war = k.hero("karna", (0.0, 2.3, 1.1), face=-8, pose_name="dash", tag_name="warrior")
    moves.arm(war, "R", (-0.15, -0.5, 0.15), (-0.1, -0.85, 0.2), (-0.05, -1.1, 0.25))
    war.fingers("R", 8, spread=22)
    war.rig.rotation_euler.rotate_axis("X", math.radians(24))
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    hand_p = war.rig.matrix_world @ war.pb["DEF-hand.R"].tail

    # small hot scarlet palm core (no face-on disc), sparks, crimson + cyan slash arcs behind him
    core = k.sphere("palm_core", 0.05, tuple(hand_p), k.emission("palm_core_m", (1.0, 0.3, 0.2), 3.0), seg=12)
    sparks = k.motes(tuple(hand_p), (0.9, 0.6, 0.7), n=45, r=(0.004, 0.012), color=(1.0, 0.22, 0.1), strength=8.0, seed=24)
    sm1 = k.smear((0.0, 2.8, 1.9), 1.5, 150, 290, width=0.18, color=(1.0, 0.1, 0.08), strength=1.5,
                  plane_rot=(80, -10, 15), name="crimson_arc")
    sm2 = k.smear((0.2, 3.4, 2.2), 2.0, -40, 70, width=0.12, color=(0.2, 0.95, 0.95), strength=1.4,
                  plane_rot=(85, 10, -20), name="cyan_arc")
    for o in (core, sparks, sm1, sm2):
        o.visible_shadow = False
        k.tag(o, "fx")

    # out-of-focus foreground soldier silhouette, cut by the right frame edge
    fg = k.kit("krk_kaurava_soldier", (0.95, 0.55, -0.2), face=150, m=k.silhouette_mat("fg_sil", (0.004, 0.005, 0.008)))
    k.tag(fg, "foreground_sil")

    # chiaroscuro: hard scarlet rims from back-left, teal back light from back-right, faint red bounce from the palm
    k.light("SPOT", (-3.0, 6.5, 3.5), color=(1.0, 0.08, 0.05), energy=3200, size=0.3, target=(0, 2.3, 1.8), spot=35)
    k.light("SPOT", (3.2, 7.0, 4.0), color=(0.1, 0.85, 0.95), energy=3000, size=0.4, target=(0, 2.3, 1.8), spot=35)
    p = k.light("POINT", (hand_p.x, hand_p.y - 0.25, hand_p.z), color=(1.0, 0.2, 0.1), energy=120, size=0.1)
    p.visible_camera = False
    k.light("AREA", (0, 12, 6), color=(0.1, 0.5, 0.6), energy=2500, size=8.0, target=(0, 24, 4))
    k.light("AREA", (0, -3, 0.5), color=(0.25, 0.3, 0.45), energy=60, size=2.0, target=(0, 2.3, 1.8))

    k.camera((0.3, -0.55, 0.8), (0.0, 2.3, 1.9), lens=24, roll=-17, dof_target=(0.0, 2.2, 1.8), fstop=1.6)
    k.post(mist=(6, 30, (0.06, 0.26, 0.3), 0.5), bloom=0.7, bloom_threshold=0.8, posterize=10, ink=0.9,
           ink_color=(0.01, 0.008, 0.015), contrast=14, vignette=0.45, saturation=1.2)
