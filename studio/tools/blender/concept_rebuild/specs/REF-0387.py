"""REF-0387 War-council night in Duryodhana's tent (reel rebuild, original scene, 9:16 anime / cel-shaded): an eye-level
medium two-shot inside a royal-indigo war tent on the eve of Kurukshetra; Karna (right) and Duryodhana (left) stand
side by side in solemn counsel, Karna's raised hand cradling a small glowing blue orb; deep royal-blue night light with
silver highlights, a carved gold chariot wheel leans against the tent pole behind them and a vermilion war flag hangs at
the back; through the tent flap, a sliver of the warm dusty camp. (Duryodhana is a kit Kaurava soldier figure: one rigged
hero per scene.)"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna and Duryodhana in the royal-blue war tent"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in solemn counsel in the two-shot", src="start_beats", tags=["karna"], min=0.04),
    dict(item="Duryodhana beside him", src="start_beats", tags=["duryodhana"], min=0.02),
    dict(item="Royal-indigo war-tent interior", src="start_beats / lighting", tags=["tent"], min=0.2),
    dict(item="Carved gold chariot wheel prop", src="blender_tasks / end_beats", tags=["wheel"], min=0.008),
    dict(item="Vermilion war flag", src="palette", tags=["flag"], min=0.004),
    dict(item="Glowing blue cosmic orb in hand", src="vfx_elements / end_beats", tags=["orb"], min=0.0008),
    dict(item="Eye-level medium two-shot", src="camera_angle / shot_scale", cam=dict(z_min=1.2, z_max=2.0, pitch_min=-10, pitch_max=10)),
    dict(item="Deep royal-blue night tent light with silver and warm gold highlights, vermilion accent; solemn brotherhood",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {7: "partial: deep royal-blue tent with silver rim, gold wheel, vermilion flag and a blue orb at Karna's chest read as the solemn night council; but Duryodhana is a helmeted kit spearman with a round shield (no rig, reads as a guard, not a king), the floor rug goes magenta under posterize, and the 'sunlit dust' contrast is absent (the camp-flap sliver is hidden)"}


def build(k):
    import math
    import bpy
    from mathutils import Vector
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.01, 0.02, 0.08), horizon=(0.03, 0.05, 0.15), strength=0.4)
    k.ground(c1=(0.03, 0.035, 0.07), c2=(0.06, 0.06, 0.1), scale=0.5)
    indigo = k.mat("tent_indigo", (0.04, 0.07, 0.35), 0.8)
    indigo2 = k.mat("tent_indigo_dark", (0.02, 0.035, 0.2), 0.8)
    T = [A.drape(k, "back_drape", 9.0, 4.5, (0, 5.0, 0), 0, indigo, folds=9, depth=0.15)]
    for sx in (-1, 1):
        T.append(A.drape(k, f"side_drape{sx}", 7.0, 4.5, (sx * 4.2, 1.6, 0), sx * 90, indigo2, folds=7, depth=0.15))
    T.append(k.cyl("tent_roof", 6.5, 3.0, (0, 2.0, 4.4), indigo2, seg=24, r2=0.15))
    T.append(k.plane("rug", 8, 7, (0, 2, 0.01), k.mat("rug", (0.12, 0.05, 0.08), 0.9)))
    for o in T:
        k.tag(o, "tent")
    # tent flap gap at the back-left: warm dusty camp beyond
    k.tag(k.plane("camp_beyond", 3, 4, (-2.6, 5.6, 2), A.gradient_emit("camp_glow", (0.75, 0.45, 0.2), (0.35, 0.18, 0.1), 0.8,
                                                                          axis="Y", lo=-2, hi=2), rot=(90, 0, 0)), "camp")
    pole_m = k.mat("pole_wood", (0.12, 0.07, 0.04), 0.7)
    k.tag(k.cyl("tent_pole", 0.08, 5.5, (0.4, 3.2, 0), pole_m, seg=12), "tent")
    # carved gold chariot wheel leaning on the pole behind them
    gold = k.mat("wheel_gold", (0.9, 0.6, 0.2), 0.3, metal=1.0)
    wl = k.wheel((1.1, 3.4, 0.95), r=0.95, spokes=12, m=gold, rim_m=gold, face=80, name="gold_wheel")
    for o in (wl if isinstance(wl, (list, tuple)) else [wl]):
        o.rotation_euler.x += math.radians(-8)
        k.tag(o, "wheel")
    # vermilion war flag hanging at the back right
    k.tag(A.drape(k, "war_flag", 0.9, 1.6, (1.25, 4.6, 1.6), 0, k.mat("vermilion", (0.75, 0.08, 0.03), 0.7), folds=3, depth=0.06), "flag")
    k.cyl("flag_staff", 0.03, 3.8, (1.25, 4.62, 0), pole_m, seg=8)
    # silver war-council table props: low table with a silver bowl and map
    silver = k.mat("silver", (0.75, 0.78, 0.85), 0.25, metal=1.0)
    k.tag(k.box("council_table", (1.8, 0.8, 0.7), (-0.2, 3.0, 0.35), k.mat("table", (0.08, 0.05, 0.03), 0.6)), "tent")
    k.tag(k.sphere("silver_bowl", 0.18, (-0.6, 3.0, 0.78), silver, seg=16, scale=(1, 1, 0.5)), "tent")
    # Duryodhana: kit Kaurava figure, left of frame, turned toward Karna
    d = k.kit("krk_kaurava_soldier", (-0.6, 1.3, 0), face=-20, scale=1.05)
    k.tag(d, "duryodhana")
    for c in d.children_recursive:
        k.tag(c, "duryodhana")
    # Karna (rigged), right, counsel gesture with the orb in his raised hand
    A.register_poses2(k)
    h = k.hero("karna", (0.5, 1.2, 0), face=15, pose_name="counsel", tag_name="karna")
    A.no_hero_subsurf()
    hp = A.hand(h, "R")
    k.tag(k.sphere("orb", 0.08, tuple(hp + Vector((0.05, -0.3, -0.18))), k.emission("orb_m", (0.4, 0.75, 1.0), 6.0), seg=16), "orb")
    k.tag(k.sphere("orb_glow", 0.13, tuple(hp + Vector((0.05, -0.3, -0.18))), k.glow_falloff("orb_g", (0.3, 0.6, 1.0), 1.2, 1.5)),
          "orb_glow")
    k.light("POINT", tuple(hp + Vector((0, -0.3, 0.1))), color=(0.35, 0.65, 1.0), energy=40, size=0.1)
    # lighting: royal-blue key from the left, silver rim behind, small warm gold lamp low right
    k.light("AREA", (-3.0, -2.5, 3.0), color=(0.3, 0.45, 1.0), energy=900, size=3, target=(0, 1.2, 1.4))
    k.light("AREA", (1.5, 4.2, 3.2), color=(0.75, 0.82, 1.0), energy=500, size=2, target=(0, 1.2, 1.5))
    k.light("POINT", (2.2, 2.4, 1.1), color=(1.0, 0.6, 0.25), energy=60, size=0.1)
    k.tag(k.sphere("lamp_flame", 0.05, (2.2, 2.4, 1.1), k.emission("lamp_m", (1.0, 0.6, 0.2), 8.0), seg=8, scale=(1, 1, 1.8)), "lamp")
    k.camera((0.0, -1.7, 1.5), (0.0, 2.0, 1.2), lens=30)
    k.post(bloom=0.3, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.35, saturation=1.1, contrast=10)
