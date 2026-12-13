# Krishna: 10 animation expressions (teeth, tongue and facial detail)

Identity: attach `krishna_closeup_approved.png` as the reference on every request. Keep the same face, skin, eyes,
brows, nose, jaw, earrings and tilak. Photorealistic, 4K, neutral grey background (#9A9A9A), even studio light, no text.
Negative prompt: cartoon, anime, illustration, CGI, plastic or waxy skin, airbrush, extra teeth, deformed mouth,
asymmetric face, blur, watermark, text, celebrity likeness.

Framing for every expression: head and shoulders, front-facing or three-quarter, same camera height and distance,
so the 10 shots line up as shape keys.

## Each expression: what to show, and the ARKit keys it drives

Each prompt lists the face parts that must read clearly: **upper teeth, lower teeth, tongue, eyes and lids, brows,
cheeks, lip corners, nose, chin**. The last column names the ARKit 52-shape keys to build for it.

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

## Research: Krishna in other series, films and cartoons

- **Mahabharat (2013 animated film):** the most expensive animated Indian film of its time, per [Wikipedia](https://en.wikipedia.org/wiki/Mahabharat_(2013_film)). Reviewers said the expressions were weak, and some noted that the characters were given the faces of known stars. Lesson: keep our features expressive and distinct from any real person.
- **Krishna: Aayo Natkhat Nandlal (2006):** the first Hindi computer-animated film about Krishna, per [Wikipedia](https://en.wikipedia.org/wiki/Krishna_(2006_film)). It shows the child-Krishna mischief trait used in expression 3.
- **Little Krishna cartoon style:** stock model sheets show the blue skin, peacock feather and yellow dhoti, with a playful child expression set. These are a visual baseline, not an official design, so use them only for the child version.
- **Live-action Mahabharat (1988 TV series):** a major reference for the dignified, calm Krishna in expressions 1 and 9. See [Wikipedia](https://en.wikipedia.org/wiki/Mahabharat_(1988_TV_series)).
- **Convention:** Sandeep Ashwath's article on animated mythologicals notes that deities are often framed frontally, with zoom-ins at moments of revelation. We use that for expressions 7 and 10. Source: [Animation Studies journal](https://oldjournal.animationstudies.org/sandeep-ashwath-mythical-past-animated-present/).

**Gaps:** I didn't find official character design sheets or art books for the 2013 film or any Little Krishna series. Check the studio credits or art books for those.

**Caution:** a religious-community source objects to depicting Krishna as a cartoon, and cites Srila Prabhupada's warnings about depicting Krishna's pastimes in film. Check this before you release anything with a devotional audience: [ISKCON IRM](https://iskconirm.com/docs/webpages/LK.html).
