# @shakuni · passport v2 (series, all seasons)

Shakuni (Ganguli: Sakuni; also Saubala, "son of Suvala"), prince and later king of Gandhara, brother of Gandhari and maternal uncle of Duryodhana (B01-adi.txt 7597-7601, 13284-13296). "Dwapara himself", the third age, born as a man (B01 8257-8259). The master of dice who wins Yudhishthira's kingdom "adopting unfair means" (B02-sabha.txt 5809 and after), a conjurer of illusions in battle (B07-drona.txt 4782-4805), killed by Sahadeva on the eighteenth day (B09-shalya.txt 3590-3617). Appears S1E04 (Gandhari's wedding) to S6E22; key episodes S2E06 (lac-house council), S3E09-E10 (the dice), S5E16, S6E22.

Model matched: `model/front_v1.png` (front T-pose; read 2026-12-11). Kept from it: the narrow lined face with sharp cheekbones, hooked nose, narrowed watchful eyes and thin sly smile, the grey-streaked pointed beard and grey hair curling at the temples, the jewelled gold crown set over a dark headcloth (ushnisha), lapis-blue stones in the collar, armlets and rings, the long sleeveless open over-drape with a gold border, the lean wiry arms and barefoot stance. Changed on purpose: (1) the dark green cloth becomes smoke-slate grey with indigo-black (green is taken by Arjuna's sash and the twins); the lapis stones become his accent. (2) The black-and-white chequerboard panel is removed: a chequered board belongs to chess-type games that come much later than the Mahabharata's dice, and it would mislead. In its place, a border of small embroidered dice-pip dots (design). (3) The over-drape stays unstitched (an uttariya worn long and open), not a stitched vest.

## Descriptor (paste verbatim, never shorten)

Shakuni, prince of Gandhara in his late fifties, light olive-brown skin weathered by mountain wind, a narrow lined face with high sharp cheekbones, a thin hooked nose, narrowed heavy-lidded watchful dark eyes and a thin closed smile, a grey-streaked black pointed beard trimmed close at the cheeks and a thin moustache, grey hair curling at the temples, a dark indigo-black headcloth wound close to the head under a small jewelled crown of antique gold set with lapis lazuli, gold earrings with lapis drops, a lean wiry build with long fingers and long forearms, a broad gold collar set with lapis cabochons and a string of small gold beads, gold armlets and heavy gold wrist cuffs with lapis, gold rings on several fingers, a long smoke-slate grey fine-wool uttariya worn open and hanging from both shoulders to the knees with a narrow gold border of small embroidered dots like dice pips, a smoke-slate grey dhoti with an indigo-black border, an indigo-black sash at the waist, barefoot, often holding two long four-sided ivory dice in one hand, painted 3D look with soft brush texture on skin and cloth, warm gold key light and cool blue shadow, Vedic-era material culture only.

- **Signature items:** the long four-sided dice in his hand; the lapis lazuli on gold; the open grey wool uttariya; the headcloth under the crown.
- **Tell:** his hands are never still: the dice turn over and over in his fingers while his face stays still; he speaks softly and smiles before he answers. At the board he leans in, never sits back. In council he speaks into Duryodhana's ear from behind his shoulder.
- **Palette:** smoke slate `#5E6168`, indigo-black `#1E2233`, lapis `#26418F`, antique gold `#B08A3E`. No green, no red cloth, no bright gold.
- **Drift check:** grey and indigo cloth with lapis (green cloth = the old model, re-do); headcloth under a small crown; grey-streaked pointed beard; no chequerboard pattern anywhere on him; dice are long and four-sided, never cube dice with modern pip layouts.

## Costume (by age/stage of story)

| Stage | Episodes | Costume |
|---|---|---|
| Young prince at Gandhari's wedding | S1E04 | See Age variants: he brings his sister and gives her away with many robes (B01 13292-13296). |
| Uncle at Hastinapura, plotter | S1E05-S3E09 | Main descriptor; at the lac-house council he is one of four, "Duhsasana as their fourth" (B01 17014-17016). |
| The dice | S3E10 | Main descriptor; plays with the kit dice (`../kit/model/dice_board_v1.png`: cross-shaped board, long four-sided dice, cone pawns). |
| War | S5E17-S6E22 | War variant below; he fights from a chariot with bow and lance, conjures illusions against Arjuna (B07-drona.txt 4782-4805), and charges Sahadeva with "a lance adorned with gold" (B09-shalya.txt 3608). |

## Props and weapons (canon names)

- **Dice:** Ganguli names no material and nothing magic about them. He is simply the best player alive and cheats: "I am skillful at dice. There is none equal to me in this" (B02-sabha.txt 4725); "adept at dice, superior to all in the world" (B02 4839); "betting is my bow, the dice are my arrows, the marks on them my bow-string, and the dice-board my car" (B02 5406-5409); "Sakuni, well-skilled at dice ... adopting unfair means, said unto Yudhishthira, 'Lo, I have won!'" (B02 5772-5773, 5809, 5826, 5839). Design: two long four-sided ivory dice with drilled dots, as in the kit model; long dice are a design choice from early Indian dice finds, not from Ganguli.
- **Lance:** "a lance adorned with gold" (B09 3608).
- **Bow, chariot, umbrella and standard:** Sahadeva cuts down "his umbrella and standard and bow" (B09 3602-3603); the device on his standard is not named in our search. Design: a plain slate-grey banner with a gold border and no emblem, so nothing on screen turns the dice into a royal sign.
- **Conch:** none named.

## Voice

Hindi VO casting note: male, fifties, light dry baritone, smooth and close to the microphone, a faint northwestern (Gandhara) flavour in the vowels (design: slightly broader a, never a comic accent); unhurried, amused, never loud. Laughs quietly through the nose. The more dangerous the line, the softer.

Pronunciation: Shakuni = SHA-ku-nee (Ganguli spells Sakuni); Saubala = SOW-ba-la; Suvala/Subala = SU-ba-la; Gandhara = gaan-DHAA-ra; Uluka = OO-loo-ka; aksha (dice) = UK-sha.

## Rig spec

- Height 172 cm (design; Arjuna reference ~180 cm). Build lean, wiry, slightly forward-hunched neck and shoulders, long hands. Head-to-body 1:7.25.
- Rigify human metarig with full finger chains and an extra `dice_L`/`dice_R` socket per hand for the turning-dice idle (looping finger animation, 2 dice). Extra bones: `crown` over a `headcloth` mesh (no sim), `uttariya` chain (2 x 6 bones, both sides).
- Face shape keys for Rhubarb visemes A-H + X with the same names as `../arjuna/model/rig/arjuna_hero_v1.visemes.json`; add `smile_closed`, `sneer_L`, `eyes_narrow`, `brow_raise_L` (asymmetric), corrective `beard_jaw`.
- Cloth sim: wool uttariya is heavy, slow cloth; dhoti light. Hair and beard: short groom, no sim except a few strands at the temples.

## Age variants

### Young prince of Gandhara at his sister's wedding (S1E04, about thirty; age is a design choice)

Young Shakuni, prince of Gandhara in his early thirties, light olive-brown skin, a narrow handsome face with sharp cheekbones, a thin hooked nose and bright watchful dark eyes, a short black pointed beard and thin moustache, black hair curling at the temples, an indigo-black headcloth under a small antique-gold crown set with lapis lazuli, gold earrings with lapis drops, a lean wiry body, a broad gold and lapis collar, gold armlets, a smoke-grey fine-wool uttariya hanging open from both shoulders with a gold dotted border, a smoke-grey dhoti with an indigo-black border, barefoot, smiling politely as a guest, painted 3D look, warm gold key and cool blue shadow, Vedic-era material culture only.

### War (S5E17-S6E22, about seventy)

Shakuni in battle, an old warrior-king of Gandhara, light olive-brown skin deeply lined, the same narrow hooked-nose face with a long grey pointed beard and grey moustache, an indigo-black headcloth bound tight under a small antique-gold war crown with lapis, a lean wiry frame in a light scale cuirass of dark iron edged in antique gold over a smoke-slate grey dhoti, an indigo-black sash, gold and lapis wrist cuffs, a bow in the left hand and a long lance with a gold-banded shaft, standing in a chariot, painted 3D look, warm gold key and cool blue shadow, Vedic-era material culture only.

## Canon sources (Ganguli)

- Son of Suvala, "from the curse of the gods became the slayer of creatures and the foe of virtue", brother of Gandhari: B01-adi.txt 7597-7601. Dwapara incarnate: B01 8257-8259.
- King Suvala hesitates, then agrees to Gandhari's marriage; Shakuni brings his sister and gives her away "along with many valuable robes": B01 13284-13296. (Suvala is alive and consenting here: no imprisonment, no grievance.)
- Lac-house council of four: B01 17014-17016; plots with Duryodhana: B01 16902.
- At Maya's hall with Duryodhana: B02-sabha.txt 4574-4576; Duryodhana confides his jealousy to him ("O son of Suvala ... O uncle"): B02 4655-4665.
- His dice claims and plan: B02 4723-4727, 4839-4842, 5404-5409; wins "adopting unfair means": B02 5772-5773, 5809, 5826, 5839 and after; "This Sakuni knoweth well the whole science of dice": B02 7284.
- Sahadeva vows to kill him, "Thou disgrace of the Gandhara kings": B02 7568-7578; Bhima names Sahadeva as his slayer: B02 7533-7535.
- Conjures "a hundred different kinds of illusions" against Arjuna: B07-drona.txt 4782-4805 (chapter B07C028, 4744-4858).
- Killed by Sahadeva; lance adorned with gold; umbrella, standard and bow cut down: B09-shalya.txt 3590-3617.
- Not in Ganguli (design choices): his age, face, palette, headcloth, the dice material and shape, the Gandhara accent.

## Canon warnings for his scenes

- **Dice from his father's bones; family starved in a Kuru prison; Shakuni's revenge vow against Bhishma.** Not in Ganguli by our search (no prison, dungeon or bones near Suvala, Gandhara or Sakuni in B01-B02). Ganguli has Suvala alive and agreeing to the marriage (B01 13284-13296) and Shakuni's power at dice as plain skill plus cheating (B02 4725, 5809). His evil is given a cosmic cause: he is Dwapara incarnate (B01 8257-8259). The dice never glow, never obey him by magic, never show bones.
- **The limp.** Shakuni's limp (a TV staple) is not in Ganguli by our search. He walks normally.

## Period rules

Vedic-era dress only: unstitched dhoti, sash and uttariya (wool allowed for a man of the northwest; design), headcloth (ushnisha) allowed, no stitched coat or vest, no turban of later Rajput style with a tail and plume, no chequerboard textiles, no cube dice with modern pip layouts, no paper, no coins. Lapis lazuli is period-right for the northwest (design note). His death is shown bloodless: the arrow, a cut to the Pandavas blowing their conches.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
