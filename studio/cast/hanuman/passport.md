# @hanuman · passport v2 (text lock candidate)

Hanuman, chief of the monkeys, son of the Wind god (Vayu) by the wife of Kesari, Rama's devotee and Bhima's elder brother by the same father. In S4E13 he lies old and drowsy across the path to heaven in a grove of golden plantains, tests Bhima with his tail, tells his story, shows Bhima the form in which he leapt the ocean, embraces him, and promises to roar from the flagstaff of Arjuna's car (sc03 to sc09). Two looks: the old monkey (main descriptor) and the huge form (variant). Later his voice from Arjuna's banner at Kurukshetra is a 2D/sound beat, not this rig.

## Descriptor (paste verbatim, never shorten)

Hanuman, the aged chief of the monkeys, a powerful old monkey-god in a broadly human form, very full, heavy shoulders and a deep chest narrowing to a slender waist, a short thick neck set down into the shoulders, long strong arms and shorter bowed legs, a coat of short coppery-red fur like burnished copper, paler copper-cream on the chest and belly, a monkey face of red-copper skin with a short muzzle, small lips, a coppery tongue, sharp white teeth and white incisors that show when he smiles, red ears, quick bright brown eyes, heavy-lidded and a little bloodshot with drowsiness, his head and brows gone pale silver-white with age like the moon, a thick mane of rust-red and orange hair round the head and shoulders like a heap of asoka flowers, a short white beard at the chin, a long tail covered in long hair and bent a little at the end, a plain ochre-red cotton loincloth knotted at the waist, plain copper bands on the upper arms and ankles, barefoot; painted 3D animated-series character, crisp silhouette, soft painted fur shading, warm gold key light and cool blue shadow; his radiance shows only as warm light and moving leaves around him, never as a glow on his fur or skin.

## Signature items

- **Coppery body, red ears, small lips, white teeth, moon-pale head, asoka-flower mane.** Canon, word for word: "of coppery hue like that of the lightning-flash ... having his short flesh neck supported on his shoulders; and with his waist slender in consequence of the fullness of his shoulders ... Hanuman's head furnished with small lips, and coppery face and tongue, and red ears, and brisk eyes, and bare white incisors sharpened at the edge. And his head was like unto the shining moon ... with mane scattered over, resembling a heap of asoka flowers" (B03 15838-15850).
- **The tail raised like Indra's banner pole.** Canon: "his long tail, raised like unto the pole consecrated to Indra, and sounding like thunder" (B03 15825-15827); "covered with long hair, and a little bent at the end, was raised like unto a banner" (15844-15845). The tail lies across the path for the test (B03 15924-15939).
- **Old age.** Canon: "In consequence of age, I have no strength to get up" (B03 15927-15928). Our silver head and white chin hair carry it; his body stays powerful.
- **Eyes reddened with drowsiness** (B03 15853, 15861): slightly bloodshot whites, heavy lids, never glowing.
- **Palette:** fur copper `#A9532A`, chest copper-cream `#D9A37A`, face and ears red-copper `#B4462E`, mane asoka orange-red `#D9542A` to `#E8873A`, silver head `#D8D6D0`, ochre-red cloth `#A8442A`. No gold, no saffron-yellow fur.
- **Silhouette:** a wedge: huge shoulders and mane on a slender waist, a long banner-like tail curving up behind.

## Tell

Half-lidded amusement: he barely moves until Bhima bows (E13-05-05), when he opens his eyes fully for the first time. When he speaks of Rama his eyes fill (E13-06-04, E13-09-02).

## Drift check

Coppery-red fur (not golden-yellow), red ears, silver head, asoka-red mane, long hairy tail bent at the tip, ochre-red loincloth. No crown, no tilak, no gold jewellery, no mace, no mountain in his hand. Fur or skin with a glow means a failed shot.

## Costume (by stage of story)

| Stage | Shots | Look |
|---|---|---|
| Old monkey, lying across the path | S4E13 E13-03-01 to E13-05-05 | As descriptor, reclining on a rock shelf among golden plantains, tail across the path. E13-03-02 says "coppery body glowing like a fire": render as warm rim light and the golden plantains' reflected light, not emissive fur. |
| Old monkey, sitting and standing | E13-06-01 to E13-07-04, E13-08-05 to E13-09-04 | As descriptor, sitting up and later standing; a halo of wind-blown leaves (E13-06-01) is FX. |
| Huge form | E13-08-01, E13-08-03 | See Variants. |

## Props and weapons (canon names)

- None in Ganguli's S4E13 chapters. He fights in the Rama story with trees and rocks (told, not shown). No gada (mace) on screen in this series unless a later chapter gives one.

## Voice

Hindi VO casting note: an old, warm, gravelly baritone in its sixties or seventies, slow and amused, with a laugh under the words; it opens into a big, ringing voice only for the banner promise ("fierce shouts", B03 16313-16316); breaks with feeling for Rama. Pronunciation: Hanuman = "HUH-noo-maan" (short "Ha", stress on the first syllable); Kesari = "KAY-suh-ree"; Vrikodara = "vri-KO-duh-ruh"; Raghu = "RUG-hoo"; Ravana = "RAA-vuh-nuh".

## Rig spec

