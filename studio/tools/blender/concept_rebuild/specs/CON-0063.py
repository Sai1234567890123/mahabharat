"""CON-0063 Warm Peach-Gold Subsurface Portrait Key: medium 65 mm portrait rig using a gentle diffused golden
window-key wrapping cheek and crown reflection over cool palace twilight. Stylized Painterly / Arcane Hybrid."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Warm Peach-Gold Subsurface Portrait Key"
CHECKLIST = [
    dict(item="Poised royal character in medium portrait", src="description / animation", tags=["hero"], min=0.10, where="center"),
    dict(item="Sculpted gold crown catching warm metallic highlight", src="lighting / assets", tags=["crown"], min=0.01, where="upper_half"),
    dict(item="Cool slate-blue palace lotus backdrop contrasting warm key", src="lighting / style", tags=["backdrop"], min=0.25),
    dict(item="Medium 50-85 mm portrait camera with subtle DOF", src="camera", cam=dict(lens_min=50, lens_max=85, dof=True)),
    dict(item="Luminous soft golden window-key wrapping cheek & crown reflection", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    4: "partial: warm gold key wraps the crown and shoulder ornaments against a cool slate-blue backdrop with koi motes; the face reads pale grey-white rather than warm peach subsurface",
}
# a2 fix pass (13 Dec): never rendered before (empty result); crown re-seated on the head at 0.7 scale (it floated as a
# bucket above his own crown), key dimmed, camera pulled back. Preview 2: auto 4/4, gate pass.


def poised_turn(h):
    """Calm poised portrait turn with lingering gaze."""
    import moves
    moves.arm(h, "L", *moves.DOWN); moves.arm(h, "R", *moves.DOWN)
    h.turn("chest", "Z", -12)
    h.turn("head", "Z", 22)
    h.turn("head", "X", -4, keep=True)


def build(k):
    import _agent1 as a1
    k.POSES["poised_turn"] = poised_turn
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.12, 0.24), horizon=(0.14, 0.24, 0.38), ground=(0.05, 0.08, 0.14), strength=0.45)

    # Cool slate-blue palace aquatic backdrop + subtle golden fish motes
    bg_m = k.mat_noise("twilight_lotus_wall", (0.08, 0.16, 0.28), (0.18, 0.30, 0.44), scale=2.0, rough=0.82, bump=0.2)
    k.tag(k.plane("palace_bg", 10, 8, (0, 3.8, 1.8), bg_m, rot=(90, 0, 0)), "backdrop")
    k.tag(k.plane("palace_fl", 20, 20, (0, 0, 0), bg_m), "backdrop")
    k.tag(k.motes((0.0, 2.4, 1.6), (1.4, 0.6, 0.7), n=28, r=(0.015, 0.032), color=(1.0, 0.78, 0.30), strength=4.0, seed=63, name="koi_motes"), "backdrop")

    import _agent2 as a2
    h = k.hero("krishna", (0.0, 0.0, 0.0), face=18, pose_name="poised_turn", tag_name="hero")
    import _w19_A as w
    w.hero_sss(h, weight=0.3, radius=(1.0, 0.45, 0.28), scale=0.02, tint=(0.95, 0.6, 0.42), tint_fac=0.5, skip=())  # rig skin reads blue-white: warm peach tint
    hz = a2.head_pos(h).z   # a2: crown sat as a big bucket above his own crown: seat it on the head, smaller
    gold_m = k.mat("portrait_gold", (0.98, 0.74, 0.22), rough=0.20, metal=0.95)
    gem_m = k.mat("portrait_gem", (0.86, 0.12, 0.14), rough=0.2)
    k.tag(a1.kiritamukuta_crown(k, (0.0, -0.01, hz + 0.24), gold_m, gem_m, scale=0.7, name="portrait_crown"), "crown")

    # Luminous diffused golden window side-key wrapping cheek + soft peach fill
    k.light("AREA", (1.6, -0.85, 1.85), color=(1.0, 0.74, 0.42), energy=230, size=1.8, target=(0.0, 0.0, 1.54))
    k.light("AREA", (-1.5, -1.6, 1.65), color=(0.95, 0.72, 0.6), energy=35, size=2.4, target=(0.0, 0.0, 1.54))
    k.light("AREA", (0.0, 1.4, 2.2), color=(1.0, 0.85, 0.55), energy=140, size=1.2, target=(0.0, 0.0, 1.62))

    k.camera((-0.12, -2.1, 1.55), (0.0, 0.0, 1.62), lens=65, dof_target=(0.0, -0.05, 1.6), fstop=2.2)
    k.post(kuwahara=4, bloom=0.45, bloom_threshold=0.88, vignette=0.28, saturation=1.08)
