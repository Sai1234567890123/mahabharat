# Krishna: 10 Animation Expressions (Teeth, Tongue and Facial Detail)

**Identity Reference**: [`preproduction/art/krishna/krishna_closeup_approved.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/krishna_closeup_approved.png)  
**Source Grid**: [`preproduction/art/krishna/turnaround_v2/09_arkit_10_expressions_grid.jpg`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/09_arkit_10_expressions_grid.jpg)  
**Alignment Engine**: Gemini 4 Argon (`publishers/google/models/gemini-4-argon` via GCP ADC Vertex AI)

---

## Fixed-Camera Framing Specification
- **Camera**: Straight-on, eye level, 85 mm lens equivalent, head centered.
- **Top Margin**: Crown top sits exactly **8%** from the top frame edge.
- **Bottom Margin**: Chin apex sits exactly **15%** from the bottom frame edge.
- **Lighting**: Soft key light from front-left, shadowless facial fill, neutral grey background (`#9A9A9A`).
- **Static Geometry**: Crown, peacock feather, Vaishnava tilak, earrings, and hair remain fixed in place across all shape key frames.

---

## Aligned 10-Expression Deliverables (Fixed 85mm Camera)

Master Contact Sheet: [`preproduction/art/krishna/turnaround_v2/aligned_expressions/10_expressions_aligned_contact_sheet.jpg`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/10_expressions_aligned_contact_sheet.jpg)  
Audit Report: [`preproduction/art/krishna/turnaround_v2/aligned_expressions/alignment_audit_report.json`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/alignment_audit_report.json)

| # | Expression Name | Aligned Shape-Key Frame (1024x1024) | Scale Factor | Roll Alignment | Key Visual Landmark Feature |
|---|---|---|---|---|---|
| **01** | **Serene** | [`01_serene_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/01_serene_aligned.png) | 2.567x | 0.00° | Sealed relaxed lips, closed eyelids |
| **02** | **Flute Smile** | [`02_flute_smile_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/02_flute_smile_aligned.png) | 2.560x | 0.00° | Cheeks elevated, closed-lip smile |
| **03** | **Mischievous Grin** | [`03_mischievous_grin_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/03_mischievous_grin_aligned.png) | 2.529x | -0.30° | Lopsided mouth corner, upper teeth |
| **04** | **Big Laugh** | [`04_big_laugh_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/04_big_laugh_aligned.png) | 2.402x | -0.59° | Open oral cavity, upper/lower teeth & tongue |
| **05** | **Teeth Smile** | [`05_teeth_smile_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/05_teeth_smile_aligned.png) | 2.557x | 0.00° | Upper & lower dental arches, relaxed jaw |
| **06** | **Tongue Tip** | [`06_tongue_tip_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/06_tongue_tip_aligned.png) | 2.486x | -0.62° | Pink tongue apex protruding through lips |
| **07** | **Awe & Surprise** | [`07_awe_surprise_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/07_awe_surprise_aligned.png) | 2.456x | 0.00° | High arched brows, widened eyes, O-aperture |
| **08** | **Sorrow** | [`08_sorrow_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/08_sorrow_aligned.png) | 2.510x | -0.92° | Inner brows raised, trembling lower lip |
| **09** | **Resolve** | [`09_resolve_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/09_resolve_aligned.png) | 2.523x | -0.90° | Furrowed brow, pressed lips, clenched jaw |
| **10** | **Conch-Blow** | [`10_conch_blow_aligned.png`](file:///C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/preproduction/art/krishna/turnaround_v2/aligned_expressions/10_conch_blow_aligned.png) | 2.513x | 0.00° | Puffed buccinator cheeks, tight oral pucker |

### 1. Serene (Calm, Meditative)
- **Face Read**: Eyes softly closed or half-open, gentle relaxed mouth with no teeth showing, brows level and calm.
- **Story Arc**: The divine calm of the approved reference, the stillness of a deity, opening discourse of the Bhagavad Gita.
- **Target ARKit Keys**: `eyeBlinkLeft/Right` (partial ~0.8), `mouthClose` (1.0), `browInnerUp` (0.0).

### 2. Flute Smile (Playful, Closed Mouth)
- **Face Read**: Soft closed-lip smile, one corner slightly higher, eyes a little narrowed, cheeks lifted, no teeth.
- **Story Arc**: Pleased, mischievous, sure of himself, flute playing stance.
- **Target ARKit Keys**: `mouthSmileLeft/Right` (0.6), `cheekSquintLeft/Right` (0.5), `eyeSquintLeft/Right` (0.2).

### 3. Mischievous Grin (Natkhat, Child Krishna Trait)
- **Face Read**: Lopsided grin, one corner pulled up, upper teeth showing, eyes narrowed, one brow raised.
- **Story Arc**: A prankster who knows the cosmic answer, butter thief lore.
- **Target ARKit Keys**: `mouthSmileLeft` (1.0), `mouthSmileRight` (0.3), `mouthDimpleLeft` (0.6), `browOuterUpLeft` (0.5), `eyeSquintLeft` (0.4).

### 4. Big Laugh (Upper and Lower Teeth, Tongue)
- **Face Read**: Mouth wide open, upper and lower teeth fully visible, pink tongue apex visible behind lower incisors, eyes squinted, cheeks raised.
- **Story Arc**: Joy, full belly laugh, celebration of divine leela.
- **Target ARKit Keys**: `jawOpen` (0.6), `mouthSmileLeft/Right` (1.0), `mouthDimpleLeft/Right` (0.5), `cheekSquintLeft/Right` (0.8), `tongueOut` (0.2).

### 5. Teeth Smile (Upper and Lower Teeth, Relaxed)
- **Face Read**: Open smile, about six upper and six lower teeth visible, mouth open about 1.5 cm, eyes softened.
- **Story Arc**: Warmth, easy confidence, reassuring Arjuna on the battlefield.
- **Target ARKit Keys**: `jawOpen` (0.25), `mouthSmileLeft/Right` (0.9), `mouthUpperUpLeft/Right` (0.4).

### 6. Tongue Tip (Teasing)
- **Face Read**: Lips parted, tip of the tongue just showing past the upper teeth, eyes lightly narrowed, one brow raised.
- **Story Arc**: Cheeky, playful defiance, affectionate teasing.
- **Target ARKit Keys**: `tongueOut` (0.5), `jawOpen` (0.15), `browOuterUpRight` (0.4), `mouthSmileRight` (0.4).

### 7. Awe and Surprise (Wide Eyes, Open Mouth)
- **Face Read**: Eyes wide, brows raised high, mouth open with upper teeth visible, lower lip relaxed, jaw dropped.
- **Story Arc**: Wonder at the cosmic form (Vishvarupa), sudden revelation.
- **Target ARKit Keys**: `jawOpen` (0.6), `browInnerUp` (1.0), `eyeWideLeft/Right` (0.8), `mouthFunnel` (0.1).

### 8. Sorrow (Tender, Lips Trembling)
- **Face Read**: Brows raised in the centre, inner brows lifted, lower lip slightly pushed up, mouth closed, eyes glistening, no teeth.
- **Story Arc**: Compassion, grief for a fallen friend or warrior, divine empathy.
- **Target ARKit Keys**: `browInnerUp` (0.8), `browDownLeft/Right` (0.0), `mouthFrownLeft/Right` (0.4), `mouthShrugLower` (0.3), `eyeSquintLeft/Right` (0.2).

### 9. Resolve (Stern, Teeth Clenched)
- **Face Read**: Brows pulled down and together, mouth closed, lips pressed, upper and lower teeth just visible behind closed lips, chin raised slightly.
- **Story Arc**: Focus, duty, warrior's resolve, call to arms.
- **Target ARKit Keys**: `browDownLeft/Right` (0.8), `mouthPressLeft/Right` (0.6), `mouthClose` (0.4), `eyeSquintLeft/Right` (0.4).

### 10. Conch-Blow (Pucker, Cheeks)
- **Face Read**: Lips pushed forward in a small round shape, cheeks slightly puffed, eyes relaxed, no teeth visible.
- **Story Arc**: The moment of blowing the Panchajanya conch, signature series story beat.
- **Target ARKit Keys**: `mouthPucker` (0.9), `mouthFunnel` (0.5), `cheekPuffLeft/Right` (0.4), `eyeBlinkLeft/Right` (0.1).

---

## 3D Mouth & Face Parts Specification (For Agent 2)
1. **Upper Teeth**: Separate mesh anchored to skull; remains fixed during speech and jaw drop.
2. **Lower Teeth**: Separate mesh parented to the jaw bone / `jawOpen` shape key.
3. **Tongue**: Independent mesh with deform rig and `tongueOut` shape key for expressions 4 & 6.
4. **Oral Cavity Backing**: Dark absorption cavity behind teeth to give physical depth.
5. **ARKit 52 Priority Build Order**:
   - Primary: `jawOpen`, `mouthSmileLeft/Right`, `mouthDimpleLeft/Right`, `eyeBlinkLeft/Right`, brow controls.
   - Secondary: `tongueOut`, `mouthPucker`, `cheekPuffLeft/Right`, `cheekSquintLeft/Right`.
