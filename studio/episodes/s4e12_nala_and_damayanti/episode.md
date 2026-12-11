# Season 4, Episode 12 "Nala and Damayanti"

Status: **draft spec v1 (Claude, 2026-12-11)**. Scene list, shot spec and canon check written; nothing approved by sai yet.

- **Season / episode:** S4E12 (Forest and Disguise, Vana Parva)
- **Logline:** In the rain of the Kamyaka forest, the sage Brihadashwa tells the grieving Yudhishthira of King Nala, who also lost everything at dice, left his sleeping wife in the forest with half her cloth, and was found again by her through a lie about a second swayamvara.
- **Runtime target:** 1200 s (shots sum to 1200 s), 15 scenes, 77 anchor shots (62 `3d`, 15 `ai`).
- **Source:** Ganguli, Vana Parva, `mahabharat-research/source/B03-vana.txt`, chapters B03C052-B03C079, lines 5554-8135.
  - B03C052 (5554-5714): the frame. Bhima urges war, Yudhishthira refuses, Vrihadaswa (Brihadashwa) arrives.
  - B03C053-B03C057 (5716-6108): the swans, the gods' errand, the swayamvara.
  - B03C058-B03C062 (6115-6405): Kali, the dice, the single cloth, the desertion.
  - B03C063-B03C065 (6409-6981): Damayanti's trials; Chedi.
  - B03C066-B03C067 (6983-7099): Karkotaka; Bahuka in Ayodhya.
  - B03C068-B03C072 (7101-7563): the search, the ruse, the drive, the dice lore, Kali leaves.
  - B03C073-B03C076 (7565-7932): Kundina, Kesini, the recognition.
  - B03C077-B03C079 (7934-8135): Nala wins his kingdom back; the frame closes.
- **Two looks.** The frame (sc01, and the last two shots of sc15) keeps the series look: gold key, blue shadow, painted far plates. The told tale is a **storybook layer** in the NSD world palette (swan gold `#F2D27A`, rose sandstone `#D79A82`, forest `#2E5A3A`, night `#0E2347`), with softer values, broader brushwork and a warm paper-grain vignette. We go in and out of the tale through painted cards (PLAN-091): the sage's fire smoke becomes a card in sc01, and the festival city folds back into a card and dissolves to rain in sc15. Each scene in `shots.json` carries `"layer": "frame"` or `"storybook"`.

## Scene breakdown

