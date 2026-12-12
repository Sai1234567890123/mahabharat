"""CON-0356 Vishvarupa Darshan scale reveal (2D anime / cel-shaded, 16:9). The end beat of the storyboard as one frame:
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
    dict(item="Colossal multi-armed emissive Vishvarupa towering over the field", src="required_assets / description",
         tags=["vishvarupa", "vr_arms"], min=0.03),
    dict(item="Tiny foreground golden chariot for scale contrast", src="required_assets", tags=["chariot"], min=0.003),
    dict(item="Arjuna bowing with joined palms before the chariot", src="description", tags=["arjuna"], min=0.0008),
    dict(item="Glowing halo rings and magenta/cyan cosmic nebula bursts", src="vfx", tags=["halo", "nebula"], min=0.002),
    dict(item="Low angle looking up at the colossal form, wide lens", src="camera_plan", cam=dict(z_max=2.0, pitch_min=8, lens_max=28)),
    dict(item="Self-illuminated neon cyan/magenta cosmic aura against clean sunlit yellow on the chariot", src="lighting",
         visual=True),
    dict(item="Peacock cyan, golden chariot yellow, royal violet cosmic blue, magenta rim glow; mythic grandeur", src="palette / atmosphere",
         visual=True),
]
VISUAL = {5: "partial: the colossal form is self-lit neon royal blue with a cyan Fresnel rim and magenta/cyan nebula bursts behind; the golden chariot gets a warm yellow key but reads small and dark-ish against the glow (stale PNG: Arjuna moved beside the chariot and given a cyan self-glow after this render)",
          6: "pass: peacock cyan, golden chariot yellow and halo rings, violet-to-royal-blue sky with magenta nebulae; the scale contrast reads. Extra arms are plain tapered tubes and the nebulae are flat cel ellipses"}


def build(k):
    import _agent5 as A
    A.vishvarupa_reveal(k, portrait=False)
