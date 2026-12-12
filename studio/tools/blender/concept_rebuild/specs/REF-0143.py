"""REF-0143 Chandamama-style painted plate (reel 9:16, classical Telugu gouache/tempera illustration): a straight-on
full-frame painted page framed in a vermilion-and-gold border: Krishna in gold crown and yellow-gold silk stands in a
garden of emerald trees under a cobalt sky while Draupadi (primitive figure, vermilion saree; no female rig) kneels
offering a lotus. High-saturation painted chiaroscuro, warm gold highlights. Original Mahabharata staging, no captions."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Chandamama-Style Painted Plate: Krishna and Draupadi in the Garden"
CHECKLIST = [
    dict(item="Crowned Krishna in classical jewellery as the central figure", src="mahabharata_application",
         tags=["krishna"], min=0.05, where="center"),
    dict(item="Kneeling woman in a vermilion saree drape", src="mahabharata_application", tags=["draupadi"], min=0.02),
    dict(item="Emerald-green trees framing the scene", src="palette", tags=["trees"], min=0.08),
    dict(item="Cobalt-blue painted sky", src="palette", tags=["sky"], min=0.08),
    dict(item="Vermilion and antique-gold painted border (full-frame plate)", src="shot_scale / palette",
         tags=["border"], min=0.08),
    dict(item="Straight-on flat framing", src="camera_angle", cam=dict(pitch_max=6, pitch_min=-6)),
    dict(item="High-saturation painted chiaroscuro, warm gold highlights, jewel-toned shadows", src="lighting / style",
         visual=True),
    dict(item="Palette vermilion, antique gold, emerald, ochre skin, cobalt sky", src="palette", visual=True),
]
TARGET_CELL = (4, 5)
VISUAL = {
    6: "partial: saturated warm-gold key on Krishna with cool blue fill reads painted (kuwahara), but the chiaroscuro is "
       "softer and plainer than the dense gouache plates; the reel cells are mostly a talking head in front of an "
       "orange door, so vs_target_cell stays low (concept text wins: we rebuild the illustration, not the presenter)",
    7: "pass: vermilion border and saree, gold trim and crown, emerald trees and grass, cobalt sky. Draupadi is a "
       "primitive figure (no female rig), moved into frame after preview 2 (checked with --check-only)",
}


def build(k):
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.05, 0.12, 0.6), horizon=(0.15, 0.3, 0.75), ground=(0.2, 0.25, 0.1), strength=0.8)
    k.sun(azimuth=-35, elevation=40, color=(1.0, 0.8, 0.5), strength=4.0)
    k.ground(size=80, c1=(0.12, 0.3, 0.08), c2=(0.3, 0.42, 0.12), scale=0.8)
    cam = Vector((0, -5.0, 1.45))
    sky = _s2.grad_card(k, "sky", (0, 18, 7), (40, 22), (0.2, 0.4, 0.85), (0.02, 0.07, 0.5), strength=1.0)
    k.tag(sky, "sky")
    bark = k.mat("bark_m", (0.25, 0.14, 0.07), 0.8)
    leaf = k.mat("leaf_m", (0.03, 0.32, 0.1), 0.7)
    T = [k.tree((-3.2, 5, 0), h=9, trunk_r=0.5, canopy_r=3.2, bark=bark, leaf=leaf, seed=1, name="tree_l"),
         k.tree((3.4, 6, 0), h=10, trunk_r=0.55, canopy_r=3.5, bark=bark, leaf=leaf, seed=2, name="tree_r"),
         k.tree((0.8, 13, 0), h=8, trunk_r=0.4, canopy_r=3.0, bark=bark, leaf=leaf, seed=3, name="tree_b")]
    _s2.tag_all(k, T, "trees")
    k.hero("krishna", (0.35, 0, 0), face=-12, pose_name="mudra", tag_name="krishna")
    saree = k.mat("saree_m", (0.85, 0.12, 0.04), 0.55)
    d = _s2.figure(k, (-0.72, -0.85, 0), saree, face=-70, h=1.6, pose="kneel", name="draupadi", skirt=True)
    k.tag(d, "draupadi")
    gold = k.mat("gold_m", (0.9, 0.62, 0.2), 0.3, metal=1.0)
    k.tag(k.sphere("lotus", 0.12, (-0.42, -1.05, 0.95), k.mat("lotus_m", (1.0, 0.45, 0.6), 0.5)), "draupadi")
    # lotus pond strip in front
    k.plane("pond", 6, 1.2, (0, -1.7, 0.01), k.mat("pond_m", (0.05, 0.2, 0.45), 0.15))
    for i, x in enumerate((-2.2, -1.0, 1.4, 2.4)):
        k.sphere(f"pad{i}", 0.22, (x, -1.7, 0.02), k.mat("pad_m", (0.1, 0.45, 0.12), 0.6), seg=12, scale=(1, 1, 0.08))
    k.light("AREA", (2.5, -4, 5), color=(1.0, 0.78, 0.45), energy=900, size=3, target=(0, 0, 1.2))
    k.light("AREA", (-3, 2, 3), color=(0.3, 0.35, 1.0), energy=250, size=3, target=(0, 0, 1.2))
    # painted vermilion/gold plate border just in front of the lens
    camo = k.camera(tuple(cam), (0, 0, 1.35), lens=40)
    verm = k.emission("verm_m", (0.75, 0.22, 0.05), 1.0)
    gm = k.emission("goldb_m", (0.9, 0.62, 0.15), 1.2)
    B = []
    hw, hh = 0.076, 0.135          # half frame size at 0.3 m with a 40 mm lens on a 36 mm sensor (9:16)
    t, g = 0.009, 0.002
    for nm, (x, y, sx, sy) in dict(top=(0, hh - t / 2 + 0.003, 0.2, t + 0.006), bot=(0, -hh + t / 2 - 0.003, 0.2, t + 0.006),
                                   l=(-hw + t / 2 - 0.003, 0, t + 0.006, 0.3), r=(hw - t / 2 + 0.003, 0, t + 0.006, 0.3)).items():
        b = k.plane("border_" + nm, sx, sy, (x, y, -0.3), verm); b.parent = camo; B.append(b)
    for nm, (x, y, sx, sy) in dict(top=(0, hh - t - g, 2 * hw - 2 * t, g), bot=(0, -hh + t + g, 2 * hw - 2 * t, g),
                                   l=(-hw + t + g, 0, g, 2 * hh - 2 * t), r=(hw - t - g, 0, g, 2 * hh - 2 * t)).items():
        b = k.plane("gold_" + nm, sx, sy, (x, y, -0.299), gm); b.parent = camo; B.append(b)
    _s2.tag_all(k, B, "border")
    k.post(kuwahara=6, saturation=1.35, contrast=10, vignette=0.15, tint=(1.0, 0.85, 0.6, 0.1))
