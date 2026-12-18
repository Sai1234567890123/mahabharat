# Craft rules from study 103, mapped to our shots

| Rule (time in video) | Our use |
|---|---|
| Rig once, keep a default character with every feature saved; build walk / run / idle cycles for background people (15:18) | `anim_lib.py` + `moves.py` already hold moves; add idle-breath and walk cycles for crowd sadhus and soldiers |
| Twos with a Stepped modifier, not baked constants (16:41) | `stepped_per_cut.py`; keeps Bezier keys editable |
| Re-phase twos at every camera cut (18:39) | Stepped modifier offset = shot start |
| Root on ones while the camera travels (20:26) | S01 push-in, teaser tracking shots |
| Animate everything in the viewport first, light and texture after (23:47) | Step 8 before step 10; matches our order |
| Append the newest rig and copy the action over to update an old shot (24:19) | Our versioned `<hero>_hero_vN.blend`; record which version each shot uses |
| Build only what the camera sees; a few wall pieces and a fake room block the light (25:17) | Hermitage interiors: walls only behind CAM_S07/S08 |
| Low-contrast world, big soft lights, no hard pinpoint lights on glossy surfaces (26:10) | Gold-leaf ornaments and polished armour flicker the same way as scratched plastic |
| Light-link rims per character (26:59) | `linked_character_lights.py` |
| Change a reference pose when the literal copy reads wrong in your medium (11:41) | Painted-3D poses may differ from the shot card when the silhouette reads better |
| Drop background action that pulls focus from the speaker (13:20) | Grade C/B shots: keep background disciples still during Vyasa's lines |
