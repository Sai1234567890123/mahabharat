# gemini-4-argon audit, Krishna round 3 (r8)

Model: gemini-4-argon (Vertex AI, global, ADC). Studio lighting.

**1. Identity:** **FAIL**
The 3D model distorts the reference’s symmetrical, smooth facial features into a lumpy, asymmetrical mesh with a squinted right eye, a crooked mouth, and a false mustache-like crease above the upper lip.

**2. Face texture alignment and cleanliness:** **FAIL**
The texture is severely blotchy with baked-in lighting, featuring a large grey smear across the right cheek and mouth, a jagged and smeared forehead tilak, and crown textures bleeding onto the forehead skin.

**3. Mouth closed:** **FAIL**
The zoomed view reveals jagged, low-poly triangles collapsing inward on the screen-left side of the lips, with a sharp dark crease cutting across the philtrum above the mouth.

**4. Mouth half open and open (teeth inside, artifacts):** **FAIL**
The mouth opening is an asymmetrical polygonal hole on only the screen-left side, exposing flat, unmodeled 2D rectangular blocks for teeth that float and clip straight through the lower lip texture.

**5. Nose:** **FAIL**
The nostrils and alar base are collapsed into jagged, uneven polygons with dark texture smudging, lacking the clean, symmetrical definition of the reference nose.

**6. Expressions:**
* **01 serene:** **FAIL** — The face is identical to the broken neutral pose, showing a lopsided mouth and a drooping right eye instead of a calm expression.
* **02 flute smile:** **FAIL** — The screen-left side of the mouth collapses into a jagged, pinched hole with no upward curvature of the lips or cheeks.
* **03 mischievous grin:** **FAIL** — The mouth remains static and lopsided while boxy, fake teeth blocks simply clip through the left side of the lower lip.
* **04 big laugh:** **FAIL** — The jaw and cheeks do not move at all, merely separating two rows of rectangular block teeth over the lower lip texture.
* **05 teeth smile:** **FAIL** — The expression is indistinguishable from the mischievous grin, featuring zero corner-of-mouth movement and clipping block teeth on the left side.
* **06 tongue tip:** **FAIL** — A flat, pink polygonal rectangle sticks horizontally between the clipping block teeth on the left side of the mouth.
* **07 awe:** **FAIL** — The eyeballs stretch vertically into distorted, uncanny shapes while the asymmetrical left-side mouth hole exposes clipping block teeth.
* **08 sorrow:** **FAIL** — The lower lip bloats into a deformed, swollen lump on the left side, with virtually no movement in the eyebrows or eyelids.
* **09 resolve:** **FAIL** — The inner brows pinch slightly, but the mouth remains a blotchy, asymmetrical mess with a jagged gap on the left side.
* **10 conch blow:** **FAIL** — The cheeks do not puff out and the lips do not purse; instead, the left corner of the mouth pinches inward into a smeared grey smudge.

**7. Overall:** **FAIL — Not ready for animation tests.**
**Top 3 fixes in order:**
1. Rebuild the facial topology with clean, symmetrical edge loops around the eyes, nose, and a complete, functional mouth cavity with proper 3D teeth and gums.
2. Re-project and clean the diffuse texture to remove baked shadows, grey smears, crown bleed, and philtrum artifacts, ensuring a clean albedo map.
3. Recreate all 10 blendshapes from scratch using anatomical muscle deformation rather than localized vertex pinching and clipping geometry.

**8. Mesh/Texture adjustment vs. New Topology:**
These problems cannot be fixed by adjusting the existing mesh and texture because the current asset is a raw, unriggable 3D scan or AI-generated mesh with fused lips, chaotic triangulation, and placeholder geometric blocks for teeth. The character requires complete retopology into a clean animation base mesh with proper edge loops for the lips and eyelids, a full anatomical mouth interior, and newly baked UV textures.