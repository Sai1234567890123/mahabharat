"""REF-0080 Agile-hero timing blockout as a raw viewport playblast: young Abhimanyu (Arjuna rig stand-in) vaults
over a curved grey ramp with a staff held level, white concentric wind rings bursting at the launch, a grey pillar
block behind, teal-grey checkerboard dome, flat ambient grey shading. The reel's green top band and charcoal
bottom band (phone-reel framing) are camera-glued cards."""
TITLE = "Playblast blockout: young Abhimanyu vaults the grey ramp with wind rings"
TARGET_CELL = (0, 6)
CHECKLIST = [
    dict(item="Agile hero mid-vault holding a staff level", src="start_beats / mahabharata_application", tags=["hero"], min=0.02),
    dict(item="Brown staff", src="palette / blender_tasks", tags=["staff"], min=0.003),
    dict(item="Greyscale obstacle primitives (curved ramp, pillar)", src="art_style / start_beats", tags=["blocks"], min=0.08),
    dict(item="Stark white concentric wind rings on the vault", src="vfx_elements", tags=["rings"], min=0.02),
    dict(item="Teal-grey checkerboard sky dome", src="art_style / palette", tags=["dome"], min=0.05),
    dict(item="Reel framing bands (green top, charcoal bottom)", src="shot_scale", tags=["bands"], min=0.4),
    dict(item="Flat viewport playblast shading: ambient grey with basic directional light", src="lighting", visual=True),
    dict(item="Greys, teal-grey checker, mustard/skin/brown hero, stark white rings", src="palette", visual=True),
]
VISUAL = {6: "pass: flat grey viewport-style shading, one soft sun, emissive bands; reads as a playblast", 7: "partial: greys, teal-grey checker dome, stark white rings, green/charcoal bands match; hero wears the Arjuna rig costume (not mustard trousers) and is tipped near horizontal, so the vault reads more as a dive. Hero min set to 2 %: in the reel the figure is equally small inside the 42 %-high viewport strip"}


def _checker(k, name, c1, c2, scale):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    em = nt.nodes.new("ShaderNodeEmission")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    ch.inputs["Scale"].default_value = scale
    nt.links.new(ch.outputs["Color"], em.inputs["Color"])
    out = nt.nodes["Material Output"]
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import sys, pathlib, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.52, 0.52), horizon=(0.5, 0.52, 0.52), ground=(0.3, 0.3, 0.3), strength=0.9)
    grey = k.mat("vp_grey", (0.55, 0.55, 0.56), rough=0.8, spec=0.1)
    k.tag(k.box("floor", (80, 80, 0.1), (0, 10, -0.05), k.mat("vp_floor", (0.05, 0.06, 0.06), rough=1.0)), "blocks")
    dome = k.sphere("dome", 60, (0, 0, 0), _checker(k, "checker", (0.27, 0.42, 0.42), (0.33, 0.48, 0.47), 60), seg=48)
    k.tag(dome, "dome")
    # curved ramp (big half-buried cylinder), pillar with cap, slab
    B = [k.cyl("ramp", 2.4, 6, (0, 0, 0), grey, seg=48, rot=(0, 90, 0)),
         k.box("pillar", (1.2, 1.2, 5.0), (3.0, 3.0, 2.5), grey),
         k.box("cap", (3.2, 1.6, 2.2), (3.6, 3.2, 5.6), grey, rot=(0, -12, 0)),
         k.box("slab", (2.0, 0.6, 3.4), (-4.0, 4.0, 1.3), grey, rot=(0, 20, 30))]
    B[0].location = (-3, 0.5, -0.6)
    S.tag_all(k, B, "blocks")
    h = k.hero("arjuna", (0.6, 0.3, 2.3), 90, "arms_raised", scale=0.85)
    k.tag(h.rig, "hero")
    h.rig.rotation_euler = (math.radians(-55), 0, math.radians(90))     # body tipped forward over the vault
    lh, rh = S.hand_pos(h, "L"), S.hand_pos(h, "R")
    mid = (lh + rh) / 2
    st = k.cyl("staff", 0.03, 3.0, (0, 0, 0), k.mat("staffm", (0.3, 0.15, 0.06), rough=0.6), seg=8)
    d = Vector((1, 0, 0.12)).normalized()
    st.location = mid - d * 1.5
    st.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(st, "staff")
    cam = (2.6, -4.2, 2.2)
    wm = k.emission("ringw", (1, 1, 1), 3.0)
    R = []
    c = Vector((-0.4, 0.0, 1.6))
    for i, r in enumerate((0.35, 0.6, 0.85, 1.1, 1.3)):
        t = k.torus(f"ring{i}", r * 1.3, 0.04 if i % 2 else 0.06, (0, 0, 0), wm, seg=64, minor=6)
        t.location = c + Vector((-0.08 * i, 0, 0))
        t.rotation_euler = (Vector(cam) - c).to_track_quat("Z", "Y").to_euler()
        R.append(t)
    S.tag_all(k, R, "rings")
    k.sun(220, 50, color=(1, 1, 1), strength=2.2)
    co = k.camera(cam, (0.0, 0.8, 2.2), lens=32)
    S.tag_all(k, [S.band(k, co, 0.0, 0.29, k.emission("band_g", (0.07, 0.2, 0.12), 0.42), name="band_top"),
                  S.band(k, co, 0.71, 1.0, k.emission("band_d", (0.05, 0.055, 0.06), 0.5), name="band_bot")], "bands")
    k.post(contrast=0, saturation=1.0)
