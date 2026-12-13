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
VISUAL = {
    4: "partial: paper-white shrine arches and path against an ink-black dais and dark ponds read as stark graphic dualism around the glowing dancer, but the dancer stays mostly pale cyan with only thin magenta/gold edges",
    5: "partial: posterized ink-outlined architecture reads as an ink blueprint and the emissive figure as a shader-driven apparition; no wireframe/UV-grid layer, and the dancer is the Krishna rig in a mudra hold (no female dancer rig exists)",
}


def _iridescent_mat():
    import bpy
    m = bpy.data.materials.new("irid_dancer")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.7
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.12, 0.92, 1.0, 1)
    mid = ramp.color_ramp.elements.new(0.45)
    mid.color = (0.95, 0.20, 0.85, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.0, 0.82, 0.25, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6   # anime style clips emission above ~3 to white
    # spectral gradient up the body (object-space Z of the rig meshes ~0..1.9 m) plus a facing shimmer
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mz = nt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; mz.inputs[1].default_value = 0.42
    mf = nt.nodes.new("ShaderNodeMath"); mf.operation = "MULTIPLY"; mf.inputs[1].default_value = 0.35
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.use_clamp = True
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mz.inputs[0])
    nt.links.new(lw.outputs["Facing"], mf.inputs[0])
    nt.links.new(mz.outputs[0], ad.inputs[0])
    nt.links.new(mf.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=-0.05)
    k.world_sky(zenith=(0.68, 0.70, 0.72), horizon=(0.78, 0.78, 0.80), ground=(0.25, 0.25, 0.26), strength=0.7)

    # Monochrome off-white & charcoal-ink shrine architecture + lotus pond path
    paper_m = k.mat("paper_shrine", (0.86, 0.86, 0.85), rough=0.85, spec=0.1)
    ink_m = k.mat("ink_stone", (0.03, 0.03, 0.035), rough=0.75, spec=0.2)
    pond_m = k.mat("ink_pond", (0.09, 0.10, 0.11), rough=0.12, spec=0.8)

    hall = k.hall(length=28, width=9.0, h=6.0, spacing=4.5, m=paper_m, wall_m=paper_m, arches=True, back_wall=True, roof=True, name="shrine")
    for o in hall:
        k.tag(o, "shrine")
    # Axial stone path down center
    for i in range(12):
        k.tag(k.box(f"path_slab_{i}", (2.2, 1.1, 0.12), (0, -2.0 + i * 1.25, 0.06), paper_m), "shrine")
    k.tag(k.box("dancer_dais", (3.2, 3.2, 0.24), (0, 5.5, 0.12), ink_m), "shrine")

    # Lotus pond flanking both sides of the stone path
    for side in (-1, 1):
        k.tag(k.plane(f"pond_{side}", 3.5, 18.0, (side * 3.0, 4.0, 0.02), pond_m), "pond")
        for j in range(6):
            lx, ly = side * (2.2 + (j % 2) * 0.9), -0.5 + j * 1.6
            k.tag(k.disc(f"lpad_{side}_{j}", 0.34, (lx, ly, 0.04), ink_m, seg=18), "pond")
            k.tag(k.sphere(f"lbud_{side}_{j}", 0.11, (lx, ly, 0.11), paper_m, seg=10), "pond")

    # Iridescent classical dancer centered at vanishing point
    dancer = k.hero("krishna", (0.0, 5.5, 0.24), face=0, pose_name="mudra", scale=1.15, tag_name="dancer", silhouette=_iridescent_mat())
    dancer.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Clean ink-blueprint lighting + neon rim accents on dancer
    k.sun(azimuth=-20, elevation=55, color=(0.95, 0.96, 1.0), strength=2.6, angle=6.0)
    k.light("AREA", (0.0, -2.5, 3.5), color=(0.92, 0.95, 1.0), energy=700, size=5.0, target=(0, 5.5, 1.4))

    k.camera((0.0, -1.4, 1.4), (0.0, 5.5, 1.45), lens=30)
    k.post(bloom=0.55, bloom_threshold=0.85, posterize=14, ink=1.0, ink_color=(0.02, 0.02, 0.025), contrast=10, vignette=0.22)
