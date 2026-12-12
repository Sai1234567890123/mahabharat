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
VISUAL = {5: "pending: ready for L4 render"}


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

    # Salt plain & striped badland cliffs
    plain = k.plane("salt_plain", 360.0, 360.0, (0.0, 45.0, -4.0), k.mat_noise("salt_m", (0.45, 0.40, 0.34), (0.62, 0.56, 0.46), scale=0.8, rough=0.9))
    mesas = k.mountains((0.0, 58.0, -4.5), width=110.0, height=20.0, depth=14.0, m=strata, seed=72, peaks=10, name="striped_mesas")
    mesas_l = k.mountains((-26.0, 35.0, -4.5), width=35.0, height=13.0, depth=10.0, m=strata, seed=73, peaks=5, name="mesa_l")
    for o in (plain, mesas, mesas_l):
        k.tag(o, "badlands")

    # Twin towering eroded chalk-white limestone spires
    sp1 = k.spire((-2.2, 22.0, -4.0), h=18.5, r=3.2, m=chalk, tiers=8, name="chalk_spire_1")
    sp2 = k.spire((4.8, 25.0, -4.0), h=16.0, r=2.8, m=chalk, tiers=7, name="chalk_spire_2")
    k.displace(sp1, 0.55, 1.8, seed=1)
    k.displace(sp2, 0.50, 1.8, seed=2)
    k.tag(sp1, "chalk_spires")
    k.tag(sp2, "chalk_spires")

    # Foreground cliff ledge + hooded traveler overlooking the badlands
    ledge = k.box("cliff_ledge", (6.5, 4.5, 3.0), (-1.4, -1.6, 0.2), dark_earth, rot=(0, -6, 12))
    k.tag(ledge, "cliff_ledge")
    cloak_m = k.mat("exile_cloak", (0.14, 0.13, 0.16), rough=0.82)
    ex = k.hero("arjuna", (-1.15, -1.5, 1.72), -155, "stand", tag_name="exile", silhouette=cloak_m)
    A.slim(ex, 1)
    k.tag(A.drape(k, "exile_cape", 0.85, 1.35, (-1.15, -1.6, 1.75), -155, cloak_m, folds=4, depth=0.07), "exile")

    k.camera((-1.6, -5.2, 2.2), (0.5, 22.0, 4.5), lens=26)
    k.post(mist=(24, 95, (0.68, 0.72, 0.76), 0.30), contrast=8, saturation=1.08, vignette=0.18)