- Height 182 cm standing upright (design), shorter than Bhima's 198 cm so Bhima's head rests on "the smaller monkey's shoulder" (E13-09-01). Build: very heavy shoulders and chest, slender waist, short neck, long arms (fingertips to the knee), shorter bowed legs. Head-to-body 1:6.5.
- Rigify human metarig with a monkey-adjusted spine and a 24-bone tail chain (spline IK plus FK overrides, a "banner" pose preset and a "lying across the path" preset with ground collision).
- Face rig: muzzle-adjusted; Rhubarb `mouth_A` to `mouth_H` and `mouth_X` driving lips and jaw (keep the small lips readable over the teeth), plus `blink_L/R`, `lids_heavy`, `brow_up/down_L/R`, `ear_twitch_L/R` (E13-05-04), `smile_teeth`.
- Groom: short body fur, a longer mane groom with medium stiffness, long tail hair with secondary motion; silver-to-copper gradient on the head. Loincloth: cotton cloth sim.
- Huge-form scale: one root scale control; groom and cloth switch to a low-detail proxy above 10x, with painted matte detail in the sky plates (E13-08-03).

## Age variants (form and disguise variants; gods do not age)

### Huge form (S4E13 E13-08-01, E13-08-03), descriptor (paste verbatim)

Hanuman in the gigantic form in which he leapt the ocean, the same aged monkey-god grown as tall as the Vindhya mountains, his coppery-red body vast as a golden mountain against the sky, enormous shoulders and chest, the long hairy tail lashing across the clouds, his face set in a frown with coppery eyes and sharp white teeth bared, the silver head and asoka-red mane blown back by high wind, the ochre-red loincloth at his waist, the sun blazing behind him; painted 3D animated-series character at colossal scale, crisp silhouette against a painted sky, soft painted shading, warm gold key light and cool blue shadow; the sun behind him blazes, his body never glows.

Canon: "assumed a gigantic body which (both) in length and breadth increased exceedingly ... elevating himself to the height reached by the Vindhya ... with coppery eyes, and sharp teeth, and a face marked by frown ... lashing his long tail ... like unto the sun in splendour, and unto a golden mountain" (B03 16132-16142); "I can, however, go on swelling my size as long as I wish" (16148-16149).

## Model reference on disk

- `model/front_v1.png` (gemini-3.1-flash-image, logged 2026-11-28 in `studio/log.md`, "pending review"). Viewed 2026-12-11: usable for the build (heavy chest and shoulders on a narrower waist, long arms, human hands and feet), the pale chest, the white beard and brows of age, the long tail with a tuft, and a red-orange waist cloth. Differences from this passport, to fix when the sheet is made (do not edit or regenerate the file itself): (1) the fur is golden-yellow; canon is coppery ("of coppery hue", B03 15839-15840), so shift to copper-red; (2) the tall jewelled gold crown and the U-shaped forehead mark are later temple iconography, not in Ganguli: remove both and show the asoka-red mane instead (B03 15849-15850); (3) the jewelled gold armlets, wrist cuffs and anklets become plain copper bands; (4) the ears are not red: make them red (B03 15846-15847); (5) the waist cloth is an ornate gold-bordered dhoti: make it a plain ochre-red loincloth.

## Canon sources

Ganguli translation, `mahabharat-research/source/` (all B03-vana.txt):

- 15816-15832: Hanuman, knowing Bhima as his brother, lies across the path to heaven among plantain trees, yawns, lashes his tail "raised like unto the pole consecrated to Indra".
- 15836-15855: the full description (coppery hue, short neck, slender waist, full shoulders, long hairy tail bent at the end, small lips, coppery face and tongue, red ears, white incisors, moon-bright head, asoka-flower mane, eyes reddened, lying like a blazing fire, "of huge body, lying like unto the Himalaya").
- 15862-15948: the conversation and the test of the tail; "In consequence of age" (15927).
- 15950-15952: "I was begotten by the wind god upon the wife of Kesari. I am a monkey, by name Hanuman."
- 16005-16007: the boon of Rama. 16033-16043: "Time is irresistible". 16132-16151: the huge form. 16172-16192: back to normal size; advice. 16276-16293: the embrace. 16294-16316: the offer to bind Duryodhana and the banner promise.
- Design choices (not in Ganguli): height in cm, the white beard and chest colouring, the loincloth, copper bands, the exact fur colours.

## Canon warnings (TV and folk myths kept out)

- **Hanuman wears a crown, carries a mace, has golden-yellow fur** (temple and calendar iconography). Ganguli's Hanuman in this episode is coppery with red ears and an asoka-red mane (B03 15838-15850), old and drowsy (15927-15928), with no crown or weapon. See Model reference.
- **Bhima lifts the tail with his mace, or in one heave.** Ganguli: left hand first, then both arms, sweat and strain; no mace (B03 15932-15939). Logged in `s4e13_bhima_and_hanuman/canon_check.md`.
- **Hanuman gives Bhima three hairs** (the Purushamriga folk tale). Ganguli: the gift is the embrace and the banner promise (B03 16276-16282, 16310-16316). Logged in S4E13.
- **Hanuman sits on Arjuna's banner from Khandava onward, or because of a wager with Arjuna at Rameshwaram.** Ganguli: the Khandava car's banner carries "a celestial ape" (B01 24235-24237); Hanuman promises the flagstaff to Bhima here (B03 16313-16316). Logged in S2E08 and S4E13.

## Period rules

Plain cotton and copper only; no gold, no jewels, no stitched cloth. No sectarian forehead marks. Painted fur, not plastic or photoreal fur; no glow on fur or skin (bible). The huge form is staged with tiny figures against a colossal shape and a painted sky (bible "tiny figures against colossal sky").

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
