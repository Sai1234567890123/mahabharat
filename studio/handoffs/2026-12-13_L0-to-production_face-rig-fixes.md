# Face rig fixes found in the facial animation pass (L0 to the production pipeline owner)

From: L0, thread "Add film-quality facial animation to the Mahabharata characters" (draft PR #86).
To: whoever owns `studio/tools/blender/production/face_rig.py` (Varsha Agent's production pipeline).

`face_rig.py` was run unchanged on the five hero rigs (outputs in the project's shared `face-anim/rigs/`). The QA
sheets showed these problems. The script was not edited, because its path is claimed as active.

1. **Arjuna, bare-headed (`arjuna_bare_hero_v1`):** the brow keys (grief, surprise, pain, eyeBlink) open a tear in the
   skin above the brows, along the cut where the hair cap meets the forehead. The tear shows the dark inside of the
   mesh. Likely fix: pin the vertices on the open boundary loop of the cut (weight 0 in every brow and lid field), or
   fill the cut before the keys are built.
2. **Krishna (`krishna_hero_v3`), and Shalya, who shares the head:** the eyelid shells show a thin white rim when
   the lids close (eyeBlink, blink half, eyeSquint, pain). The shell's edge seems to take the eye-white colour from
   the texture. Likely fix: sample the lid shell's colour from the skin just above the lid crease, or tuck the shell
   edge under the lash line.
3. **All heroes:** the eyes are painted on the head, so `eyeLook*` keys only move the lids. Real eyeball meshes
   (cornea plus iris, rotated by a look-at bone) are the upgrade that makes eye direction and eye darts possible.
4. **Shalya (`shalya_hero_v1`):** his beard and moustache are separate meshes that the face keys don't move, so
   jawOpen and the wide visemes drop the chin behind a still beard. The smile keys (joy, contempt) also open small
   pale gaps at the mouth corners. Likely fix: transfer the jaw and lip keys to the beard and moustache (surface
   deform or a shape-key transfer bound to the head), and weld or tuck the mouth-corner cut.
