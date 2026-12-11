# Season 6, Episode 21 "The Anjalika"

- **Season / episode:** S6E21 (Karna Parva, the seventeenth day)
- **Folder:** `studio/episodes/s6e21_the_anjalika/`
- **Runtime target:** 1200 s (20 min), 15 scenes, 77 anchor shots (69 `3d`, 8 `ai`). Shot durations sum to 1200 s.
- **Teaser inside:** all 22 teaser shots A01-A22 (`episodes/ep01_arjuna_vs_karna/shots.json`, canon-locked 2026-11-26) are referenced by 20 anchor shots in sc09-sc14 (field `teaser_ref`, `ref` = `episodes/ep01_arjuna_vs_karna/shots.json#Axx`). The teaser's route picks are kept: A02, A08, A21 `ai`; the other 19 `3d`. Nothing in `ep01_arjuna_vs_karna/` was edited.
- **Reuse:** sc01 is story scene 01 "Suryaputra" (`episodes/ep01_arjuna_vs_karna/story_scene_01_karna_dawn.md`), referenced shot by shot.
- **Status:** spec draft v1 (Claude, 2026-12-11). Nothing here is signed off by sai.

## Logline

On the seventeenth day Karna rides out with a king who despises him at the reins, spares the brother he promised his mother he would spare, and meets Arjuna while the gods take sides. His teacher's curse and a Brahmin's curse catch him at the same hour: the weapon leaves his memory, the earth takes his wheel, and the Anjalika sends the son of the sun back into the sun.

## Source

Ganguli, Karna Parva, `mahabharat-research/source/B08-karna.txt`. Line numbers below point into that file unless marked B05 (`B05-udyoga.txt`).

| Chapter | Lines | What it covers |
|---|---|---|
| B08C032 | 3297-3466 | Duryodhana begs Shalya to drive Karna; Shalya refuses to serve a Suta's son (3376-3420) |
| B08C035 | 4023-4158 | Shalya agrees, with the compact "I will utter whatever words I may wish" (4096-4098) |
| B08C036 | 4160-4251 | Dawn: Karna circumambulates his car and adores Surya (4183-4186); "sun and fire" on one car; "seize Yudhishthira" (4208); "Proceed" (4246) |
| B08C037-C041 | 4253-4906 | Omens; the quarrel on the drive: jackal and lion (4533-4560), the mace threat (4688-4698), the crow and the swan (4713-4891) |
| B08C042 | 4908-5059 | Karna tells Shalya of Rama's curse (4918-4935) and the Brahmin's homa calf (5028-5051) |
| B08C049 | 5788-6001 | Karna breaks Yudhishthira, touches his shoulder, remembers Kunti's words, and lets him go (5866-5917) |
| B05 (Udyoga) | B05 17456-17468 | Karna's promise to Kunti: "Except Arjuna, thy other sons ... shall not yet be slain by me" |
| B08C065-C071 | 8022-8849 | The wounded king's rebuke ("give thy Gandiva", 8346-8348); Arjuna's sword; Krishna's counsel ('thou', 8546); harsh words; shame; the embrace (8776-8783); the vow by the feet (8830-8836) |
| B08C083 | 10433-10549 | Bhima kills Duhshasana and keeps his vow (staged by dust and roar only) |
| B08C086-C088 | 10816-11273 | Krishna points out Karna's car; the gods gather; Indra and Surya dispute (11007-11012) |
| B08C089 | 11275-11606 | The net of arrows; the Bhargava weapon (11393); Bhima rebukes Arjuna (11421-11430); Arjuna's brahmastra (11460-11466) |
| B08C090 | 11608-11965 | The serpent Aswasena, the crown, Krishna's foot; Karna refuses to shoot twice; Kala's whisper and the forgotten brahmastra (11874-11885); eleven strings; the wheel; "O Partha, O Partha, wait" (11942-11965) |
| B08C091 | 11967-12165 | "Whither had this virtue of thine gone?"; Gandiva drops; the banner; the truth-vow and the Anjalika; the light enters the sun (12131-12133) |
| B08C092 | 12167-12215 | Shalya's report to Duryodhana: "This is Destiny" (12198-12210) |
| B08C094 | 12361-12583 | Karna's body like heated gold (12481-12494); "Karna! Oh Karna!" (12452-12453); "I give" (12506-12507); the pale sunset (12515-12517); the two conchs (12546-12556) |

