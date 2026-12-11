# S4E14 "Savitri"

- **Season / episode:** Season 4 (Forest and Disguise), episode 14
- **Folder:** `studio/episodes/s4e14_savitri/`
- **Status:** spec draft (Claude, 2026-12-11); sai's sign-off pending
- **Runtime target:** 1200 s (15 scenes, 78 anchor shots; shot durations sum to 1200 s)
- **Routes:** 70 shots `3d` (Blender 5.3 + UE 5.8), 8 shots `ai` (establishing wides, sky and water only, per Decision A)
- **Aspect:** 16:9 with a 9:16 safe centre band
- **Layers:** the Savitri tale (sc02 to sc10) uses the **storybook layer**, as S4E12 does for Nala: painted-card transitions, the warm storybook palette, softer edges. The Kamyaka frame (sc01 and the last shot of sc10), Karna (sc11-sc12) and the lake (sc13-sc15) use the series look. Every shot in `shots.json` carries a `layer` field.

## Logline

Yudhishthira asks the sage Markandeya whether any woman was ever like Draupadi, and hears of Savitri, who walked after the god of death until he gave her husband back. Then, as the thirteenth year begins, Karna peels off the armour he was born with in exchange for a single dart, and Yudhishthira, alone at a lake beside his four fallen brothers, answers the questions of a Yaksha who turns out to be his father.

## Source chapters (Ganguli, Vana Parva, `mahabharat-research/source/B03-vana.txt`)

| Chapter | Lines | What it holds | Used in |
|---|---|---|---|
| B03C291 | 30846-30960 | Yudhishthira's question about Draupadi; Aswapati's eighteen-year vow; the goddess Savitri in the fire; the daughter born and named; no suitor dares ask; "choose for yourself"; the golden car | sc01-sc03 |
| B03C292 | 30962-31056 | Narada at court; Savitri names Satyavan; Narada's praise and the one defect; "Twice I shall not select"; Narada approves and rises | sc03-sc04 |
| B03C293 | 31058-31122 | The wedding at Dyumatsena's asylum under the Sala tree; bark and red cloth; she counts the days | sc05 |
| B03C294 | 31124-31218 | The three-night fast; the morning blessing; "I will eat when the Sun goes down"; she goes into the forest with him | sc06 |
| B03C295 | 31220-31531 | The head pain; his head in her lap; Yama; the thumb-sized soul; seven paces; the boons; the noose untied; the night walk home with the axe | sc07-sc10 |
| B03C296 | 31533-31651 | Dyumatsena sees; the night search; the sages' assurances; Savitri tells all | sc10 |
| B03C297 | 31653-31699 | The men of Salwa; the kingdom returned; the hundred sons; "the daughter of Drupada will rescue you all" | sc10 |
| B03C298-B03C300 | 31701-31920 | Thirteenth year; Surya as a Brahmana in a dream warns Karna; Karna's refusal; "ask for the dart"; "It is even so" | sc11 |
| B03C307 (end) | 32425-32436 | The secret kept by the Sun; Karna's mid-day worship in the water; Indra: "Give me!" | sc12 |
| B03C308 | 32440-32568 | The bargain; the dart and its terms; the cutting of the mail and ear-rings; drums and flowers; the Pandavas move to Dwaitavana | sc12 |
| B03C309-B03C310 | 32570-32762 | The deer and the fire-sticks; the banyan; the brothers' regrets; Nakula in the tree; the lake; four brothers fall | sc13 |
| B03C311 | 32764-33155 | Yudhishthira's lament; no wounds, no poison; the crane; the Yaksha; the questions; "let Nakula live" | sc14-sc15 |
| B03C312 | 33157-33245 | The brothers rise; Dharma revealed; the boons, including the year unrecognised in Virata's kingdom | sc15 |

**Chapter ids differ from the plan.** `series_plan.md` lists B03C291-B03C301 and B03C310-B03C312. In `db/chapters.csv`, Savitri is B03C291-B03C297, Karna's dream is B03C298-B03C300 and the gift is B03C308; B03C301-B03C307 are Kunti's back-story (already staged in S1E04 from those lines) and are not used; the Yaksha is B03C309-B03C312. B03C313 begins the year in disguise (S4E15). Line ranges in this folder come from the text, not the plan's ids (open question 1).