| Sc | Title | What we show | Ganguli lines | Verdict | World | Dur s |
|---|---|---|---|---|---|---|
| 01 | A King More Wretched | Kamyaka in the rain, Arjuna away. Bhima urges war before the term ends; Yudhishthira will not lie about the time. Brihadashwa arrives; Yudhishthira asks if any king was ever more unlucky. The sage's smoke becomes a painted card and the tale opens. | 5554-5714 | canon | KMY (L_ForestRuins) | 80 |
| 02 | The Golden Swans | Nala catches a golden swan; it promises to praise him to Damayanti. The swans fly to Vidarbha; her swan speaks to her; she says, tell Nala the same. | 5716-5794 | canon | NSD | 75 |
| 03 | The Gods on the Road | Damayanti pines; a swayamvara is called; kings pour in. Indra, Agni, Varuna and Yama come down and make Nala promise to be their messenger. | 5796-5898 | canon + dramatised | NSD | 70 |
| 04 | The Messenger | Unseen by Indra's power, Nala gives the gods' message faithfully. Damayanti chooses him anyway and finds the blameless way: she will choose him in front of the gods. He reports all of it truthfully. | 5901-6001 | canon | NSD | 75 |
| 05 | Five Nalas | Five men alike on the dais. Her truth-prayer; the gods show their marks (no sweat, no blink, no dust, no shadow, feet off the ground, fresh garlands). She garlands the one real man; eight boons; their vow. | 6007-6108 | canon | NSD | 100 |
| 06 | Kali's Vow and the Dice | Kali and Dvapara arrive too late; Kali vows ruin. Twelve years later Nala prays without washing his feet and Kali enters him. Dvapara becomes the die; Nala loses to Pushkara for months; the citizens say "he liveth not". | 6115-6216 | canon | NSD | 80 |
| 07 | One Cloth | Damayanti sends the twins to Kundina with Varshneya. Pushkara offers Damayanti as the stake; Nala walks out in one cloth. Three nights outside the city. The birds that are the dice fly off with his cloth. He keeps pointing her to the road to Vidarbha. | 6218-6334 | canon | NSD | 80 |
| 08 | Half a Cloth | The travellers' shed at night. He finds a sword, cuts her cloth in half, goes and comes back like a swing, blesses her and leaves. | 6340-6405 | canon | NSD | 75 |
| 09 | Damayanti Alone | She wakes alone. The serpent and the hunter (her curse; he falls like a burnt tree). The Asoka tree. The caravan and the elephants. The Chedi queen-mother takes her in on her own conditions. | 6411-6979 | canon + dramatised | NSD | 90 |
| 10 | Karkotaka | The forest fire; the Naga in coils; the tenth step and the bite; Nala's form is changed; two celestial cloths. Bahuka in Ayodhya and his nightly verse. | 6985-7094 | canon | KHD (re-use), HST (Ayodhya) | 75 |
| 11 | The Search and the Ruse | Sudeva finds her in Chedi by the lotus mark between her brows. Her words go out on every road. Parnada brings back Bahuka's answer. She sends word of a second swayamvara at sunrise tomorrow; Rituparna orders the one-day drive. | 7101-7407 | canon + dramatised | NSD, HST | 80 |
| 12 | A Hundred Yojanas in a Day | Lean Sindhu horses; the car flies like a bird; the king's fallen garment; the Vibhitaka count; dice-lore for horse-lore; Kali comes out of Nala, begs, and hides in the tree. | 7408-7563 | canon | NSD, HST | 80 |
| 13 | The Charioteer's Wonders | The car's rattle at Kundina; peacocks and elephants answer. Kesini questions Bahuka; she sees the gods' boons at work (doorways rise, pots fill, fire from grass). Damayanti tastes his cooking and knows. He weeps over the twins. | 7565-7817 | canon | NSD | 70 |
| 14 | Recognition | Her question; "it was Kali"; her oath on Wind, Sun and Moon; the Wind answers from the sky; flowers; he puts on the Naga's cloth and is himself again. | 7819-7930 | canon | NSD | 75 |
| 15 | One Throw, and the Forest Again | Nala returns with one white car; one throw wins back the kingdom; he forgives Pushkara. The city folds into a painted card; back in the rain, Brihadashwa gives the lesson and the science of dice to Yudhishthira and leaves. | 7934-8135 | canon | NSD, KMY | 95 |

Total: 1200 s.

## Cast (tags)

Frame: `@yudhishthira`, `@bhima`, `@draupadi`, `@nakula`, `@sahadeva` (the last three in the wide only), `@brihadashwa`.

Tale: `@nala`, `@nala_bahuka` (Nala's changed form after Karkotaka's bite; same skeleton, separate look, like `arjuna_bare`), `@damayanti`, `@indra`, `@agni`, `@varuna`, `@yama`, `@kali`, `@dvapara`, `@pushkara`, `@varshneya`, `@indrasena_boy`, `@indrasena_girl`, `@forest_hunter`, `@chedi_queen_mother`, `@sunanda`, `@karkotaka`, `@rituparna`, `@jivala`, `@sudeva`, `@parnada`, `@vidarbha_queen`, `@kesini`.

Voices only (no figure, no tag): the swan, the citizens, the dice-birds, Vayu (the Wind) from the sky.