Range covered: lines 3297-12556. Cut: the Tripura tale (B08C033-C034, 3468-4021), Karna's rewards offered for news of Arjuna (C038), the long Madraka insults (C040, C044-C045), the general battle chapters C050-C064, C072-C082 and C084-C085, Ashvatthama's peace plea (11226-11240; see open question 4), and Krishna's long review in C073.

## Scene breakdown

| Sc | Title | What we show | Ganguli lines | Verdict | World | Dur s |
|---|---|---|---|---|---|---|
| 01 | Suryaputra | Story scene 01 reused: Karna's river prayer at dawn, the scars, "Today I keep only my word"; then, armed, he walks round his car adoring the sun and mounts beside Shalya. | 4173-4199 | added + canon | L_Kurukshetra (river bend) | 55 |
| 02 | The Charioteer King | Night: Duryodhana begs; Shalya refuses to drive a Suta's son, then agrees on one condition. Dawn: thousands of drums; "seize Yudhishthira"; "Proceed". | 3297-3466, 4023-4158, 4173-4246 | canon + dramatised | L_Kurukshetra (camp sub-level) | 70 |
| 03 | Jackal and Lion | Omens; Shalya's taunts on the drive; Karna's mace threat; the crow-and-swan fable as painted cards. | 4253-4906 | canon + dramatised | L_Kurukshetra | 80 |
| 04 | Two Curses | Karna tells Shalya of Rama's curse (the worm, the forgotten weapon) and the Brahmin's homa calf (the wheel). | 4908-5059 | canon + dramatised | L_Kurukshetra (cards) | 70 |
| 05 | The King Spared | Karna strips Yudhishthira of bow and armour, touches his shoulder, remembers Kunti, and lets him go with a sneer. | 5788-5916; B05 17461-17468 | canon + dramatised | L_Kurukshetra | 80 |
| 06 | Give Thy Gandiva | In the tent the wounded king thinks Karna is dead, learns he is not, and tells Arjuna to give away Gandiva; Arjuna draws his sword. | 8022-8390 | canon | L_Kurukshetra (camp) | 75 |
| 07 | The Brothers Reconciled | Krishna's counsel ('thou'); Arjuna's harsh words; his shame; the king's grief; the embrace; the vow by the feet. | 8362-8849 | canon + dramatised | L_Kurukshetra (camp) | 85 |
| 08 | The Vow Kept | Bhima's mace breaks Duhshasana's car; Bhima remembers the hair; he leaps into the dust; only his face, the roar and the dust. | 10433-10549 | dramatised | L_Kurukshetra | 80 |
| 09 | The Gods Take Sides | Krishna points out Karna's car; the ring (A02); Indra and Surya dispute; the salute and the draw (A03, A04); the first clash and the charge (A01, A05). | 10816-11150, 11598-11606 | canon + dramatised | L_Kurukshetra | 75 |
| 10 | The Net of Arrows | The seven-arrow fan (A06), arrows split (A07); Bhima's rebuke and Arjuna's brahmastra; arrows blot out the sun (A08); the exhausted gaze (A09). | 11275-11606, 11627-11666 | canon + dramatised | L_Kurukshetra | 80 |
| 11 | The Serpent Arrow | The snake arrow (A10, A11); Shalya's warning and "Karna never aims an arrow twice"; the line of fire and Krishna's foot (A12, A13); the crown (A14, A15); Karna refuses the serpent; Arjuna cuts it; Krishna lifts the car. | 11579-11800 | canon + dramatised | L_Kurukshetra | 90 |
| 12 | The Wheel | Kala's whisper; the brahmastra forgotten; Karna rails at righteousness; eleven bowstrings; the wheel (A16); "Partha, wait" (A17). | 11866-11965 | canon + dramatised | L_Kurukshetra | 85 |
| 13 | Whither Was Thy Virtue | Krishna's reminder with memory cards (A17 insert, extended); Karna hangs his head; fire, water, wind; Gandiva drops; Karna at the wheel again. | 11967-12053 | canon + dramatised | L_Kurukshetra | 85 |
| 14 | The Anjalika | "Before he gets upon his car"; the banner (A18); the truth-vow and the draw (A19); the sun goes dark (A20); the light into the sun (A21); no celebration (A22). | 12053-12165 | canon + changed | L_Kurukshetra | 100 |
| 15 | The Sun Sets Pale | Shalya's bare car; Karna a gold glow on the earth; Shalya's report; "Karna! Oh Karna!"; the pale sunset and the two conchs; "I give". | 12150-12215, 12445-12556 | canon + dramatised | L_Kurukshetra | 90 |