## Scene breakdown

| Sc | Title | What we show | Ganguli lines | Verdict | World | Dur s |
|---|---|---|---|---|---|---|
| 01 | A More Faithful Lady? | Kamyaka at dusk. Yudhishthira grieves for Draupadi and asks Markandeya whether any lady was ever like her. Markandeya begins; fire sparks become the first painted card. | 30851-30862 | canon + dramatised | KMY | 60 |
| 02 | The Goddess in the Fire | Aswapati's eighteen-year vow; the goddess Savitri rises from the Agnihotra fire; he asks for sons, she promises a daughter; the baby named Savitri; the grown girl no suitor dares approach. | 30862-30919 | canon | MDR | 80 |
| 03 | Choose for Yourself | Her father sends her to choose; the golden car through the hermitages; a glimpse of Satyavan with his clay horses; back at court before Narada, she names him. | 30922-30993 | canon + dramatised | MDR | 80 |
| 04 | One Year | Narada: a great wrong; every virtue; one defect, death within a year. "Twice I shall not choose." Narada approves and rises into the sky. | 30993-31054 | canon | MDR | 85 |
| 05 | Bark and Red Cloth | The blind king under the Sala tree; the forest wedding; she puts off her ornaments for bark and red cloth; she counts the days on her fingers. | 31060-31117 | canon | HRM | 60 |
| 06 | Three Nights | The three-night fast; the morning blessing; "I will eat when the Sun goes down"; she goes with him into the flowering woods, watching him as if already lost. | 31126-31216 | canon | HRM | 75 |
| 07 | The Noose | The axe and the head pain; his head in her lap; Yama standing there; "Know me for Yama"; the thumb-sized soul drawn out on the noose; Yama turns south. | 31222-31268 | canon | HRM | 90 |
| 08 | Seven Paces | "Go back." "Whither my husband is carried, thither will I follow." Seven paces make a friendship. Boons: her father-in-law's sight, his kingdom, a hundred sons for her father. | 31268-31343 | canon | HRM | 85 |
| 09 | The Incomparable Boon | The fourth boon (a hundred sons of her and Satyavan); Yama offers an incomparable boon with no exception; she asks for Satyavan, since that boon needs him; the noose untied; four hundred years. | 31344-31415 | canon | HRM | 75 |
| 10 | The Night Way Home | "I have slept long." The axe on her shoulder by moonlight; Dyumatsena sees; the search; the truth by the fire; the kingdom returns; back at Kamyaka: "the daughter of Drupada will rescue you all." | 31416-31697 | canon + dramatised | HRM, KMY | 85 |
| 11 | The Dream | Thirteenth year. Surya, as a Brahmana in a dream, warns Karna that Indra will beg his mail and ear-rings. "Death is not fraught with such terrors for me as untruth." The condition: the dart. "It is even so." | 31712-31915 | canon | HST | 85 |
| 12 | The Armour and the Dart | Noon at the ghat. "Give me!" The offers; "I had recognised thee"; the dart and its terms; "no scar shall remain"; the mail and ear-rings peel away as light, his face calm. Drums and flowers from the sky. | 32429-32550 | canon + changed | HST | 90 |
| 13 | The Deer and the Lake | The deer with the fire-sticks; the banyan; the brothers' regrets; Nakula in the tree; the crystal lake; four brothers drink against the voice and fall as if asleep. | 32580-32760 | canon | DVT | 85 |
| 14 | The Questions | No wounds, no poison. The crane; the Yaksha on the tree. "Do thou ask me." The questions, ending on "What is most wonderful?" | 32764-33111 | canon + dramatised | DVT | 85 |
| 15 | Let Nakula Live | One brother may live: Nakula, for Madri's sake. All rise. The Yaksha is Dharma, his father. The boon: the year unrecognised in Virata's kingdom. Hook to S4E15. | 33111-33243 | canon | DVT | 80 |

