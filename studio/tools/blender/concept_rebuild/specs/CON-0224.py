"""CON-0224 Dynamic Dutch-angled airborne lunge: scarlet-rimmed warrior plunging toward camera past out-of-focus right silhouette."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dutch-Angled Scarlet Airborne Lunge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Airborne warrior plunging forward with splayed hand reaching toward lens", src="description / camera_plan", tags=["warrior"], min=0.05),
    dict(item="Out-of-focus dark foreground silhouette framing right edge", src="description", tags=["foreground_sil"], min=0.04, where="right"),
    dict(item="Halated scarlet-crimson rim/hand glow and cyan-teal back streaks", src="lighting_plan / style", tags=["fx"], min=0.015),
    dict(item="Dark midnight-teal urban/courtyard arena backdrop", src="lighting_plan / style", tags=["arena"], min=0.25),
    dict(item="Steep Dutch-angled shallow-focus action framing", src="camera_plan", cam=dict(lens_max=34, dof=True)),
    dict(item="Deep obsidian shadows punctured by scarlet-crimson bloom and cyan-teal depth", src="lighting_plan", visual=True),
    dict(item="Arcane-adjacent French 2D/3D hybrid brushwork and chromatic energy look", src="style / palette", visual=True),
]
VISUAL = {
    5: 'partial: obsidian black masses with scarlet bloom and a cyan-teal area low right, but the face-on halo renders as a big pale pink filled disc that hides most of the lunging warrior',
    6: 'fail: posterize + ink give a graphic look and chromatic arcs, but there is no brush texture or 2D/3D hybrid painting and the subject reads as an abstract glow disc',
}


def build(k):
    import bpy
    import moves
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.15)
    k.world_sky(zenith=(0.015, 0.04, 0.065), horizon=(0.04, 0.11, 0.14), ground=(0.01, 0.02, 0.03), strength=0.45)

    # Midnight-teal urban arena floor & dark architectural walls
    dark_slate = k.mat_noise("midnight_slate", (0.02, 0.045, 0.06), (0.05, 0.09, 0.11), scale=2.0, rough=0.65, bump=0.2)
    k.tag(k.plane("arena_floor", 40, 40, (0, 8, 0), dark_slate), "arena")
    for sx in (-6.5, 6.5):
        k.tag(k.box(f"wall_{sx}", (1.5, 24, 9), (sx, 8, 4.5), dark_slate), "arena")
    k.tag(k.box("back_wall", (20, 1.5, 10), (0, 16, 5), dark_slate), "arena")

    # Out-of-focus foreground silhouette framing right edge
    fg_m = k.silhouette_mat("fg_right_sil", (0.01, 0.012, 0.018))
    fg_sh = k.sphere("fg_r_sh", 0.28, (0.64, -1.42, 1.38), fg_m, seg=12, scale=(1.1, 0.75, 1.1))
    fg_hd = k.sphere("fg_r_hd", 0.14, (0.68, -1.42, 1.72), fg_m, seg=12)
    k.tag(k.join([fg_sh, fg_hd], "foreground_sil"), "foreground_sil")

    # Airborne lunging warrior plunging forward-left with hand reaching into lens space
    war = k.hero("karna", (-0.25, 0.85, 0.62), face=12, pose_name="sword_draw", tag_name="warrior")
    moves.arm(war, "R", (-0.2, -0.45, 0.0), (-0.15, -0.82, 0.15), (-0.05, -1.12, 0.22))
    war.fingers("R", 10, spread=18)
    war.rig.rotation_euler.rotate_axis("X", math.radians(22))
    war.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Scarlet-crimson halated hand glow + cyan-teal speed streaks
    hand_p = war.rig.matrix_world @ war.pb["DEF-hand.R"].tail
    cam_pos = (0.15, -2.8, 1.45)
    glow = k.halo(tuple(hand_p), 0.55, (1.0, 0.14, 0.10), strength=14.0, face_to=cam_pos, rings=1, rays=10, name="scarlet_hand")
    sm1 = k.smear((-0.3, 0.9, 1.35), 1.15, 120, 250, width=0.22, color=(1.0, 0.15, 0.12), strength=12.0,
                  plane_rot=(82, -12, 10), name="crimson_arc")
    sm2 = k.smear((-0.4, 1.2, 1.55), 1.35, -30, 80, width=0.14, color=(0.15, 0.88, 0.92), strength=9.0,
                  plane_rot=(85, 10, -10), name="cyan_arc")
    sp = k.motes((-0.2, 0.8, 1.4), (1.8, 1.2, 1.0), n=110, r=(0.008, 0.022), color=(1.0, 0.25, 0.12), strength=12.0, seed=24)
    for o in (glow, sm1, sm2, sp):
        o.visible_shadow = False
        k.tag(o, "fx")

    k.light("POINT", (hand_p.x, hand_p.y - 0.15, hand_p.z), color=(1.0, 0.16, 0.10), energy=480, size=0.25)
    k.light("SPOT", (-2.4, 3.2, 3.0), color=(1.0, 0.18, 0.12), energy=1600, size=0.5, target=(-0.25, 0.85, 1.4), spot=45)
    k.light("AREA", (2.5, 4.5, 3.5), color=(0.18, 0.85, 0.92), energy=650, size=3.0, target=(-0.25, 0.85, 1.4))

    k.camera(cam_pos, (-0.1, 0.8, 1.55), lens=26, roll=-14, dof_target=(-0.25, 0.85, 1.5), fstop=2.0)
    k.post(mist=(6, 32, (0.04, 0.10, 0.13), 0.45), bloom=0.85, bloom_threshold=0.78, posterize=12, ink=0.9,
           ink_color=(0.015, 0.01, 0.02), contrast=12, vignette=0.4)
