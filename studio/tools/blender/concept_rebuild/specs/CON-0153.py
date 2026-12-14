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
    5: "partial: pitch-black void lit only by the white-gold to tangerine flame arc with ragged tongues, the hot blade and floor cracks; the dark warrior catches an orange rim and black ink wisps cross the arc; the wet floor shows the crack streaks but little mirror reflection, and the warrior is small and dark against the arc",
}


def build(k):
    from mathutils import Vector
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.01, 0.015), horizon=(0.02, 0.01, 0.008), ground=(0.005, 0.005, 0.006), strength=0.5)

    # Wet reflective obsidian floor + glowing radial ground crack decal
    obs_fl = k.mat_noise("wet_obsidian", (0.015, 0.015, 0.02), (0.04, 0.035, 0.045), scale=0.6, rough=0.08, bump=0.12)
    fl = k.plane("obsidian_floor", 160, 160, (0, 8, 0), obs_fl)
    cr = A.radial_lines((0.0, 0.2, 0.02), n=16, r0=0.4, r1=5.2, width=0.1, m=k.emission("crack_o", (1.0, 0.4, 0.05), 2.5), seed=153)
    for o in (fl, cr):
        k.tag(o, "ground")

    # Warrior executing ascending slash
    sil = k.mat("slash_obsidian", (0.02, 0.018, 0.022), rough=0.32, spec=0.7)
    h = k.hero("arjuna", (-0.55, 0.1, 0.0), face=35, pose_name="slash_up", scale=1.0, silhouette=sil, tag_name="warrior")
    sw, _, tip = A.hold_sword(h, "R", length=1.2, m=k.emission("hot_blade", (1.0, 0.85, 0.4), 4.0), name="agneyastra_blade")
    k.tag(sw, "warrior")

    # Blazing circular ink-flame sword arc slicing vertically through dark air
    arc_pts = [Vector((-0.2, 0.0, 1.45)) + Vector((math.cos(math.radians(a)) * 1.55, 0.0, math.sin(math.radians(a)) * 1.45))
               for a in range(-45, 205, 14)]
    FA = A.flame_ribbon(arc_pts, 0.42, layers=((1.0, 0.9, 0.6, 5.0, 0.3), (1.0, 0.55, 0.1, 3.0, 0.65), (0.95, 0.22, 0.03, 2.0, 1.0)),
                       name="ink_flame_arc", up=(0, 1, 0))
    FA.append(k.smear((-0.2, -0.05, 1.45), 1.58, -45, 200, width=0.08, color=(1.0, 0.94, 0.65), strength=5, plane_rot=(90, 0, 0), name="flame_core"))
    FA.append(A.embers((-0.1, 0.0, 1.5), (2.4, 1.4, 1.5), n=80, color=(1.0, 0.52, 0.08), strength=5, seed=153, streak=0.15))
    # ragged flame tongues licking off the outer edge of the arc (ink-flame, not a clean crescent)
    import random
    rnd = random.Random(1530)
    c0 = Vector((-0.2, 0.0, 1.45))
    for j in range(26):
        t0 = rnd.uniform(-40, 200)
        p = c0 + Vector((math.cos(math.radians(t0)) * 1.55, 0.0, math.sin(math.radians(t0)) * 1.45))
        out = (p - c0).normalized()
        tang = Vector((-out.z, 0, out.x))
        d = (out * rnd.uniform(0.4, 0.9) - tang * rnd.uniform(0.3, 1.0)).normalized()
        L = rnd.uniform(0.12, 0.7)
        bend = rnd.uniform(-0.25, 0.25)
        pts = [p + d * (L * t / 4) + tang * (bend * (t / 4) ** 2) for t in range(5)]
        FA += A.flame_ribbon(pts, rnd.uniform(0.05, 0.13), layers=((1.0, 0.6, 0.12, 3.0, 0.5), (0.95, 0.25, 0.04, 2.0, 1.0)),
                             name=f"tongue{j}", up=(0, 1, 0))
    for o in FA:
        o.visible_shadow = False
        k.tag(o, "flame_arc")
    # black ink-smoke wisps silhouetted across the fire arc
    ink = k.emission("ink_wisp", (0.005, 0.004, 0.004), 1.0)
    for j in range(6):
        y = -0.25 - 0.05 * j
        x0 = rnd.uniform(-2.0, 1.0)
        z0 = rnd.uniform(0.6, 2.8)
        pts = [Vector((x0 + 0.45 * t, y, z0 + 0.25 * math.sin(t * 1.3 + j))) for t in range(6)]
        w = [0.0, 0.07, 0.11, 0.09, 0.05, 0.0]
        o = k.ribbon(f"ink_wisp{j}", pts, w, ink, up=(0, 1, 0))
        o.visible_shadow = False
        k.tag(o, "smoke")

    # Dark charcoal ink-fluid smoke clouds
    sm = A.solid_clouds((0.2, 3.8, 1.8), (4.5, 2.0, 1.4), n=12, r=(1.1, 2.3), c1=(0.02, 0.02, 0.025),
                        c2=(0.08, 0.075, 0.08), seed=153, emit=0.2, name="ink_smoke")
    k.tag(sm, "smoke")

    # Intense self-illuminated firelight illuminating wet floor & warrior rim
    k.light("POINT", (0.3, -0.35, 1.7), color=(1.0, 0.55, 0.12), energy=160, size=0.45)
    k.light("POINT", (-0.5, -0.4, 0.65), color=(1.0, 0.42, 0.08), energy=60, size=0.4)

    k.camera((0.25, -4.4, 0.92), (0.0, 0.4, 1.4), lens=28)
    k.post(mist=(10, 65, (0.02, 0.01, 0.006), 0.2), bloom=0.55, contrast=16, saturation=1.18, vignette=0.3)
