"""CON-0153 Agneyastra / Nakula or Satyaki sword-arc flame trail & high-speed blade-dash VFX. Dark hyper-stylized
3D Demon-Slayer-inspired ink-flame velocity: warrior slashing vertically through dark charcoal ink-smoke with a
blazing circular white-gold & tangerine flame arc over a wet reflective obsidian floor."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Blazing Ink-Flame Sword Arc and Obsidian Floor Slash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior executing high-speed sword slash in dark silhouette", src="original_shot_description / style", tags=["warrior"], min=0.03),
    dict(item="Blazing circular white-gold and orange flame sword arc", src="original_shot_description / lighting_plan", tags=["flame_arc"], min=0.04),
    dict(item="Dark charcoal ink-wash smoke clouds framing the night void", src="lighting_plan / style", tags=["smoke"], min=0.05),
    dict(item="Wet reflective obsidian floor with radial cracked-earth shockwave", src="style vfx_elements", tags=["ground"], min=0.14, where="lower_third"),
    dict(item="Low ground-hugging kinetic tracking angle", src="camera_plan / style", cam=dict(lens_max=34, z_max=1.3, pitch_min=2)),
    dict(item="Pitch-black obsidian void lit solely by incandescent white-gold/orange fire and floor reflection", src="style lighting / palette", visual=True),
]
VISUAL = {
    5: 'partial: fire arc, sparks and floor-slash streaks carry all the light, but the void reads smoky brown-grey rather than pitch black and the floor shows streaks, not a reflection',
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.012, 0.01, 0.015), horizon=(0.06, 0.025, 0.015), ground=(0.01, 0.01, 0.012), strength=0.7)

    # Wet reflective obsidian floor + glowing radial ground crack decal
    obs_fl = k.mat_noise("wet_obsidian", (0.015, 0.015, 0.02), (0.04, 0.035, 0.045), scale=0.6, rough=0.08, bump=0.12)
    fl = k.plane("obsidian_floor", 160, 160, (0, 8, 0), obs_fl)
    cr = A.radial_lines((0.0, 0.2, 0.02), n=16, r0=0.4, r1=5.2, width=0.1, m=k.emission("crack_o", (1.0, 0.42, 0.06), 10.0), seed=153)
    for o in (fl, cr):
        k.tag(o, "ground")

    # Warrior executing ascending slash
    sil = k.mat("slash_obsidian", (0.02, 0.018, 0.022), rough=0.32, spec=0.7)
    h = k.hero("arjuna", (-0.55, 0.1, 0.0), face=35, pose_name="slash_up", scale=1.0, silhouette=sil, tag_name="warrior")
    sw, _, tip = A.hold_sword(h, "R", length=1.2, m=k.emission("hot_blade", (1.0, 0.85, 0.4), 16.0), name="agneyastra_blade")
    k.tag(sw, "warrior")

    # Blazing circular ink-flame sword arc slicing vertically through dark air
    arc_pts = [Vector((-0.2, 0.0, 1.45)) + Vector((math.cos(math.radians(a)) * 1.55, 0.0, math.sin(math.radians(a)) * 1.45))
               for a in range(-45, 205, 14)]
    FA = A.flame_ribbon(arc_pts, 0.44, name="ink_flame_arc", up=(0, 1, 0))
    FA.append(k.smear((-0.2, -0.05, 1.45), 1.58, -45, 200, width=0.22, color=(1.0, 0.94, 0.65), strength=18, plane_rot=(90, 0, 0), name="flame_core"))
    FA.append(A.embers((-0.1, 0.0, 1.5), (2.4, 1.4, 1.5), n=180, color=(1.0, 0.52, 0.08), strength=24, seed=153, streak=0.2))
    for o in FA:
        o.visible_shadow = False
        k.tag(o, "flame_arc")

    # Dark charcoal ink-fluid smoke clouds
    sm = A.solid_clouds((0.2, 3.8, 1.8), (4.5, 2.0, 1.4), n=12, r=(1.1, 2.3), c1=(0.02, 0.02, 0.025),
                        c2=(0.08, 0.075, 0.08), seed=153, emit=0.2, name="ink_smoke")
    k.tag(sm, "smoke")

    # Intense self-illuminated firelight illuminating wet floor & warrior rim
    k.light("POINT", (0.3, -0.35, 1.7), color=(1.0, 0.55, 0.12), energy=850, size=0.45)
    k.light("POINT", (-0.5, -0.4, 0.65), color=(1.0, 0.42, 0.08), energy=260, size=0.4)

    k.camera((0.25, -4.4, 0.92), (0.0, 0.4, 1.4), lens=28)
    k.post(mist=(10, 65, (0.05, 0.025, 0.015), 0.35), bloom=0.85, contrast=16, saturation=1.18, vignette=0.3)