Total: 1200 s. Key scenes: sc04, sc07, sc09, sc12, sc14.

## Cast (tags)

- **Frame and lake:** `@yudhishthira`, `@bhima`, `@arjuna` (LOCKED; exile look is a frame note only, passport untouched), `@nakula`, `@sahadeva`, `@draupadi` (frame only, silent), `@markandeya`, `@dwaitavana_brahmana` (new), `@yaksha`, `@dharma`.
- **Savitri tale (storybook layer):** `@savitri`, `@satyavan`, `@yama`, `@narada`, `@ashwapati` (new), `@malavi` (new, the queen, one shot), `@savitri_devi` (new, the goddess in the fire, one shot), `@dyumatsena` (new), `@saivya` (new, Satyavan's mother).
- **Karna:** `@karna` (LOCKED; every frame before E14-12-05 carries a note that he still has his natural body-mail and ear-rings; passport untouched), `@surya` (the passport's Brahmana-in-the-dream staging), `@indra` (the passport's Brahmana guise for this scene, revealed only at E14-12-03/04).
- **Not tagged:** the hermitage sages named at 31555-31584 (background, no lines), Aswapati's counsellors, the men and army of Salwa (far wides only), the Brahmanas at the ghat, the deer, the cranes.

## Passports needed

The validator (2026-12-11) reports no passport yet for: `@ashwapati`, `@dharma`, `@dwaitavana_brahmana`, `@dyumatsena`, `@malavi`, `@saivya`, `@savitri_devi`.

- `@dharma` is already covered by `studio/cast/yama/passport.md`, variant "Dharma" (its own note says so). The validator still lists the tag until the lead decides on a folder or an alias. No shot needs changing.
- `@yaksha`: passport v2 arrived during this task (crane form and revealed form). Frames now follow it: standing in the crown of the tree, a dark lake-jade silhouette with a sun-gold rim (energy on the edge, never on skin), pale gold unblinking eyes; the fallen brothers asleep in cool blue light. At the reveal its fire-light settles into `@dharma` (E14-15-04), as the passport says.
- `@dyumatsena`: old, blind, seated on kusa grass under a Sala tree (31067-31068); sight restored, "strong like fire or the Sun" (31303-31304, 31535-31537). Needs blind and seeing variants.
- `@saivya`: his aged wife, searching the woods at night with Dyumatsena (31538-31546).
- `@ashwapati`: the pious king of the Madras, given to vows and frugal fare during his eighteen years (30862-30876). A vow look and a court look.
- `@malavi`, `@savitri_devi`, `@dwaitavana_brahmana`: one-shot parts; a short passport each, or treat as named extras (open question 8).

Existing passports checked while writing: `@savitri` (forest-wife main look and Princess variant; counting the days on her fingers is her tell), `@satyavan` (clay horse at the throat, axe on the right shoulder, death as grey-blue light, no snake), `@yama` (noose in the left hand, mace low in the right, no buffalo, no horns), `@surya` (Brahmana staging for Karna's dream), `@indra` (Brahmana guise for the armour), `@markandeya` (looks twenty-five, silver-grey hair), `@narada`, and the Exile variants of the five brothers and Draupadi.

## Worlds used

| Code | Level | Scenes | Dressing |
|---|---|---|---|
| KMY | `/Game/ForestRuins/L_ForestRuins` | sc01, end of sc10 | Kamyaka hermitage at dusk, same dressing as S4E12 and S4E13 |
| MDR | `/Game/Hastinapur/L_Hastinapur` (re-dress) | sc02-sc04 | Madra palace: fire hall with a square altar, court, storybook grade |
| HRM | `/Game/Unbuilt/L_Hermitage` | sc05-sc10 | Dyumatsena's asylum, the flowering woods, the clearing, the path south, the night path home |
| HST | `/Game/Hastinapur/L_Hastinapur` | sc11-sc12 | A palace bedchamber at night; the river ghat at noon |
| DVT | `/Game/ForestRuins/L_ForestRuins` (re-dress) | sc13-sc15 | Dwaitavana: banyan clearing and the crystal lake |

## Worlds needed

- **`L_Hermitage` (unbuilt; also needed by S1E03):** a great Sala tree with a kusa seat; leaf huts and a fire altar; a clearing with felled branches; a path south where the trees open onto a dusk sky; the night path with moonlight between trees, a far burning tree and a Palasa grove (31454-31457, 31525). Planned asset row `PLAN-054`.
- **`L_Hastinapur` (exists):** needs a palace bedchamber (bed, sheet, lamps) and a noon lighting state for `HST-ghat_steps`; a Madra fire hall and court as re-dresses of the throne hall.
- **`L_ForestRuins` (exists):** a Dwaitavana lake re-dress: crystal water, lotuses, canes, flowering shrubs, cranes, one tree leaning over the water, and a banyan clearing (32622, 32754-32758). Base `UE-Fab_Lotus_Swamp`.

## 9:16 Shorts plan

| Short | Scenes | Why |
|---|---|---|
| 1 "Twice I Shall Not Choose" | sc04 (trim to 60 s) | Savitri's answer to Narada and her father; one close-up carries it |
| 2 "Know Me for Yama" | sc07 | The death in her lap and the god, in a locked vertical frame |
| 3 "Seven Paces" | sc08 + sc09 (cut to 90 s) | The walk and the incomparable boon |
| 4 "Rather Death Than Untruth" | sc11 | Karna's dream; close-up-led |
| 5 "The Armour" | sc12 | The bargain and the peeling of the mail |
| 6 "What Is Most Wonderful?" | sc14 | The questions, ending on the famous answer |
| 7 "Let Nakula Live" | sc15 | The choice and the reveal of Dharma; hook to S4E15 |

## Open questions for sai

1. **Chapter ids.** The plan's ids do not match `chapters.csv` (see above). This spec follows the text: B03C291-B03C297, B03C298-B03C300 with the end of B03C307 and B03C308, and B03C309-B03C312. OK to correct the plan?
2. **The cutting (E14-12-05, verdict changed).** Ganguli has Karna cut the mail from his body and give it "still dripping" (32537-32541). Per the bible's no-gore rule, the mail lifts off as sheets of gold light while his face stays calm and his skin is unmarked; Indra's promise that no scar will remain (32522-32524) supports this. OK?
3. **Karna's natural armour look.** Frames here say "a seamless gold body-mail grown over chest and back, with the natural ear-rings", and that it peels away as light. His locked passport shows the later look (bare earlobes, carved cuirass). Please settle the pre-gift look once, for S1E04, S1E05 and this episode.
4. **Where Karna is.** Ganguli does not say. We use a Hastinapura bedchamber and the river ghat below the palace for the mid-day worship (32429-32431). OK, or Anga?
5. **Draupadi in the frame (E14-01-03, E14-10-05).** Markandeya speaks to Yudhishthira; Draupadi as a silent listener is ours. Keep her, or cut to the two men?
6. **The Yaksha's questions.** Ganguli has about thirty rounds (32875-33111). On screen: four (weightier than the earth, the friend of the exile, the highest duty, most wonderful), with the rest as murmur under a sky shot. Any favourite to add?
7. **Yama and Dharma as one rig.** The Yama passport treats Dharma as an aspect of the same being. The Yaksha's fire settles into that Dharma form at E14-15-04, so the god who takes Satyavan and the father who returns four sons read as one. Intended?
8. **One-shot characters.** The goddess Savitri (flame-gold woman, or light and voice only?), Malavi and the Dwaitavana Brahmana: passports, or named extras?
9. **Kunti's back-story (B03C301-B03C307).** Skipped as already staged in S1E04. Add one line of the Sun's secret (32425-32427) before sc12, or leave it?
10. **`PLAN-054` buffalo.** The planned asset row for Savitri's forest lists a buffalo. Ganguli gives Yama no mount (31236-31241) and the Yama passport bans it. Ask the asset owner to drop it.
11. **Yama's mace.** Ganguli names only the noose here (31241); the passport puts a mace low in his right hand. Show it, or noose only for this episode?
