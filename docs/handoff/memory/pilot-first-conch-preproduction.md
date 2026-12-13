---
name: pilot-first-conch-preproduction
description: Mahabharat MVP pilot "The First Conch" preproduction package and procedural concept-art pipeline live in /mnt/project-files/preproduction
metadata:
  type: project
  modified: 2026-10-10T05:26:31.541Z
---

On 2026-10-09 sai asked for an MVP preproduction package and concept art built on the trailer research ([[trailer-style-direction]]). Delivered in /mnt/project-files/preproduction/ (also copied to the device folder `claude projects\mahabharat-preproduction` and the repo branch claude/project-thread-0l2fba):
- Pilot = Bhishma Parva Section XXV conches → chariot between armies → Gandiva slips → Vishvarupa (Section XXXV) → Arjuna rises; 12 beats, 18 shots, 84 s, 4 acts (A dawn, B stillness, C Vishvarupa, D war dawn).
- `data/shots.json` is the single source of truth (acts, palettes, character color/energy codes, conch colors, cameras, FX, prompts). Docs 05 and 06 are generated from it.
- Concept art is Blender (bpy 5.2, headless Cycles, emission toon shader, metaball proxy figures) + numpy/PIL 2D compositor (sky, stepped haze, line art, FX, lens, impact frames), with depth/lineart/ID control passes for AI paint-over.

**Why:** no Gemini/Vertex credentials existed in the container, so concept art had to be procedural; frames are layout/design, not final paintings.

**How to apply:** For the next step (AI paint-over, turnarounds, LoRAs, Veo/Wan motion) reuse art/control passes and 06-prompt-pack.md; needs Gemini or Vertex access added via Project settings → Cloud environment (never commit credentials). Character codes: Krishna indigo skin/yellow silk/white-gold energy; Arjuna silver armor/electric blue; Bhishma white/palmyra standard/aqua; Duryodhana crimson/blood red; Bhima saffron/wind green; Yudhishthira cream+royal blue/pale gold.

Update 2026-10-10: GCP project at that time was `aiautomationplatform` ([cost details removed]; sai's ADC login lives only on the PC). `scripts/paint_over.py` paints frames with gemini-3.1-flash-image and QA-scores with gemini-3.8-flash. The org policy iam.disableServiceAccountKeyCreation blocks JSON service-account credentials, so the cloud-environment service-account route is dead; sai runs the script on the PC with their own ADC login (`gcloud auth application-default login`). Claude cannot type in terminals on sai's PC (click-only), so PC runs are done by sai. v01 and v02 paint-overs exist for all 8 hero shots; v02 is the tightened prompt. Next: a v03 pass for SH050 and SH070 (cel-style linework) with the no-outline wording (commit 8363a2c).
