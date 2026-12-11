# @bhishma · passport v2 (text lock candidate)

Bhishma, born Devavrata, son of King Shantanu and the river Ganga; the Kuru grandsire. Regent and elder from S1E03 to S5E18 (Kashi swayamvara, the princes' marriages, the dice hall, the embassy, the Gita, the bed of arrows). Young Devavrata of S1E02 has his own passport: `../devavrata/passport.md`.

## Descriptor (paste verbatim, never shorten)

Bhishma, the Kuru grandsire, an Indian warrior-elder in his late seventies who still stands like a soldier, very tall and broad-shouldered with a long straight back and heavy forearms, warm brown skin weathered at the cheeks and brow, a broad high forehead with a thin vertical white sandal mark, deep-set dark eyes under heavy white brows, a long full white beard combed straight to the middle of the chest and a white moustache, white hair falling to the shoulders, a white cotton turban wound high around a narrow gold diadem band with a small gold palmyra-leaf crest at the front, small gold ear studs, a broad gold collar, wide silver armlets edged in gold, a plain white cotton uttariya over the left shoulder, a white cotton dhoti with a narrow gold border, barefoot in the hall, standing with his weight square on both feet and his hands folded at the waist; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow.

## Signature items

- **The white turban with the gold palmyra crest.** Canon: white head-gear and the palmyra standard (B06 2687-2690, 2760, 3062-3063). The palmyra (tala) is his emblem in every variant from the regent on.
- **All-white dress.** Canon at Kurukshetra (white head-gear, white umbrella, white mail, white banner, white steeds, white bow); we carry the white into his court dress so he reads as one figure across 15 episodes.
- **Silhouette:** the tallest vertical in any Kuru group: high turban, long beard, straight back. No other elder has a turban this tall.
- **Colour accent:** white, silver and a single gold palm. Arjuna (silver-steel with deep blue and green) is never all white; Shalya's ivory turban is low and his beard grey, and the two never share a frame.
- **Palette:** white `#F2EFE6`, silver `#C9CDD2`, gold `#D9A21B` (palm crest, collar and borders only). No blue, no saffron, no black.

## Tell

Stands absolutely still with hands folded while others argue; when he decides, he lifts his chin and speaks once. In battle he never turns his back (B05 22064-22065, his own vow at the Parashurama fight).

## Drift check

White turban with a gold palm crest (not a gold crown), white beard to mid-chest, white dhoti. A coloured dhoti, a black beard on the old Bhishma, a tall gold crown, or closed shoes means a failed shot. On the regent variant only: dark beard with grey, same palm crest.

## Costume (by age and stage of story)

| Stage | Episodes | Look |
|---|---|---|
| Regent | S1E03 to S1E04 | about 40; black hair and short beard with first grey at the temples; white and gold court dress; armour for the Kashi abduction (single chariot, B01 12480). See Age variants. |
| Grandsire (main descriptor) | S1E05 to S5E16 | white hair and beard; white court dress; no armour in Hastinapura. |
| Kurukshetra | S5E17 to S5E18 | white mail, white turban over the gold band, white bow, sword; silver chariot, white horses, palmyra standard with five stars. See Age variants. |
| Bed of arrows | S5E18 | as Kurukshetra, armour loosened, lying on a bed of shafts. See Age variants. |

## Props and weapons (canon names)

- **Bow:** "white bow" (B06 11457), here a long bow wrapped in silver bands. Arms: bow and sword (B06 3062).
- **Standard:** a tall silver staff with a gold palmyra and five stars (B06 2689, 2760, 6630-6631; "five palmyras", 8864). Prop name: `talaketu` (palmyra-bannered, B06 22306-22307 note).
- **Chariot:** made of silver (B06 2690), white steeds (B06 3063, 11457). Note: Arjuna also drives white horses; tell the two cars apart by the silver car and palmyra standard against Arjuna's gold car and ape banner.
- **Umbrella:** white umbrella over his head (B06 2687, 3061-3062).
- **Conch:** blown with a lion's roar to open the battle (B06 3475-3477). Name not given in Ganguli; prop `SM_bhishma_conch` is a plain white conch with a silver mouth band (design).
- **Arrow pillow:** three keen shafts from Gandiva hold his head (B06 17064-17068).

## Voice

Hindi VO casting note: a deep, slow bass-baritone in his sixties or older, resonant chest voice, clear diction with no tremble even when old, unhurried pace with long pauses before verdicts; Ganguli gives him "a voice deep as the roar of the clouds" (B01 12486). The regent variant uses the same actor, lighter and faster. Pronunciation: Bhishma = "BHEESH-muh" (aspirated bh); Devavrata = "DAY-vuh-vruh-tuh"; Gangeya (son of Ganga) = "GAANG-ay-yuh"; Shantanava = "SHAAN-tuh-nuh-vuh".

## Rig spec

- Height 192 cm (tallest of the Kuru elders; Arjuna reference about 180 cm). Build: big-framed, broad shoulders, heavy forearms, slight thickening at the waist with age, no stoop. Head-to-body ratio 1:7.5 (heroic, matching the locked heroes).
- Rigify human metarig with face rig. Shape keys for Rhubarb lip-sync on the head mesh: `mouth_A` to `mouth_H` and `mouth_X`; plus `blink_L/R`, `brow_down_L/R`, `brow_up_L/R`, `jaw_open`. The beard must deform with the jaw: bind beard cards to jaw and chin bones with a soft weight falloff so `mouth_A` and `mouth_X` read through it.
- Cloth sim: dhoti and uttariya (cotton preset, medium weight); turban is rigid mesh. Hair sim: shoulder hair and beard as curve groom with low stiffness at the tips only.
- Kurukshetra rig: armour as rigid pieces skinned to chest, shoulder and forearm bones; a separate prop rig for the bed of arrows (instanced shafts, no deformation on the body).

## Age variants

### Regent Bhishma (S1E03 to S1E04), descriptor (paste verbatim)

Bhishma as the young Kuru regent, an Indian warrior-prince of about forty, very tall and broad-shouldered with a long straight back, warm brown skin, the handsome open face of his father Shantanu made harder and leaner, deep-set dark eyes under straight black brows, a short black beard trimmed close to the jaw with first grey at the chin, black hair to the shoulders with grey at the temples, a white cotton turban wound around a narrow gold diadem band with a small gold palmyra-leaf crest at the front, small gold ear studs, gold armlets, a white uttariya over the left shoulder, a white cotton dhoti with a narrow gold border, a tall bow wrapped in silver bands in his left hand; for the Kashi swayamvara he adds a sleeveless silver-white cuirass of small overlapping plates and a quiver of white-fletched arrows; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow.

### Kurukshetra Bhishma (S5E17 to S5E18), descriptor (paste verbatim)

Bhishma, commander of the Kuru army at Kurukshetra, an Indian warrior-elder in his late seventies standing upright in a silver chariot, very tall and broad-shouldered, warm brown weathered skin, deep-set dark eyes under heavy white brows, a long full white beard to the middle of the chest, white hair to the shoulders, a white turban wound high over a gold diadem band with a gold palmyra-leaf crest at the front, a sleeveless silver-white cuirass of small overlapping plates with gold filigree edging and a gold lotus boss at the centre of the chest, rounded silver shoulder guards, wide silver bracers and silver greaves over bare shins, a broad gold-and-silver belt, a white silk sash, a white dhoti, plain leather strap sandals, a long white bow wrapped in silver bands in his left hand and a straight sword at his left hip, a white umbrella with a gold rim held above him and a tall silver standard bearing a gold palmyra and five stars; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow.

### Bed of arrows (S5E18), staging note

Same as Kurukshetra Bhishma with the turban off, white hair spread, armour loosened. He lies face up with his head to the east (B06 16833), held clear of the ground by a dense bed of arrow shafts beneath him ("his body touched not the ground", B06 16840); his head rests on three upright shafts that Arjuna shoots into the earth (B06 17064-17068). Bloodless by the bible: shafts read as a bed under and behind him, never as wounds; no arrow enters the frame through his body in a close-up. A cool rain (B06 16842-16843), swans circling (B06 16851-16874), and later a jet of water from the earth (B06 17205-17209). Verdict: canon event, dramatised for the gore rule.

## Model reference on disk

- `model/front_v1.png` (gemini-3.1-flash-image, logged 2026-11-28 in `studio/log.md`, "pending review"). Viewed 2026-12-11: usable as the reference for the Kurukshetra variant's face, white beard and hair, silver-white armour with gold filigree, white dhoti and silver greaves. Differences from this passport, to fix when the sheet is made (do not edit or regenerate the file itself): (1) it shows a tall gold crown; canon is white head-gear (B06 2687, 3063), so wrap a white turban over a gold band and keep only the gold palmyra crest; (2) it shows closed slipper shoes; use strap sandals (war) or bare feet (court); (3) it is a labelled multi-view sheet on grey, not TRELLIS-ready (log entry 2026-11-27).

## Canon sources

Ganguli translation, `mahabharat-research/source/`:

- B01-adi.txt 12209-12212: Devavrata resembles Shantanu in beauty and is a mighty car-warrior.
- B01-adi.txt 12245-12256: studied the Vedas with Vasishtha; skilled in all weapons, "a mighty bowman"; knows all the weapons of Parashurama (12253).
- B01-adi.txt 12395-12398: gives up the throne and takes the vow of brahmacharya; 12404-12406 gods rain flowers and name him Bhishma; 12418-12421 Shantanu's boon of death at will.
- B01-adi.txt 12480-12503: goes to Varanasi "in a single chariot", takes the three princesses on his car; 12486 "a voice deep as the roar of the clouds"; 12552 "Bow in hand, and brow furrowed".
- B01-adi.txt 13229-13232: raises Dhritarashtra, Pandu and Vidura "as if they were his own sons"; 13285 "the grandfather of the Kurus".
- B05-udyoga.txt 22064-22072: his vow never to turn his back in battle; Ganga (Bhagirathi) stands on the field at the Parashurama fight.
- B06-bhishma.txt 2687-2691: white head-gear, white umbrella, white mail, gold palmyra standard, car made of silver; 2760 palmyra standard with five stars; 3061-3064 white umbrella, bow and sword, white head-gear, white banner, white steeds, "like a white mountain"; 6630-6631 silver standard with palmyra and five stars; 8863-8864 five palmyras on his standard; 11457 white steeds and white bow; 3475-3477 blows his conch with a lion's roar.
- B06-bhishma.txt 16829-16843: pierced all over, falls from his car with his head to the east before sunset; his body does not touch the ground; cool rain. 16846-16874: Ganga sends sages as swans; he holds his life for the northern solstice. 17017-17079: asks for a pillow; Arjuna's three shafts. 17205-17209: Arjuna's Parjanya weapon brings up a jet of water.
- Design choices (not in Ganguli): his age, face, beard length, skin tone, height, the gold diadem band under the turban, the palm crest on the turban, the court dress, the conch's look.

## Canon warnings (TV and folk myths kept out)

- **"Bound to the throne of Hastinapura."** TV versions make Bhishma swear to serve and protect the throne forever. Ganguli's vow is only two things: he gives up the throne and he will have no children (B01 12395-12398). His later loyalty is to the Kuru house, not a sworn oath to the throne. Do not write the oath line.
- **The vow scene's witnesses.** In Ganguli the vow is spoken in the fisher chief's court before "many Kshatriya chiefs of venerable age" (B01 12345-12348, 12394), not on the river bank before Ganga.
- **Bed of arrows gore.** Ganguli says not two fingers' breadth of his body was unpierced (B06 16830-16831); we keep it bloodless per the bible.

## Period rules

Vedic-era material culture only: bronze, silver and gold, cotton and silk, draped unstitched cloth (dhoti, uttariya, turban). Armour is small overlapping plates or carved plate in the style of the locked heroes, never Western plate, mail hoods or helmets with visors. Sandals or bare feet, never closed shoes or boots. No stirrups or horned saddles on the white steeds. No text on the standard.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
