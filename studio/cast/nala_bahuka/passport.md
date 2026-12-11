# @nala_bahuka · passport v2 (storybook layer, form variant of @nala)

Bahuka (Ganguli: Vahuka), the changed form of King Nala after the Naga Karkotaka bites him at the tenth step "so that people may not recognise thee" (B03-vana.txt 7007-7012). As Bahuka he serves King Rituparna of Ayodhya as superintendent of the stables and as cook (B03 7047-7058), drives the one-day run to Kundina, learns the dice, sheds Kali, and is recognised by Damayanti through his cooking and his tears. Same skeleton as `@nala` (like `arjuna_bare` to `arjuna`). Storybook layer only (NSD palette, softer values, broader brush, paper-grain vignette). Episodes: S4E12 sc10-sc14 (20 tagged shots).

Model matched: none yet. Build as a shape-key and bone-length variant of the `@nala` rig, not a separate character.

## Descriptor (paste verbatim, never shorten)

Bahuka, the royal charioteer of Ayodhya, King Nala in a changed form, looking a weathered man of about fifty, the same tall frame as Nala but with shoulders rounded forward a little and noticeably short forearms, so his hands hang at the hip rather than mid-thigh, the same warm golden-brown skin, a broad plain weathered face with a heavy jaw, a wide flat nose, thick brows and deep lines from nose to mouth, a short rough grey-streaked beard, Nala's own wide-set dark brown eyes unchanged and steady, cropped greying black hair under a plain twisted headcloth of undyed hemp, a knee-length undyed hemp dhoti tied tight for work, a faded cerulean-blue rag knotted at the waist, leather guards on both forearms, a coiled leather rein and a goad hung at the hip, dust on his feet, barefoot, painted 3D storybook look: softer values, broad brush texture on skin and cloth, warm paper-grain vignette, swan-gold and rose-sandstone light, Vedic-era material culture only.

## Signature items

- **The short arms.** The one physical fact Ganguli gives: "of unsightly appearance and possessed of short arms" (B03 7326-7327, 7662-7663). Shortened forearms only; the body is not shrunk.
- **Nala's eyes.** Shape, colour and gaze identical to `@nala`; it is how the audience knows him and how Damayanti's recognition scene reads (E12-10-04, E12-14-02).
- **The faded cerulean rag:** the last trace of Nala's colour (design).
- **Palette:** dust hemp `#B5A58A`, faded cerulean `#8AA6B8` (rag only), leather brown `#6B4A2E`. No gold at all.

## Tell

Every evening he says the same verse to nobody (B03 7068-7072): he stands still, looks away toward the road (design), and his hands stop working. In company he turns his face away when tears come (E12-13-02).

## Drift check

Plain, never grotesque: no hump, no dwarfism, no crooked back, no scars, no limp, nothing played for laughs (open question 2 in S4E12 episode.md). Skin tone **identical** to Nala, never darkened (the change is "beauty", not colour). Eyes identical to Nala. If he looks like a different actor in the eyes, the shot fails.

## Costume (by stage of story)

| Stage | Shots | Look |
|---|---|---|
| Just bitten | E12-10-04 | Main descriptor's face and body, still in the half cloth from the shed (no headcloth yet), Karkotaka's two folded cloths in his hands. |
| Stable master in Ayodhya | sc10 end, sc11, sc12 | Main descriptor. |
| The run to Kundina | sc12 | Same, headcloth tails flying, dust to the knees. Kali leaves his chest as smoke (E12-12-05): black-green vapour, never liquid. |
| Kundina courtyard and kitchen | sc13 | Same, sleeves of cloth tucked; the boons work around him (doorways rise, pots fill, grass catches fire in the sun, flowers stay fresh: B03 7769-7790). |
| Recognition | sc14 | Same; then he draws Karkotaka's cloth round his shoulders and light runs over him into `@nala` (E12-14-04). |

## Props (canon names)

- Reins and goad; the lean Sindhu horses with their curls (B03 7410-7422).
- An axe for the Vibhitaka tree (design: Ganguli says only that he "alighted from the car, and felled that tree", B03 7516-7517, as shown in E12-12-04); never a hand close-up.
- Karkotaka's two celestial cloths, carried folded in his waist-cloth (B03 7033-7036).
- Cooking pots and a handful of grass that catches fire in the sun (B03 7776-7780).

## Voice

Same actor as `@nala`, pitched lower and rougher, fewer words, a stable-hand's plainness. The nightly verse in his own (Nala's) warm voice. Pronunciation: Bahuka = BAA-hoo-kuh (series spelling; Ganguli writes Vahuka, VAA-hoo-kuh); Rituparna = RI-too-pur-nuh; Jivala = JEE-vuh-luh; Varshneya = VAARSH-nay-yuh.

## Rig spec

- Same `@nala` skeleton (182 cm). Bone-length overrides: `forearm.L/R` x0.88, `hand.L/R` x0.95; `spine.003` and `shoulder.L/R` rotated 6 degrees forward for the rounded posture.
- Face: a `bahuka_face` corrective shape set (jaw +, nose width +, brow ridge +, cheek hollow, naso-labial depth) driven 0 to 1, so the transformation shots blend Nala to Bahuka and back. Eyes and eyelids excluded from the morph.
- Viseme names as `../arjuna/model/rig/arjuna_hero_v1.visemes.json` (A-H + X); add `brow_inner_up`, `tear_line`.
- Groom: short beard card set and cropped hair, both fading to Nala's grooms over the blend. Cloth: hemp dhoti (stiff), headcloth tails (light sim), rag.

## Canon sources (Ganguli)

- The bite at the tenth step, the change of form, "I have deprived thee of thy beauty, so that people may not recognise thee", the name Vahuka, the celestial cloth: B03-vana.txt 7007-7012, 7024-7036.
- Takes service with Rituparna as horse-master and cook, superintendent of stables, pay ten thousand: B03 7047-7059.
- "of unsightly appearance and possessed of short arms": B03 7325-7327; "unsightly and possessed of short arms": B03 7662-7663; Varshneya: "Vahuka ... is of unsightly appearance": B03 7453.
- Kesini's report of the wonders: B03 7766-7790.
- Damayanti tastes the meat he cooked and knows him: B03 7796-7803.
- He wears the pure garment and regains his native form: B03 7905-7906.
- Not in Ganguli (design choices): his apparent age, beard, face shapes, headcloth, rag, leather guards, palette.

## Canon warnings

- **A dwarf or hunchbacked Bahuka.** Some retellings and stage versions make him a dwarf or hunchback. Ganguli says only "unsightly" and "short arms" (B03 7326-7327). Keep him full height.
- **Bahuka the cook only.** He is first of all the king's horse-master (B03 7056-7058); the cooking is one of his arts (7051-7052).

## Period rules

Vedic-era work dress: unstitched hemp, leather, no stitched tunic, no turban wound in a modern style, no stirrups or saddles. Storybook grade always on.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
