"""REF-0400 as a Mahabharata frame (9:16): the dice hall of Hastinapura, a medium close-up of Shakuni seated at the
dice board, ivory pasha dice on the cloth before him, in saturated high-key court light: gold pillars, teal-blue
silk drapes, vermilion carpet, warm amber lamps. Eye-level broadcast portrait framing. (No TV show's actors,
headers, letterbox bars or emblems; the Karna rig stands in for Shakuni, no Shakuni rig exists.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Shakuni at the dice board"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Shakuni close-up at the centre of the frame", src="end_beats / shot_scale", tags=["shakuni"], min=0.12, where="center"),
    dict(item="Ivory dice on the dice board", src="middle_beats", tags=["dice"], min=0.002),
    dict(item="Dice board / chaupar cloth in the lower frame", src="middle_beats", tags=["board"], min=0.04, where="bottom"),
    dict(item="Ornate court behind: gold pillars and teal drapes", src="palette / blender_tasks", tags=["court"], min=0.15),
    dict(item="Eye-level MCU portrait framing", src="shot_scale / camera_angle", cam=dict(lens_min=50, dof=True)),
    dict(item="High-key saturated studio court light with warm amber rim", src="lighting", visual=True),
    dict(item="Gold, vermilion red, teal/royal blue, warm amber, skin tones", src="palette", visual=True),
]
VISUAL = {
    5: "partial: bright, even high-key studio light with saturated colour like the TV court shots; the amber rim from behind is weak and the lamps are only small bokeh dots",
    6: "pass: gold crown and armour, vermilion carpet/board, teal drapes, amber throne and warm skin tones",
}
# Shakuni is the Karna rig (moustache, sun breastplate), not a bearded Shakuni: no Shakuni rig exists.


def build(k):
    import bpy
    import _agent2 as a2
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.2, 0.15, 0.1), horizon=(0.3, 0.22, 0.15), ground=(0.1, 0.06, 0.04), strength=0.5)
    carpet = k.mat_noise("carpet", (0.45, 0.04, 0.03), (0.65, 0.1, 0.05), scale=6, rough=0.9)
    fl = k.plane("floor", 30, 30, (0, 2, 0), carpet)
    k.tag(fl, "court")
    teal = k.mat_noise("drape", (0.02, 0.18, 0.25), (0.05, 0.3, 0.38), scale=2, rough=0.6, bump=0.6)
    gold = k.mat("gold", (0.9, 0.62, 0.2), rough=0.3, metal=1.0)
    court = []
    for i in range(9):
        x = -4 + i * 1.0
        court.append(k.box(f"drape{i}", (0.9, 0.15, 7), (x, 4.0 + (i % 2) * 0.12, 3.5), teal))
    for x in (-1.9, 1.9, -3.8, 3.8):
        court.append(k.pillar((x, 2.8, 0), h=6, r=0.25, m=gold, name=f"gp{x}"))
    for c in court:
        k.tag(c, "court")
    # throne back and seat
    wood = k.mat("throne", (0.5, 0.2, 0.06), rough=0.5)
    k.tag(k.box("throne_back", (1.2, 0.12, 1.0), (0, 1.2, 0.5), wood), "court")
    k.box("seat", (1.0, 0.8, 0.45), (0, 0.15, 0.22), k.mat("cushion", (0.6, 0.06, 0.05), rough=0.8))
    h = k.hero("karna", (0, 0.15, 0.0), face=0, pose_name="seated", tag_name="shakuni")
    hp = a2.head_pos(h)
    # low table with chaupar cloth and dice
    k.box("table", (1.2, 0.7, 0.08), (0, -0.75, 0.6), wood)
    cloth = k.mat("chaupar", (0.75, 0.08, 0.06), rough=0.8)
    b = k.box("board", (1.1, 0.6, 0.01), (0, -0.75, 0.645), cloth)
    k.tag(b, "board")
    stripes = k.mat("chaupar_gold", (0.95, 0.75, 0.25), rough=0.5)
    for i, (sx, sy) in enumerate(((1.1, 0.08), (0.12, 0.6))):
        k.tag(k.box(f"stripe{i}", (sx, sy, 0.012), (0, -0.75, 0.647), stripes), "board")
    ivory = k.mat("ivory", (0.92, 0.86, 0.72), rough=0.35)
    dice = [k.box(f"die{i}", (0.09, 0.022, 0.022), (-0.15 + i * 0.12, -0.8 + 0.04 * i, 0.664), ivory,
                  rot=(0, 0, 20 * i - 15)) for i in range(3)]
    k.tag(k.join(dice, "dice"), "dice")
    # high-key studio lights plus warm amber rim and lamps
    k.light("AREA", (1.6, -2.5, 2.4), (1.0, 0.92, 0.82), 260, 2.5, target=hp)
    k.light("AREA", (-2.0, -2.0, 1.6), (0.9, 0.9, 1.0), 90, 3, target=hp)
    k.light("SPOT", (-1.2, 1.6, hp.z + 1.0), (1.0, 0.6, 0.25), 300, 0.3, target=hp)
    lamp = k.emission("lamp", (1.0, 0.7, 0.3), 6)
    for i, (x, z) in enumerate(((-1.2, 2.2), (1.3, 2.0), (-0.6, 2.6), (0.8, 2.7))):
        k.sphere(f"lamp{i}", 0.05, (x, 3.6, z), lamp, seg=8)
    k.camera((0.1, -2.1, hp.z - 0.05), (0, 0, hp.z - 0.25), lens=55, dof_target=hp, fstop=2.8)
    k.post(bloom=0.35, saturation=1.2, contrast=6, vignette=0.2, tint=(1.0, 0.9, 0.75, 0.06))
