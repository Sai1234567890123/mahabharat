"""CON-0231 B&W ink-engraving two-shot: kneeling Satyavati pleading up at stoic, white-bearded Bhishma in a pillared
Hastinapur chamber; a dense cross-hatched column anchors frame left against a soft parchment back wall."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Satyavati Pleading Beside Stoic Bhishma (B&W Ink)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pleading Satyavati looking up with raised hand", src="description / camera_plan", tags=["satyavati"], min=0.04, where="left"),
    dict(item="Stoic armored Bhishma standing tall beside her", src="description / camera_plan", tags=["bhishma"], min=0.07, where="right"),
    dict(item="Pillared Hastinapur palace chamber with dark left foreground column", src="description / lighting_plan", tags=["chamber"], min=0.35),
    dict(item="Subtle upward gaze two-shot framing", src="camera_plan", cam=dict(lens_min=32, pitch_min=4)),
    dict(item="Dark cross-hatched left pillar contrast against sunlit parchment back wall", src="lighting_plan", visual=True),
    dict(item="Strict B&W ink comic/engraving look (Satyavati from primitives; no female rig)", src="style / palette", visual=True),
]
VISUAL = {
    4: "pass: a near-black cross-hatched column anchors frame left; the back wall is a light hatched paper tone with a carved frieze and niches, brightest behind Satyavati",
    5: "partial: strict black ink on off-white paper with screen-space cross-hatching reads as an engraving panel and Bhishma reads stoic with a white beard, but primitive Satyavati has a blank face (no female rig) and there are no impact subtitles",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1
    import _agent4 as a4
    import _agent5
    k.render_setup(samples=16, style="3d", exposure=0.0, look="None")
    k.world_sky(zenith=(0.9, 0.88, 0.83), horizon=(0.9, 0.88, 0.83), strength=1.0)
    Ld = (0.55, -0.55, 0.65)          # window light from upper right-front
    paper = (0.93, 0.9, 0.82)
    wall_m = a4.ink_hatch_mat("ink_wall", (0.2, -0.9, 0.3), tone=-0.12, scale=34, ao=0.95, ao_dist=0.9, paper=paper)
    niche_m = a4.ink_hatch_mat("ink_niche", Ld, tone=0.42, scale=40, ao=0.8, paper=paper)
    relief_m = a4.ink_hatch_mat("ink_relief", Ld, tone=0.05, scale=40, ao=0.9, ao_dist=0.5, paper=paper)
    floor_m = a4.ink_hatch_mat("ink_floor", Ld, tone=0.25, scale=36, ao=0.9, ao_dist=0.8, paper=paper)
    col_m = a4.ink_hatch_mat("ink_column", Ld, tone=0.1, scale=40, ao=0.7, paper=paper)
    fg_m = a4.ink_hatch_mat("ink_fg_column", Ld, tone=0.5, scale=44, ao=0.8, paper=paper)
    body_m = a4.ink_hatch_mat("ink_bhishma", Ld, tone=0.22, scale=46, ao=0.6, paper=paper)
    sari_m = a4.ink_hatch_mat("ink_sari", Ld, tone=-0.05, scale=46, ao=0.6, paper=paper)
    skin_m = a4.ink_hatch_mat("ink_skin", Ld, tone=0.12, scale=46, ao=0.5, paper=paper)
    hair_m = k.emission("ink_black", (0.02, 0.02, 0.02), 1.0)
    white = k.emission("paper_white", paper, 1.0)

    ch = [k.plane("floor", 20, 20, (0, 4, 0), floor_m),
          k.plane("back_wall", 14, 8, (0, 4.2, 4.0), wall_m, rot=(90, 0, 0))]
    for i, x in enumerate((-2.4, 2.6)):
        ch.append(k.pillar((x, 3.4, 0), h=3.6, r=0.3, m=col_m, bands=4, name=f"mid_col{i}"))
    ch.append(k.box("lintel", (7, 0.6, 0.45), (0.1, 3.4, 4.55), col_m))
    ch.append(k.arch((-2.4, 3.4, 4.3), (2.6, 3.4, 4.3), 0.9, 0.3, col_m, name="back_arch", pointed=1.0))
    ch.append(k.pillar((-1.2, -0.55, 0), h=3.6, r=0.3, m=fg_m, bands=3, name="fg_column"))
    # carved relief on the back wall: dado band, frieze and three arched niches so the parchment wall is not flat
    ch.append(k.box("dado", (14, 0.25, 0.7), (0, 4.05, 0.35), relief_m))
    ch.append(k.box("frieze", (14, 0.2, 0.35), (0, 4.08, 3.0), relief_m))
    for i, x in enumerate((-1.95, 2.75)):
        ch.append(k.box(f"niche{i}", (0.7, 0.3, 1.2), (x, 4.12, 1.75), niche_m))
        ch.append(k.arch((x - 0.42, 4.0, 2.35), (x + 0.42, 4.0, 2.35), 0.32, 0.1, relief_m, name=f"niche_arch{i}", pointed=1.0))
        for sx in (-0.42, 0.42):
            ch.append(k.box(f"niche_jamb{i}{sx}", (0.1, 0.2, 1.25), (x + sx, 4.0, 1.75), relief_m))
    for o in ch:
        k.tag(o, "chamber")

    # Satyavati kneeling, turned up toward Bhishma with her hands raised in a plea
    sat, _ = _agent1.woman(k, (-0.4, 0.6, 0.0), face=62, h=1.62, pose="kneel", saree=sari_m, border=body_m, skin=skin_m,
                           hair=hair_m, name="satyavati")
    k.tag(sat, "satyavati")

    # Bhishma: stoic, armoured, white hair and long white beard
    bh = k.hero("karna", (0.7, 1.45, 0.0), face=-38, pose_name="stand", tag_name="bhishma", silhouette=body_m)
    bh.turn("head", "X", 6, keep=True)
    bh.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    chin = a4.head_point(bh, 0.12)
    fwd = Vector((-math.sin(math.radians(38)), -math.cos(math.radians(38)), 0))
    beard = k.sphere("beard", 1.0, tuple(chin + fwd * 0.06 + Vector((0, 0, -0.12))), white, seg=16, scale=(0.085, 0.06, 0.17))
    k.tag(beard, "bhishma")
    for o in bh.rig.children_recursive:
        if any(w in o.name.lower() for w in ("earring", "kundal")):
            o.hide_render = True

    # low camera at Satyavati's eye line, looking up at Bhishma
    k.camera((-0.35, -2.9, 0.75), (0.25, 1.3, 1.25), lens=40)
    k.post(ink=1.0, ink_color=(0.0, 0.0, 0.0), saturation=0.0, contrast=16, vignette=0.22)
