# @surya · passport v2 (text lock candidate)

Surya, the sun god, also Vivaswat, Arka, Tapana, "he of a thousand rays"; father of Karna and of Yama. In S1E04 the girl Pritha (Kunti) tests Durvasa's mantra, Surya steps out of the sun's disc, and Karna is born with natural armour and earrings. Later he warns Karna in a dream, in the guise of a Brahmana, not to give his armour to Indra (Vana Parva, B03 31703-31920).

## Descriptor (paste verbatim, never shorten)

Surya, the sun god, a radiant Indian god of young prime, about thirty in looks, tall with mighty arms and a broad deep chest, skin of a warm honey-yellow with a soft satin sheen, a broad handsome face with a gentle smile, large calm dark-amber eyes, clean-shaven, three soft lines across the throat like the rings of a conch shell, black hair to the shoulders in loose waves, a gold diadem with a ring of short straight gold rays standing up around it, large round gold earrings shaped as rayed sun discs, a sleeveless coat of fine gold scale mail that covers the whole torso and catches the light like water, gold armlets on the upper arms and wide gold bracers, a white silk dhoti with a broad gold border, a short saffron-gold silk uttariya, barefoot, standing in front of the blazing white-gold disc of the sun; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow; only the sun disc behind him blazes, his skin and armour never glow.

## Signature items

