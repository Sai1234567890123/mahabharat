# sai's Mahabharat project: vision and current state (read from the repo Sai1234567890123/mahabharat, all branches, and the project files, 2026-11-25)

## Vision
- An animated Mahabharat web series, faithful to the Ganguli translation (all 18 parvas are in the repo as text, plus a database of 2,107 chapters, 3,508 scenes, 12,048 paragraph "shots", annotations and an offline reader).
- Look target (chosen 2026-10-09): Baahubali: The Eternal War (Ishan Shukla; Alcyde, 88 Pictures, Studio Khara). Rule from the trailer analysis: "3D owns form, space and camera; paint owns surface; 2D owns energy." Impact frames (1-3 flat-colour frames per big hit), locked symmetrical frames for the sacred, tumbling cameras in battle, tiny figures against colossal scale, sacred geometry as FX, palette shift per act, imperfect lens.
- Web-series look (2026-11-20, from 3 reference reels sai liked): painted 3D (rigged, real anatomy, painted surfaces, Arcane-like), painted matte backgrounds (mid ground 3D, far ground paint), gold key / blue shadow, two-colour astra glow (Karna sun-gold/orange, Arjuna white/lightning blue), energetic camera, quiet story close-ups with subtitled dialogue between action beats. Episodes 60-90 s, 16:9 with 9:16 safe area plus a vertical cut for Reels/Shorts.
- Earlier ambitions in the repo: a 170-shot trailer prompt list, a pilot "The First Conch" (Bhishma Parva, 18 shots, Gita moment), a series plan of ~40-50 episodes over 4 seasons (Season 1 = the war), Hastinapur/Kurukshetra/Dwaraka/Indraprastha/Vrindavan worlds in Unreal from TRELLIS.2 models.

## EP01 now: "The Anjalika", Arjuna vs Karna, 90 s, 22 shots (A01-A22)
Source: Karna Parva (B08) lines 11579-12160. Beats: arrowheads meet (hook) -> two chariots across the ring -> Karna's sun salute -> Arjuna draws Gandiva -> Krishna drives -> Karna's seven-arrow fan -> Arjuna splits them -> arrows blot out the sun -> exhausted look -> serpent arrow -> Krishna presses the chariot into the earth -> crown struck off -> Arjuna bare-headed -> Karna's wheel sinks -> "Partha, wait" / Abhimanyu memory -> banner cut -> Anjalika -> Karna's silhouette against a darkening sun -> light column enters the sun -> Arjuna does not celebrate, a far conch. Screen direction locked (Arjuna left, Karna right, sun behind Karna). No gore. No dialogue except one optional line.
Story scene 01 "Suryaputra" (45-48 s, 9 shots, Karna's dawn prayer at the river) has been rendered in 3D (v2, with code-made sound).

## Pipeline as it stands (studio/ folder, branch claude/project-thread-uivxze)
- Shot cards in shots.json -> HTML animatic and a Blender layout animatic (layout.blend, cameras.json).
- Concept art: sai's own AI concept paintings (refs/concept) + Nano Banana (gemini-3.1-flash-image) model sheets. Locked hero set (Arjuna silver-steel + deep blue, Karna gold + saffron, Krishna blue).
- 3D: TRELLIS.2 1536 image-to-3D on a rented GCP L4 spot VM (heads at 1024) -> Blender cleanup -> Rigify rig, finger bones, face rig with 12 shape keys and Rhubarb visemes -> hero rigs Arjuna v3, Krishna v2, Karna v3; bows rigged; banners; battlefield of ~14,000 geometry-node instances.
- Animation: hand keyframes "on twos" in Blender, scripted by Claude (anim_lib.py, moves.py: draw, release, block, dodge, run).
- Render: Blender Cycles on cloud CPU (no GPU, no EEVEE in the container): scene 01 took ~2 h 10 min for 48 s at 960x540, 16 samples.
- FX: Grease Pencil and Python/ffmpeg 2D FX (A06 volley proof shot).
- Sound: generated in code (numpy): river, drone, hooves, conch; voices pending (sai's own recordings).
- Unreal: Kurukshetra level (and Hastinapur etc.) on sai's PC for background plates only; another thread is building the EP01 duel set in Unreal right now.
- AI video: Veo battle tests rejected by sai 2026-11-16 (not directable). Allowed only for quiet one-action close-ups (talk tests with Veo 3.1 Fast done at $0.80 per 8 s).
- Agents/crew defined: showrunner, designer, storyboarder, reviewer, renderer, editor, publisher.

## Constraints
- Money: GCP credits gone (2026-11-13). [removed] Azure for Students, usually 0 GPU quota. Every paid step needs sai's explicit go. Total spent on the battle short so far about [removed] plus earlier ~[removed] snapshot accident.
- No Gemini/Vertex calls while a Google AUP appeal is pending (from 2026-11-25).
- PC: GTX 1650 (4 GB VRAM), ~7.5-8 GB RAM; Unreal 5.8 and Blender 5.2 installed; slow for crowds.
- Rights: never feed film/TV frames or other artists' work to models; no real-actor likeness; repo is public.
- sai judges by final quality, wants real animation craft; looks are locked and should not be reopened.

## Known weak spots (from the repo history)
- Earlier AI-video pilot drifted shot to shot (no locked characters).
- TRELLIS models are realist/oil-painting surfaces vs the painted-stylized target; hands and faces need repair; skin stretches between fingers.
- CPU-only Cycles renders are slow; no EEVEE in the cloud container.
- No voice cast yet; no proper 2D FX animator; review time is the bottleneck.
