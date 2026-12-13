"""REF-0262 Mace-duel previs in black/white with red accents (Bhima vs Duryodhana blocking): on a pure white page, a
stark black hill slope cuts the lower frame; two small black silhouettes clash with gadas on the ridge (Arjuna rig
as the Bhima stand-in, primitive Duryodhana), a jagged crimson impact spike bursts at the strike, a red tracking ring
marks the hitter's shoulder pivot, grey ink smear arcs and silhouette dust plumes kick off the ridge, faint grey
perspective grid lines in the white. All flat emission (unlit line-art look)."""
TITLE = "Previs: Bhima vs Duryodhana gada clash on a black ridge, red impact spike"
TARGET_CELL = (2, 0)
CHECKLIST = [
    dict(item="Stark black hill silhouette", src="end_beats", tags=["hill"], min=0.12, where="bottom"),
    dict(item="Two duelling silhouettes with maces", src="mahabharata_application / end_beats", tags=["fighters"], min=0.01),
    dict(item="Jagged crimson impact spikes", src="end_beats / vfx_elements", tags=["red_fx"], min=0.006),
    dict(item="Red tracking / pivot ring", src="end_beats / vfx_elements", tags=["ring"], min=0.004),
    dict(item="Grey motion-smear arcs and silhouette dust plumes", src="vfx_elements", tags=["smears"], min=0.01),
    dict(item="White page with faint perspective floor grid", src="art_style / palette", tags=["page"], min=0.4),
    dict(item="Unlit high-contrast black-and-white with pure red impact accents", src="lighting", visual=True),
    dict(item="Pure white, black/grey ink, stark crimson", src="palette", visual=True),
]
VISUAL = {
    6: 'pass: unlit flat black silhouettes on a pale page, red impact spikes and ring are the only colour',
    7: 'partial: white/black/grey/crimson palette as asked, but the page is light grey rather than pure white and the black hill fills the lower half, leaving the floor grid as faint lines at the bottom',
}


def build(k):
    import sys, pathlib, random, math
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _s3 as S
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(1, 1, 1), horizon=(1, 1, 1), ground=(1, 1, 1), strength=1.0)
    white = k.emission("page", (0.95, 0.95, 0.94), 1.6)
    ink = k.emission("ink", (0.02, 0.02, 0.02), 1.0)
    grey = k.emission("grey", (0.55, 0.55, 0.55), 1.0)
    lgrey = k.emission("lgrey", (0.82, 0.82, 0.82), 1.3)
    red = k.emission("red", (0.9, 0.05, 0.05), 1.6)
    cam = (0, -14, 1.5)
    k.tag(k.plane("page", 300, 300, (0, 60, 0), white, rot=(90, 0, 0)), "page")
    G = []
    for i in range(-12, 13):
        G.append(k.ribbon(f"gx{i}", [(i * 3, -10, 0), (i * 3, 60, 0)], [0.03, 0.03], lgrey, up=(0, 0, 1)))
    for j in range(20):
        G.append(k.ribbon(f"gy{j}", [(-40, -10 + j * 3.5, 0), (40, -10 + j * 3.5, 0)], [0.03, 0.03], lgrey, up=(0, 0, 1)))
    S.tag_all(k, G, "page")
    # black hill: slope rising to the right, ridge line jagged
    rnd = random.Random(4)
    pts = [(-12 + i * 1.2, -2, 1.0 + i * 0.18 + rnd.uniform(-0.05, 0.05)) for i in range(21)]
    hill = []
    for i in range(20):
        (x0, y0, z0), (x1, y1, z1) = pts[i], pts[i + 1]
        hill.append(k.ribbon(f"hill{i}", [(x0, y0, -15), (x0, y0, z0)], [1.25, 1.25], ink, up=(0, 1, 0)))
    hl = k.join(hill, "hill")
    k.tag(hl, "hill")
    # fighters on the ridge
    bh = k.hero("arjuna", (-0.9, -2.2, 2.67), -80, "sword_draw", scale=0.95, silhouette=ink)
    k.tag(bh.rig, "fighters")
    hp = S.hand_pos(bh, "R")
    g1 = S.mace(k, hp - Vector((0, 0, 0.3)), hp + Vector((0.6, 0, 0.9)), ink, ink, r=0.2, name="gada1")
    du = S.figure(k, (1.0, -2.2, 2.95), ink, h=1.8, robe=False, arms="out", name="duryodhana", crown=True, face=0)
    g2 = S.mace(k, (1.3, -2.2, 4.1), (0.55, -2.2, 5.0), ink, ink, r=0.2, name="gada2")
    S.tag_all(k, [g1, g2, du], "fighters")
    # crimson impact spike at the clash
    c = Vector((0.4, -2.4, 4.9))
    sp = []
    for i in range(9):
        a = rnd.uniform(0, 6.28)
        L = rnd.uniform(0.6, 1.6)
        d = Vector((math.cos(a), 0, math.sin(a)))
        sp.append(k.ribbon(f"spike{i}", [c, c + d * L], [0.32, 0.0], red, up=(0, 1, 0)))
    sp.append(k.sphere("spike_core", 0.25, tuple(c), red, seg=10))
    S.tag_all(k, sp, "red_fx")
    ring = k.torus("pivot_ring", 0.6, 0.07, tuple(S.bone_pos(bh, "upper_arm.R") if "upper_arm.R" in bh.pb else hp) ,
                   red, seg=48, minor=6, rot=(90, 0, 0))
    ring.location.y -= 0.6
    k.tag(ring, "ring")
    # grey smear arcs + dust plumes off the ridge
    sm = [k.smear((0.0, -2.6, 3.9), 1.6, 20, 160, width=0.35, color=(0.5, 0.5, 0.5), strength=1.0)]
    for i in range(4):
        x = -2.6 + i * 1.6
        z = 1.0 + (x + 12) / 1.2 * 0.18
        sm.append(k.sphere(f"plume{i}", rnd.uniform(0.25, 0.5), (x, -2.5, z + 0.15), grey if i % 2 else ink, seg=10,
                           scale=(1.5, 0.5, 1)))
    S.tag_all(k, sm, "smears")
    k.camera(cam, (0, 0, 3.4), lens=42)
    k.post(contrast=10, ink=0.6, posterize=6)