Total: 1200 s.

## Teaser shots inside the episode

| Teaser | Anchor | Scene | Route (kept) |
|---|---|---|---|
| A01, A05 | E21-09-05 | sc09 | 3d |
| A02 | E21-09-02 | sc09 | ai |
| A03, A04 | E21-09-04 | sc09 | 3d |
| A06 | E21-10-01 | sc10 | 3d |
| A07 | E21-10-02 | sc10 | 3d |
| A08 | E21-10-04 | sc10 | ai |
| A09 | E21-10-05 | sc10 | 3d |
| A10, A11 | E21-11-01 | sc11 | 3d |
| A12, A13 | E21-11-03 | sc11 | 3d |
| A14, A15 | E21-11-04 | sc11 | 3d |
| A16 | E21-12-04 | sc12 | 3d |
| A17 | E21-12-05 (shot), E21-13-02 (its memory insert, extended) | sc12, sc13 | 3d |
| A18 | E21-14-02 | sc14 | 3d |
| A19 | E21-14-03 | sc14 | 3d |
| A20 | E21-14-04 | sc14 | 3d |
| A21 | E21-14-05 | sc14 | ai |
| A22 | E21-14-06 | sc14 | 3d |

Connective beats the 90 s teaser cut, now added between them: Bhima's rebuke and the brahmastra (E21-10-03), Shalya's warning and "Karna never aims an arrow twice" (E21-11-02), the serpent refused (E21-11-05), the serpent cut and the car lifted (E21-11-06), Kala's whisper and the forgotten brahmastra (E21-12-01), Karna railing at righteousness (E21-12-02), the eleven bowstrings (E21-12-03), Krishna's reminder of the past wrongs (E21-13-01, -02), Karna's shame (E21-13-03), fire, water and wind (E21-13-04), Gandiva dropped and the second heave at the wheel (E21-13-05), Krishna's "before he gets upon his car" (E21-14-01), and the aftermath (sc15).

## Cast (tags)

`@karna`, `@arjuna`, `@arjuna_bare` (from A14 on), `@krishna`, `@shalya` (locked heroes; passports not edited), `@duryodhana`, `@yudhishthira`, `@bhima`, `@duhshasana` (only as a car and a fall into dust; never on screen in the death), `@kunti` (card), `@parashurama` (card).

Voices only (no figure, so not in `chars`): `@indra`, `@surya`, `@aswasena`, `@kala`, `@rishis` (group), `@sanjaya` (narrator).

Shalya follows his locked passport: mid-ground and from behind only. Every Shalya line in sc02-sc05, sc11 and sc15 is staged over his shoulder or in back three-quarter profile, so his lines are OFF or partial sync (see open question 1). Arjuna wears the series armour (`cast/arjuna/passport_web.md`) and the diadem Kiriti until E21-11-04, then is `@arjuna_bare` with no cloth band (sai, 2026-11-16).

### Passports needed