Not on screen on purpose: King Bhima of Vidarbha (Damayanti's father). He is only spoken of, so viewers do not mix him up with the Pandava Bhima in the frame. Narada and Parvata are told in VO, not staged (sc03). The caravan leader Suchi is part of the crowd shot only.

### Passports needed

These have no `studio/cast/<tag>/passport.md` yet:

- New for this episode: `nala`, `nala_bahuka` (or a form-variant section inside `nala`), `damayanti`, `brihadashwa`, `varuna`, `kali`, `dvapara`, `pushkara`, `varshneya`, `indrasena_boy`, `indrasena_girl`, `forest_hunter`, `chedi_queen_mother`, `sunanda`, `karkotaka`, `rituparna`, `jivala`, `sudeva`, `parnada`, `vidarbha_queen`, `kesini`.
- Series characters used here that also lack a passport today: `indra`, `agni`, `yama` (tags already in the series list). `yudhishthira`, `bhima`, `draupadi`, `nakula`, `sahadeva` have passports (checked 2026-12-11); the frame must match them.

## Worlds

| World | Level | Code | Use | State |
|---|---|---|---|---|
| Kamyaka forest (frame) | `/Game/ForestRuins/L_ForestRuins` | KMY | sc01, last two shots of sc15 | Exists (season build moves to `L_Kamyaka` later) |
| Nishadha and Vidarbha | `/Game/Unbuilt/L_Nishadha` | NSD | the whole tale: swan pool, terraces, swayamvara hall (KSH/PNC hall retinted), dice pavilion, city walls, forest night set with the travellers' shed, lotus-lake camp, Chedi terrace, Kundina | **New** (world plan, World 15) |
| Khandava burning forest | `/Game/Unbuilt/L_Khandava` | KHD | sc10 forest fire only, retinted | **New** (planned for S2 Ep 8; borrowed here) |
| Hastinapur palace pieces | `/Game/Hastinapur/L_Hastinapur` | HST | re-dressed as Rituparna's court and stables in Ayodhya (sc10, sc11, sc12) | Exists |

### Worlds needed

- `L_Nishadha` (NSD): build per `world/concepts_nb3/NB3_WORLD_CONCEPT_PROMPTS.md` World 15, plus three modules the plan does not list: a bare **travellers' shed** (poles and thatch), a **dice pavilion**, and a **kitchen courtyard** with clay pots for sc13. Correct the plan's W5 plate: Nala leaves her asleep on the ground of a shed and cuts the cloth with a sword he finds lying there (6349-6382), not "a half-torn cloth on a branch ... under a tree".
- `L_Khandava` (KHD): needed by S2 Ep 8 anyway; this episode only borrows one night of fire.

## 9:16 Shorts plan

1. **sc05 "Five Nalas"** (cut to about 60 s): five alike, the prayer, the signs, the garland. Strongest hook.
2. **sc08 "Half a Cloth"** (about 45 s): the sword, the cloth, the swing. Almost no dialogue.
3. **sc10 "The Tenth Step"** (shots E12-10-03 and 04, about 30 s): count to ten, the bite, the changed face.
4. **sc12 "Kali Leaves"** (shots E12-12-04 and 05, about 40 s): the tree count and Kali coming out.
5. **sc14 "Recognition"** (about 60 s).

Every shot keeps its subject in the centre 9:16 band; two-shots are staged with the speakers close enough to reframe.

## Open questions for sai

1. **Storybook layer.** Is the NSD palette with softer values and a paper-grain vignette enough of a difference, or should the tale go further (flatter painted backgrounds only, figures still 3D)?
2. **Bahuka's look.** Ganguli gives only "of unsightly appearance and possessed of short arms" (7326-7327) and "I have deprived thee of thy beauty" (7011-7012). Proposed: same skeleton, shorter arms, a weathered plain face, older; no hump, no dwarfism, nothing mocking, and not a darker skin tone. OK?
3. **Kali's look.** Ganguli gives no description. Proposed: a lean human figure whose edges turn to smoke, ember eyes, no horns, nothing like a Western demon. OK?
4. **Damayanti's threat** of "poison, or fire, or water or the rope" (5949-5950) is left out of the subtitles; her choice is kept. Keep it out?
5. **The hunter** (6464-6491) is kept but staged at a distance and in silhouette. Keep, or cut for a family audience and go straight from the serpent to the Asoka tree?
6. **Spellings.** Ganguli writes Vrihadaswa and Vahuka; subtitles use Brihadashwa and Bahuka (series spelling). Quotes in `canon_check.md` stay verbatim. OK?
7. **The twins.** Ganguli names both children Indrasena (6106, 6244). Subtitles never name them. OK?
