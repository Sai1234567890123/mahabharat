# gemini-4-argon audit, Krishna v24 (round 6, lit EEVEE renders)

Model: gemini-4-argon (Vertex AI, global, ADC).

**1. Identity: FAIL**
The 3D model has pale grey-brown eyes instead of the reference's deep dark brown eyes, a noticeably narrower upper lip, and washed-out, blurry eyebrows.

**2. Face texture (aligned, clean): FAIL**
The texture is low-resolution with baked-in lighting, featuring a dark smudge above the screen-left upper lip corner, pixelated blocky artifacts under the nostrils, and jagged brown polygons at the hairline under the crown.

**3. Mouth closed: FAIL**
The upper lip is practically non-existent on the screen-left side, replaced by a baked dark shadow above the lip line that misaligns with the 3D geometry.

**4. Mouth half open and open: FAIL**
Opening the mouth reveals paper-thin, sharp inner lip edges with grey texture bleeding at the corners, flat-shaded blocky white teeth, and an empty, unmodeled dark oral cavity.

**5. Nose: PASS WITH NOTES**
The overall nose proportions match the reference, but the zoomed renders reveal blocky, pixelated stair-stepping texture artifacts directly underneath the nostrils.

**6. Expressions:**
*   **01 Serene: FAIL** — The eyelids droop asymmetrically, making the character look sleepy or intoxicated rather than serene.
*   **02 Flute smile: PASS WITH NOTES** — The slight closed-mouth smirk reads, though the baked dark smudge on the upper lip distorts the symmetry.
*   **03 Mischievous grin: PASS WITH NOTES** — The asymmetric smirk works conceptually, but the eyebrows remain completely static.
*   **04 Big laugh: FAIL** — The upper face and eyes are completely dead and unengaged, while the open mouth exposes the flat, unshaded teeth geometry.
*   **05 Teeth smile: FAIL** — The lips pull back into a stiff, unnatural grimace with zero cheek-raising or eye squint.
*   **06 Tongue tip: FAIL** — No tongue tip is visible; it merely looks like a slightly open side-smirk into a dark void.
*   **07 Awe: FAIL** — The lower eyelids pull down into a robotic stare while the mouth forms a sharp-edged, polygonal hole.
*   **08 Sorrow: FAIL** — The eyebrows do not angle upward at the inner corners at all, leaving the sadness entirely to a weak lower-lip pout.
*   **09 Resolve: PASS WITH NOTES** — The brow furrow and compressed lips read as determined, though the texture between the brows stretches noticeably.
*   **10 Conch blow: FAIL** — The cheeks barely inflate and the mouth simply pinches horizontally with ugly vertical mesh creases instead of forming a circular embouchure.

**7. Integration with crown, hair and earrings: FAIL**
The crown, hair, and earrings are low-poly, decimated photogrammetry/AI meshes with melted details, jagged spiky edges clipping into the forehead, and floating white-backed flower cutouts at the neck.

**8. Overall: NOT READY**

**Top 3 fixes in order:**
1.  **Rebuild the mouth interior and lip topology:** Add proper lip thickness, model a complete oral cavity (gums, tongue, proper 3D teeth with shaders), and fix the sharp inner-lip clipping on open-mouth shapes.
2.  **Clean and re-project the face texture and eye shaders:** Remove baked shadows (especially the upper lip smudge and under-nose pixelation), darken the iris texture to match the reference, and replace painted eyebrows with 3D groom or high-res textures.
3.  **Remodel the crown, hair, and jewelry:** Replace the melted, jagged scan/AI-generated crown, hair, and earrings with clean, subdivided 3D geometry and proper hair cards/grooming that integrate cleanly at the hairline and ears.