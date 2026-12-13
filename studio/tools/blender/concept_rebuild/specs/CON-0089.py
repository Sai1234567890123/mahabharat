"""CON-0089 Macro Divine Iris Glow Cut (Kurukshetra, Karna_Vs_Arjuna). REF-0030 look: smash-cut from the gold impact
flash to an extreme 135 mm macro of Karna's eye, molten gold light blazing inside the iris, warm key from the aura below,
crimson-black arena falling off behind. Built as a stylized dark-shaded macro eye (no hero rig needed at this scale:
1 unit = 1 cm)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Macro Divine Iris Glow Cut"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Extreme macro eye close-up filling the frame", src="description / camera", tags=["eye"], min=0.08, where="center"),
    dict(item="Molten gold light glowing inside the iris", src="description / lighting", tags=["iris"], min=0.02),
    dict(item="Bronze skin, lids and snarling brow around the eye (hero face)", src="assets / shot_scale", tags=["face"], min=0.3),
    dict(item="Golden aura embers rising past the eye", src="vfx_elements", tags=["embers"], min=0.002),
    dict(item="135 mm macro ECU", src="camera", cam=dict(lens_min=120)),
    dict(item="Intense warm key + glowing iris emission against crimson-black", src="lighting / palette", visual=True),
    dict(item="Stylized dark-shaded 3D with additive flare (impact-cut energy)", src="style", visual=True),
]
VISUAL = {5: "partial: glowing molten-orange iris with a black pupil and gold catchlights, warm key and crimson-brown surround falling to black at the top; the sclera reads as a large yellow bulb and the skin is a flat red-brown slab, not detailed bronze skin",
          6: "partial: stylized macro eye with additive gold highlights and bloom, but the embers fall like rain streaks rather than rising sparks, and the lids and brow barely read"}


def _almond(w=1.25, up=0.62, lo=0.42, n=40, tilt=0.12):
    pts = []
    for i in range(n + 1):
        x = -w + 2 * w * i / n
        u = max(0.0, 1 - (x / w) ** 2)
        pts.append((x, up * u ** 0.75 + tilt * x / w))
    for i in range(n - 1, 0, -1):
        x = -w + 2 * w * i / n
        u = max(0.0, 1 - (x / w) ** 2)
        pts.append((x, -lo * u ** 0.9 + tilt * 0.4 * x / w))
    return pts


def _iris_mat(k, name="iris_m"):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    # radial fibres: noise stretched by angle -> use wave rings + noise
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "RINGS"; wave.inputs["Scale"].default_value = 3.0
    wave.inputs["Distortion"].default_value = 6.0; wave.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, 0.85, 0.35, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.3, 0.07, 0.0, 1)
    e = cr.elements.new(0.45); e.color = (1.0, 0.5, 0.03, 1)
    e = cr.elements.new(0.85); e.color = (0.75, 0.2, 0.0, 1)
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.6
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
    nt.links.new(wave.outputs["Fac"], mix.inputs[0]); mix.inputs[1].default_value = 0.18
    nt.links.new(mr.outputs["Result"], mix.inputs[2])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.6
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bmesh
    import bpy
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.0, 0.004), horizon=(0.09, 0.005, 0.012), ground=(0.02, 0.0, 0.0), strength=1.0)
    # eyeball (sclera), iris, pupil, cornea
    sclera = k.mat("sclera", (0.55, 0.42, 0.32), rough=0.3)
    ball = k.sphere("eyeball", 1.5, (0, 0, 0), sclera, seg=48)
    k.tag(ball, "eye")
    iris = k.disc("iris", 0.62, (0, -1.505, 0.05), _iris_mat(k), rot=(90, 0, 0), seg=64)
    k.tag(iris, "iris")
    pupil = k.disc("pupil", 0.2, (0, -1.51, 0.05), k.emission("pupil_m", (0, 0, 0), 0.0), rot=(90, 0, 0), seg=48)
    k.tag(pupil, "iris")
    limbal = k.torus("limbal", 0.62, 0.035, (0, -1.508, 0.05), k.mat("limbal_m", (0.05, 0.01, 0.0)), rot=(90, 0, 0), seg=64, minor=6)
    k.tag(limbal, "iris")
    glass = k.mat("cornea_m", (1, 1, 1), rough=0.02)
    b = glass.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.38
    cornea = k.sphere("cornea", 0.72, (0, -1.43, 0.05), glass, seg=40, scale=(1, 0.45, 1))
    k.tag(cornea, "iris")
    # molten-gold reflection smear + catchlights on the cornea (stylized)
    gold_hi = k.emission("catch_m", (1.0, 0.85, 0.45), 18)
    k.tag(k.ribbon("reflect", [Vector((-0.42, -1.78, 0.32)), Vector((-0.1, -1.79, 0.46)), Vector((0.28, -1.78, 0.36))],
                   [0.05, 0.09, 0.03], gold_hi, up=(0, 1, 0)), "iris")
    k.tag(k.sphere("catch2", 0.06, (0.26, -1.8, -0.18), gold_hi, seg=10), "iris")
    # eyeball brought forward so it fills the almond opening (it sat 1.5 deep and showed the black socket); the glass
    # cornea renders as a dark lens at preview samples, so it is hidden from render
    for o in (ball, iris, pupil, limbal, cornea):
        o.location.y -= 0.10
    for o in [o for o in bpy.context.scene.objects if o.name in ("reflect", "catch2")]:
        o.location.y -= 0.10
    cornea.hide_render = True
    # socket behind the lid opening, skin slab with an almond opening cut through it
    k.sphere("socket", 2.2, (0, 0.9, 0), k.mat("socket_m", (0.05, 0.015, 0.01), rough=0.8), seg=24)
    skin = k.mat_noise("skin", (0.22, 0.09, 0.04), (0.14, 0.055, 0.025), scale=3.0, rough=0.45, bump=0.25)
    face = k.box("face", (9, 0.6, 6), (0, -0.82, 0.2), skin)
    sub = face.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 3
    bm = bmesh.new()
    vs = [bm.verts.new((x, -3.0, z)) for x, z in _almond()]
    f = bm.faces.new(vs)
    bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in bm.verts:
        if v not in vs:
            v.co.y = 3.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cut = k.mesh_obj("almond", bm)
    cut.location = (0, 0, 0.05); cut.hide_render = True; cut.hide_viewport = True
    bo = face.modifiers.new("bool", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = cut; bo.solver = "EXACT"
    k.tag(face, "face")
    # lids: dark upper lash line, softer lower rim, heavy furrowed brow (snarl)
    pts = _almond()
    n = len(pts) // 2
    ink = k.mat("lash_m", (0.01, 0.005, 0.004), rough=0.6)
    upper = [Vector((x * 1.02, -1.14, z + 0.07)) for x, z in pts[:n + 1]]
    k.tag(k.ribbon("lash_upper", upper, [0.02] + [0.13] * (len(upper) - 2) + [0.02], ink, up=(0, 1, 0)), "face")
    lower = [Vector((x, -1.13, z - 0.02)) for x, z in pts[n:]]
    k.tag(k.ribbon("lid_lower", lower, [0.015] + [0.05] * (len(lower) - 2) + [0.015], k.mat("lidl", (0.2, 0.08, 0.04)), up=(0, 1, 0)),
          "face")
    lid = k.mat_noise("lid", (0.18, 0.075, 0.035), (0.12, 0.05, 0.02), scale=4, rough=0.5, bump=0.2)
    crease = [Vector((x * 1.08, -1.16, z * 1.35 + 0.32)) for x, z in pts[3:n - 2]]
    k.tag(k.ribbon("lid_crease", crease, [0.05] * len(crease), k.mat("crease_m", (0.12, 0.05, 0.02)), up=(0, 1, 0)), "face")
    brow = [Vector((-2.2, -1.25, 1.35)), Vector((-1.2, -1.3, 1.25)), Vector((-0.2, -1.32, 1.05)), Vector((0.9, -1.3, 1.15)),
            Vector((1.9, -1.25, 1.45))]
    k.tag(k.ribbon("brow", brow, [0.18, 0.32, 0.36, 0.3, 0.12], ink, up=(0, 1, 0)), "face")
    k.tag(k.box("brow_ridge", (4.6, 0.5, 0.5), (-0.1, -1.05, 1.2), lid, rot=(0, -6, 0)), "face")
    # golden aura embers rising across the lens, crimson rim from behind
    k.tag(A.embers((0, -2.4, 0), (2.2, 0.6, 1.3), n=90, color=(1.0, 0.45, 0.08), strength=4, seed=5, streak=0.25, dirn=(0.3, 0, 1),
                   name="embers"), "embers")
    k.light("AREA", (-1.5, -6, -3.0), color=(1.0, 0.68, 0.25), energy=700, size=3.0, target=(0, -1.5, 0.2))
    k.light("AREA", (3.5, 1.5, 2.5), color=(1.0, 0.08, 0.06), energy=500, size=2.0, target=(0, -1, 0.5))
    k.light("POINT", (0, -3.5, 0.6), color=(1.0, 0.75, 0.35), energy=40, size=0.2)
    k.camera((0.15, -13.6, 0.15), (0, -1.5, 0.15), lens=135, roll=3)
    k.post(bloom=0.4, bloom_threshold=1.2, contrast=12, saturation=1.2, vignette=0.45)
