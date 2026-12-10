# Krishna regeneration: prompt pack

Two agents. Agent 1 generates the reference images. Agent 2 builds the 3D model from those images.
The only identity reference is `krishna_closeup_approved.png`. Every image prompt below asks the generator to
match that face exactly, so give the approved close-up as the reference image on each request.

## Global rules (paste with every image request)

- Reference image: attach `krishna_closeup_approved.png`. Keep the same face, age, skin tone, eyes, brows, nose, lips, jaw and jewellery.
- Realism: photographic, not illustrated. Real skin texture with pores and fine hair, soft studio light, natural
  subsurface colour, no airbrushed or waxy look, no cartoon or semi-realistic rendering.
- Resolution: request the largest output the tool allows (target 4K on the long side). Keep the full frame, no crop until the end.
- Background: plain neutral grey (#9A9A9A), even light, no props, no text, no watermark, no logo.
- Negative prompt: cartoon, anime, illustration, painting, CGI, plastic skin, waxy, airbrush, oversaturated,
  extra fingers, deformed face, asymmetric eyes, blurred, low resolution, watermark, text, logo.
- Keep identity: same person in every view. Do not change age, ethnicity or facial proportions.

## Views for Agent 1

Each prompt lists the view, the pose, and what must match the reference.

**1. Front close-up (anchor, match the approved image)**
> Photorealistic head-and-shoulders portrait of the person in the reference image, front-facing, looking at camera, with a
> calm soft smile. Gold ornate crown with pearl and ruby studs, a peacock feather at the crown's left, dark hair in soft waves
> to the shoulders, gold earrings with dark gems, white and red tilak on the forehead. Studio light from the front-left,
> neutral grey background. Match the reference face exactly. 4K, photographic.

**2. Three-quarter left (for the crown and jaw)**
> Same person as the reference, head turned 45 degrees to the viewer's left, slight chin up. Photorealistic, same crown,
> tilak, earrings and hair. Show the jaw line and the crown's side studs clearly. Neutral grey background.

**3. Side profile, right (for chin and nose) — most important for the chin fix**
> Same person as the reference in strict right side profile (face pointing right). Photorealistic. Show the nose tip,
> the upper lip, the lower lip, and the chin in a clean profile silhouette. The chin should be a clear, slightly forward
> chin in line with the lower lip, as in the approved reference. Crown and hair visible. Neutral grey background.

**4. Back of head (for the crown back and hair)**
> Same person seen from directly behind, head only. Photorealistic. Show the back of the gold crown with its repousse
> ridges, studs and filigree, and the dark wavy hair falling to the shoulders. Neutral grey background.

**5. Full-body turnaround, front (A-pose)**
> Full-body photograph of the same person in A-pose, standing, feet bare, arms slightly out. Wears a yellow silk dhoti
> with gold border, a yellow shawl over the left shoulder and down the left arm with a gold armband, a pearl and gold
> necklace layered over bare chest, gold bangles. Photorealistic, 4K, neutral grey background, even light.

**6. Full-body turnaround, side and back (for the cloth and rig)**
> Same person and outfit as view 5, side profile and back view, A-pose, feet bare. Show the dhoti folds and the
> shawl drape. Photorealistic, neutral grey background.

**7. Expression sheet (face only, 3 by 2 grid)**
> Same person, six expressions in a grid: neutral, smile, mouth open, brows raised, eyes closed (blink), frown.
> Head and shoulders, photorealistic, same lighting, same framing. Neutral grey background.

**8. Hands and feet (close-up sheet)**
> Same person's hands (open palm, holding a flute-like gesture) and bare feet, photorealistic, close-up, neutral grey background.

## Model brief for Agent 2 (3D rebuild)

**Inputs:** views 1 to 8 from Agent 1, at the largest size. Use view 3 (side profile) for the chin and nose. Use view 1 for the
face texture. Use views 5 and 6 for body proportions and the cloth.

**Target:** a rigged, skinned character, 1.75 m tall, origin at the feet, Blender 5.2, with a Rigify rig, expression shape keys
(smile, jaw open, blink, brows, pucker, frown), and cloth as posed sheets (no cloth simulation).

**Steps:**
1. Build the head and body mesh from the views. Prefer a high-resolution image-to-3D run (TRELLIS.2 at 1536, on an L4 VM, stop
   it after the run) or a photogrammetry pass. Check the silhouette against views 1, 3 and 5.
2. Fix the chin and nose from view 3 first: measure the chin and nose tip, move them by the measured amount, cap the move.
3. Project the face from view 1 onto the head texture (affine fit on eyes, mouth and chin landmarks).
4. Build expression shape keys and the mouth interior (teeth and tongue behind the lip slit).
5. Rig with Rigify, skin with bone weights, and attach the crown and feather to the head bone.
6. Dhoti and shawl as bone-weighted sheets with folds. No cloth simulation.
7. Render front, side and back, and compare each against its view. Score silhouette and colour. Fix the worst mismatch first.

**Reporting:** after each step, report the score and the render paths. Stop the GPU VM after each run.

## Rules (both agents)

- Only use the approved close-up as the identity reference.
- Do not commit blend files or GLBs larger than 20 MB to git.
- No GPU run without a cost check first. L4 only, stop after use.
- Do not push to GitHub without sai's go.
