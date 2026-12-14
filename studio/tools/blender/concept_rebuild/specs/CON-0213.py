"""CON-0213 Axial symmetry lotus-pond path: B&W ink-blueprint shrine contrasting iridescent mudra dancer."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "B&W Shrine Path & Iridescent Classical Dancer"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Iridescent classical dancer centered at vanishing point in mudra pose", src="description / camera_plan", tags=["dancer"], min=0.02, where="center"),
    dict(item="Monochrome paper-white and ink-black sacred shrine arches and pathway", src="description / lighting_plan", tags=["shrine"], min=0.35),
    dict(item="Symmetrical lotus-pond flanking pathway borders", src="description", tags=["pond"], min=0.06, where="bottom"),
    dict(item="Eye-level axial symmetry looking straight down the pond path", src="camera_plan", cam=dict(lens_max=38)),
    dict(item="Stark B&W graphic shrine contrasted with luminous cyan/magenta/gold dancer", src="lighting_plan", visual=True),
    dict(item="Experimental hybrid ink-blueprint architecture and iridescent shader figure", src="style / palette", visual=True),
]
VISUAL = {4: "pass: paper-white hatched stone and ink-black sanctum door, pond and outlines frame a dancer banded in cyan, violet, magenta and gold; strong graphic dualism at thumbnail size",
          5: "partial: ink-hatched pillars with black wire overlay and blueprint ashlar lines read as a drawn shrine and the figure as a shader apparition; the dancer is the Krishna rig in a built aramandi pose (no female dancer rig), and the pillar hatching blotches a little under posterize"}


def _iridescent_mat():
    """spectral bands: facing angle + vertical waves sweep cyan -> violet -> magenta -> gold over the figure"""
    import bpy
    m = bpy.data.materials.new("irid_dancer")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.6
    wv.inputs["Distortion"].default_value = 3.0; wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = 0.55
    nt.links.new(wv.outputs["Fac"], mix.inputs[0]); nt.links.new(lw.outputs["Facing"], mix.inputs[2])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mix.outputs[0], fr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cols = [(0.0, (0.0, 0.75, 1.0)), (0.3, (0.3, 0.05, 1.0)), (0.55, (1.0, 0.0, 0.55)), (0.8, (1.0, 0.6, 0.0)), (1.0, (0.0, 0.75, 1.0))]
    ramp.color_ramp.elements[0].position = cols[0][0]; ramp.color_ramp.elements[0].color = (*cols[0][1], 1)
    ramp.color_ramp.elements[1].position = cols[-1][0]; ramp.color_ramp.elements[1].color = (*cols[-1][1], 1)
    for p, c in cols[1:-1]:
        e = ramp.color_ramp.elements.new(p); e.color = (*c, 1)
    nt.links.new(fr.outputs[0], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.25
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def _dance(h):
    """Bharatanatyam aramandi: half-sit, knees out, one arm stretched in pataka, the other raised over the head"""
    from moves import arm
    h.move("torso", (0, 0, -0.16))
    h.move("foot_ik.L", (0.22, 0.02, 0)); h.move("foot_ik.R", (-0.22, 0.02, 0))
    arm(h, "L", (1, -0.05, 0.05), (1, -0.1, 0.08), (0.6, -0.1, 0.8))
    arm(h, "R", (0.75, -0.1, 0.6), (-0.55, -0.15, 0.8), (-0.9, -0.1, 0.25))
    h.fingers("L", 5); h.fingers("R", 10)
    h.turn("head", "Y", -10)
    h.turn("chest", "Y", 5, keep=True)


def build(k):
    import bpy
    import _agent3
    import _agent5
    k.POSES["a5_dance"] = _dance
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.86, 0.86, 0.84), horizon=(0.93, 0.92, 0.89), ground=(0.3, 0.3, 0.3), strength=0.9)

    # paper-white stone with ink cross-hatching, ink-black wire overlay = blueprint shrine
    paper_m = _agent5.hatch_mat("paper_hatch", light=(0.9, 0.89, 0.86), dark=(0.06, 0.06, 0.07), scale=45.0)
    ink_m = k.mat("ink_stone", (0.03, 0.03, 0.035), rough=0.8, spec=0.1)
    wire_m = k.emission("ink_wire", (0.0, 0.0, 0.0), 1.0)
    pond_m = k.mat("ink_pond", (0.01, 0.012, 0.015), rough=0.06, spec=0.9)
    lotus_m = k.mat("lotus_paper", (0.92, 0.9, 0.86), rough=0.7)

    hall = k.hall(length=24, width=8.0, h=5.0, spacing=4.0, m=paper_m, wall_m=paper_m, arches=True, back_wall=False, roof=False, name="shrine")
    for o in hall:
        k.tag(o, "shrine")
        if "_p" in o.name or "_x" in o.name:
            k.tag(_agent5.wire_overlay(o, wire_m, thick=0.012), "shrine")
    # dark sanctum doorway behind the dancer so she glows against ink-black
    wall_m = k.mat("paper_wall", (0.84, 0.83, 0.8), rough=0.9, spec=0.05)
    k.tag(k.box("sanctum_wall", (12.0, 0.8, 9.0), (0, 13.0, 4.5), wall_m), "shrine")
    for r in range(9):  # ink ashlar courses + joints = blueprint lines on the wall
        z = 0.5 + r * 0.95
        k.tag(k.box(f"course_{r}", (12.0, 0.05, 0.035), (0, 12.58, z), wire_m), "shrine")
        for c in range(9):
            x = -6.0 + c * 1.5 + (0.75 if r % 2 else 0.0)
            if abs(x) > 1.7 and abs(x) < 6.0:
                k.tag(k.box(f"joint_{r}_{c}", (0.035, 0.05, 0.95), (x, 12.58, z + 0.475), wire_m), "shrine")
    k.tag(k.box("sanctum_door", (2.8, 0.2, 4.4), (0, 12.55, 2.4), ink_m), "shrine")
    k.tag(k.arch((-1.4, 12.4, 4.4), (1.4, 12.4, 4.4), 1.0, 0.35, paper_m, name="door_arch", pointed=1.0), "shrine")
    # axial stone path (alternating slabs)
    for i in range(13):
        k.tag(k.box(f"path_slab_{i}", (2.0, 0.95, 0.12), (0, -1.0 + i * 1.0, 0.06), paper_m), "shrine")
    k.tag(k.box("dancer_dais", (2.8, 2.4, 0.3), (0, 8.6, 0.15), ink_m), "shrine")
    k.tag(k.box("floor_ink", (30, 40, 0.2), (0, 6, -0.2), ink_m), "shrine")

    # lotus pond: ink-black mirror water both sides, paper lotus pads and buds
    for side in (-1, 1):
        k.tag(k.plane(f"pond_{side}", 2.6, 16.0, (side * 2.4, 4.0, 0.03), pond_m), "pond")
        k.tag(k.box(f"pond_rim_{side}", (0.18, 16.0, 0.16), (side * 1.12, 4.0, 0.08), paper_m), "pond")
        for j in range(7):
            lx, ly = side * (1.7 + (j % 2) * 1.2), -0.3 + j * 1.5
            k.tag(k.disc(f"lpad_{side}_{j}", 0.32, (lx, ly, 0.05), paper_m, seg=18), "pond")
            k.tag(k.cyl(f"lbud_{side}_{j}", 0.11, 0.3, (lx + 0.1, ly, 0.05), lotus_m, seg=8, r2=0.01), "pond")

    # iridescent dancer at the vanishing point
    dancer = k.hero("krishna", (0.0, 8.6, 0.3), face=0, pose_name="a5_dance", scale=1.2, tag_name="dancer", silhouette=_iridescent_mat())
    dancer.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # flat graphic key so the paper reads white, hatch carries the ink
    k.sun(azimuth=-25, elevation=50, color=(1.0, 1.0, 0.98), strength=3.2, angle=4.0)
    k.light("POINT", (0.0, 7.0, 1.6), color=(0.7, 0.3, 1.0), energy=20, size=0.3).visible_camera = False

    k.camera((0.0, 0.0, 1.4), (0.0, 8.6, 1.15), lens=36)
    k.post(bloom=0.45, bloom_threshold=0.9, posterize=12, ink=1.0, ink_color=(0.01, 0.01, 0.015), contrast=12, vignette=0.2)
