"""REF-0400 Royal court, TV-serial look: Krishna, crowned and garlanded, smiles in a bright Hastinapura court hung with
pink and saffron drapes, gold pillars and teal accents, high-key saturated studio light (middle beats 034-050: Krishna
beside the young princes). The reel is a TV edit framed between stark white borders (image band in the upper half);
we frame the shot the same way with cream border cards. No logos or captions. TARGET_CELL (4, 4)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Krishna Smiles in the Bright Hastinapura Court"
TARGET_CELL = (4, 4)
CHECKLIST = [
    dict(item="Crowned Krishna, chest-up portrait", src="middle_beats", tags=["krishna"], min=0.06),
    dict(item="Pink / saffron court drapes", src="middle_beats / palette", tags=["drapes"], min=0.03),
    dict(item="Gold court pillars", src="palette", tags=["pillars"], min=0.01),
    dict(item="Young prince beside him (primitive)", src="middle_beats", tags=["prince"], min=0.005),
    dict(item="Stark white letterbox borders", src="palette", tags=["backdrop_matte"], min=0.5),
    dict(item="Eye-level portrait framing", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=8)),
    dict(item="High-key saturated TV studio light; gold, vermilion, teal, pink", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    cam = Vector((0.15, -1.9, 1.35))
    k.world_sky(zenith=(0.3, 0.2, 0.25), horizon=(0.4, 0.3, 0.3), strength=0.8)
    h = k.hero("krishna", (0, 0, 0), face=-12, pose_name="stand")
    k.tag(h.rig, "krishna")
    pink = k.mat("drape_pink", (0.85, 0.3, 0.5), 0.7)
    saf = k.mat("drape_saffron", (0.95, 0.5, 0.08), 0.7)
    teal = k.mat("drape_teal", (0.05, 0.45, 0.5), 0.7)
    D = []
    for i, x in enumerate((-2.4, -1.2, 0.3, 1.5, 2.7)):
        D.append(k.box(f"drape{i}", (1.0, 0.05, 4.0), (x, 2.5 + 0.2 * (i % 2), 2.0), (pink, saf, teal)[i % 3]))
    _s5.tag_all(k, D, "drapes")
    gold = k.mat("gold", (0.9, 0.65, 0.2), 0.3, metal=1.0)
    P = [k.pillar((x, 1.8, 0), h=3.5, r=0.18, m=gold, name=f"pil{i}") for i, x in enumerate((-1.8, 1.0, 2.2))]
    _s5.tag_all(k, P, "pillars")
    skin = k.mat("prince_skin", (0.55, 0.35, 0.25), 0.6)
    pc = [_s5.figure(k, (-0.75, 0.9, 0), k.mat("prince_robe", (0.9, 0.75, 0.3), 0.6), h=1.45, name="prince"),
          k.sphere("prince_crown", 0.1, (-0.75, 0.9, 1.5), gold, seg=10, scale=(1, 1, 0.8))]
    _s5.tag_all(k, pc, "prince")
    k.light("AREA", (0.8, -2.0, 2.5), color=(1.0, 0.95, 0.9), energy=350, size=2.5, target=(0, 0, 1.6))
    k.light("AREA", (-1.2, -1.5, 1.8), color=(1.0, 0.9, 0.85), energy=150, size=2, target=(0, 0, 1.6))
    camo = k.camera(tuple(cam), (0, 0, 1.3), lens=30)
    _s5.letterbox(k, camo, band=0.21, offset=0.16, color=(1.0, 0.96, 0.9), strength=4.0)
    k.post(bloom=0.3, saturation=1.3, contrast=8)
