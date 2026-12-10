# 🕉️ Krishna: 10 Animation Expressions & ARKit 52 Shape Key Mapping

Reference Render: [`preproduction/art/krishna/turnaround_v2/09_arkit_10_expressions_grid.jpg`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/09_arkit_10_expressions_grid.jpg)  
Master Identity Reference: [`preproduction/art/krishna/krishna_closeup_approved.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/krishna_closeup_approved.png)

---

## 🎭 10-Expression Production Matrix

| # | Expression | Key Visual Features (Teeth, Tongue, Lids) | Narrative Story Beat | ARKit 52 Target Weights |
|---|---|---|---|---|
| **1** | **Serene** | Eyes softly closed/half-open, mouth relaxed closed, zero teeth, calm brows. | Cosmic stillness, Gita discourse opening, meditation. | `eyeBlinkLeft/Right: 0.8`<br>`mouthClose: 1.0`<br>`browInnerUp: 0.0` |
| **2** | **Flute Smile** | Closed-lip smile, corner lifted, cheeks elevated, subtle squint, no teeth. | Playful glance, flute playing posture, supreme confidence. | `mouthSmileLeft/Right: 0.6`<br>`cheekSquintLeft/Right: 0.5`<br>`eyeSquintLeft/Right: 0.2` |
| **3** | **Mischievous Grin (Natkhat)** | Asymmetrical grin, one mouth corner pulled high, upper teeth visible, one brow raised. | Prankster child trait, outsmarting adversaries, butter thief lore. | `mouthSmileLeft: 1.0`<br>`mouthSmileRight: 0.3`<br>`mouthDimpleLeft: 0.6`<br>`browOuterUpLeft: 0.5`<br>`eyeSquintLeft: 0.4` |
| **4** | **Big Laugh** | Mouth wide open, upper and lower dental arches visible, pink tongue resting behind lower incisors, cheeks high. | Unrestrained joy, victory celebration, divine leela. | `jawOpen: 0.6`<br>`mouthSmileLeft/Right: 1.0`<br>`mouthDimpleLeft/Right: 0.5`<br>`cheekSquintLeft/Right: 0.8`<br>`tongueOut: 0.2` |
| **5** | **Teeth Smile** | Open warm smile, ~6 upper and 6 lower teeth clearly visible, ~1.5cm jaw opening, relaxed brow. | Warmth, re-assuring Arjuna on the battlefield, easy majesty. | `jawOpen: 0.25`<br>`mouthSmileLeft/Right: 0.9`<br>`mouthUpperUpLeft/Right: 0.4` |
| **6** | **Tongue Tip (Teasing)** | Lips parted, tip of pink tongue just poking past upper teeth, lightly narrowed eyes, raised brow. | Cheeky affectionate banter, youthful playful defiance. | `tongueOut: 0.5`<br>`jawOpen: 0.15`<br>`browOuterUpRight: 0.4`<br>`mouthSmileRight: 0.4` |
| **7** | **Awe & Surprise** | Wide rounded eyes, brows arched high, jaw dropped, upper incisors visible, relaxed lower lip. | Witnessing cosmic phenomena, sudden realization. | `jawOpen: 0.6`<br>`browInnerUp: 1.0`<br>`eyeWideLeft/Right: 0.8`<br>`mouthFunnel: 0.1` |
| **8** | **Sorrow (Tender Grief)** | Inner brows lifted in center, lower lip pushed upward, glistening moist eyes, closed mouth. | Compassion for fallen warriors, divine empathy, deep pathos. | `browInnerUp: 0.8`<br>`browDownLeft/Right: 0.0`<br>`mouthFrownLeft/Right: 0.4`<br>`mouthShrugLower: 0.3`<br>`eyeSquintLeft/Right: 0.2` |
| **9** | **Resolve (Warrior Stern)** | Furrowed brows contracted together and down, lips pressed firmly, clenched jaw silhouette. | Duty, war counsel, blowing Panchajanya call to arms. | `browDownLeft/Right: 0.8`<br>`mouthPressLeft/Right: 0.6`<br>`mouthClose: 0.4`<br>`eyeSquintLeft/Right: 0.4` |
| **10** | **Conch-Blow (Shankhanaad)** | Puffed lateral cheeks, lips pursed forward in small round aperture for blowing shell, relaxed eyes. | Blowing Panchajanya conch at Kurukshetra, signature series beat. | `mouthPucker: 0.9`<br>`mouthFunnel: 0.5`<br>`cheekPuffLeft/Right: 0.4`<br>`eyeBlinkLeft/Right: 0.1` |

---

## 🦷 Oral Cavity & Dental Morphology Specifications for 3D Mesh
- **Upper Dentition**: 6 visible central/lateral incisors and canines, clean natural ivory shade with subtle translucency, realistic curvature along maxillary arch.
- **Lower Dentition**: 6 visible mandibular incisors and canines aligned naturally behind upper arch during occlusion.
- **Tongue**: Lingual apex visible in Big Laugh (Expression 4) and Tongue Tip (Expression 6); realistic pink mucosa with dorsal papillae texture.
- **Cheek Pouching**: Expression 10 activates bilateral buccinator puffing (`cheekPuffLeft/Right`) with tight orbicularis oris puckering (`mouthPucker`).
