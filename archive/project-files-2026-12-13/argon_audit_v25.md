# gemini-4-argon audit, Krishna v25 (round 7)

**1. Identity:** **PASS WITH NOTES** — The facial structure, eye spacing, and nose shape match the reference, though the upper lip is noticeably thinner and flatter than the approved design.
**2. Face texture (aligned, clean):** **FAIL** — The texture is blurry and low-resolution, with baked-in dark lip corners, painted-on nostril slits, and baked crown shadow teeth along the upper forehead.
**3. Mouth closed:** **FAIL** — The upper lip is nearly nonexistent on screen-right, and baked dark shadow from the source photo bleeds onto the upper lip and mouth corners.
**4. Mouth half open and open:** **FAIL** — Opening the mouth reveals flat, unshaded white blocks at the inner corners and faceted, blocky white teeth with no gums or realistic interior mouth bag.
**5. Nose:** **PASS WITH NOTES** — The overall volume and bridge profile match the reference well, but the nostrils lack proper inward 3D depth and rely on dark painted lines.

**6. Expressions:**
*   **01 Serene:** **PASS WITH NOTES** — Reads as neutral, but suffers from the baseline asymmetrical, overly thin upper lip and dark texture smudges at the corners.
*   **02 Flute smile:** **PASS WITH NOTES** — The slight widening of the mouth works, though the upper lip remains too thin and rigid compared to the reference's soft smile.
*   **03 Mischievous grin:** **PASS WITH NOTES** — The asymmetrical smirk reads clearly, but the screen-left mouth corner pinches unnaturally into the baked dark texture.
*   **04 Big laugh:** **FAIL** — The open mouth exposes the flat white upper teeth strip and gray corner artifacts, while the eyes lack genuine cheek-squint deformation.
*   **05 Teeth smile:** **FAIL** — The teeth appear as a flat, bright white Chiclet strip with dark gray gaps at the oral commissures.
*   **06 Tongue tip:** **FAIL** — No tongue tip is visible; the mouth simply hangs slightly open, showing dark emptiness and gray corner geometry.
*   **07 Awe:** **FAIL** — The jaw drop exposes faceted white lower teeth blocks and gray mesh artifacts at the mouth corners, breaking realism.
*   **08 Sorrow:** **PASS WITH NOTES** — The inner brow raise and frown read clearly, though the lower lip rollout creates a sharp, unnatural crease on the chin.
*   **09 Resolve:** **PASS** — The lowered brows and compressed lips deform cleanly and convey the intended emotion without exposing mouth interior flaws.
*   **10 Conch blow:** **FAIL** — The cheek inflation creates severe, blocky shading terminator lines across the lower face, and the pursed lips clip and pinch into a vertical slit.

**7. Integration with crown, hair and earrings:** **FAIL** — The crown, hair, and earrings look like raw, decimated 3D scan meshes with jagged edges, melted gold details, and floating/clipping geometry around the ears and forehead.

**8. Overall:** **NOT READY**

**Top 3 fixes in order:**
1.  **Rebuild the crown, hair, and earrings:** Replace the melted, jagged scan-mesh accessories with clean, high-resolution geometry and proper hair cards, and remove the jagged shadow/mesh artifacts along the forehead hairline.
2.  **Fix the mouth interior and lip topology/texture:** Model and shade proper 3D teeth, gums, and a visible tongue, eliminate the gray corner meshes, thicken the upper lip to match reference, and paint out baked lip-corner shadows.
3.  **Refine the Conch Blow and Open-Mouth blendshapes:** Smooth out the harsh cheek-puff deformation weights on `10 conch blow` and fix the tongue/jaw rigging on `06 tongue tip`, `04 big laugh`, `05 teeth smile`, and `07 awe`.