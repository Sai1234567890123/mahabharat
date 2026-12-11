# @savitri · passport v2 (storybook layer)

Savitri, daughter of King Aswapati of the Madras, born by the boon of the goddess Savitri and named for her, who chose Satyavan, the son of a blind exiled king, knowing from Narada that he would die within a year, kept a three-night fast before the fated day, followed Yama when he took Satyavan's life, and won it back by her words. Markandeya tells her story to Yudhishthira (B03-vana.txt 30846-31699), so she belongs to the **storybook layer**, the same nested-tale grade S4E12 sets for Nala and Damayanti (softer values, broader brush, warm paper-grain vignette, the tale's own palette). Never placed in a frame-layer shot. Shot in S4E14 (30 shots, E14-02-05 to E14-10-04, sc02-sc10, all `layer: storybook`), whose tale palette is SVT: sacrificial saffron `#E8A23A`, sala green `#3F6B3A`, bark red `#8E3B2A`, dusk violet `#3B2E5A`, moon silver `#C9D3E6`.

Model matched: none yet (no `model/` folder for @savitri on 2026-12-11).

## Descriptor (paste verbatim, never shorten)

Savitri, a princess of the Madras of about nineteen living as a forest wife, tall and slender-waisted with ample hips and a straight, upright carriage, warm golden-brown skin with a burnished gold sheen in warm light like a golden image, a long oval face with very large long dark eyes shaped like lotus leaves, a fine straight nose, full lips set in a calm determined line, very long thick black hair twisted into one heavy rope and coiled low at the nape, tied with a strand of grass, no jewellery at all, wearing a wrap of soft tan bark cloth over a long safflower-red cotton cloth wound round the body and over one shoulder, a thin cord of red thread on the right wrist, barefoot and dusty, painted 3D storybook look: softer values, broad brush texture on skin and cloth, warm paper-grain vignette, sala-green and saffron-gold light, Vedic-era material culture only.

## Signature items

- **Bark and red cloth.** After her father leaves she "put off all her ornaments, and clad herself in barks and cloths dyed in red" (B03 31105-31106). The red is the colour of her story from the wedding to the end.
- **The golden glow** of her skin under warm light ("resembling a golden image", 30916-30917; "burning splendour", 30919): a warm key and a subtle skin sheen only, never an emissive glow on skin (bible rule).
- **The axe on her shoulder** on the walk home, carrying Satyavan's axe while he leans on her (31514-31518).
- **Palette:** safflower red `#C8402E`, bark tan `#9C7A52`, gold `#D9A21B` (princess variant only), grass green `#7E8C4A` (the tie in her hair only). Warmer and brighter than Yudhishthira's madder `#8E2A23` and redder than Bhima's brick terracotta `#A4472B`; keep them apart in the frame-layer close-ups of the listener.

## Tell

Absolute stillness and a level gaze; she walks behind Yama at his pace, never running, and answers every refusal with a better argument (31271-31400). She counts days on her fingers (design, from 31124-31136).

## Drift check

No ornaments after the wedding; red under bark; hair coiled, not loose (except in the night vigil, design). Golden-brown skin, never lightened; "golden image" is about splendour, not fairness. Not Damayanti: Damayanti is round-faced in pale saffron, Savitri is long-faced in red and bark.

## Costume (by stage of story)

| Stage | Look |
|---|---|
| Princess who chooses (her journey on a golden car, 30952-30956) | See Age and stage variants. |
| Forest wife (main) | Main descriptor. |
| The three-night fast and the fated day | Main descriptor, thinner, eyes shadowed. |
| Following Yama at night | Main descriptor, hair loosening, lit by Yama's cold light from ahead and a burning tree far behind (31455-31456). |
| Queen-to-be at the end | Princess variant with the red cloth kept as an uttariya (design). |

## Props (canon names)

- Satyavan's axe (on the walk home, B03 31514-31515) and his fruit wallet, which she hangs on a tree (31514).
- The sacred fire she tends before the fated day (31150).
- No weapon.

## Voice

Hindi VO casting note: female, about twenty, a low clear alto, calm and very precise, never pleading; with Yama the voice gets softer as the argument gets harder. Pronunciation: Savitri = SAA-vi-tree (long first a); Satyavan = SUT-yuh-vaan; Aswapati = uh-SHWUH-puh-tee; Dyumatsena = dyoo-mut-SAY-nuh; Madra = MUD-ruh; Malavi = MAA-luh-vee.

## Rig spec

- Height 168 cm (design; "tall" is design, Ganguli gives none). Build slender, ample hips. Head-to-body 1:7.5.
- Rigify human metarig; extra bones: `hair_rope` chain (8, switchable to loose groom), `uttariya` chain (8).
- Face visemes A-H + X named as `../arjuna/model/rig/arjuna_hero_v1.visemes.json`; add `brow_inner_up`, `lids_lower`, `tear_line`, `jaw_set`.
- Cloth: bark wrap (stiff, low sim) over red cotton (soft). Skin shader: a `gold_sheen` parameter for warm-light sheen (specular tint only, no emission).

## Age and stage variants

### Princess of the Madras (her journey and the choice)

Savitri as a princess of the Madras of about eighteen, tall and slender-waisted, warm golden-brown skin with a burnished gold sheen like a golden image, a long oval face with very large lotus-leaf eyes, calm full lips, very long thick black hair in one plait wound with small gold beads, gold ear discs, a gold collar and gold bangles, a safflower-red silk antariya and breast band with a broad gold border, a fine gold gauze uttariya, standing in a light gold-plated car, barefoot, painted 3D storybook look: softer values, broad brush texture, warm paper-grain vignette, sunlit sala-green and saffron-gold light, Vedic-era material culture only.

## Canon sources (Ganguli)

- Born to Aswapati and the princess of Malava by the goddess Savitri's boon, "furnished with lotus-like eyes", named Savitri: B03-vana.txt 30904-30913.
- "like unto Sree herself in an embodied form ... maiden of slender waist and ample hips, and resembling a golden image ... eyes like lotus-leaves, and possessed of a burning splendour": B03 30913-30919.
- Sets out on a golden car to find a husband: B03 30952-30956.
- Narada's warning: Satyavan will die within a year: B03 31029-31032.
- Puts off her ornaments; "clad herself in barks and cloths dyed in red": B03 31105-31106.
- The three-night fast: B03 31136; walks with Satyavan into the forest: B03 31171-31176.
- Satyavan's head on her lap; Yama appears: B03 31234-31242; she follows Yama and wins the boons: B03 31268-31414.
- Carries the axe and hangs the wallet on a tree: B03 31512-31518.
- Not in Ganguli (design choices): her face, hair, height, the safflower shade of red, bark cloth colour, the red thread.

## Canon warnings

- **"Savitri followed Yama to his realm / into the underworld."** Ganguli has her follow him on foot, going south, in the forest (B03 31268-31271); there is no descent into the underworld. Stage it in a night forest.
- **"Satyavan was bitten by a snake."** Some retellings add a snake; Ganguli: he dies of head pain after cutting wood (B03 31224-31233).

## Period rules

Vedic-era: bark cloth, unstitched cotton, no stitched blouse, no sindoor in the parting as a modern marker (design rule: avoid it), no mangalsutra of modern form. Storybook grade always on.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
