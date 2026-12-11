# @damayanti · passport v2 (storybook layer)

Damayanti, daughter of King Bhima of Vidarbha, who chose a mortal over four gods, followed her husband into the forest in one cloth, woke alone in half of it, walked through the wilderness to Chedi, and found Nala again by her own wit. She lives only in Brihadashwa's tale (B03-vana.txt 5716-8135), so she is drawn in the **storybook layer** of S4E12: NSD world palette (swan gold `#F2D27A`, rose sandstone `#D79A82`, forest `#2E5A3A`, night `#0E2347`), softer values, broader brush, warm paper-grain vignette. Never placed in a frame-layer (Kamyaka) shot. Episodes: S4E12 sc02-sc15 (48 tagged shots).

Model matched: none yet (no `model/` folder for @damayanti on 2026-12-11).

## Descriptor (paste verbatim, never shorten)

Damayanti, princess of Vidarbha of about nineteen, medium height and slender-waisted with a deep bosom and rounded hips, warm golden-brown skin with a soft warm gold sheen in the light, a round full-moon face with very large long black eyes shaped like lotus leaves and curved lashes, a small straight nose, a gentle full mouth quick to smile, a small natural lotus-shaped birthmark of deep rose-brown exactly between the eyebrows, very long straight black hair in one loose plait to the knees wound with strings of white jasmine, small gold earrings shaped like swans' heads, a thin gold necklace with one pearl, a pale saffron-cream silk antariya pleated at the front from waist to ankle with a narrow gold border, a matching pale saffron-cream breast band, a fine ivory gauze uttariya over one shoulder, a thin gold girdle, thin gold bangles and gold anklets with tiny bells, barefoot, painted 3D storybook look: softer values, broad brush texture on skin and cloth, warm paper-grain vignette, swan-gold and rose-sandstone light, Vedic-era material culture only.

## Signature items

- **The lotus mole between her brows.** "Between the eye-brows ... there is an excellent mole from birth, resembling a lotus" (B03 7214-7216); Sudeva knows her by it when Sunanda washes off the dust (7229-7235). It is skin, not a painted dot: low contrast, slightly raised, deep rose-brown; never a red bindi, never a sticker, never glowing.
- **The half cloth.** From sc08 to sc13 she wears half of one pale saffron-cream cloth (B03 6379-6382, 6555, 6743, 6904); she holds its cut edge when she is afraid (E12-11-03).
- **Jasmine and swans** (design): the swan that carried Nala's praise to her (5769-5794).
- **Palette:** pale saffron-cream `#F3C58C`, red-gold bridal silk `#B8452E` with gold `#D9A21B`, jasmine white `#F4F1E6`, deep rose-brown `#7A3A34` (the mole only). Keep the saffron pale and creamy, never Karna's hot saffron-orange `#E9982A` (they never share a layer). No rose madder (Draupadi), no coral (Kunti).

## Tell

She does not beg; she reasons. When the gods block her way she finds "a blameless way" (B03 5976-5980); when she wants Nala found she writes a test and sends it on every road (B03 7270-7290). Her hands join and her eyes close before every great choice (the truth-prayer at the swayamvara, 6031-6050; the oath on Wind, Sun and Moon, 7881-7897).

## Drift check

