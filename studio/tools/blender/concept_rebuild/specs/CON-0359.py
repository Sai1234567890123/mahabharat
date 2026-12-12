"""CON-0359 Karna vs Arjuna storm duel on Kurukshetra (16:9, live-action film look). The middle beat as one frame:
an eye-level wide down a corridor of wet mud between two silent, motionless army ranks; Karna and Arjuna square off
in the centre as a radial white-cyan shockwave bursts between them and parts the heavy rain. Cold desaturated
teal-green overcast key, white backlight rims on wet armour, multi-tier rain streaks and spray.
Karna is the rig; Arjuna is the kit Pandava archer (one rig per scene); the ranks are re-skinned kit soldiers.
No Sanskrit text overlay (left to the edit)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna vs Arjuna: storm duel between the silent armies"
TARGET_CELL = None
# rain min 0.004: streaks are a few pixels wide at preview size
CHECKLIST = [
    dict(item="Karna and Arjuna squaring off in the centre of the corridor", src="description", tags=["karna", "arjuna"],
         min=0.004, where="center"),
    dict(item="Symmetrical silent army rows lining the duel corridor", src="required_assets", tags=["crowd"], min=0.05),
    dict(item="Multi-tier heavy rain streaks", src="vfx", tags=["rain"], min=0.004),
    dict(item="Radial shockwave burst parting the rain between the duelists", src="vfx", tags=["shock"], min=0.003),
    dict(item="Wet reflective mud underfoot", src="required_assets", tags=["ground"], min=0.1, where="bottom"),
    dict(item="Eye-level street wide down the corridor", src="camera_plan", cam=dict(z_max=2.0, lens_min=24, lens_max=50)),
    dict(item="Cold teal-green overcast storm key with sharp white rims on wet armour and spray", src="lighting", visual=True),
    dict(item="Desaturated teal-green, storm slate, wet obsidian black, silver-white spray; inevitable, fierce", src="palette / atmosphere",
         visual=True),
]
VISUAL = {
    6: "partial: cold teal-grey overcast key and heavy white rain streaks read; the white rims on wet armour are weak (the two duelists are small and lit warm), the shockwave rings are bright white",
    7: "partial: desaturated teal-green and slate sky, black army ranks and silver-white spray/rain fit; the duelists' warm gold costumes break the palette and read small, so the fierce face-off is underplayed",
}


def build(k):
    import _agent5 as A
    A.rain_duel(k, portrait=False)
