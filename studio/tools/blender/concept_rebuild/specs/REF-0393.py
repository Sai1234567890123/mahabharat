"""REF-0393 Vishvarupa Darshan scale reveal (2D anime / cel-shaded, 9:16 reel). The end beat of the storyboard as one frame:
low-angle wide; a tiny golden chariot in the foreground, sunlit yellow, Arjuna in cyan armour kneeling before it
with joined palms; behind them a colossal neon-cyan and royal-blue multi-armed Vishvarupa rises into a violet-pink sky
full of magenta and cyan nebula bursts, golden halo rings behind his head and a chakra in one hand. The cosmic form
is the krishna rig re-skinned with a self-lit blue emission + cyan Fresnel rim, extra arms and side heads from
primitives; Arjuna is a primitive figure (one rig per scene)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vishvarupa Darshan: colossal scale reveal over the tiny golden chariot"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal multi-armed emissive Vishvarupa towering over the field", src="blender_tasks / end_beats",
         tags=["vishvarupa", "vr_arms"], min=0.03),
    dict(item="Tiny foreground golden chariot for scale contrast", src="blender_tasks", tags=["chariot"], min=0.003),
    dict(item="Arjuna bowing with joined palms before the chariot", src="middle_beats / end_beats", tags=["arjuna"], min=0.0008),
    dict(item="Glowing halo rings and magenta/cyan cosmic nebula bursts", src="vfx_elements", tags=["halo", "nebula"], min=0.002),
    dict(item="Low angle looking up at the colossal form, wide lens", src="camera_angle", cam=dict(z_max=2.0, pitch_min=8, lens_max=28)),
    dict(item="Self-illuminated neon cyan/magenta cosmic aura against clean sunlit yellow on the chariot", src="lighting",
         visual=True),
    dict(item="Peacock cyan, golden chariot yellow, royal violet cosmic blue, magenta rim glow; mythic grandeur", src="palette / atmosphere",
         visual=True),
]
VISUAL = {5: "partial: neon blue/cyan self-lit Vishvarupa with magenta nebulae over a dark plain, warm yellow key on the tiny chariot; the last render predates moving Arjuna into frame (stale PNG; check-only confirms he now covers 0.003)",
          6: "pass: peacock cyan, gold halo rings and chariot, royal violet-blue sky fading from magenta at the horizon; colossal vertical scale fills the 9:16 frame. Arms are simple tubes, nebulae flat cel ellipses"}


def build(k):
    import _agent5 as A
    A.vishvarupa_reveal(k, portrait=True)
