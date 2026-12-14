"""CON-0372 Pandava Vanavasam desolate chalk badlands (natural landscape aerial/OTS look): OTS hooded exile on a
dark foreground cliff ledge overlooking terracotta-striped ochre badlands and twin towering eroded chalk-white
limestone spires under crisp golden-hour directional sunlight and pale powder-blue sky."""
import math

TITLE = "Vanavasam badlands: hooded exile overlooking twin chalk spires & striped mesas"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hooded exile figure on the foreground cliff overlooking the canyon", src="description / camera", tags=["exile"], min=0.025, where="left"),
    dict(item="Dark foreground rocky cliff ledge framing the OTS view", src="description", tags=["cliff_ledge"], min=0.10, where="bottom"),
    dict(item="Twin towering eroded chalk-white limestone spires in midground", src="description / palette", tags=["chalk_spires"], min=0.10),
    dict(item="Terracotta-striped ochre badland cliffs and cracked salt plain", src="palette / required_assets", tags=["badlands"], min=0.22),
    dict(item="OTS elevated foreground-framed cliff landscape view", src="camera", cam=dict(lens_max=32, z_min=1.4, z_max=3.5, pitch_min=0)),
    dict(item="Crisp late-afternoon directional sunlight carving shadows across chalk spires under pale blue sky", src="lighting", visual=True),
]
VISUAL = {5: "partial: crisp low side sun throws long shadows from the twin chalk spires and boulders under a pale powder-blue sky; the spires read as eroded bottle shapes rather than sharp jagged needles, the mesas are rounded striped domes, and the exile is a plain hooded primitive cloak over the rig"}


def _strata_mat(name):
    import bpy
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 0.8; wv.inputs["Distortion"].default_value = 2.5
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2; ramp.color_ramp.elements[0].color = (0.48, 0.24, 0.14, 1)
    ramp.color_ramp.elements[1].position = 0.85; ramp.color_ramp.elements[1].color = (0.76, 0.56, 0.34, 1)
    mid = ramp.color_ramp.elements.new(0.5); mid.color = (0.64, 0.42, 0.22, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.24, 0.46, 0.78), horizon=(0.74, 0.84, 0.92), ground=(0.45, 0.34, 0.22), strength=1.05)
    k.sun(azimuth=-62, elevation=24, color=(1.0, 0.88, 0.68), strength=4.5)

    chalk = k.mat_noise("chalk_bone", (0.66, 0.62, 0.54), (0.84, 0.80, 0.72), scale=1.2, rough=0.88, bump=0.55)
    dark_earth = k.mat_noise("eroded_earth", (0.16, 0.14, 0.13), (0.28, 0.24, 0.20), scale=1.5, rough=0.9, bump=0.5)
    strata = _strata_mat("badlands_strata")

    import _agent3 as A3
    # Salt plain & terracotta-striped badland mesas (crags with baked scale + strata shader; k.mountains floated)
    salt = k.mat_noise("salt_m", (0.62, 0.56, 0.46), (0.78, 0.72, 0.6), scale=0.8, rough=0.9, bump=0.3)
    plain = k.plane("salt_plain", 400.0, 400.0, (0.0, 120.0, 0.0), salt)
    mesa_m = A3.strata_mat("mesa_strata", (0.5, 0.24, 0.13), (0.82, 0.62, 0.4), (0.66, 0.42, 0.22), scale=0.18, distort=3.0)
    bad = [plain]
    for mi, (mx, my, sx, sy, sz) in enumerate(((-34, 62, 16, 7, 9), (-8, 74, 14, 6, 11), (18, 68, 18, 7, 8),
                                               (44, 60, 14, 6, 10), (-52, 44, 10, 6, 7))):
        bad.append(A3.crag(k, (mx, my, 0.5), (sx, sy, sz), mesa_m, seed=72 + mi, strength=0.1, size=0.12, name=f"mesa{mi}"))
    for o in bad:
        k.tag(o, "badlands")

    # Twin towering eroded chalk-white limestone spires
    # each spire = wide eroded base + narrow jagged pinnacle (one ellipsoid read as a smooth egg)
    spires = [A3.crag(k, (-2.0, 26.0, 2.5), (4.2, 4.0, 5.5), chalk, seed=1, strength=0.14, size=0.12, name="chalk_spire_1b"),
              A3.crag(k, (-2.2, 26.0, 11.0), (2.4, 2.3, 9.0), chalk, seed=3, strength=0.13, size=0.09, name="chalk_spire_1"),
              A3.crag(k, (7.0, 30.0, 2.0), (3.6, 3.4, 4.8), chalk, seed=2, strength=0.14, size=0.12, name="chalk_spire_2b"),
              A3.crag(k, (7.2, 30.0, 9.5), (2.0, 2.0, 7.8), chalk, seed=4, strength=0.13, size=0.09, name="chalk_spire_2")]
    for o in spires:
        k.tag(o, "chalk_spires")

    # Elevated foreground cliff ledge + hooded traveler (back to camera, left third) overlooking the badlands
    ledge = [k.box("cliff_ledge", (12.0, 10.0, 3.0), (-1.0, -4.0, 0.0), dark_earth)]
    ledge += A3.rocks(k, (-1.0, 0.6, 1.5), (5.5, 0.6), 7, r=(0.4, 0.9), m=dark_earth, seed=72, name="ledge_rock")
    for o in ledge:
        k.tag(o, "cliff_ledge")
    cloak_m = k.mat("exile_cloak", (0.14, 0.13, 0.16), rough=0.82)
    ex = k.hero("arjuna", (-1.5, -1.0, 1.5), 180, "stand", tag_name="exile", silhouette=cloak_m)
    # hooded travelling cloak over the rig (primitives)
    hood = [k.cyl("exile_cloak_body", 0.36, 1.35, (-1.5, -0.95, 1.55), cloak_m, seg=16, r2=0.2),
            k.sphere("exile_hood", 0.16, (-1.5, -0.93, 3.25), cloak_m, seg=16, scale=(1.0, 1.05, 1.15))]
    for o in hood:
        k.tag(o, "exile")

    k.camera((0.0, -6.0, 3.0), (2.0, 30.0, 5.0), lens=26)
    k.post(mist=(30, 160, (0.68, 0.72, 0.76), 0.30), contrast=8, saturation=1.08, vignette=0.18)
