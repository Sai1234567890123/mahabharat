# 🕉️ Krishna: Master Production Specification (Parts 1–6)
*Document Version: 2.0 (Design Lock & ARKit 52 Specification)*  
*Approved Reference:* [`preproduction/art/krishna/krishna_closeup_approved.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/krishna_closeup_approved.png)

---

## 📷 Part 1. Fixed-Camera Template (For Every Expression Frame)

Use this exact prompt wrapper for every individual expression frame so that all facial passes line up seamlessly as ARKit 52 shape keys in Blender:

```text
Photorealistic head-and-shoulders portrait of the person in the reference image, same identity, same crown, tilak, earrings and dark hair. Camera: straight-on, eye level, 85 mm lens, head centred, crown top 8 percent from the frame edge, chin 15 percent from the bottom. Lighting: one soft key light from front-left, no shadows on the face, neutral grey background (#9A9A9A). Only the mouth, eyes, brows and cheeks change, as described: [EXPRESSION]. Keep the hair and crown unchanged. 4K, photographic. 
Negative: cartoon, anime, CGI, plastic or waxy skin, airbrush, extra teeth, deformed mouth, asymmetric face, blur, watermark, text, celebrity likeness.
```

- **Reference Image on Every Request**: `krishna_closeup_approved.png`
- **Identity Lock**: Keep same face, skin tone (`#B07856`), eyes, brows, nose, jaw, earrings, and Vaishnava tilak.

---

## 🌐 Part 2. Seven/Eight View Prompts (Agent 1 Deliverables)

### Global Rules (Mandatory on Every Request)
- **Reference Image**: Attach `krishna_closeup_approved.png`. Keep the same face, age, skin tone, eyes, brows, nose, lips, jaw, and jewellery.
- **Realism**: Photographic, not illustrated. Real skin texture with pores and fine hair, soft studio light, natural subsurface colour, no airbrushed or waxy look, no cartoon or semi-realistic rendering.
- **Resolution**: Request the largest output the tool allows (target 4K on the long side). Keep full frame, no crop until the end.
- **Background**: Plain neutral grey (`#9A9A9A`), even light, no props, no text, no watermark, no logo.
- **Negative Prompt**: `cartoon, anime, illustration, painting, CGI, plastic skin, waxy, airbrush, oversaturated, extra fingers, deformed face, asymmetric eyes, blurred, low resolution, watermark, text, logo.`
- **Keep Identity**: Same person in every view. Do not change age, ethnicity, or facial proportions.

### Canonical Views
1. **Front Close-Up (Anchor)**: Photorealistic head-and-shoulders portrait of the person in the reference image, front-facing, looking at camera, calm soft smile. Gold ornate crown with pearl and ruby studs, peacock feather at crown's left, dark hair in soft waves to shoulders, gold earrings with dark gems, white and red tilak on forehead. Front-left studio light, neutral grey background. Match reference face exactly. 4K, photographic.
2. **Three-Quarter Left (Crown & Jaw)**: Same person, head turned 45° to viewer's left, slight chin up. Photorealistic, same crown, tilak, earrings, and hair. Show jaw line and crown side studs clearly. Neutral grey background.
3. **Side Profile, Right (Chin & Nose — Most Critical for Chin Fix)**: Same person in strict right side profile (face pointing right). Photorealistic. Show nose tip, upper lip, lower lip, and chin in a clean silhouette. The chin must be a clear, slightly forward chin in line with the lower lip, as in the approved reference. Crown and hair visible. Neutral grey background.
4. **Back of Head (Crown Back & Hair)**: Same person seen from directly behind, head only. Photorealistic. Show the back of the gold crown with repoussé ridges, studs, and filigree, and dark wavy hair falling to shoulders. Neutral grey background.
5. **Full-Body Turnaround, Front (A-Pose)**: Full-body photograph in A-pose, standing, feet bare, arms slightly out. Yellow silk dhoti with gold border, yellow shawl over left shoulder down left arm with gold armband, pearl and gold necklace layered over bare chest, gold bangles. 4K photographic, neutral grey background, even light.
6. **Full-Body Turnaround, Side and Back (Cloth & Rig)**: Same person and outfit as view 5, side profile and back view, A-pose, bare feet. Shows dhoti folds and shawl drape. Photorealistic, neutral grey background.
7. **Expression Sheet (Face Only, Multi-Grid)**: 6 to 8 expressions in a clean grid: neutral, smile, mouth open, brows raised, eyes closed (blink), frown. Head and shoulders, photorealistic, same lighting and framing. Neutral grey background.
8. **Hands and Feet (Close-Up Sheet)**: Open palm, holding flute-like gesture, and bare feet close-up, photorealistic, neutral grey background.

*All 8 generated deliverables are archived in:* [`preproduction/art/krishna/turnaround_v2/`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/)

---

## 🏗️ Part 3. Model Brief for Agent 2 (3D Rebuild)

- **Inputs**: Views 1 to 8 from Agent 1 at largest resolution.
  - View 3 (Side profile) for chin and nose silhouette calibration.
  - View 1 for affine facial texture projection.
  - Views 5 and 6 for full-body proportions and cloth geometry.
- **Target Specifications**:
  - Height: **1.75 m** tall, world origin at feet.
  - Software: **Blender 5.2** (or 4.2+ LTS).
  - Rig: **Rigify** armature with bone-weighted skinning.
  - Expression System: Shape keys for ARKit 52 standard.
  - Cloth Strategy: **Posed polygon sheets with modeled folds (no cloth simulation)**.
- **Execution Workflow**:
  1. Head and body mesh generated via TRELLIS.2 (1536 resolution on Google Cloud L4 VM; immediately stop VM after run). Check silhouette against views 1, 3, and 5.
  2. Fix chin and nose from View 3 first: measure chin and nose tip offsets, translate vertices by measured delta, cap movement.
  3. Project face texture from View 1 onto head mesh via affine landmark fitting (pupils, mouth corners, chin apex).
  4. Build mouth interior (upper teeth, lower teeth, tongue meshes behind lip slit) and expression shape keys.
  5. Rig with Rigify, paint bone weights, parent crown and peacock feather to head bone.
  6. Model dhoti and shawl as bone-weighted sheets with sculpted folds.
  7. Render validation passes (front, side, back) and compute silhouette/color delta scores against 2D views.
  8. **Reporting & Cloud Hygiene**: Report scores and render paths after each step. **Always stop L4 GPU VM after every run.**

---

## 🎭 Part 4. Ten Animation Expressions (ARKit 52 Targets)

| # | Expression | Key Facial & Dental Reads | Story Arc | ARKit 52 Blendshape Targets |
|---|---|---|---|---|
| **1** | **Serene** | Eyes softly closed/half-open, mouth relaxed closed, no teeth, level calm brows. | Meditative calm, divine stillness. | `eyeBlinkLeft/Right` (partial), `mouthClose`, `browInnerUp: 0` |
| **2** | **Flute Smile** | Closed-lip smile, corner lifted, cheeks raised, subtle eye squint, no teeth. | Playful confidence, flute stance. | `mouthSmileLeft/Right: 0.6`, `cheekSquintLeft/Right`, `eyeSquintLeft/Right: 0.2` |
| **3** | **Mischievous Grin (*Natkhat*)** | Asymmetric grin, corner pulled up, upper teeth showing, eyes narrowed, one brow up. | Prankster child trait, outwitting adversaries. | `mouthSmileLeft: 1.0`, `mouthSmileRight: 0.3`, `mouthDimpleLeft: 0.6`, `browOuterUpLeft: 0.5`, `eyeSquintLeft: 0.4` |
| **4** | **Big Laugh** | Mouth wide open, upper and lower teeth fully visible, tongue visible behind lower teeth, cheeks raised. | Full belly laugh, divine joy. | `jawOpen: 0.6`, `mouthSmileLeft/Right: 1.0`, `mouthDimpleLeft/Right: 0.5`, `cheekSquintLeft/Right: 0.8`, `tongueOut: 0.2` |
| **5** | **Teeth Smile** | Open smile, ~6 upper and 6 lower teeth visible, mouth open ~1.5 cm, softened eyes. | Warmth, reassuring Arjuna. | `jawOpen: 0.25`, `mouthSmileLeft/Right: 0.9`, `mouthUpperUpLeft/Right: 0.4` |
| **6** | **Tongue Tip (Teasing)** | Lips parted, tongue tip showing past upper teeth, narrowed eyes, one brow raised. | Cheeky, playful defiance. | `tongueOut: 0.5`, `jawOpen: 0.15`, `browOuterUpRight: 0.4`, `mouthSmileRight: 0.4` |
| **7** | **Awe & Surprise** | Wide eyes, brows raised high, open mouth with upper teeth visible, relaxed lower lip, dropped jaw. | Cosmic revelation (*Vishvarupa*). | `jawOpen: 0.6`, `browInnerUp: 1.0`, `eyeWideLeft/Right: 0.8`, `mouthFunnel: 0.1` |
| **8** | **Sorrow (Tender Grief)** | Brows raised in center, lower lip pushed up, mouth closed, glistening eyes, no teeth. | Compassion for fallen friends. | `browInnerUp: 0.8`, `browDownLeft/Right: 0`, `mouthFrownLeft/Right: 0.4`, `mouthShrugLower: 0.3`, `eyeSquintLeft/Right: 0.2` |
| **9** | **Resolve (Warrior Stern)** | Brows down and together, lips pressed, teeth clenched behind closed lips, chin raised. | Focus, duty, warrior counsel. | `browDownLeft/Right: 0.8`, `mouthPressLeft/Right: 0.6`, `mouthClose: 0.4`, `eyeSquintLeft/Right: 0.4` |
| **10** | **Conch-Blow (*Shankhanaad*)** | Lips pushed forward in small round aperture, cheeks puffed, eyes relaxed, no teeth. | Blowing Panchajanya conch. | `mouthPucker: 0.9`, `mouthFunnel: 0.5`, `cheekPuffLeft/Right: 0.4`, `eyeBlinkLeft/Right: 0.1` |

### Oral Cavity Anatomy for 3D Mesh
- **Upper Teeth & Lower Teeth**: Separate meshes. Upper teeth stay fixed to skull; lower teeth parented to/follow `jawOpen`.
- **Tongue**: Separate rigged submesh. Follows `jawOpen` and carries `tongueOut` shape key for teasing shots.
- **Mouth Cavity**: Dark interior backing behind dentition so open mouth reads with natural depth.
- **Priority Build Order**: `jawOpen`, `mouthSmile`, `mouthDimple`, `eyeBlink`, and brow keys first. Then `tongueOut`, `mouthPucker`, and cheek keys.

---

## 📚 Part 5. Research Notes & Cultural Reverence Cautions

- **Mahabharat (2013 Animated Film)**: Heavily criticized by reviewers for weak expressions and caricature star likenesses. **Lesson**: Keep Krishna's features emotionally expressive, original, and distinct from any celebrity.
- **Krishna: Aayo Natkhat Nandlal (2006)**: First Hindi 3D animated film; establishes historical benchmark for the child-Krishna mischief trait (`Expression 3`).
- **Live-Action Mahabharat (1988 TV Series, B.R. Chopra)**: Gold standard for dignified, serene majesty (`Expressions 1 and 9`).
- **Cinematic Framing Convention**: Sandeep Ashwath's study (*Animation Studies*) notes that epic deities benefit from frontal framing with zoom-ins during moments of revelation (`Expressions 7 and 10`).
- **Devotional & Cultural Reverence**: Religious organizations (e.g. ISKCON IRM) caution against irreverent or trivializing cartoonish caricatures. Maintain sacred dignity, authentic iconography, and noble aesthetics across all deliverables.

---

## ⚖️ Part 6. Studio Operating Rules

1. **Approved Reference Only**: Use `krishna_closeup_approved.png` exclusively as identity anchor.
2. **Fixed Framing Discipline**: Maintain exact camera distance, 85 mm lens, and studio lighting so all shape key frames register cleanly.
3. **Git Hygiene**: **Never commit `.blend` or `.glb` files over 20 MB** to the Git repository. Store large binaries in local scratch/preproduction caches.
4. **Cloud Cost Discipline**: **No cloud GPU runs without prior cost quotation. L4 GPU only. Shut down the VM immediately after generation completes.**
5. **Security**: Zero credentials, tokens, or private keys in prompts, code commits, or chat messages. Load from local environment variables.
6. **Executive Gate**: **Do not push commits or deploy without Sai's explicit approval.**
