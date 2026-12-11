"""CON-0113 Astra release impact frame: medium shot of Arjuna (bare-chested) thrusting an energy-charged arm out, caught
on the stark black/white inversion frame of an anime impact breakdown: ink-black silhouette against blown white, a
flaming electric-cyan aura, a spiked white starburst at the palm, ink-blot and blood-maroon splatter, jagged black
ground spikes erupting from the forest-ruin floor."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra Release: Impact-Frame Inversion"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior extending an energy-charged arm, medium framing", src="original_shot_description", tags=["arjuna"], min=0.06),
    dict(item="Flaming electric-cyan aura around the warrior", src="lighting_plan / vfx_elements", tags=["aura"], min=0.02),
    dict(item="Spiked white starburst sphere at the palm", src="vfx_elements", tags=["starburst"], min=0.02),
    dict(item="Ink-blot and maroon splatter alphas", src="vfx_requirements / vfx_elements", tags=["ink"], min=0.02),
    dict(item="Jagged ground-impact spikes", src="vfx_elements", tags=["spikes"], min=0.02, where="lower_third"),
    dict(item="Eye-level camera", src="camera_plan", cam=dict(z_min=1.0, z_max=2.2)),
    dict(item="Stark B/W chiaroscuro inversion with electric cyan highlights", src="lighting_plan palette", visual=True),
    dict(item="Explosive kinetic raw impact energy, anime impact-frame look", src="story_purpose / art_style", visual=True),
]
VISUAL = {6: "pass: ink-black Arjuna silhouette (rig re-skinned black emission) against blown white, electric-cyan flame aura, white spiked starburst, black and blood-maroon ink blots, yellow-green cross grid", 7: "partial: reads as an anime impact frame, but the splats are discs (not drippy alphas) and the ink post outlines make them look like balls; Hanuman is not in frame (no rig)"}


def build(k):
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    # blown-white impact frame background, ink-black ground
    k.world_sky(zenith=(0.95, 0.97, 1.0), horizon=(1.0, 1.0, 1.0), ground=(0.02, 0.02, 0.02), strength=1.0)
    k.plane("flash_back", 80, 40, (0, 14, 8), k.emission("flash_m", (1.0, 1.0, 1.0), 1.6), rot=(90, 0, 0))
    k.ground(size=200, c1=(0.01, 0.01, 0.012), c2=(0.03, 0.03, 0.035), scale=0.8, bump=0.3)
    ink = k.emission("ink_m2", (0.0, 0.0, 0.0), 0.0)
    # forest-ruin pillar stumps as black cut-outs against the white
    for x, h in ((-4.5, 5.0), (4.8, 3.6), (-7.5, 7.0), (7.0, 6.0)):
        k.pillar((x, 6, 0), h=h, r=0.55, m=ink, bands=3)
    # Arjuna: ink silhouette, arm thrust out to frame right
    sil = k.silhouette_mat("arj_sil", (0.0, 0.0, 0.0))
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="palm_thrust", scale=1.0, silhouette=sil)
    A.reskin_hero(h, k.emission("arj_ink", (0.0, 0.0, 0.0), 0.0))
    hp, _ = A.hand_pos(h, "R")
    # starburst at the palm
    k.tag(k.halo(tuple(hp + Vector((-0.15, 0, 0))), 0.55, color=(1.0, 1.0, 1.0), strength=30, face_to=(0, -6, 1.6), rays=16, name="burst"), "starburst")
    k.tag(A.spikes(tuple(hp), n=14, r=(0.0, 0.05), length=(0.4, 1.1), thick=(0.03, 0.08), m=k.emission("burst_m", (0.85, 1.0, 1.0), 20),
                   seed=2, name="burst_spikes", tilt=(60, 120)), "starburst")
    # cyan flaming aura: flame ribbons licking up around the body and along the arm
    for i in range(9):
        x = -0.55 + 0.14 * i
        pts = A.jitter([(x, 0.15, 0.1 + 0.25 * j) for j in range(9)], 0.12, seed=i, axis=(1, 0, 0))
        for o in A.flame_ribbon(pts, 0.35, layers=((0.6, 1.0, 1.0, 12, 0.25), (0.1, 0.85, 1.0, 10, 0.7), (0.0, 0.45, 1.0, 6, 1.0)),
                                name=f"aura{i}", up=(0, 1, 0)):
            k.tag(o, "aura")
    sh = Vector((0.25, 0, 1.45))
    for i in range(3):
        pts = A.jitter([sh + (hp - sh) * (t / 8) for t in range(9)], 0.06, seed=10 + i)
        for o in A.flame_ribbon(pts, 0.22, layers=((0.6, 1.0, 1.0, 12, 0.3), (0.1, 0.85, 1.0, 10, 0.8)), name=f"armaura{i}", up=(0, 1, 0)):
            k.tag(o, "aura")
    k.light("POINT", tuple(hp), color=(0.3, 0.9, 1.0), energy=400, size=0.3)
    # ink-blot and blood-maroon splatter flung across the white
    k.tag(A.ink_splats((0.5, 5, 3.0), (5, 0.5, 2.5), n=26, r=(0.1, 0.55), m=ink, seed=3, name="ink_black"), "ink")
    k.tag(A.ink_splats((1.5, 4, 2.5), (4, 0.5, 2.0), n=12, r=(0.08, 0.35), m=k.emission("maroon_m", (0.35, 0.0, 0.02), 1.0),
                       seed=4, name="ink_maroon"), "ink")
    # yellow-green cross-grid flash lines
    gm = k.emission("grid_m", (0.85, 1.0, 0.3), 8)
    for i in range(4):
        k.plane(f"grid_h{i}", 30, 0.03, (0, 8, 0.8 + i * 1.1), gm, rot=(90, 0, 0))
        k.plane(f"grid_v{i}", 0.03, 30, (-4 + i * 2.7, 8, 4), gm, rot=(90, 0, 0))
    # jagged black ground spikes erupting
    k.tag(A.spikes((0.6, 0.6, 0), n=26, r=(0.9, 3.2), length=(0.6, 1.8), thick=(0.08, 0.25), m=ink, seed=6, name="gspikes"), "spikes")
    k.camera((0.6, -4.6, 1.5), (0.4, 0, 1.15), lens=35)
    k.post(bloom=0.0, posterize=6, ink=1.0, contrast=18, saturation=1.2, vignette=0.2)


from mathutils import Vector  # noqa: E402  (used inside build)
