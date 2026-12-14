"""REF-0263 Colour-script frame: Hastinapura warmth against the Lakshagriha plot. Low 9:16 view down a sunlit golden
pillared palace hall; Arjuna in the foreground lifts a glowing cyan astra orb overhead, wrapped in a golden flame aura,
cyan magic ripples spreading on the floor at his feet. Through the open far end the lacquer house Lakshagriha burns
blood-crimson and orange under a violet night sky, and black shadow conspirators with glowing eyes lurk in the side
arches. Clean cel-shaded anime look (posterize + ink): warm gold vs crimson threat vs cyan / violet magic."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hastinapura Gold against the Burning Lakshagriha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna lifting the glowing divine orb", src="end_beats / mahabharata_application", tags=["arjuna"], min=0.03),
    dict(item="Luminous cyan orb inside a golden flame aura", src="vfx_elements / end_beats", tags=["orb"], min=0.004),
    dict(item="Warm sunlit golden palace hall", src="start_beats / palette / mahabharata_application", tags=["hall"],
         min=0.25),
    dict(item="Burning Lakshagriha in crimson-orange fire beyond the archway", src="start_beats / lighting / mahabharata_application",
         tags=["lakshagriha"], min=0.02),
    dict(item="Shadowy figures with glowing eyes in the archways", src="middle_beats", tags=["shadows"], min=0.004),
    dict(item="Cyan magic floor ripples", src="vfx_elements / middle_beats", tags=["ripples"], min=0.004),
    dict(item="Low up-angle on the hero", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Sharp cel-lit contrast: daylight gold, volcanic crimson/orange, cyan/magenta magic rims",
         src="lighting / palette", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A2
    import _agent3 as A3
    import _agent5 as A5
    rnd = random.Random(263)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.02, 0.14), horizon=(0.3, 0.06, 0.12), ground=(0.1, 0.03, 0.02), strength=1.0)
    cam = Vector((0.5, -3.9, 1.0))
    goldstone = k.mat_noise("goldstone", (0.75, 0.5, 0.2), (0.95, 0.72, 0.35), scale=1.0, rough=0.6, bump=0.2)
    wall = k.mat("wall", (0.7, 0.42, 0.16), 0.7)
    H = k.hall(length=30, width=11, h=8, spacing=5, m=goldstone, wall_m=wall, arches=True, back_wall=False, roof=True)
    for side in (-1, 1):
        H.append(k.box(f"sidewall{side}", (0.6, 34, 14), (side * 8.5, 13, 7), wall))
    floor = k.mat_noise("floor", (0.6, 0.38, 0.14), (0.85, 0.6, 0.3), scale=0.8, rough=0.35, bump=0.1)
    H.append(k.plane("floor", 20, 34, (0, 13, 0.0), floor))
    # sunlit gold: bright pools on the floor + warm inner light
    sunp = k.emission("sunpool", (1.0, 0.82, 0.5), 1.4)
    for i, y in enumerate((2.5, 7.5, 12.5)):
        H.append(k.plane(f"pool{i}", 3.5, 2.0, (-2.5 + (i % 2) * 5, y, 0.01), sunp, rot=(0, 0, 20)))
    k.tag(H, "hall")
    # Lakshagriha burning beyond the open end
    lac = k.mat("lacquer", (0.08, 0.02, 0.015), 0.5)
    roof = k.mat("lac_roof", (0.05, 0.015, 0.01), 0.6)
    import _agent1 as A1
    L = [A1.hip_roof(k, (0, 46, 0), 16, 9, 5, 5, lac, roof, name="lakshagriha")]
    k.ground(size=400, c1=(0.12, 0.04, 0.02), c2=(0.2, 0.07, 0.03), scale=0.3, loc=(0, 0, -0.02))
    fm = (k.emission("f_out", (0.8, 0.04, 0.02), 2.2), k.emission("f_mid", (1.0, 0.3, 0.03), 2.4),
          k.emission("f_core", (1.0, 0.75, 0.25), 2.6))
    for i, x in enumerate((-6, -2, 2, 6)):
        L.append(A5.fire(k, f"fire{i}", (x, 41.0, 0.0), rnd.uniform(10, 16), 6.0, fm, seed=i, n=4))
    k.tag(L, "lakshagriha")
    k.light("POINT", (0, 38, 5), color=(1.0, 0.25, 0.05), energy=60000, size=4.0)
    # shadow conspirators in the side arches
    sm = k.emission("shadow", (0.01, 0.005, 0.01), 1.0)
    eye = k.emission("eyes", (1.0, 0.1, 0.5), 6.0)
    S = []
    for i, (x, y) in enumerate(((-4.6, 12.5), (4.7, 17.5), (-4.4, 22.5), (4.5, 8.5))):
        o, e = A5.shadow_figure(k, f"shade{i}", (x, y, 0), 2.0, sm, eye_m=eye, horns=i % 2 == 0, face_to=(0.5, 0))
        S += [o] + e
    k.tag(S, "shadows")
    # Arjuna lifting the cyan orb, golden flame aura, cyan ripples on the floor
    hp = Vector((0.4, 0.0, 0.0))
    h = k.hero("arjuna", tuple(hp), face=-8, pose_name="crown_lift", tag_name="arjuna")
    A3.no_hero_subsurf()
    bpy.context.view_layer.update()
    hl, _ = A2.hand_pos(h, "L")
    hr, _ = A2.hand_pos(h, "R")
    oc = (hl + hr) / 2 + Vector((0, -0.05, 0.18))
    O = [k.sphere("orb", 0.2, tuple(oc), k.emission("orb_m", (0.1, 0.85, 1.0), 1.8), seg=20, scale=(0.9, 0.9, 1.15))]
    for i, (dx, a0, a1) in enumerate(((-0.35, -80, 30), (0.35, 260, 150), (0.0, -60, 240))):
        pts = A2.arc_points((hp.x + dx, hp.y - 0.25, 1.1), 0.75 + 0.1 * i, a0, a1, n=22, plane="XZ", wobble=0.05, seed=i)
        O += A2.flame_ribbon(pts, 0.22, layers=((1.0, 0.95, 0.7, 1.6, 0.35), (1.0, 0.7, 0.15, 1.4, 0.7),
                                                (1.0, 0.45, 0.05, 1.2, 1.0)), name=f"aura{i}")
    k.tag(O, "orb")
    cy = k.emission("ripple", (0.3, 0.95, 1.0), 2.5)
    k.tag([k.torus(f"ripple{i}", r, 0.03, (hp.x, hp.y + 0.2, 0.02), cy, seg=96, minor=4) for i, r in enumerate((0.9, 1.6, 2.4, 3.3))],
          "ripples")
    k.light("POINT", tuple(oc + Vector((0, -0.4, 0))), color=(0.4, 0.95, 1.0), energy=120, size=0.2)
    k.light("POINT", (-2.0, -2.0, 1.5), color=(0.8, 0.3, 1.0), energy=250, size=0.5)
    # warm daylight inside the hall
    k.light("AREA", (0, 8, 11.5), color=(1.0, 0.8, 0.5), energy=4000, size=10, target=(0, 8, 0))
    k.light("AREA", (0, -6, 6), color=(1.0, 0.82, 0.55), energy=800, size=4, target=(0.4, 0, 1.4))
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT":
            o.visible_camera = False
            o.visible_glossy = False
    k.camera(tuple(cam), (0.0, 20.0, 3.6), lens=24)
    k.post(posterize=10, ink=0.85, bloom=0.4, bloom_threshold=1.2, saturation=1.15, contrast=8, vignette=0.25)
