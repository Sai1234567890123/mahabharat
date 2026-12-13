# gemini-4-argon audit, Krishna v23 (clean MPFB2 face, round 5)

Model: gemini-4-argon (Vertex AI, global, ADC). Studio lighting.

**1. Identity: PASS WITH NOTES**
The eyes, nose, lips, and tilak match the facial proportions of the reference, though the baked lighting makes the skin appear significantly blotchier and muddier than the clean reference.

**2. Face texture: FAIL**
The texture has severe artifacts, including blocky brown patches on the upper lip, hard-edged skin tone seams along the forehead/crown border, black speckles on the lower-right chin, and a black squiggle on the outer left brow.

**3. Mouth closed: PASS WITH NOTES**
The lips seal properly, but there is an unnatural, dark baked shadow above the screen-left corner of the upper lip that distorts the lip line.

**4. Mouth half open and open: FAIL**
White triangular geometry/texture artifacts clip through both outer corners of the mouth, the teeth look like flat grey blocks, and the inner mouth cavity is an unlit black void.

**5. Nose: PASS**
The nose geometry and texture are continuous and clean across the front, three-quarter, and profile views without visible seams or wedges.

**6. Expressions:**
*   **01 serene: PASS WITH NOTES** — The relaxed eyelids read as serene, though the asymmetrical baked shadow on the upper lip makes the mouth look slightly crooked.
*   **02 flute smile: PASS** — The gentle upward curve of the closed lips clearly reads as a subtle smile.
*   **03 mischievous grin: FAIL** — White inner-mouth geometry clips through the left lip line during the asymmetrical smirk.
*   **04 big laugh: PASS WITH NOTES** — The open mouth and squinted eyes read as a laugh, but the upper teeth look like a flat, unshaded white strip.
*   **05 teeth smile: FAIL** — The lips part too narrowly, exposing a thin, unnatural white bar of teeth that looks like a texture error rather than a smile.
*   **06 tongue tip: FAIL** — The pink tongue geometry clips straight through the solid chin below the lower lip instead of protruding from the mouth opening.
*   **07 awe: FAIL** — While the widened eyes and dropped jaw read as awe, bright white triangular artifacts protrude from both corners of the mouth.
*   **08 sorrow: PASS WITH NOTES** — The downturn of the mouth and inner brow raise read as sad, though the lip deformation creates a sharp pinch on the screen-left side.
*   **09 resolve: FAIL** — The furrowed brows are paired with a distinct upward smile on the lips, failing to read as serious resolve.
*   **10 conch blow: PASS** — The puffed cheeks and tightly pursed central lips clearly convey blowing into an instrument.

**7. Integration: FAIL**
The crown, hair, and earrings consist of jagged, decimated scan geometry with floating polygon shreds, and the forehead skin texture terminates in a harsh, unblended stair-stepped seam right below the crown rim.

**8. Overall: NOT READY**
Top 3 fixes in order:
1.  **Fix mouth rig, inner mouth geometry, and blendshapes:** Eliminate the white corner clipping artifacts in open-mouth poses, remodel/shader the teeth, and fix the `06 tongue tip` blendshape so the tongue exits between the lips rather than clipping through the chin.
2.  **Clean up the face texture:** Remove the baked-in blocky patches on the upper lip, the black mark on the left brow, the speckles on the chin, and the hard color seam along the hairline/crown border.
3.  **Rebuild/retopologize accessories and hair:** Replace the shredded, noisy 3D scan meshes of the crown, earrings, and hair with clean, manifold geometry that integrates smoothly with the head mesh.