# Krishna: 7 view prompts, 8 base expressions, 10 teeth expressions

Identity: attach `krishna_closeup_approved.png` as the reference on every request. Keep the same face, skin,
brows, nose, jaw, earrings and tilak. Photorealistic, 4K, neutral grey background (#9A9A9A), even studio light, no text.
Negative prompt: cartoon, anime, illustration, CGI, plastic or waxy skin, airbrush, extra teeth, deformed mouth,
asymmetric face, blur, watermark, text.

## Priority order (why these)

The expression set follows the ARKit 52-shape standard, which Apple defines and which VTube Studio, VSeeFace and most
Blender face-rig tools use. Build in this order, so the most-used shapes come first:

1. **jawOpen** (mouth opening, needed for every talking or teeth shot)
2. **mouthSmileLeft/Right** and **mouthDimpleLeft/Right** (smile and teeth)
3. **eyeBlinkLeft/Right** (blink)
4. **browInnerUp**, **browDownLeft/Right**, **browOuterUpLeft/Right** (brows)
5. **mouthPucker**, **mouthFunnel** (lips)
6. **eyeSquintLeft/Right**, **cheekSquintLeft/Right** (smile squint)
7. **mouthFrownLeft/Right**, **mouthStretchLeft/Right**, **mouthRollUpper/Lower** (frown, teeth covering)

Source for the 52-shape standard: [Apple ARKit blendshape locations](https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapes.md). For production naming and tools: [ReveRig docs](https://superhivemarket.com/products/reverig/docs), [ARKit Creator Blender add-on](https://github.com/tsikerdekis/ARKit-Creator-Blender-Addon/).

## 7 view prompts

1. **Front close-up (anchor):** head and shoulders, front-facing, calm soft smile, gold crown with pearl and ruby studs, peacock feather at the left, dark wavy hair to the shoulders, gold earrings, white and red tilak. Match the reference exactly.
2. **Three-quarter left:** head turned 45 degrees to the viewer's left, chin slightly up, crown and earrings visible.
3. **Side profile right:** strict profile facing right. Clear nose tip, upper and lower lip, and a clear chin in line with the lower lip. This view drives the chin and nose fix.
4. **Back of head:** the crown's back with repousse ridges and studs, dark hair to the shoulders.
5. **Full-body A-pose, front:** feet bare, yellow silk dhoti with gold border, yellow shawl over the left shoulder and arm, gold armband, pearl and gold necklace over bare chest, gold bangles.
6. **Full-body side and back:** same outfit, A-pose, showing dhoti folds and the shawl drape.
7. **Hands and feet:** close-up of open hands with bangles and bare feet, same skin tone.

## 8 base expressions (face close-up, same framing as view 1)

1. **Neutral:** relaxed mouth, eyes open, brows level.
2. **Smile (closed):** soft closed-mouth smile, cheeks lifted.
3. **Jaw open:** mouth open about 2 cm, lower teeth just visible, relaxed brows.
4. **Brows up:** eyebrows raised, eyes wide, mouth closed.
5. **Blink:** both eyes closed, lids relaxed.
6. **Frown:** brows pulled down and together, mouth flat, lips pressed.
7. **Pucker:** lips pushed forward into a small O, cheeks relaxed.
8. **Squint smile:** eyes narrowed by the smile, cheeks raised.

## 10 smiling-with-teeth expressions (upper and lower teeth visible)

Each keeps the same identity and framing. Teeth are clean, natural, not oversized.

1. **Open smile, upper and lower teeth:** wide smile, about 6 upper and 6 lower teeth visible, mouth open about 1.5 cm.
2. **Closed-lip smile, teeth hidden:** smile with lips together, upper lip curved, no teeth.
3. **Smile, upper teeth and tongue tip:** lower lip covers the lower teeth, upper teeth showing, tip of the tongue just touching the upper teeth.
4. **Smile, lower teeth only:** upper lip covers the upper teeth, lower teeth showing.
5. **Big laugh with tongue:** eyes narrowed (squint), mouth wide open, upper and lower teeth fully visible, tongue visible resting behind the lower teeth, cheeks raised.
6. **Half smile, left corner:** smile raised on the image's left, teeth showing on that side only.
7. **Half smile, right corner:** smile raised on the image's right, teeth showing on that side only.
8. **Gentle teeth-showing smile:** calm eyes, mouth open about 0.5 cm, upper teeth showing.
9. **Teeth and tongue, lips parted:** mouth slightly open, upper and lower teeth visible, tongue flat on the lower teeth, lips relaxed.
10. **Dimpled smile, teeth showing:** dimples at both corners, upper and lower teeth visible, eyes softly squinted.

## Build notes for Agent 2

- Map the base expressions to ARKit names: 1 neutral (none), 2 smile (mouthSmile), 3 jaw open (jawOpen), 4 brows up (browInnerUp), 5 blink (eyeBlink), 6 frown (browDown and mouthFrown), 7 pucker (mouthPucker), 8 squint smile (eyeSquint and mouthSmile).
- The 10 teeth expressions map to combinations of jawOpen with mouthSmile and mouthDimple at 0.3 to 1.0, plus mouthRollUpper/Lower to show teeth on one side only.
- Teeth are separate meshes (upper and lower), so they follow jawOpen; upper teeth stay still.
- Tongue is a separate mesh too: it follows jawOpen and gets **tongueOut** (ARKit) for the tongue-tip shots (expressions 3 and 9 above).
- Parts to build for the mouth: upper teeth, lower teeth, tongue, and the mouth cavity behind them. Keep the cavity dark so the open mouth reads.
- Check each key against its reference image at full value and at half value before accepting it.
