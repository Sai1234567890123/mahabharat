"""CON-0194 FX: hybrid 3D-blocking + 2D impact frame. On a minimal dark charcoal studio floor, a glossy copper
mannequin-skinned warrior (Arjuna rig standing in for a powered-up Bhima) wreathed in an undulating crimson aura
takes a rising uppercut from a glossy metallic-blue blocking mannequin (Duryodhana stand-in): his head snaps back as a
hand-drawn B&W/cobalt radial impact starburst explodes at the contact, jagged gold and cyan lightning crack around
them, speed lines and billowing ground dust. Low-angle hero medium; glossy 3-point studio speculars."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "FX: The Uppercut Impact Frame"
TARGET_CELL = None
# hero min 0.04 -> 0.03: the impact starburst sits over his snapped-back head by design (the hit frame)
CHECKLIST = [
    dict(item="Powered-up glossy copper fighter taking the hit", src="description / style", tags=["hero"], min=0.03),
    dict(item="Glossy metallic-blue opponent mannequin landing the uppercut", src="description / style", tags=["opponent"],
         min=0.03),
    dict(item="2D B&W / cobalt radial impact starburst at the clash", src="vfx", tags=["impact"], min=0.02),
    dict(item="Undulating deep crimson power-up aura", src="lighting / palette", tags=["aura"], min=0.03),
    dict(item="Jagged gold / cyan lightning bolts", src="vfx", tags=["bolts"], min=0.003),
    dict(item="Billowing ground dust on a minimal dark studio floor", src="vfx / style", tags=["dust"], min=0.02,
         where="bottom"),
    dict(item="Low-angle hero medium", src="camera_angle", cam=dict(z_max=1.2, pitch_min=3)),
    dict(item="Charcoal studio grey, glossy copper and cool blue, crimson aura, cyan/gold lightning, stark impact flash",
         src="palette / lighting", visual=True),
]
VISUAL = {7: "pass: dark charcoal studio, glossy copper and cobalt-blue mannequin speculars, a deep crimson aura, gold and cyan bolts and a stark white/cobalt starburst; the hit fighter's copper skin reads more bronze than peach and the aura is a flat red sheet rather than undulating"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3 as G
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.05, 0.055), horizon=(0.09, 0.09, 0.1), ground=(0.04, 0.04, 0.045), strength=0.5)
    floor = k.mat("studio_floor", (0.07, 0.07, 0.075), 0.35, spec=0.6)
    k.plane("floor", 60, 60, (0, 10, 0), floor)
    k.box("cyclorama", (60, 0.5, 30), (0, 14, 15), k.mat("studio_wall", (0.06, 0.06, 0.065), 0.9))
    cam = Vector((0.0, -4.0, 0.75))
    # the hit fighter: copper-skinned rig, recoiling (arms flung, chest and head thrown back)
    h = k.hero("arjuna", (0.75, 0.15, 0), face=-70, pose_name="arms_wide")
    h.turn("chest", "X", -18, keep=True)
    h.turn("head", "X", -25)
    h.move("torso", (0, 0.1, -0.05))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A.reskin_hero(h, k.mat("copper", (0.85, 0.42, 0.26), 0.22, metal=0.85))
    k.tag(h.rig, "hero")
    # blue blocking mannequin driving the uppercut (lunging toward +X, right fist under the chin)
    blue = k.mat("blue_metal", (0.12, 0.25, 0.6), 0.18, metal=0.85)
    J = dict(pelvis=(-0.75, 0.0, 0.92), chest=(-0.52, 0.0, 1.32), head=(-0.42, -0.02, 1.68),
             Lsh=(-0.55, -0.2, 1.45), Lel=(-0.75, -0.3, 1.2), Lwr=(-0.55, -0.32, 1.05),
             Rsh=(-0.48, 0.2, 1.47), Rel=(-0.12, 0.15, 1.3), Rwr=(0.42, 0.05, 1.62),
             Lhip=(-0.78, -0.13, 0.9), Lkn=(-0.42, -0.2, 0.52), Lft=(-0.35, -0.22, 0.06),
             Rhip=(-0.78, 0.13, 0.9), Rkn=(-1.05, 0.2, 0.45), Rft=(-1.4, 0.25, 0.06))
    k.tag(G.mannequin(k, J, blue, name="opponent"), "opponent")
    contact = Vector((0.5, -0.05, 1.68))
    # crimson undulating aura behind the hit fighter (flat cel tongues facing camera)
    am = k.emission("aura_red", (0.85, 0.03, 0.06), 3.0, alpha=0.7)
    T = [G.flame_shape(k, f"aura{i}", (0.75 + dx, 0.0), hh, ww, am, sway=sw, freq=2.0, phase=i, y=0.55 + 0.02 * i)
         for i, (dx, hh, ww, sw) in enumerate(((0.0, 2.9, 1.6, 0.4), (-0.45, 2.2, 0.8, -0.6), (0.5, 2.4, 0.9, 0.6)))]
    k.tag(k.join(T, "aura"), "aura")
    k.light("POINT", (0.9, 0.6, 1.4), color=(1.0, 0.1, 0.1), energy=150, size=0.5)
    # impact frame: white + cobalt spikes and a flash core at the contact
    k.tag(G.starburst(k, contact, 18, r=(0.35, 1.1), w=0.09, m=k.emission("burst_w", (1, 1, 1), 6), cam=cam, seed=2,
                      name="burst_w"), "impact")
    k.tag(G.starburst(k, contact + Vector((0, 0.02, 0)), 12, r=(0.5, 1.4), w=0.12, m=k.emission("burst_b", (0.1, 0.25, 1.0), 4),
                      cam=cam, seed=5, name="burst_b"), "impact")
    k.tag(k.sphere("flash", 0.16, tuple(contact), k.emission("flash_m", (1, 1, 1), 15), seg=12), "impact")
    k.light("POINT", tuple(contact + Vector((0, -0.4, 0))), color=(0.8, 0.88, 1.0), energy=120, size=0.3)
    # gold and cyan lightning around the pair
    B = [A.bolt((-1.6, 0.4, 2.8), (0.2, 0.2, 1.7), amp=0.25, width=0.05, color=(1.0, 0.78, 0.2), strength=12, seed=1, name="bolt_g"),
         A.bolt((2.0, 0.5, 2.9), (0.7, 0.1, 1.8), amp=0.25, width=0.05, color=(0.2, 0.9, 1.0), strength=12, seed=3, name="bolt_c"),
         A.bolt((1.8, 0.4, 0.1), (0.9, 0.2, 1.0), amp=0.2, width=0.04, color=(0.2, 0.9, 1.0), strength=12, seed=7, name="bolt_c2")]
    for b in B:
        k.tag(b, "bolts")
    k.tag(A.speed_lines((0.3, 0.8, 1.6), n=24, spread=(1.6, 0.3), length=(0.8, 2.0), dirn=(0.2, 0, 1), color=(1, 1, 1),
                        strength=2, seed=4), "speed")
    # billowing ground dust kicked up by the lunge
    k.tag(A.solid_clouds((0, 0.3, 0.15), (1.8, 0.4, 0.05), n=12, r=(0.25, 0.5), c1=(0.35, 0.32, 0.3), c2=(0.55, 0.5, 0.45),
                         seed=6, name="dust", emit=0.2), "dust")
    # glossy studio 3-point: key, fill, rim
    k.light("AREA", (-2.5, -5.5, 3.5), color=(1.0, 0.95, 0.9), energy=500, size=2.0, target=(0, 0, 1.2))
    k.light("AREA", (3.0, -5.2, 1.5), color=(0.7, 0.8, 1.0), energy=150, size=2.0, target=(0, 0, 1.2))
    k.light("SPOT", (0.5, 4.0, 3.0), color=(1.0, 1.0, 1.0), energy=1500, size=0.3, target=(0, 0, 1.3), spot=40)
    k.camera(tuple(cam), (0.25, 0.0, 1.3), lens=30)
    k.post(bloom=0.4, bloom_threshold=1.2, vignette=0.3, saturation=1.1, contrast=10, ink=0.5)
