# Krishna regeneration pack (all details in one file)

Date: 2026-10-14. Status: prompts only, not pushed. No credentials in this file.

## Part 1. Fixed-camera template (use for every expression frame)

Photorealistic head-and-shoulders portrait of the person in the reference image, same identity, same crown, tilak,
earrings and dark hair. Camera: straight-on, eye level, 85 mm lens, head centred, crown top 8 percent from the frame
edge, chin 15 percent from the bottom. Lighting: one soft key light from front-left, no shadows on the face, neutral
grey background (#9A9A9A). Only the mouth, eyes, brows and cheeks change, as described: [EXPRESSION]. Keep the hair and
crown unchanged. 4K, photographic. Negative: cartoon, anime, CGI, plastic or waxy skin, airbrush, extra teeth,
deformed mouth, asymmetric face, blur, watermark, text, celebrity likeness.

Reference image on every request: krishna_closeup_approved.png.

## Part 2. Seven view prompts (Agent 1)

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


## Part 3. Model brief for Agent 2 (3D rebuild)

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


## Part 4. Ten animation expressions (teeth, tongue, facial parts, ARKit keys)

### 1. Serene (calm, meditative)
- **Face:** eyes softly closed or half-open, gentle relaxed mouth with no teeth showing, brows level and calm.
- **Read:** the divine calm of the approved reference, the stillness of a deity.
- **Keys:** eyeBlinkLeft/Right (partial), mouthClose, browInnerUp (zero).

### 2. Flute smile (playful, closed mouth)
- **Face:** soft closed-lip smile, one corner slightly higher, eyes a little narrowed, cheeks lifted, no teeth.
- **Read:** pleased, mischievous, sure of himself.
- **Keys:** mouthSmileLeft/Right (0.6), cheekSquintLeft/Right, eyeSquintLeft/Right (0.2).

### 3. Mischievous grin (natkhat, the child Krishna trait)
- **Face:** lopsided grin, one corner pulled up, upper teeth showing, eyes narrowed, one brow raised.
- **Read:** a prankster who knows the answer.
- **Keys:** mouthSmileLeft (1.0), mouthSmileRight (0.3), mouthDimpleLeft (0.6), browOuterUpLeft (0.5), eyeSquintLeft (0.4).

### 4. Big laugh (upper and lower teeth, tongue)
- **Face:** mouth wide open, **upper and lower teeth fully visible**, **tongue visible behind the lower teeth**, eyes squinted, cheeks raised.
- **Read:** joy, full belly laugh.
- **Keys:** jawOpen (0.6), mouthSmileLeft/Right (1.0), mouthDimpleLeft/Right (0.5), cheekSquintLeft/Right (0.8), tongueOut (0.2).

### 5. Teeth smile (upper and lower teeth, relaxed)
- **Face:** open smile, about six upper and six lower teeth visible, mouth open about 1.5 cm, eyes softened.
- **Read:** warmth and easy confidence.
- **Keys:** jawOpen (0.25), mouthSmileLeft/Right (0.9), mouthUpperUpLeft/Right (0.4).

### 6. Tongue tip (teasing)
- **Face:** lips parted, tip of the tongue just showing past the upper teeth, eyes lightly narrowed, one brow raised.
- **Read:** cheeky, playful.
- **Keys:** tongueOut (0.5), jawOpen (0.15), browOuterUpRight (0.4), mouthSmileRight (0.4).

### 7. Awe and surprise (wide eyes, open mouth)
- **Face:** eyes wide, brows raised high, mouth open with upper teeth visible, lower lip relaxed, jaw dropped.
- **Read:** wonder at the cosmic form.
- **Keys:** jawOpen (0.6), browInnerUp (1.0), eyeWideLeft/Right (0.8), mouthFunnel (0.1).

### 8. Sorrow (tender, lips trembling)
- **Face:** brows raised in the centre, inner brows lifted, lower lip slightly pushed up, mouth closed, eyes glistening, no teeth.
- **Read:** compassion, grief for a friend.
- **Keys:** browInnerUp (0.8), browDownLeft/Right (0), mouthFrownLeft/Right (0.4), mouthShrugLower (0.3), eyeSquintLeft/Right (0.2).

### 9. Resolve (stern, teeth clenched)
- **Face:** brows pulled down and together, mouth closed, lips pressed, upper and lower teeth just visible behind closed lips, chin raised slightly.
- **Read:** focus, duty, a warrior's resolve.
- **Keys:** browDownLeft/Right (0.8), mouthPressLeft/Right (0.6), mouthClose (0.4), eyeSquintLeft/Right (0.4).

### 10. Conch-blow (pucker, cheeks)
- **Face:** lips pushed forward in a small round shape, cheeks slightly puffed, eyes relaxed, no teeth visible.
- **Read:** the moment of blowing the conch, a key story beat for the series.
- **Keys:** mouthPucker (0.9), mouthFunnel (0.5), cheekPuffLeft/Right (0.4), eyeBlinkLeft/Right (0.1).

## Mouth and face parts to build (for Agent 2)

- **Upper teeth and lower teeth:** separate meshes. Upper teeth stay still; lower teeth follow jawOpen.
- **Tongue:** a separate mesh. It follows jawOpen and gets tongueOut for the tip shots.
- **Mouth cavity:** dark, behind the teeth and tongue, so the open mouth reads.
- **Lip corners and dimples:** driven by the mouthSmile and mouthDimple keys.
- **Brows:** browInnerUp, browDown and browOuterUp, from the six brow keys.
- **Eyes and lids:** eyeBlink, eyeSquint, eyeWide and eyeLook.
- **Cheeks:** cheekPuff and cheekSquint.
- **Chin:** driven by jawOpen (with a small jawForward for the resolve shot).

## Priority (why this order)

The ARKit 52-shape standard is the naming target: [Apple ARKit blendshapes](https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapes.md). Build jawOpen, the smile and dimple keys, the blinks, and the brows first, because most of the 10 use them. Then tongueOut, the pucker and the cheek keys.

## Part 5. Research notes and cautions

## Research: Krishna in other series, films and cartoons

- **Mahabharat (2013 animated film):** the most expensive animated Indian film of its time, per [Wikipedia](https://en.wikipedia.org/wiki/Mahabharat_(2013_film)). Reviewers said the expressions were weak, and some noted that the characters were given the faces of known stars. Lesson: keep our features expressive and distinct from any real person.
- **Krishna: Aayo Natkhat Nandlal (2006):** the first Hindi computer-animated film about Krishna, per [Wikipedia](https://en.wikipedia.org/wiki/Krishna_(2006_film)). It shows the child-Krishna mischief trait used in expression 3.
- **Little Krishna cartoon style:** stock model sheets show the blue skin, peacock feather and yellow dhoti, with a playful child expression set. These are a visual baseline, not an official design, so use them only for the child version.
- **Live-action Mahabharat (1988 TV series):** a major reference for the dignified, calm Krishna in expressions 1 and 9. See [Wikipedia](https://en.wikipedia.org/wiki/Mahabharat_(1988_TV_series)).
- **Convention:** Sandeep Ashwath's article on animated mythologicals notes that deities are often framed frontally, with zoom-ins at moments of revelation. We use that for expressions 7 and 10. Source: [Animation Studies journal](https://oldjournal.animationstudies.org/sandeep-ashwath-mythical-past-animated-present/).

**Gaps:** I didn't find official character design sheets or art books for the 2013 film or any Little Krishna series. Check the studio credits or art books for those.

**Caution:** a religious-community source objects to depicting Krishna as a cartoon, and cites Srila Prabhupada's warnings about depicting Krishna's pastimes in film. Check this before you release anything with a devotional audience: [ISKCON IRM](https://iskconirm.com/docs/webpages/LK.html).

## Part 6. Rules

- Use only the approved close-up as the identity reference.
- Keep the same camera, lighting and crop on every frame, so shape keys line up.
- Do not commit blend files or GLBs over 20 MB to git.
- No GPU run without a cost check. L4 only. Stop the VM after use.
- No credentials in prompts, files or chat. Load secrets from your own environment (see SETUP_AGENTS_PLACEHOLDERS.md).
- Do not push without Sai's go.
