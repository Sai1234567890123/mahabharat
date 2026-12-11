"""CON-0173 Staging: extreme close-up of Hanuman's face turned 90 degrees in frame, eyes closed in meditative calm,
vermilion tilak flanked by ash-white vibhuti, breath vapour drifting from the nostrils, rudraksha beads crisp in the
foreground; warm ember rim light grazing fur and brow against a plum smoke void. Built from primitives + particle fur
(no Hanuman hero in the kit)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Hanuman, Breath Before the Storm"
TARGET_CELL = (6, 4)
CHECKLIST = [
    dict(item="Hanuman's face filling the frame, eyes closed", src="description", tags=["face", "fur"], min=0.15),
    dict(item="Vermilion tilak stripe flanked by ash-white vibhuti lines", src="description / palette", tags=["tilak"], min=0.006),
    dict(item="Rudraksha beads in the foreground", src="description", tags=["beads"], min=0.004),
    dict(item="Subtle breath vapour drifting from the nostrils", src="vfx", tags=["breath"], min=0.002),
    dict(item="ECU, 90-degree rotated/canted framing, shallow DOF", src="camera", cam=dict(lens_min=70)),
    dict(item="Warm ember-amber side/rim light grazing fur and brow against a dusty smoky void", src="lighting", visual=True),
    dict(item="Bronze/terracotta skin, charcoal-umber fur, vermilion tilak, plum-smoke background", src="palette", visual=True),
]
VISUAL = {5: "partial: ember rim and warm key grazing the fur and brow, dark plum void; skin reads as smooth plastic, no pore or bristle detail",
          6: "partial: terracotta skin, umber particle fur, vermilion tilak with white vibhuti, plum background; the face is built from primitive blobs (no Hanuman asset), far from hyper-real"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(2)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.05, 0.06), horizon=(0.3, 0.14, 0.15), ground=(0.08, 0.04, 0.04), strength=0.3)
    smoke = k.mat_noise("smoke", (0.1, 0.04, 0.05), (0.45, 0.22, 0.24), scale=3, rough=1.0, bump=0.0)
    k.plane("void", 4, 4, (0, 0.8, 0), smoke, rot=(90, 0, 0))
    skin = k.mat_noise("skin", (0.16, 0.06, 0.035), (0.4, 0.2, 0.11), scale=60, rough=0.55, bump=0.6)
    fur_m = k.mat_noise("fur", (0.03, 0.018, 0.012), (0.2, 0.11, 0.06), scale=20, rough=0.6)
    # head: furred skull, bare face mask, protruding muzzle, heavy brow, closed lids
    head = k.sphere("skull", 0.125, (0, 0.04, 0.02), fur_m, seg=48, scale=(1.0, 1.0, 1.1))
    F = [k.sphere("mask", 0.105, (0, -0.035, 0.02), skin, seg=48, scale=(0.95, 0.7, 1.05)),
         k.sphere("muzzle", 0.07, (0, -0.1, -0.05), skin, seg=32, scale=(1.15, 0.85, 0.8)),
         k.sphere("brow", 0.05, (0, -0.095, 0.045), skin, seg=32, scale=(2.0, 0.6, 0.5)),
         k.sphere("chin", 0.045, (0, -0.07, -0.1), skin, seg=24, scale=(1.3, 0.9, 0.7))]
    lid = k.mat("lid", (0.18, 0.08, 0.04), 0.5)
    for sx in (-1, 1):
        F.append(k.sphere(f"lid{sx}", 0.022, (sx * 0.038, -0.11, 0.022), lid, seg=16, scale=(1.3, 0.55, 0.6)))
        F.append(k.box(f"lash{sx}", (0.04, 0.004, 0.003), (sx * 0.038, -0.123, 0.016), k.mat("lash", (0.02, 0.01, 0.01), 0.6)))
        F.append(k.sphere(f"nostril{sx}", 0.008, (sx * 0.016, -0.165, -0.04), k.mat("nos", (0.04, 0.02, 0.015), 0.7), seg=10))
    face = k.join(F, "face")
    k.displace(face, 0.004, 0.02, 3)
    k.tag(face, "face")
    # particle fur on the skull + beard ruff
    def furify(o, n, length, seed):
        ps = o.modifiers.new("fur", "PARTICLE_SYSTEM").particle_system
        st = ps.settings
        st.type = "HAIR"; st.count = n; st.hair_length = length; st.use_advanced_hair = True
        st.radius_scale = 0.0012; st.root_radius = 1.0; st.tip_radius = 0.15
        st.child_type = "INTERPOLATED"; st.rendered_child_count = 8; st.child_percent = 4; st.child_radius = 0.02
        st.roughness_2 = 0.03; st.kink = "CURL"; st.kink_amplitude = 0.004
        st.material = 1
        ps.seed = seed
        vg = o.vertex_groups.new(name="furmask")       # no fur on the face side (normals toward camera, -Y)
        for v in o.data.vertices:
            w = max(0.0, min(1.0, (v.normal.y + 0.35) / 0.4))
            if w > 0:
                vg.add([v.index], w, "REPLACE")
        ps.vertex_group_density = "furmask"
        ps.vertex_group_length = "furmask"
    head.data.materials.append(fur_m)
    furify(head, 5000, 0.05, 1)
    ruff = k.torus("ruff", 0.12, 0.05, (0, -0.01, -0.06), fur_m, seg=48, minor=16, scale=(1.05, 0.9, 1.0))
    ruff.data.materials.append(fur_m)
    furify(ruff, 4000, 0.06, 2)
    k.tag(head, "fur"); k.tag(ruff, "fur")
    # tilak: vermilion stripe up the forehead, white vibhuti lines either side (laid on the brow/mask curve)
    red = k.mat("tilak", (0.75, 0.04, 0.02), 0.4)
    ash = k.mat("vibhuti", (0.9, 0.88, 0.82), 0.8)
    T = []
    for i in range(8):
        z = 0.06 + i * 0.011
        y = -0.098 + (z - 0.06) ** 2 * 3.0 + i * 0.002
        T.append(k.box(f"tr{i}", (0.012, 0.004, 0.012), (0, y - 0.004, z), red))
        for sx in (-1, 1):
            T.append(k.box(f"tw{i}{sx}", (0.005, 0.004, 0.012), (sx * 0.013, y - 0.002, z), ash))
    k.tag(k.join(T, "tilak"), "tilak")
    # rudraksha beads, crisp, slung across the foreground
    bead = k.mat_noise("rudraksha", (0.12, 0.04, 0.02), (0.35, 0.15, 0.06), scale=120, rough=0.5, bump=1.0)
    B = []
    for i in range(16):
        t = i / 15
        x = -0.16 + 0.32 * t
        B.append(k.sphere(f"bead{i}", 0.011, (x, -0.2, -0.13 + 0.06 * (2 * t - 1) ** 2), bead, seg=12))
    k.tag(k.join(B, "beads"), "beads")
    # breath vapour wisps from the nostrils
    wm = k.glow_falloff("breath_m", (0.95, 0.85, 0.8), 0.35, 2.0)
    for i in range(4):
        sx = (-1, 1)[i % 2]
        p0 = Vector((sx * 0.016, -0.17, -0.045))
        pts = [p0 + Vector((sx * 0.01 * j + rnd.uniform(-0.004, 0.004), -0.025 * j, -0.012 * j)) for j in range(5)]
        w = k.ribbon(f"breath{i}", pts, [0.002, 0.006, 0.01, 0.013, 0.015], wm, up=(1, 0, 0))
        w.visible_shadow = False
        k.tag(w, "breath")
    # light: ember rim from the side/behind + low warm key + faint plum fill
    k.light("AREA", (0.35, 0.25, 0.1), color=(1.0, 0.45, 0.15), energy=45, size=0.3, target=(0, 0, 0))
    k.light("AREA", (-0.3, -0.35, 0.05), color=(1.0, 0.6, 0.35), energy=9, size=0.4, target=(0, -0.1, 0))
    k.light("AREA", (0.0, -0.6, -0.3), color=(0.6, 0.35, 0.45), energy=3, size=1.0, target=(0, 0, 0))
    k.camera((0.02, -1.05, 0.0), (0, 0, -0.005), lens=85, roll=90, dof_target=(0, -0.12, 0.02), fstop=2.0)
    k.post(bloom=0.4, vignette=0.45, contrast=10, saturation=1.05, tint=(1.0, 0.82, 0.8, 0.08))
