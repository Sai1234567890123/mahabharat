# AI matte (LTX 2.5 Alpha Gen) for us: when, and the cost

What the video shows (Alex Villabon, 2026-10-02): an open LoRA for LTX 2.5 in ComfyUI; video in, matte out, no
prompt. Official limit about 6 s at about 1080p (frames = 8n+1, 145 frames); he ran up to 241 frames. About 3 min for
121-145 frames on his workstation. Strong on fur, hair, motion blur, splashes, smoke, glass; weak on focus changes and
on new shapes appearing mid-clip (holes, ghosting); change the seed or split the range if a clip fails.

| Need in our pipeline | Use AI matte? |
|---|---|
| Our own 3D renders | No: render passes already carry alpha (step 10) |
| sai's phone acting reference (step 8) | No: a cloth backdrop + Blender Keying is enough for a ghost |
| Real dust, smoke, water elements filmed by sai for comp texture (step 9/11) | Maybe: busy backgrounds, soft edges |
| Anything from film or TV | Never (house rule) |

Cost: will not fit sai's GTX 1650 (4 GB). A rented 24 GB GPU for one test session: Quote, roughly USD 1-2 for an hour
(not checked; needs sai's go per house rules). Free first: key on cloth.