- **parashurama**: no folder (validator, 06:22 UTC). Needed for one painted card (sc04) and later S1E05/S4 Karna backstory.
- Voice-only tags with no passport and no figure: **surya**, **indra**, **aswasena**, **kala**, **sanjaya** (narrator), **rishis** (group). They need only a voice note; no sheet.
- Existing passports used as they are: bhima, duhshasana, yudhishthira, duryodhana, kunti.

## Worlds used

- `/Game/Kurukshetra/L_Kurukshetra` (KRK) for every scene: the red-earth ring, the open field, and the **war camps** sub-level (CMP, `CMPP_` / `CMP3D_` per `world/concepts_nb3`) for Duryodhana's tent (sc02) and Yudhishthira's tent (sc06-sc07).

### Worlds needed (new sets inside L_Kurukshetra)

- **River bend at dawn** (sc01): reuse the story_scene_01 key frames and river plate; the river is left unnamed, as in that plan.
- **Yudhishthira's tent interior** (CMP): a low bed, door cloth, weapons stand.
- **Duryodhana's red war tent interior** (CMP, `SM_krk_war_tent_red`).
- **Karna's chariot** with the gold elephant's-rope standard: built for the teaser layout but **not in the master register**; register it before shot assembly (E21 uses `SM_krk_rank_chariot` as the stand-in id).
- **Painted story cards** (PLAN-091) for the crow and swan, Rama's curse, the homa calf, Kunti's promise, Bhima's memory and Krishna's reminder.

## 9:16 Shorts plan

| Short | Scenes / shots | Why |
|---|---|---|
| 1 "Suryaputra" | sc01 | Already planned as Short 1 (NEXT_TASKS, decision C); the episode reuses it. |
| 2 "The Anjalika" | sc09-sc14 teaser cut | The teaser itself (Short 2); the episode anchors extend it. |
| 3 "Jackal and Lion" | sc03 (E21-03-02, -03) | The best quarrel lines, 30 s. |
| 4 "The King Spared" | sc05 (E21-05-03, -04, -05) | The touch, Kunti's promise, "Karna will never slay one like you"; 50 s. |
| 5 "Give Thy Gandiva" | sc06-04 + sc07-05 | Sword drawn, then the embrace; 30 s. |
| 6 "Partha, Wait" | sc12-04, sc12-05, sc13-01 | The wheel, the plea, Krishna's answer; 63 s. |
| 7 "I Give" | sc15-01, sc15-05 | The epitaph over the last light; 36 s. |

sc08 (Bhima) is not released as a Short on its own: out of context the restraint reads as hiding, and the platform context is a death scene.

## Open questions for sai

1. **Shalya's close-ups.** His locked passport says mid-ground and from behind only. This episode gives him about 15 lines (sc02-sc05, sc11, sc15). We staged all of them over the shoulder or in back three-quarter. Do you want a close-up-capable Shalya (needs your unlock of his passport), or keep the restraint?
2. **Karna's horses.** Ganguli names them white (Krishna at 10822-10825: "White steeds are yoked unto it"). The passport keeps dun so the teams read apart. Keep dun for the episode too?
3. **Bhima's face in sc08.** Ganguli has him "bathed in blood" (10536-10544). We show pale gold dust only, no blood anywhere, and never the act (your brief). OK, or show nothing of his face after the leap?
4. **Ashvatthama's peace plea** (11225-11240, "Fie on war!", 11227) is cut for time. It is a strong 15 s beat before the duel; add it to sc09 by taking 15 s from sc10?
5. **Arjuna's diadem.** Ganguli keeps calling him "diadem-decked" after the crown falls (12054, 12069, 12106, 12109). We stay bare-headed from A14, as you decided. Confirm.
6. **sc14 ending vs sc15 conchs.** We keep the teaser's quiet ending (A22) and place the canon conch blast of Krishna and Arjuna in sc15-04, where Ganguli's C094 repeats it (12546-12556). OK?
7. **Kunti card (sc05).** Ganguli here says only "He then remembered the words of Kunti" (5899). We show a painted card of the promise (B05 17461-17468). Keep the card, or keep his face only?