Golden-brown skin, never lightened to porcelain; the mole present in every close-up from sc02, faint under dust in sc09-sc11 (7217-7222) and bright when washed (7229-7232); straight black hair (Draupadi's is curly: they must read apart if ever compared); pale saffron-cream, not orange. No nose ring, no stitched blouse.

## Costume (by stage of story)

| Stage | Shots | Look |
|---|---|---|
| Princess in the garden | sc02-sc04 | Main descriptor (E12-02-04 "pale saffron silk"). |
| Swayamvara bride | sc05 | See Age and stage variants: red-gold silk, white garland (E12-05-02); she catches the hem of his garment and puts the garland on him (B03 6063-6065). |
| Queen of Nishadha | sc06-sc07 | Main descriptor with a small gold fillet and more gold (design); after the loss, "clad in one piece of cloth" (6269-6270): the same pale saffron-cream cloth, ornaments gone. |
| Half a cloth, the wilderness | sc08-sc11 | See variants: half a garment, "lean and pale and smutted, and with hair covered with dust" (6759-6762), "her hair dishevelled" (6905-6906). |
| Waiting at Kundina | sc11-sc14 | See variants: "clad in a piece of red cloth, and wearing matted locks, and covered with dirt and dust" (7837-7839), used in E12-14-01. |
| Restored queen | sc14-sc15 | Main descriptor, "blazed forth in beauty, her weariness gone" (7928), festival gold. |

## Props (canon names)

- The swayamvara garland (B03 6064-6065): white flowers, kept in both hands at the waist (E12-05-02).
- No weapon. Her curse is her weapon: the hunter "fell down dead on the ground, like a tree consumed by fire" (B03 6486-6491); staged as a pale fire-light around her and the hunter falling in silhouette (E12-09-02), never a wound.

## Voice

Hindi VO casting note: female, about twenty, a clear bright mezzo with steel in it, quick and articulate, a lawyer's precision in the gods' scene and a low steady voice for the oath. Weeps openly (6930-6948) but never wails.

Pronunciation: Damayanti = duh-MUH-yun-tee; Vidarbha = vi-DUR-bhuh; Bhaimi = BHAI-mee (daughter of Bhima); Kundina = KOON-di-nuh; Indrasena = IN-druh-SAY-naa; Sunanda = soo-NUN-daa; Kesini = KAY-shi-nee.

## Rig spec

- Height 163 cm (design; Nala 182 cm). Build slender, narrow waist, full bust and hips. Head-to-body 1:7.25.
- Rigify human metarig; extra bones: `plait` chain (12 bones, switchable to a loose dishevelled groom and to a matted groom), `uttariya` chain (8), `anklet` jiggle for bell sound sync.
- Face shape keys: visemes A-H + X named as `../arjuna/model/rig/arjuna_hero_v1.visemes.json`; add `brow_inner_up`, `lids_lower`, `tear_line` (wet-line blend), `jaw_set`. The mole is a decal in the skin texture with a `dust_cover` mask driven 0-1 for sc09-sc11.
- Cloth: antariya, breast band, uttariya as three layers; the **half cloth** is a separate asset (one long cloth cut lengthwise, worn wrapped and over one shoulder) and must hold up in the shed scene with Nala lying under the other half.

## Age and stage variants

### Swayamvara bride (S4E12 sc05)

Damayanti as a bride of about nineteen, warm golden-brown skin with a soft warm gold sheen, a round full-moon face, very large long black lotus-leaf eyes with curved lashes lowered, the small natural lotus-shaped rose-brown birthmark between her brows, very long straight black hair in one plait wound with white jasmine and a thin gold chain along the parting, swan-head gold earrings, a red-gold silk antariya and breast band with heavy gold borders, a fine gold gauze uttariya over the head and one shoulder, gold girdle, bangles and belled anklets, a garland of white flowers held in both hands at her waist, barefoot, painted 3D storybook look: softer values, broad brush texture, warm paper-grain vignette, swan-gold and rose-sandstone light, Vedic-era material culture only.

### In half a cloth, the wilderness (S4E12 sc08-sc11)

Damayanti alone in the forest, about twenty-five, warm golden-brown skin dulled with dust, the same round face now thin and pale, very large black lotus-leaf eyes red from weeping, the small lotus-shaped birthmark between her brows almost hidden under dust, very long straight black hair come loose from its plait, dishevelled and grey with dust, no ornaments at all, wrapped in half of one pale saffron-cream cloth, its cut edge frayed, worn round the body and over one shoulder, bare feet scratched and dusty, painted 3D storybook look: softer values, broad brush texture, warm paper-grain vignette, deep forest-green and night-blue light, Vedic-era material culture only.

### Waiting at Kundina (S4E12 sc11-sc14)

Damayanti at her father's palace while she waits for Nala, about twenty-six, warm golden-brown skin, the round face thin and grave, very large black lotus-leaf eyes, the small lotus-shaped rose-brown birthmark clear between her brows, her long black hair matted into heavy locks and tied back, no ornaments, one plain piece of red cotton cloth wrapped round the body and over the head, dust on her feet and hem, barefoot, painted 3D storybook look: softer values, broad brush texture, warm paper-grain vignette, lamp-gold and night-blue light, Vedic-era material culture only.

## Canon sources (Ganguli)

- Born by Damana's boon; "slender-waisted"; shone among her maids "like the luminous lightning of the clouds"; "large-eyed ... beauty like that of Sree": B03-vana.txt 5734-5751.
- "blazing in beauty ... of slender waist and fair eyes ... she seemed to rebuke the light of the moon": B03 5906-5910.
- Catches the hem of his garment and puts the wreath on his neck; "that fair-complexioned maiden": B03 6062-6066.
- Clad in one piece of cloth: B03 6269-6270; the sword and the half cloth: B03 6374-6382.
- "deep bosom and round hips ... face resembling the full moon, and eyes graced with curved eye-lashes": B03 6474-6478; the hunter falls "like a tree consumed by fire": B03 6488-6491.
- "lean and pale and smutted, and with hair covered with dust": B03 6759-6762; "her hair dishevelled and soiled with dust": B03 6904-6906.
- "Resembling the full moon ... possessed of large eyes like beautiful lotuses": B03 7125-7127; "black hair and of eyes like lotus-leaves": B03 7149; "this damsel of black eyes": B03 7157.
- The mole: "Between the eye-brows ... an excellent mole from birth, resembling a lotus", hidden by dust, "shineth like gold": B03 7213-7224; Sunanda washes it: B03 7229-7235.
- "clad in a piece of red cloth, and wearing matted locks, and covered with dirt and dust": B03 7837-7839.
- "blazed forth in beauty, her weariness gone": B03 7928.
- Not in Ganguli (design choices): exact face, straight hair, plait and jasmine, swan earrings, pale saffron-cream palette, the red-gold bridal silk (from S4E12 shots), height.

## Canon warnings

- **The mole is not a bindi or a tilak.** Ganguli calls it a mole from birth placed "by the Creator himself" (B03 7215-7219). Do not stage it as make-up.
- **Damayanti's threat.** She tells Nala she will take "poison, or fire, or water or the rope" if he refuses her (B03 5949-5950). S4E12 leaves it out of the subtitles (episode.md open question 4); no shot implies it.
- **"Nala left her under a tree."** Ganguli: asleep on the ground of a shed (B03 6340-6382).

## Period rules

Vedic-era dress only: unstitched antariya, breast band and uttariya; no stitched choli, no petticoat, no modern nivi sari with a pinned pallu, no nose ring, no bindi sticker, no mirror-work. No crowd near camera in her close-ups (maids as soft painted shapes far back). Storybook grade always on.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
