# Prompt pack: S5E16 allowed AI shots (from study 079)

Each prompt = story line + camera + `[MASTER STYLE]` (paste `master_style_painted.md` block) + driving frame.
`@first_frame` and `@depth` come from `ai_drive_frames.py` on our own set. Nothing here is generated yet; any
paid GPU run needs sai's go naming the command, the folder and the cost.

| Shot | Type | Prompt (story + camera) | Refs | Stays 3D / comp |
|---|---|---|---|---|
| E16-02-01 | sky | A mild dawn in Kartika: dew on ripe fields, mist lifting, the sky warming from blue to gold. Locked extreme wide, 18mm, horizon in the lower third. [MASTER STYLE] | @first_frame (matte dawn plate over L_Virata terrain), @depth | Nothing in frame but land and sky |
| E16-03-01 | sky | Thunder from a cloudless sky over a far city; dust darkens the horizon; a south-west wind bends the grass toward camera. Locked wide, 24mm. [MASTER STYLE] | @first_frame (matte sky over L_Hastinapur far layer), @depth | Lightning added as 2D FX on twos |
| E16-03-02 | water | A great eastward river turns and runs against its course; water swells out of wells. Locked wide, 28mm, river bend left to right. [MASTER STYLE] | @first_frame (L_Ganga river bend), @depth, reversed flow map | Wells and pots are 3D props on top |
| E16-12-05 | sky | Celestial drums in the sky, flowers rain down, the earth trembles, the ocean heaves. Locked extreme wide, 18mm. [MASTER STYLE] | @first_frame (Hastinapur far layer + sea plate), @depth | No figures; flowers can be a 3D particle pass instead |

Rules carried over from the video that help: one style block for all shots (consistency), 480p tests before any
upscale (cheaper), extend only shots you already like. Rules we do not take: no character or face shots, no
"Arcane" or studio names in prompts, no live-action hybrids.
