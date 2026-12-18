# Mesh to MetaHuman for an original hero head (study 042), Unreal 5.9 on sai's PC

Goal: a MetaHuman-topology face with Epic's full facial rig, conformed to OUR sculpted hero head, for Unreal shots
that need close-up lip sync (S1E01 Vyasa VO in S02/S04, Brahma in S05). Rules: only our own original heads
(no scans of real people, bible "no real actor likeness"); the MetaHuman look is photoreal, so the painted-3D
textures and the comp relight (studies 038/040) still have to be applied on top.

| # | Step (video time) | Our setting |
|---|---|---|
| 1 | Face-only mesh, cleaned (2:48-5:13) | `prepare_head_for_metahuman.py` on the hero .blend; check the printed vertex count drop |
| 2 | Enable the MetaHuman plugin, restart (6:19) | Unreal 5.9 project in `C:\Users\dharm\MahabharatBuild\` |
| 3 | Import FBX into `/Game/Cast/<hero>/MH/` (6:35) | One folder per hero |
| 4 | New MetaHuman Identity asset; Components from Mesh (7:05) | Pick the imported face |
| 5 | Camera at eye level, field of view about 15, Unlit view (7:21-7:44) | Flat, evenly lit face so landmarks are found |
| 6 | Body type, Neutral Pose, Promote Frame, Track Active Frame (7:52-8:16) | Fix eye and brow curves by hand against the hero's passport sheet |
| 7 | Identity Solve, check with template mesh overlay A/B (8:48-9:38) | Nose, lips and cheeks should sit on our sculpt |
| 8 | Mesh to MetaHuman, open in MetaHuman Creator (9:54-10:19) | Lower region influence only where the solve drifts |
| 9 | Skin, eyes, brows from the passport colours, not from a photo picker of a person (10:59-) | e.g. Krishna blue skin `#8C96C8` needs a custom texture later |
| 10 | Export and test one viseme line with the hero's `.visemes.json` | e.g. `studio/cast/arjuna/model/rig/arjuna_web_face_v1.visemes.json` |

Licence note: MetaHuman assets are licensed for use in Unreal Engine; rendering them in Blender needs a check of
Epic's current terms (not checked here).
