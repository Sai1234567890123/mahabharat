"""REF-0415 rebuilt as an original Rakshasa-brute lookdev sheet (9:16, Blender studio 3D): a bulky beak-masked
Rakshasa with a spiked gada, shown twice on a turntable stage. Behind and left, the work-in-progress model in
MatCap studio grey with crimson armour, ivory beak mask and a gold wireframe overlay; in front and right, the finished
cel/toon version in vivid violet and crisp white with black outlines, in its breathing idle (knees soft, chest up).
Both are built from primitives (no rakshasa rig) on a neutral Blender-grey backdrop."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Rakshasa brute lookdev: grey WIP model vs violet toon final"
TARGET_CELL = None
CHECKLIST = [
    dict(item="WIP brute in studio grey with crimson armour", src="middle_beats / palette", tags=["brute_wip"], min=0.04),
    dict(item="Finished toon brute in violet and white", src="middle_beats / palette", tags=["brute_toon"], min=0.06),
    dict(item="Spiked mace in the brute's grip", src="middle_beats", tags=["mace"], min=0.006),
    dict(item="Beak-shaped mask on the head", src="start_beats / middle_beats", tags=["mask"], min=0.003),
    dict(item="Gold wireframe overlay on the WIP model", src="palette / vfx_elements", tags=["wire"], min=0.003),
    dict(item="Ground-plane turntable stage", src="camera_angle", tags=["stage"], min=0.05),
    dict(item="Front-three-quarter, roughly eye-level character framing", src="camera_angle", cam=dict(z_min=0.8, z_max=2.4)),
    dict(item="Neutral MatCap grey WIP vs flat bright cel shading with crisp outlines on violet/white", src="lighting / art_style",
         visual=True),
]
VISUAL = {
    7: "pass: WIP model reads neutral grey studio/MatCap with crimson plates and a gold wire overlay; the final model is flat "
       "violet/white cel with black outline rims, though the outline only catches some silhouette edges and the toon brute "
       "turns more side-on than front-three-quarter",
}


def _brute(k, name, loc, face, body, armor, mask_m, mace_m, breathe=0.0):
    """bulky beak-masked Rakshasa (~2.5 m) from primitives; returns (body_obj, mask_obj, mace_obj)"""
    import _agent5 as a5
    z = -0.06 * breathe              # knee bounce
    P, A = [], []
    for s in (-1, 1):
        P.append(a5.beam(k, f"{name}_thigh{s}", (s * 0.28, 0, 1.0 + z), (s * 0.36, -0.12, 0.5 + z), 0.22, 0.19, body))
        P.append(a5.beam(k, f"{name}_shin{s}", (s * 0.36, -0.12, 0.5 + z), (s * 0.38, 0.0, 0.08), 0.19, 0.15, body))
        A.append(k.box(f"{name}_foot{s}", (0.28, 0.45, 0.14), (s * 0.38, -0.1, 0.07), armor))
        A.append(k.sphere(f"{name}_knee{s}", 0.16, (s * 0.37, -0.2, 0.52 + z), armor, seg=16))
    A.append(k.cyl(f"{name}_belt", 0.5, 0.38, (0, 0, 0.88 + z), armor, seg=24, r2=0.46))
    P.append(k.sphere(f"{name}_torso", 0.62, (0, 0, 1.55 + z), body, seg=20, scale=(1.18, 0.85, 0.95 + 0.05 * breathe)))
    A.append(k.sphere(f"{name}_chestplate", 0.5, (0, -0.28, 1.5 + z), armor, seg=20, scale=(1.0, 0.45, 0.9)))
    for s in (-1, 1):
        sh = (s * 0.78, 0, 1.9 + z)
        el = (s * 1.0, -0.15, 1.35 + z)
        hd = (s * 0.88, -0.48, 1.08 + z)
        A.append(k.sphere(f"{name}_pauldron{s}", 0.34, sh, armor, seg=18, scale=(1.1, 1.0, 0.8)))
        P.append(a5.beam(k, f"{name}_arm{s}", sh, el, 0.2, 0.17, body))
        P.append(a5.beam(k, f"{name}_fore{s}", el, hd, 0.17, 0.16, body))
        A.append(a5.beam(k, f"{name}_bracer{s}", el, hd, 0.19, 0.18, armor))
        P.append(k.sphere(f"{name}_fist{s}", 0.16, hd, body, seg=14))
    P.append(k.sphere(f"{name}_neck", 0.24, (0, -0.05, 2.12 + z), body, seg=14))
    A.append(k.sphere(f"{name}_helm", 0.3, (0, 0.02, 2.32 + z), armor, seg=18, scale=(1.0, 1.05, 0.9)))
    for s in (-1, 1):
        A.append(a5.beam(k, f"{name}_horn{s}", (s * 0.22, 0.02, 2.45 + z), (s * 0.42, 0.08, 2.78 + z), 0.07, 0.01, armor, seg=8))
    M = [a5.beam(k, f"{name}_beak", (0, -0.2, 2.32 + z), (0, -0.7, 2.12 + z), 0.17, 0.01, mask_m, seg=12),
         k.sphere(f"{name}_brow", 0.22, (0, -0.2, 2.36 + z), mask_m, seg=14, scale=(1.2, 0.5, 0.6))]
    # spiked gada in the right fist (screen left for a figure facing the camera), held upright
    g0 = (-0.88, -0.5, 0.75 + z)
    g1 = (-0.92, -0.62, 2.0 + z)
    G = [a5.gada(k, g0, g1, mace_m, r=0.24, name=f"{name}_gada")]
    for i in range(10):
        a = 2 * math.pi * i / 10
        v = (math.cos(a), math.sin(a) * 0.9, 0.35 * ((i % 2) * 2 - 1))
        c = (g1[0] + v[0] * 0.2, g1[1] + v[1] * 0.2, g1[2] + v[2] * 0.2)
        G.append(a5.beam(k, f"{name}_spike{i}", c, (c[0] + v[0] * 0.2, c[1] + v[1] * 0.2, c[2] + v[2] * 0.2), 0.05, 0.0, mace_m, seg=6))
    out = []
    for parts, nm in ((P + A, "body"), (M, "mask"), (G, "mace")):
        o = k.join(parts, f"{name}_{nm}")
        o.location = loc
        o.rotation_euler = (0, 0, math.radians(face))
        out.append(o)
    return out


def build(k):
    import _agent5 as a5
    k.render_setup(samples=16, style="3d", exposure=0.1)
    cam = (1.5, -5.6, 1.35)
    k.world_sky(zenith=(0.22, 0.22, 0.23), horizon=(0.3, 0.3, 0.31), ground=(0.18, 0.18, 0.18), strength=1.0)
    # neutral Blender-grey cyclorama and two turntable discs
    k.plane("cyc_floor", 40, 40, (0, 0, -0.02), k.mat("cyc_grey", (0.16, 0.16, 0.165), 0.8))
    k.plane("cyc_wall", 40, 20, (0, 9, 10), k.mat("cyc_wall", (0.2, 0.2, 0.21), 0.9), rot=(90, 0, 0))
    disc = k.mat("turntable", (0.32, 0.32, 0.33), 0.5)
    ring = k.emission("turn_ring", (1.0, 0.55, 0.15), 1.2)
    for nm, (x, y) in (("tt_wip", (-1.75, 2.2)), ("tt_toon", (0.55, 0.0))):
        k.tag(k.cyl(nm, 1.5, 0.06, (x, y, 0), disc, seg=64), "stage")
        k.tag(k.torus(nm + "_ring", 1.52, 0.015, (x, y, 0.06), ring, seg=96, minor=4), "stage")
    # WIP model: matcap grey, crimson armour, ivory mask, gold wireframe overlay
    grey = k.mat("wip_grey", (0.32, 0.32, 0.32), 0.55, spec=0.6)
    crimson = k.mat("wip_crimson", (0.55, 0.04, 0.04), 0.45)
    ivory = k.mat("wip_ivory", (0.85, 0.82, 0.74), 0.5)
    wb, wm, wg = _brute(k, "wip", (-1.75, 2.2, 0.06), -25, grey, crimson, ivory, grey)
    k.tag(wb, "brute_wip"); k.tag(wm, "mask"); k.tag(wg, "mace")
    gold = k.emission("wire_gold", (1.0, 0.7, 0.2), 1.5)
    k.tag(a5.wire_overlay(wb, gold, thick=0.008, name="wip_wire"), "wire")
    # finished toon model: violet/white cel with black outlines, breathing idle
    violet = a5.toon_mat("toon_violet", (0.38, 0.1, 0.7), outline_w=0.32)
    white = a5.toon_mat("toon_white", (0.92, 0.9, 0.95), outline_w=0.32)
    dark = a5.toon_mat("toon_dark", (0.15, 0.05, 0.25))
    tb, tm, tg = _brute(k, "toon", (0.55, 0.0, 0.06), -30, violet, white, white, dark, breathe=1.0)
    k.tag(tb, "brute_toon"); k.tag(tm, "mask"); k.tag(tg, "mace")
    # flat studio lighting: big soft key, fill, rim
    k.light("AREA", (4, -6, 6), color=(1, 1, 1), energy=1500, size=5, target=(0, 1, 1.3))
    k.light("AREA", (-5, -4, 3), color=(0.9, 0.92, 1.0), energy=500, size=5, target=(0, 1, 1.3))
    k.light("AREA", (0, 6, 5), color=(1, 1, 1), energy=700, size=3, target=(0, 1, 1.5))
    k.camera(cam, (-0.55, 1.1, 1.2), lens=38)
    k.post(bloom=0.1, vignette=0.15, contrast=6, saturation=1.05)
