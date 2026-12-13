# gemini-4-argon audit, Krishna v15 (round 2)

Model: gemini-4-argon (Vertex AI, global, ADC). Renders in studio lighting.

**1. Identity: FAIL**
The facial features are distorted beyond recognition due to severe projection offsets, with the tilak warped and split by a vertical line, asymmetrical collapsed eyes, and a double-mouth appearance.

**2. Face texture: FAIL**
The texture is completely misaligned with the 3D geometry—a painted mouth sits on the upper philtrum while the actual 3D mouth cut opens inside the lower lip/chin, accompanied by massive gray/white blotches on the right cheek and neck speckles.

**3. Mouth closed: FAIL**
The mouth does not read as closed or natural; the 3D opening sits inside the painted lower lip and shows jagged, low-poly triangulated edges with a dark, smeared lip texture above it.

**4. Mouth half open and open: FAIL**
While six blocky rectangular teeth are separate and inside the cavity, the surrounding mouth opening has severe jagged polygon spikes, and the upper lip region shows torn, faceted geometry.

**5. Nose: FAIL**
The nose exhibits dark, crumpled polygon artifacts around the nostrils and tip, with a sharp vertical texture seam running down from the glabella/tilak area.

**6. Expressions: FAIL**
None of the 10 expressions read as intended because deformations occur only in a tiny, jagged rectangular hole on the lower lip/chin while the painted upper mouth remains static:
* **01 serene:** FAIL (Weak) – Distorted neutral with a double mouth and collapsed right eye.
* **02 flute smile:** FAIL (Weak) – Slight asymmetric pull on the lower-lip hole; does not read as a smile.
* **03 mischievous grin:** FAIL (Weak) – Exposes the blocky teeth grid in the chin hole with zero cheek or eye engagement.
* **04 big laugh:** FAIL (Weak) – Slightly wider rectangular teeth cutout; upper face is completely dead.
* **05 teeth smile:** FAIL (Weak) – Visually almost identical to 03 and 04; reads as a geometric glitch, not a smile.
* **06 tongue tip:** FAIL (Weak) – No distinct tongue tip reads; looks identical to the open teeth grid in 03/05.
* **07 awe:** FAIL (Weak) – Right eye socket warps open slightly and the rectangular teeth box drops vertically, reading as broken mesh rather than awe.
* **08 sorrow:** FAIL (Weak) – Minor downward slant of the lower lip patch; upper face and brows show no sorrow.
* **09 resolve:** FAIL (Weak) – Slight brow pinch, but ruined by the double-mouth texture artifact.
* **10 conch blow:** FAIL (Weak) – Lower lip area pinches inward into a smeared gray smudge instead of puffing cheeks and pursing lips.

**7. Overall: FAIL**
This model is not ready for animation tests. 

**Top 3 Fixes in Order:**
1. **Rebuild topology and UV projection alignment:** Align the 3D mesh landmarks (especially the mouth slit, lips, eyes, and nose) directly with the reference texture so the 3D mouth opens at the actual lip line rather than the chin, and Subdivide/smooth the jagged low-poly mouth border.
2. **Clean the albedo texture:** Remove the large gray/white projection smears on the right cheek/mouth, fix the vertical seam splitting the tilak, and remove the pale grid speckles on the neck and forehead.
3. **Resculpt teeth and expression blendshapes:** Replace the flat, piano-key rectangular teeth blocks with anatomical dental arches, and re-author all 10 blendshapes so the entire face (cheeks, nasolabial folds, eyelids, brows, and properly aligned lips) deforms naturally.