- **Mail and earrings.** Canon: Kunti "beheld that god of divine form accoutred in mail and adorned with ear-rings" (B03 32140-32141). They are the origin of Karna's natural armour and earrings: infant Karna's "soft golden mail" and "two small bright earrings" in S1E04 (E04-03-02, E04-05-03) must be the same gold scale and the same rayed-disc earring design at baby scale.
- **Honey-yellow skin, mighty arms, conch-lined neck, armlets, diadem, smile.** Canon: "he was of a yellowish hue like honey, and was possessed of mighty arms, and his neck was marked with lines like those of a conchshell. And furnished with armlets, and decked with a diadem, he came smiling" (B03 32146-32150).
- **The disc behind him.** He divides himself in two by yoga, one self giving heat, the other appearing to Kunti (B03 32150-32152). On screen: the sun disc stays in the sky (or on the roof's horizon) behind him; he steps out of its light.
- **Palette:** skin `#D7A552` (honey), gold `#D9A21B`, white silk `#F5F0E2`, saffron-gold `#E9A93A` (small accents only). Energy: disc core `#FFF8E1`, rim `#FFC23A`, rays `#FFDFA0`.
- **Silhouette:** a ring of short rays round the head and a full disc behind. Karna (locked) has a rounded gold crown with a sun disc on the front and a sun-face relief on his cuirass; Surya has no sun-face anywhere on his body, so father and son read apart.

## Tell

A warm, patient smile even when he insists (B01 13344-13347); he never steps closer than one arm's length to Kunti. Light moves with his gestures, his body does not hurry.

## Drift check

Honey-yellow skin (not gold-metal like Kubera, not copper like Agni, not dark like Karna), clean-shaven, ray diadem, rayed-disc earrings, gold scale mail, white dhoti. No sun-face relief on his chest, no seven-horse car in the Kunti scenes, no touching Kunti.

## Costume (by stage of story)

| Stage | Episodes / shots | Look |
|---|---|---|
| Kunti's roof | S1E04 E04-02-03, E04-02-04, E04-02-05 | As descriptor. In E04-02-05 he is only a soft defocused light behind Kunti: the point of light that enters her is 2D, at her brow, nothing else (B03 32294-32297 "by virtue of Yoga power", not "in the flesh"). |
| Brahmana in Karna's dream | later Vana Parva episode | See Variants (staging note). |
| Sun on his car | wide sky shots, any episode | The disc only, in the sky, with a far, tiny painted car of seven steeds and a red-gold charioteer (Aruna) if a shot ever needs it (B06 17081-17082; B01 3927-3973). Never in a close frame. |

## Props and weapons (canon names)

- **Kavacha and kundala** (the mail and earrings, B03 32140-32141; Karna born "accoutred with natural armour and with face brightened by ear-rings", B01 13357-13358). Build one gold scale material and one earring mesh and share them with `@karna` (infant variant).
- No weapon.

## Voice

Hindi VO casting note: a warm, bright, open baritone around thirty, clear and smiling, unhurried; never booming; a very slight bloom of room tone, no echo. Pronunciation: Surya = "SOOR-yuh"; Vivaswat = "vi-VUS-vut"; Arka = "UR-kuh"; Tapana = "TUH-puh-nuh"; Aditya = "aa-DIT-yuh"; Pritha = "PRI-thaa".

## Rig spec

- Height 192 cm (design). Build: broad, mighty arms, deep chest, athletic but not heavy. Head-to-body 1:7.75.
- Rigify human metarig with face rig; Rhubarb `mouth_A` to `mouth_H`, `mouth_X`, `blink_L/R`, `brow_up/down_L/R`, `smile_L/R`, `jaw_open`. Clean-shaven: the three neck lines are a normal-map detail on the throat, not geometry.
- Cloth sim on dhoti and uttariya only; the scale mail is a rigid-plate layer skinned to chest and spine with a shader that breaks the reflections into scales (no emission). Diadem rays rigid.
- FX: `SM_surya_disc` as a separate emissive card (the only emissive element), with 2D ray animation on twos.

## Age variants (form and disguise variants; gods do not age)

### Brahmana in Karna's dream (later Vana Parva episode), staging note

Surya appears to the sleeping Karna "in the guise of a Brahmana versed in the Vedas" (B03 31725) and later names himself: "I am he of a thousand rays" (B03 31756-31757). Use the main face and build in a plain white cotton Brahmana's dress, sacred thread, no mail, no diadem, the earrings removed; a warm light behind him in the dream space. Write a full descriptor when that episode is specified.

## Canon sources

Ganguli translation, `mahabharat-research/source/`:

- B01-adi.txt 13326-13360: Kunti summons Arka; "Here I am, O black-eyed girl!"; "my approach cannot be futile"; Karna born with natural armour and ear-rings. 3927-3973: Aruna, Garuda's brother, placed before the Sun.
- B02-sabha.txt 942: Yama "the son of Vivaswat".
- B03-vana.txt 31703-31920: Surya in a Brahmana's guise warns Karna in a dream; "I am he of a thousand rays" (31756-31757). 32134-32152: Kunti on the roof sees the god "accoutred in mail and adorned with ear-rings"; honey-yellow, mighty arms, conch-lined neck, armlets, diadem, smiling; divides himself in two by yoga. 32290-32298: he enters her by yoga power and does not touch her "in the flesh".
- B06-bhishma.txt 17080-17082: "the Sun on his car ... unto which are yoked seven steeds".
- Design choices (not in Ganguli): age, face, height, the ray diadem's shape, the earrings' disc shape, the white-and-gold dress, scale-mail pattern.

## Canon warnings (TV and folk myths kept out)

- **Karna's conception staged as a seduction or a touch.** Ganguli: by yoga power, not in the flesh (B03 32294-32297). Already logged in `s1e04_born_of_gods/canon_check.md`.
- **Surya arrives on his seven-horse chariot to Kunti's room.** Ganguli has the car in the sky as the Sun (B06 17081-17082) but in Kunti's scene he divides himself by yoga and appears to her in person (B03 32150-32152); no chariot lands on the roof.
- **Surya gives Karna the armour later as a gift.** Ganguli: Karna is born wearing it (B01 13359-13360); Surya only warns him not to give it away (B03 31725-31920).

## Period rules

Vedic-era material: gold, silk, cotton, draped and unstitched. Scale mail is small gold scales in the style of the locked heroes' armour, never Western chain mail or plate. Glow only on the sun disc and rays, never on skin or mail (bible).

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
