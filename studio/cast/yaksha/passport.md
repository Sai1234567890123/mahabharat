# @yaksha · passport v2 (crane form and revealed form)

The Yaksha of the lake, a voice that speaks first as a crane, which kills Nakula, Sahadeva, Arjuna and Bhima for drinking before answering, then shows itself to Yudhishthira as a gigantic being on a tree, asks him its questions, revives his brothers, and reveals that it is Dharma, Yudhishthira's own father, who also took the Brahmana's fire-sticks in the form of a deer to test him. Frame-layer character (it is part of the Pandavas' own story, not a told tale), so it takes the series look: gold key, blue shadow, painted far plates. End of the forest exile, Vana Parva (B03-vana.txt 32600-33240); shot in S4E14 sc13-15 (E14-13-05 voice only, E14-14-02, E14-14-04 to E14-14-06, E14-15-01 to E14-15-03; reveal cut to `@dharma` at E14-15-04).

The Yaksha has two looks on one tag: the **crane** and the **revealed form**. When the Yaksha drops the disguise and names himself Dharma, cut to `@dharma` (tag already used in S1E04) for the god in his own form.

Model matched: none yet.

## Descriptor (paste verbatim, never shorten)

The Yaksha of the lake in its revealed form, a gigantic being as tall as a palmyra palm, standing in the crown of a tall tree above a still crystal lake, a broad, massive, mountain-like body with heavy shoulders and long arms, its form seen as a dark silhouette of deep lake-jade and shadow whose outline burns with a rim of sun-gold and fire-orange light like the low sun behind a cloud, a broad grave face with high cheekbones and a wide mouth, very large unusual eyes, pale gold, round and unblinking, set wide apart, long dark hair streaming up and back like a cloud edge, a few strands of white crane feathers in the hair and at the shoulders, a heavy collar of river stones and lotus roots, a lake-jade cloth at the hips, no weapons, painted 3D look with soft brush texture, warm gold key and cool blue shadow, the sky behind full of rain-cloud, Vedic-era culture only.

## Signature items

- **Unusual eyes:** the one face detail Ganguli gives ("Yaksha of unusual eyes", B03 32861): pale gold, round, wide-set, never blinking.
- **Size against the tree:** "huge body tall like a palmyra-palm ... gigantic like a mountain, staying on a tree" (32861-32863). The trick is scale: the Yaksha stands in the tree's crown, the tree is tall, Yudhishthira is tiny at the water's edge.
- **Fire-or-sun rim:** "looking like fire or the Sun" (32862): the light is on the edge of the silhouette as energy FX, never an emissive skin.
- **Crane feathers** carried over from the crane form (design) so the two looks read as one being.
- **Palette:** lake jade `#2F6E5E`, deep shadow `#1A2A2A`, sun-fire rim `#FFB347` with orange `#E8792E`, crane white `#EDEBE4` with grey-tipped primaries `#9EA3A8`, eyes pale gold `#E8D38A`. No red skin, no blue god-skin (Krishna).

## Tell

It never moves its feet; only the head turns, and the voice arrives a beat before the mouth moves, "deep as that of the clouds" (32863-32864).

## Drift check

Not a Rakshasa, not a monster: no horns, no tusks, no skull ornaments, no claws (TV and calendar art often give one). The crane form is a real-looking bird, slightly too still and too large, not a cartoon. The four dead brothers are shown asleep on the bank in blue light, no wounds.

## Forms

| Form | Look |
|---|---|
| Voice from the sky | No figure: sound over the lake, cranes lifting (32661-32662). |
| The crane | See Form variants below. "I am a crane, living on tiny fish" (32831). |
| Revealed form (main) | Main descriptor (32859-32864). |
| Dharma | Cut to `@dharma`. "I am even thy father, the Lord of justice" (33171-33172). |
| The deer (backstory) | A plain spotted deer carrying the fire-sticks in its antlers (33188-33193, 33212-33213): a real deer, not a tag. |

## Props (canon names)

- The Brahmana's fire-sticks (arani), which the deer carries off and Dharma returns (B03 33188-33193, 33212-33213).
- The lake: "a crystal lake inhabited by cranes" (32660); the brothers fetch water in their quivers (32657).

## Voice

Hindi VO casting note: male, ageless, a very deep slow bass that seems to come from the whole sky, every question measured; as Dharma at the end, the same voice warmed and fatherly. Pronunciation: Yaksha = YUK-shuh; Dharma = DHUR-muh; arani = UH-ruh-nee.

## Rig spec

- Revealed form: 24 m tall (design, palmyra palm height). Simplified Rigify metarig scaled; the body is mostly silhouette, so a mid-poly mesh with a rim-light shader and a 2D fire/sun rim pass on twos. Face visemes A-H + X named as `../arjuna/model/rig/arjuna_hero_v1.visemes.json` (it speaks a lot); add `brow_lower`, `lids_none` (lids locked open). Hair: card groom with slow upward drift.
- Crane: 1.6 m tall bird (oversized; slightly taller than a real crane), bird rig with wing, neck and beak controls; beak sync to dialogue is not used (the crane's voice comes "from the sky", so the beak stays shut).

## Form variants

### The crane (descriptor, paste verbatim)

The crane of the lake, a tall white crane standing alone in the shallows at the edge of a still crystal lake, chalk-white body feathers with the long wing feathers folded behind and tipped in soft grey, a long slender neck and long dark legs, a long straight dark beak, a small head with a pale crown and a faint gold ring around each round, unblinking eye, standing completely still while the other cranes of the lake move and feed, slightly larger than a real crane, painted 3D look with soft brush texture, warm gold key and cool blue shadow, reeds and lotus leaves in soft focus, Vedic-era culture only.

## Canon sources (Ganguli)

- "a crystal lake inhabited by cranes"; the voice from the sky; Nakula drinks and drops dead: B03-vana.txt 32656-32668; the brothers sent with quivers for water: B03 32656-32658.
- "I am a crane, living on tiny fish": B03 32830-32835; Yudhishthira: "This could not have been done by a bird!": B03 32839-32840.
- "I am ... a Yaksha, and not an amphibious bird": B03 32851-32852.
- "that Yaksha of unusual eyes and huge body tall like a palmyra-palm and looking like fire or the Sun, and irresistible and gigantic like a mountain, staying on a tree, and uttering a loud roar deep as that of the clouds": B03 32859-32864.
- The questions, and the choice of Nakula to live: B03 32874-33140.
- "I am even thy father, the Lord of justice"; "I came hither to test thy merit": B03 33171-33184.
- The deer and the fire-sticks: B03 33188-33193, 33212-33213.
- Not in Ganguli (design choices): the face, jade palette, crane feathers, collar, the exact height and the crane's look. Ganguli gives no colour for the crane (B03 32830-32852); it is white to match S4E14 shot E14-14-02 ("a white crane on the shallows"). The revealed form standing on one leg in the lake (E14-15-01) is a staging echo of the crane, not a Ganguli detail; in Ganguli it stays "on a tree" (B03 32859-32864).

## Canon warnings

- **A horned or demonic Yaksha.** TV and calendar art often give the Yaksha horns or a skull crown; Ganguli gives unusual eyes, huge size and fire-or-sun splendour (B03 32861-32863), and it is Dharma (33171-33172). No demon features.
- **Only Nakula and Sahadeva die.** In Ganguli all four younger brothers drop dead, Nakula, Sahadeva, Arjuna and Bhima, before Yudhishthira comes (B03 32656-32730).

## Period rules

No Western giant or ogre features, no armour. Water stays clear and still; dead brothers are shown asleep in blue light, no wounds.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
