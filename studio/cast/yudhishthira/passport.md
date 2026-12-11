# @yudhishthira · passport v2 (series, all seasons)

Yudhishthira, eldest of the five Pandavas, son of Kunti by Dharma (B01-adi.txt 7606-7608, 8328-8329, 14425-14431). The king who is "always kind", who will not burn the world with an angry look and so walks covering his face (B02-sabha.txt 7832-7838). Appears from S1E04 (birth) to the end; key episodes S1E05, S3E09-E10, S4E12, S4E14, S5E17, S6E20, S6E22.

Model matched: `model/front_v1.png` (front, side, back and head detail; read 2026-12-11). Kept from it: the tall gold mukuta with a rayed halo ring behind and a lotus finial, the calm open oval face, clean-shaven jaw, black hair falling to the shoulders, red-and-white urdhva tilak, gold drop earrings, broad gold collar, gold armlets and wrist cuffs, the wide gold belt plaque and the deep-pleated dhoti cut. Changed on purpose: the red-orange dhoti becomes ivory with a madder-red border (red-orange sits too close to Karna's saffron, and ivory gives the eldest a calm, priestly read); the curled-toe gold slippers are removed (period rule below); the body is kept lean but a little broader in the chest (see Canon sources: "slender" and "stout like a lion" both appear).

## Descriptor (paste verbatim, never shorten)

Yudhishthira, eldest Pandava prince and king in his late thirties, warm golden-wheat brown skin with a coppery glow on the face, a calm open oval face with a prominent straight aquiline nose and large wide-set dark eyes with a coppery-brown iris, level brows, clean-shaven jaw, black hair falling straight to the shoulders, a red and white urdhva tilak on the forehead, a tall gold mukuta crown of stacked tiers with a lotus-bud finial and a rayed gold halo ring standing behind it, small gold drop earrings, a broad gold collar necklace, lean upright build with a broad chest and long neck, carries himself very straight and still with hands often joined or resting, a fine ivory silk uttariya shawl worn over the left shoulder, gold armlets and plain gold wrist cuffs, a wide gold belt plaque, a deep-pleated ivory silk dhoti with a broad madder-red border and thin pale-gold edging, barefoot in court, in war a light ivory-and-pale-gold scale cuirass and a long war-dart with a gold and coral handle held upright like a staff, painted 3D look with soft brush texture on skin and cloth, warm gold key light and cool blue shadow, Vedic-era material culture only.

- **Signature items:** ivory dhoti with the madder-red border; the upright war-dart (shakti); the rayed halo ring behind the crown.
- **Tell:** stillness and restraint. He lowers or covers his eyes when angry instead of looking at the person (B02 7836-7838). In the dice hall he loses his composure only in the hands, never in the face.
- **Palette:** ivory `#EFE6D2`, madder red `#8E2A23`, pale gold `#D8B86A`. No saffron, no crimson, no blue.
- **Drift check:** ivory dhoti with a red border (red-orange or saffron dhoti = failed shot, it reads as Karna); clean-shaven at court and war; halo ring behind crown; the dart, never a bow, in his hero shots.

## Costume (by age/stage of story)

| Stage | Episodes | Costume |
|---|---|---|
| Boy prince | S1E04 end, S1E05 | See Age variants. Plain ivory cotton, small gold fillet, finger-guards and bow at the tournament (B01 16014-16015). |
| Crown prince, Indraprastha king | S2E06-S3E10 | Main descriptor. Rajasuya: add a white royal umbrella over him in wides (design). |
| Dice hall | S3E10 | Main descriptor, then he takes off ornaments and royal robes and puts on deer-skin (B02 7453-7456). |
| Exile, 12 years | S4E11-S4E14 | See Age variants: deer-skin over bark cloth, matted hair, short beard (B03 847, 1092-1093, 12757-12759). |
| Year in disguise (Kanka, dice-master at Virata's court) | S4E15 | Exile face, hair washed and tied, plain undyed cotton, no gold (design; role from B04). |
| War | S5E17-S6E22 | Main descriptor with the light scale cuirass; ivory steeds with black manes (B07 3939-3941); standard of a golden moon with planets and two drums, Nanda and Upananda (B07 4081-4085). |

## Props and weapons (canon names)

- **Conch: Anantavijaya** (Ganguli spelling; B06-bhishma.txt 3483-3484 and 7430-7431). Model: a long white conch with a pale gold mouth band (design).
- **War-dart (shakti):** "a dart whose handle was adorned with gold and gems", "effulgent with gems and corals", with which he kills Shalya (B09-shalya.txt 2147-2156). Design: ash shaft, gold and coral bands, leaf-shaped steel head.
- **Bow:** "adorned with images of Indragopakas" (red velvet mites) (B04-virata.txt 3679-3681). Arrows: "short and well-tempered and thick shafts, furnished with long feathers and golden heads, and consisting of three knots" (B04 3698-3700).
- **Sword:** "of excellent blade and cased in a well-painted sheath, and furnished with a golden hilt" (B04 3705-3707).
- **Standard:** golden moon with planets around it, drums Nanda and Upananda tied to it (B07-drona.txt 4081-4085; B03-vana.txt 28403-28405).
- **Chariot:** stays four fingers above the ground until his half-truth about Ashvatthama, then touches earth (B07 25584-25586). FX note for S6E20: a thin cushion of light under the wheels that goes out on the lie.
- **Dice:** at the dice hall he uses the kit dice (`../kit/model/dice_board_v1.png`), never his own set.

## Voice

Hindi VO casting note: male, late thirties to forties, baritone-tenor, warm and even, unhurried; never shouts; a slight tightness when he is ashamed (dice, Drona). Pace slow, sentences finished cleanly. Dharma speeches are quiet and certain, not preachy.

Pronunciation: Yudhishthira = yoo-DHISH-thi-ra (dh aspirated, soft th); Ajatashatru = a-JAA-ta-SHUT-roo; Dharmaraja = DHUR-ma-RAA-ja; Anantavijaya = a-NUN-ta-vi-JA-ya; Kanka = KUNG-ka; Nanda, Upananda = NUN-da, oo-pa-NUN-da.

## Rig spec

- Height 178 cm (design; Arjuna reference ~180 cm, check against `../arjuna/model/rig/arjuna_hero_v4.blend`). Build lean-athletic, chest broader than waist by a clear step, less bulk than Arjuna in the arms. Head-to-body 1:7.5.
- Rigify human metarig; extra bones: `crown` (detachable crown with halo ring as a child mesh), `uttariya` chain (6 bones) for the shawl, `prop.R` socket for the dart, `prop.L` for the bow, `conch` socket at the right hand.
- Face shape keys for Rhubarb visemes A-H + X, same names as `../arjuna/model/rig/arjuna_hero_v1.visemes.json` (`jaw_open`, `mouth_wide`, `mouth_round`, `mouth_press`); add `brow_inner_up`, `eyes_lowered` and `lids_close` for his lowered-eye tell.
- Cloth sim: dhoti pleats and uttariya (cloth, pinned at belt and shoulder); exile deer-skin is a stiff cloth with high bending stiffness. Hair: shoulder-length guide curves, light sim; exile matted hair is a rigid groom with a few loose strands simmed.

## Age variants

### Boy prince, tournament (S1E05, about 16; age is a design choice)

Young Yudhishthira, Pandava prince of about sixteen, slim and straight-backed, warm golden-wheat brown skin, a smooth open oval face with a straight aquiline nose and large calm dark eyes, no facial hair, black hair to the nape held by a thin plain gold fillet with a small lotus boss, small red tilak, small gold ear studs, a plain ivory cotton dhoti with a thin madder-red border girded high for the arena, a narrow ivory uttariya tied across the chest, gold armlets, a leather finger-guard on the right hand and a light bow with red insect-shaped inlays, barefoot on the sand, painted 3D look, warm gold key and cool blue shadow, Vedic-era material culture only.

### Exile (S4E11-S4E15, late thirties)

Yudhishthira in forest exile, a king in his late thirties, warm golden-wheat brown skin darkened and weathered by sun, the same calm aquiline face now thinner, a short untrimmed black beard, black hair grown long and twisted into matted locks piled loosely on the head, a small faded red tilak, no crown and no jewels, a black antelope deer-skin worn over the left shoulder and tied at the waist with a grass cord over a wrap of beaten tan bark cloth, a plain wooden staff, barefoot and dust-stained, posture still upright, painted 3D look, warm gold key and cool blue shadow, Vedic-era material culture only.

## Canon sources (Ganguli)

- Born of Dharma, eldest; the sky-voice at his birth: B01-adi.txt 14425-14431; portion of Dharma: B01 8328-8329; B01 7606-7608.
- Complexion and face: "With a complexion like that of pure gold, possessed of a prominent nose and large eyes, and endued with a slender make" (B03-vana.txt 28407-28409); "complexion is bright like that of pure gold, who is stout like a full-grown lion, whose nose is so prominent, whose eyes are large and expansive, and whose face is broad and of coppery hue" (B04-virata.txt 6207-6210); "large aquiline nose ... eyes that are, again, of a coppery hue" (B15-asramavasika.txt 1807-1808). The "golden" complexion is read as warm golden-brown skin, not pale skin (design reading).
- Best car-warrior among Drona's pupils: B01 15840-15842. Tournament entry "with Yudhishthira at their head", finger-protectors, bows and quivers: B01 16012-16016.
- Covers his face leaving the city: B02-sabha.txt 7832-7838.
- Deer-skins at the start of exile: B02 7453-7456, 7709-7712; matted hair and bark: B03 847, 1092-1093, 12757-12759.
- Steeds ivory with black manes: B07-drona.txt 3939-3941. Standard (moon, planets, drums): B07 4081-4085.
- Conch Anantavijaya: B06-bhishma.txt 3483-3484, 7430-7431.
- Weapons named at the shami tree: B04 3679-3681 (bow), 3698-3700 (arrows), 3705-3707 (sword).
- Kills Shalya with the gold-and-gem dart: B09-shalya.txt 2147-2156.
- Chariot four fingers above ground until the lie: B07 25584-25586.
- Not in Ganguli (design choices): his height, the ivory and madder palette, the halo ring, the beard in exile, the dart as a staff in court.

## Period rules

Vedic-era (about 1000 BCE) dress: unstitched dhoti and uttariya only, no stitched shirt or jacket, no curled-toe slippers (front_v1 shows Mughal-era juttis; drop them), no turban, no paper, no coins with faces. Armour is light scale or lamellar on leather, never a Western plate cuirass or helmet with a visor. Chariot horses without stirrups or saddles. No crowds in close-ups; no text in frame.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
