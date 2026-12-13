# gemini-4-argon audit, Krishna v14

Model: gemini-4-argon (Vertex AI, global, ADC)

**1. Identity: PASS WITH NOTES**
The projected photo matches the reference’s eyes, brows, nose, and tilak, but the lips are obscured by geometry artifacts and the crown rim is baked directly onto the forehead skin.

**2. Face texture: FAIL**
While the central face in the latest renders is smoother than v9, the texture still exhibits dark, repetitive stamp-like artifacts across the chin, blurred skin details, and baked-in crown/hair elements at the temple edges.

**3. Mouth closed: FAIL**
The lips do not read as natural because a jagged, flat, pink polygonal patch clips directly over the center-right of the mouth.

**4. Mouth half open and open: FAIL**
The teeth are flat, unshaded 2D white blocks floating outside the lip surface on the character's right side, while the open mouth creates severe brown polygonal tearing beneath the lower lip and white spikes above the upper lip.

**5. Nose: PASS WITH NOTES**
The nose avoids the polygonal bridge-tearing seen in v9, though a faint horizontal discoloration line remains just above the nostrils in the zoom renders and the philtrum pulls unnaturally into a sharp V-wedge when the mouth opens.

**6. Expressions: FAIL**
None of the expressions deform the facial musculature (brows, cheeks, eyelids, and jaw remain completely static), relying entirely on broken mouth overlays:
*   **01 serene:** FAIL (Weak) — Static base face ruined by the jagged pink mouth patch.
*   **02 flute smile:** FAIL (Weak) — Virtually identical to serene with no discernible lip pursing or cheek engagement.
*   **03 mischievous grin:** FAIL (Weak) — The lips do not move; it only swaps the pink patch for floating 2D grid-teeth.
*   **04 big laugh:** FAIL (Weak) — The jaw does not drop and the eyes do not squint; the upper lip merely indents into a jagged V over flat teeth.
*   **05 teeth smile:** FAIL (Weak) — Identical to mischievous grin, reading as a static face with a pasted-on 2D tooth grid.
*   **06 tongue tip:** FAIL (Weak) — The tongue is a flat pink oval floating entirely outside the closed lower lip beneath the 2D teeth.
*   **07 awe:** FAIL (Weak) — Brows and eyes are completely neutral, with only one row of flat teeth visible.
*   **08 sorrow:** FAIL (Weak) — No inner-brow raise or lip downturn; identical to serene.
*   **09 resolve:** FAIL (Weak) — Only adds dark under-eye circles without brow lowering or jaw tightening.
*   **10 conch blow:** FAIL (Weak) — Cheeks are not puffed and lips are not pursed; identical to serene.

**7. Overall: FAIL**
This model is not ready for animation tests. 

**Top 3 Fixes in Order:**
1.  **Rebuild the mouth rig and interior geometry:** Remove the floating 2D tooth grids, pink lip-patch, and floating tongue oval; model a proper 3D oral cavity with recessed teeth/tongue and weight the lips so they part cleanly without tearing the chin mesh.
2.  **Sculpt true anatomical blendshapes:** Create actual mesh deformations for the 10 expressions that move the brows, eyelids, cheeks, lips, and jaw rather than swapping 2D mouth overlays on a frozen face.
3.  **Clean the albedo texture and UVs:** Paint out the dark repetitive pixel artifacts on the chin, remove the baked crown/earring projections from the skin texture, and blend the harsh texture seams along the temples and neck.