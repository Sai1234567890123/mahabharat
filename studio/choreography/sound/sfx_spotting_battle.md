# SFX spotting: "The Mace Duel" (S6E22 sc10, shots E22-10-01..06), 90 s at 24 fps

Draft for sai's review. Frame 0 = 00:00:00 (tc is mm:ss:ff, 24 fps; the 45.0 s handoff is frame 1080). Hit times follow the shared beat skeleton exactly (clash 9.0, head blow 38.0, hurl 50.0, jump 51.0, chest 53.5, flank 63.0, forehead 68.0, fall 71.5, rise 74.0, knockdown and mail 78.0, flowers from 81.0, rise 88.0). Footfall times are provisional: re-spot them against the locked animation (each footfall is its own row in `sfx_spotting.csv`, so a conform only shifts frames).

Sources: `studio/episodes/s6e22_the_mace/sound_cues.md` (sc10 and the global rules), canon B09-shalya.txt 7564-7721. Every Freesound id below is already in `studio/refs/asset-catalogue/freesound_picks.csv`; every CC-BY one is in `freesound_credits_ccby.csv` and `CREDITS.md`, so the end-credit line already exists. No new downloads.

## Rules this sheet keeps

- **No gore in sound.** No bone cracks, flesh hits, wet or blood sounds anywhere. Every blow is mace on mace or mace on armour/helmet. The coat of mail breaking at 78.0 is metal plates and rings only. Canon says Bhima bled; we neither show nor hear it: his face-wipe at 85.5 is dry cloth.
- **Every clash plays dry** (episode rule): drums only between exchanges.
- **Celestial shimmer** uses the episode's shared ids (FS-875778, FS-436421) so sc10-06 matches sc14-04, lighter here.
- **Bhima is always heavier**: lower pitch, longer tails, a sub layer (FS-810709) under each footfall; Duryodhana is quicker and brighter (he is the more skilful).

## Cue list

Footfalls and other runs are grouped to one row here (all frames listed); the CSV has one row per hit.

| tc | frame | beat | layer | description | freesound_id | licence | notes |
|---|---|---|---|---|---|---|---|
| 00:00:00 | 0 | B1 (E22-10-01) | ambience | Wind bed over Samantapanchaka, runs 0-90 s, gusts follow the drama | FS-726317 + FS-711106 | FS-726317 CC0; FS-711106 CC0 | 726317 looped low; 711106 gusts on cue; never under the 38.0 s drop louder than -30 dB |
| 00:00:00 | 0 | B1 (E22-10-01) | ambience | Watchers ring murmur bed (Pandavas, Balarama, Krishna, kings), runs 0-90 s | FS-766658 | FS-766658 CC0 | duck -8 dB at every clash; hush to near nothing 28.0-30.0 and 38.0-40.5 |
| 00:00:00 | 0 | B1 (E22-10-01) | foley | Leather mace loops and armour creak bed under all movement (both fighters) | FS-791127 | FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | cut small pieces of 791127 to body moves; Bhima larger plates, Duryodhana tighter |
| 00:00:10 to 00:05:14 | 10, 25, 41, 56, 72, 88, 103, 119, 134 | B1 (E22-10-01) | foley | Duryodhana footfall (walk-in from right) x9 (B1 walk-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:00:14 to 00:05:10 | 14, 34, 53, 72, 91, 110, 130 | B1 (E22-10-01) | foley | Bhima footfall (walk-in from left) x7 (B1 walk-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:05:12 | 132 | B1 (E22-10-01) | vo-efforts | Bhima long breath in through the nose before the charge | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: Bhima VO actor, close mic, 1 s; no growl yet |
| 00:05:17 | 137 | B1 (E22-10-01) | vo-efforts | Duryodhana short sharp breath, jaw set | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: Duryodhana VO actor |
| 00:06:00 to 00:08:12 | 144, 153, 161, 170, 179, 187, 196, 204 | B1 (E22-10-01) | foley | Bhima footfall (bull-like charge, sand kicked) x8 (B1 charge-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:06:00 | 144 | B1 (E22-10-01) | foley | Sand scuffs under every charge step, both fighters | FS-571945 + FS-504289 | FS-571945 CC0; FS-504289 CC0 | layer at -6 dB under each charge footfall 6.0-8.7 |
| 00:06:02 to 00:08:16 | 146, 154, 162, 169, 177, 185, 192, 200, 208 | B1 (E22-10-01) | foley | Duryodhana footfall (charge, sand kicked) x9 (B1 charge-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:06:07 | 151 | B1 (E22-10-01) | ambience | Watchers lean in: murmur rises | FS-766658 | FS-766658 CC0 | +4 dB swell 6.3-8.8, then duck |
| 00:07:22 | 190 | B1 (E22-10-01) | sfx | Bhima wind-up whoosh: octagonal steel mace raised overhead | FS-425855 | FS-425855 CC-BY 3.0 (credit: Soundholder; in CREDITS.md) | slow low swing slice, pitched -4 st; 0.6 s |
| 00:08:00 | 192 | B1 (E22-10-01) | sfx | Duryodhana wind-up whoosh: fluted iron mace | FS-827311 | FS-827311 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | pitched -2 st; shorter and brighter than Bhima |
| 00:08:13 | 205 | B1 (E22-10-01) | sfx | Both swing whooshes converge into the clash | FS-777675 + FS-851339 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-851339 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | use the reverse-doppler swing of 777675 timed so its peak lands on 9.00 |
| 00:08:18 | 210 | B1 (E22-10-01) | foley | Both plant front feet, braced | FS-571945 + FS-504381 | FS-571945 CC0; FS-504381 CC0 | sand bite under both feet |
| 00:09:00 | 216 | B1 (E22-10-01) | sfx | FIRST CLASH: mace on mace, sparks | FS-703595 + FS-371353 + FS-699984 | FS-703595 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-371353 CC0; FS-699984 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | HARDEST transient of B1-B2; dry (no music); 699984 ring-out tail 2.5 s |
| 00:09:00 | 216 | B1 (E22-10-01) | sfx | Thunderclap layer on the clash (canon: like two thunderbolts) | FS-732989 | FS-732989 CC-BY 4.0 (credit: -CASK-; in CREDITS.md) | start same frame as clash, crack trimmed so the metal transient leads; tail rolls 3 s |
| 00:09:01 | 217 | B1 (E22-10-01) | sfx | Spark fizz on the clash | DESIGN | n/a (to be recorded/designed: own work, CC0 on release) | DESIGN: 337854 small metal hit granulated to 40 ms grains + high-pass 4 kHz, 0.4 s fizz |
| 00:09:04 | 220 | B1 (E22-10-01) | foley | Duryodhana recoil: feet slide back in sand | FS-504381 | FS-504381 CC0 |  |
| 00:09:06 | 222 | B1 (E22-10-01) | foley | Bhima recoil: heavier slide back in sand | FS-504289 + FS-571945 | FS-504289 CC0; FS-571945 CC0 | longer slide, lower pitch |
| 00:09:07 | 223 | B1 (E22-10-01) | ambience | Watchers gasp | FS-764102 | FS-764102 CC0 |  |
| 00:10:05 | 245 | B1 (E22-10-01) | vo-efforts | Bhima roar after the recoil (canon: loud roar) | FS-265554 | FS-265554 CC0 | pitch -2 st, chest-heavy; or RECORD with Bhima actor |
| 00:10:19 | 259 | B1 (E22-10-01) | vo-efforts | Duryodhana answers with his war cry | FS-621340 | FS-621340 CC0 | dry, no reverb version |
| 00:11:00 to 00:14:05 | 264, 278, 298, 322, 341 | B1 (E22-10-01) | foley | Duryodhana footfall x5 (B1 settle-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:11:05 to 00:13:02 | 269, 288, 314 | B1 (E22-10-01) | foley | Bhima footfall x3 (B1 settle-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:11:12 | 276 | B1 (E22-10-01) | vo-efforts | Both fighters heavy breathing, settling | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: two actors, 3 s each, mouth-open breaths, no groans |
| 00:15:00 | 360 | B2 (E22-10-02) | foley | Circling feet scrape sand between steps | FS-571945 | FS-571945 CC0 | sparse, every 2nd step |
| 00:15:05 to 00:28:07 | 365, 378, 391, 404, 418, 431, 458, 472, 485, 498, 511, 524, 538, 551, 564, 577, 590, 604, 617, 653, 666, 679 | B2 (E22-10-02) | foley | Duryodhana footfall (clockwise circling) x22 (B2 mandala-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:15:10 to 00:28:07 | 370, 386, 403, 420, 437, 454, 470, 487, 523, 540, 557, 574, 595, 612, 629, 646, 662, 679 | B2 (E22-10-02) | foley | Bhima footfall (counter-clockwise circling) x18 (B2 mandala-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:18:12 | 444 | B2 (E22-10-02) | sfx | Duryodhana feint: half swing whoosh | FS-827311 | FS-827311 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | short, cut off at 60 % |
| 00:18:13 | 445 | B2 (E22-10-02) | ambience | Watchers flinch: small gasp | FS-764102 | FS-764102 CC0 | -6 dB, short |
| 00:21:00 | 504 | B2 (E22-10-02) | sfx | Bhima feint: low short whoosh | FS-425855 | FS-425855 CC-BY 3.0 (credit: Soundholder; in CREDITS.md) | pitched -5 st, 0.4 s |
| 00:22:00 | 528 | B2 (E22-10-02) | ambience | Wind gust crosses the ring | FS-711106 | FS-711106 CC0 | gust +6 dB 22.0-24.0 |
| 00:24:00 | 576 | B2 (E22-10-02) | foley | Bhima advance stamp: weight drives into ground | FS-651500 | FS-651500 CC0 | low end only (high-pass off, low-pass 2 kHz), -8 dB; no impact crack |
| 00:26:12 | 636 | B2 (E22-10-02) | foley | Duryodhana feint and spin: sand scuff on the pivot | FS-504381 + FS-571945 | FS-504381 CC0; FS-571945 CC0 |  |
| 00:26:12 | 636 | B2 (E22-10-02) | sfx | Duryodhana spin whoosh | FS-827311 | FS-827311 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | pitched -3 st |
| 00:28:00 | 672 | B2 (E22-10-02) | ambience | Watchers fall silent (tension) | FS-766658 | FS-766658 CC0 | fade murmur to -40 dB by 28.6 |
| 00:28:12 | 684 | B2 (E22-10-02) | vo-efforts | Two breaths only, in the hush | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: Bhima slow, Duryodhana quick |
| 00:30:05 to 00:36:05 | 725, 737, 749, 761, 773, 785, 797, 809, 821, 833, 845, 857, 869 | B3 (E22-10-03) | foley | Duryodhana footfall (quick closing steps) x13 (B3 close-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:30:12 to 00:35:07 | 732, 751, 770, 790, 809, 828, 847 | B3 (E22-10-03) | foley | Bhima footfall (slow, then planted from 36.0) x7 (B3 close-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:36:19 | 883 | B3 (E22-10-03) | sfx | Duryodhana wind-up whoosh for the head blow | FS-425855 | FS-425855 CC-BY 3.0 (credit: Soundholder; in CREDITS.md) | pitched -3 st, longest wind-up so far |
| 00:37:14 | 902 | B3 (E22-10-03) | sfx | Swing whoosh into the head blow | FS-777675 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | peak lands 38.0 |
| 00:37:17 to 00:37:17 | 905 | B3 (E22-10-03) | foley | Duryodhana footfall (lunge plant with the swing) x1 (B3 lunge-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:38:00 | 912 | B3 (E22-10-03) | ambience | THE DROP: music cuts on this frame; all beds duck | SILENCE | n/a (silence) | hold 38.0-40.5: only the 337832 ring decays + wind at -32 dB; Bhima does not move: no footfall, no breath |
| 00:38:00 | 912 | B3 (E22-10-03) | sfx | HEAD BLOW on Bhima: mace on helmet, dull ring | FS-337832 + FS-248150 | FS-337832 CC0; FS-248150 CC-BY 4.0 (credit: hykenfreak; in CREDITS.md) | metal on helmet only, NO crack, NO flesh; 248150 sub boom under it. If the costume has no helmet: 718749 low thump + 248150, still no crack |
| 00:38:14 to 00:38:14 | 926 | B3 (E22-10-03) | foley | Duryodhana footfall (steps back, sand scuff) x1 (B3 recover-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:40:12 | 972 | B3 (E22-10-03) | ambience | Watchers wonder: low astonished murmur grows | FS-764102 + FS-766658 | FS-764102 CC0; FS-766658 CC0 | gasp at -10 dB, then murmur swells to normal by 43.0 |
| 00:41:12 | 996 | B3 (E22-10-03) | vo-efforts | Bhima one slow exhale (unmoved) | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: Bhima actor, nose exhale, very close |
| 00:43:14 to 00:44:05 | 1046, 1061 | B3 (E22-10-03) | foley | Duryodhana footfall (back to guard spot) x2 (B3 reset-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:44:00 | 1056 | B3 (E22-10-03) | foley | Bhima settles into GUARD: knees bend, sand scuff, mail settles | FS-571945 + FS-791127 | FS-571945 CC0; FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) |  |
| 00:45:00 | 1080 | B4 (E22-10-04) | foley | Both in GUARD (handoff frame 1080): leather loops creak once | FS-791127 | FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | tiny, -12 dB |
| 00:45:07 to 00:48:14 | 1087, 1100, 1114, 1127, 1140, 1153, 1166 | B4 (E22-10-04) | foley | Duryodhana footfall x7 (B4 circle-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:45:14 to 00:48:00 | 1094, 1114, 1133, 1152 | B4 (E22-10-04) | foley | Bhima footfall x4 (B4 circle-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:49:02 to 00:49:02 | 1178 | B4 (E22-10-04) | foley | Bhima footfall (braced plant for the whirl) x1 (B4 brace-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:49:05 | 1181 | B4 (E22-10-04) | sfx | Bhima whirls the mace overhead (canon: whirl) | FS-784593 | FS-784593 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | two cycles of the whirl whoosh, pitched -4 st, 49.2-49.9 |
| 00:49:22 to 00:49:22 | 1198 | B4 (E22-10-04) | foley | Bhima footfall (throw step) x1 (B4 throw-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:50:00 | 1200 | B4 (E22-10-04) | sfx | Bhima HURLS the mace | FS-492230 | FS-492230 CC-BY 4.0 (credit: SoundFlakes; in CREDITS.md) | release + effort below |
| 00:50:00 | 1200 | B4 (E22-10-04) | vo-efforts | Bhima throw effort (short bellow) | FS-695383 | FS-695383 CC-BY 4.0 (credit: F.M.Audio; in CREDITS.md) | pitched -3 st or RECORD with Bhima actor |
| 00:50:01 | 1201 | B4 (E22-10-04) | sfx | Mace flight: heavy doppler whoosh past Duryodhana | FS-851339 | FS-851339 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | pan right to left across the cut, 0.9 s |
| 00:50:23 | 1223 | B4 (E22-10-04) | foley | Duryodhana takeoff: sand kick (Kausika jump) | FS-504381 + FS-571945 | FS-504381 CC0; FS-571945 CC0 |  |
| 00:51:00 | 1224 | B4 (E22-10-04) | foley | Duryodhana in the air: cloth and loops whip | FS-503265 + FS-791127 | FS-503265 CC0; FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | trousers rustle cut to a 0.3 s whip |
| 00:51:05 | 1229 | B4 (E22-10-04) | sfx | Hurled mace lands in the dust and skids | FS-651500 + FS-675887 | FS-651500 CC0; FS-675887 CC0 | 651500 ground impact + debris tail; small 248150 optional at -12 dB |
| 00:51:13 to 00:51:13 | 1237 | B4 (E22-10-04) | foley | Duryodhana footfall (two-foot landing) x1 (B4 land-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:51:13 | 1237 | B4 (E22-10-04) | foley | Landing sand spray | FS-571945 | FS-571945 CC0 |  |
| 00:52:00 to 00:52:19 | 1248, 1258, 1267 | B4 (E22-10-04) | foley | Duryodhana footfall x3 (B4 attack-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:52:19 | 1267 | B4 (E22-10-04) | sfx | Duryodhana wind-up whoosh | FS-827311 | FS-827311 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | pitched -2 st |
| 00:53:07 | 1279 | B4 (E22-10-04) | sfx | Swing whoosh into the chest blow | FS-777675 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | peak at 53.5 |
| 00:53:12 | 1284 | B4 (E22-10-04) | sfx | CHEST BLOW on Bhima: mace on breastplate | FS-620355 + FS-403313 + FS-703595 | FS-620355 CC-BY 4.0 (credit: marb7e; in CREDITS.md); FS-403313 CC-BY 4.0 (credit: klankbeeld; in CREDITS.md); FS-703595 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | armour only: plate thud + metal ring; no body hit sound |
| 00:53:17 | 1289 | B4 (E22-10-04) | vo-efforts | Bhima breath knocked out (stupefied), no cry | FS-621416 | FS-621416 CC-BY 4.0 (credit: Pogtavia; in CREDITS.md) | use only the breath part of 621416 (trim any groan), pitched -3 st |
| 00:53:22 to 00:54:14 | 1294, 1310 | B4 (E22-10-04) | foley | Bhima footfall (stagger back, scuff) x2 (B4 stagger-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:54:05 | 1301 | B4 (E22-10-04) | ambience | Watchers groan | FS-764142 | FS-764142 CC0 | use the low groan start, not the booing; -6 dB |
| 00:55:00 to 00:59:05 | 1320, 1334, 1349, 1363, 1378, 1392, 1406, 1421 | B4 (E22-10-04) | foley | Duryodhana footfall x8 (B4 circle2-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 00:56:00 to 00:56:19 | 1344, 1363 | B4 (E22-10-04) | foley | Bhima footfall (walks to his mace) x2 (B4 fetch-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 00:57:12 | 1380 | B4 (E22-10-04) | foley | Bhima lifts his mace from the dust | FS-486295 + FS-675887 | FS-486295 CC0; FS-675887 CC0 | metal haft scrape + dust spill; only if the animation stages the fetch |
| 00:58:05 to 00:59:19 | 1397, 1416, 1435 | B4 (E22-10-04) | foley | Bhima footfall x3 (B4 return-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 01:00:05 to 01:01:12 | 1445, 1459, 1476 | B5 (E22-10-05) | foley | Duryodhana footfall x3 (B5 guard-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:00:10 to 01:02:10 | 1450, 1462, 1474, 1486, 1498 | B5 (E22-10-05) | foley | Bhima footfall (rushes in like an elephant) x5 (B5 rush-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 01:02:10 | 1498 | B5 (E22-10-05) | sfx | Bhima wind-up whoosh | FS-425855 | FS-425855 CC-BY 3.0 (credit: Soundholder; in CREDITS.md) | pitched -4 st |
| 01:02:19 | 1507 | B5 (E22-10-05) | sfx | Swing whoosh into the flank | FS-777675 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | peak at 63.0 |
| 01:03:00 | 1512 | B5 (E22-10-05) | sfx | FLANK BLOW on Duryodhana: mace on side armour | FS-620355 + FS-486295 + FS-703595 | FS-620355 CC-BY 4.0 (credit: marb7e; in CREDITS.md); FS-486295 CC0; FS-703595 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | armour plates + ring; no body sound |
| 01:03:10 | 1522 | B5 (E22-10-05) | foley | Duryodhana drops to his knees in the dust | FS-504289 + FS-675887 + FS-791127 | FS-504289 CC0; FS-675887 CC0; FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | knee plates hit sand, mail settles; no bone sound |
| 01:03:12 | 1524 | B5 (E22-10-05) | ambience | Srinjayas cry out (canon: a loud cry arose) | FS-764054 | FS-764054 CC0 | cheer/cry at -4 dB, 2.5 s |
| 01:04:00 | 1536 | B5 (E22-10-05) | vo-efforts | Duryodhana pained breath, teeth set | FS-621416 | FS-621416 CC-BY 4.0 (credit: Pogtavia; in CREDITS.md) | breath part only, -6 dB |
| 01:04:05 to 01:05:00 | 1541, 1560 | B5 (E22-10-05) | foley | Bhima footfall x2 (B5 retreat-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 01:05:12 | 1572 | B5 (E22-10-05) | foley | Duryodhana pushes up from his knees: sand and mail | FS-571945 + FS-791127 | FS-571945 CC0; FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) |  |
| 01:06:05 to 01:07:07 | 1589, 1603, 1615 | B5 (E22-10-05) | foley | Duryodhana footfall x3 (B5 rise-attack-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:07:10 | 1618 | B5 (E22-10-05) | sfx | Duryodhana wind-up whoosh | FS-827311 | FS-827311 CC-BY 4.0 (credit: Artninja; in CREDITS.md) |  |
| 01:07:19 | 1627 | B5 (E22-10-05) | sfx | Swing whoosh into the forehead blow | FS-777675 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | peak at 68.0 |
| 01:08:00 | 1632 | B5 (E22-10-05) | sfx | FOREHEAD BLOW on Bhima: mace on helmet brow | FS-337856 + FS-699984 | FS-337856 CC0; FS-699984 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | short dull metal + ring; NO crack, NO wet sound (canon blood is not shown or heard) |
| 01:08:12 | 1644 | B5 (E22-10-05) | foley | Bhima absorbs the blow: sand scuff, weight shifts | FS-504289 | FS-504289 CC0 |  |
| 01:09:00 to 01:10:00 | 1656, 1680 | B5 (E22-10-05) | foley | Duryodhana footfall x2 (B5 step-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:09:05 to 01:09:14 | 1661, 1670 | B5 (E22-10-05) | foley | Bhima footfall x2 (B5 brace-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 01:09:19 | 1675 | B5 (E22-10-05) | sfx | Bhima wind-up whoosh | FS-425855 | FS-425855 CC-BY 3.0 (credit: Soundholder; in CREDITS.md) | pitched -4 st, longest of B5 |
| 01:10:17 | 1697 | B5 (E22-10-05) | sfx | Swing whoosh into the felling blow | FS-777675 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | peak at 70.9 |
| 01:10:22 | 1702 | B5 (E22-10-05) | sfx | Bhima's felling blow: mace on Duryodhana's armour (canon: loud as the thunderbolt) | FS-703595 + FS-403313 + FS-151201 | FS-703595 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-403313 CC-BY 4.0 (credit: klankbeeld; in CREDITS.md); FS-151201 CC-BY 4.0 (credit: hokstnator; in CREDITS.md) | 151201 thunder at -10 dB under the metal |
| 01:11:12 | 1716 | B5 (E22-10-05) | sfx | Duryodhana falls like an uprooted sala tree: slow fall begins, groan of wood | DESIGN | n/a (to be recorded/designed: own work, CC0 on release) | DESIGN: 141580 creak pitched -12 st, 0.5 s, very low (-18 dB): a tree-groan colour, not a body sound |
| 01:11:22 | 1726 | B5 (E22-10-05) | foley | Body fall into dust (armoured) | FS-792414 + FS-651500 + FS-675887 | FS-792414 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-651500 CC0; FS-675887 CC0 | 792414 trimmed to the body-fall/armour crash part only (no punches); dust settles 1.5 s |
| 01:12:00 | 1728 | B5 (E22-10-05) | ambience | Watchers roar | FS-764054 + FS-675058 | FS-764054 CC0; FS-675058 CC0 |  |
| 01:14:00 | 1776 | B5 (E22-10-05) | foley | Sand pours off his armour as he rises | FS-675887 + FS-791127 | FS-675887 CC0; FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md) |  |
| 01:14:00 | 1776 | B5 (E22-10-05) | vo-efforts | Duryodhana rises like an elephant from a lake: huge breath and a rising growl | FS-621340 | FS-621340 CC0 | low half of the war cry, pitched -3 st; or RECORD |
| 01:14:14 to 01:14:14 | 1790 | B5 (E22-10-05) | foley | Duryodhana footfall (stands) x1 (B5 stand-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:15:05 to 01:17:00 | 1805, 1819, 1834, 1848 | B6 (E22-10-06) | foley | Duryodhana footfall x4 (B6 attack-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:15:12 to 01:17:02 | 1812, 1831, 1850 | B6 (E22-10-06) | foley | Bhima footfall x3 (B6 close-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 01:16:19 | 1843 | B6 (E22-10-06) | sfx | Duryodhana wind-up whoosh (biggest of the duel) | FS-425855 + FS-827311 | FS-425855 CC-BY 3.0 (credit: Soundholder; in CREDITS.md); FS-827311 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | 425855 at -3 st and 827311 at -2 st stacked |
| 01:17:12 to 01:17:12 | 1860 | B6 (E22-10-06) | foley | Duryodhana footfall (plants for the blow) x1 (B6 plant-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:17:14 | 1862 | B6 (E22-10-06) | sfx | Swing whoosh into the knockdown | FS-777675 | FS-777675 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | peak at 78.0 |
| 01:18:00 | 1872 | B6 (E22-10-06) | sfx | KNOCKDOWN BLOW on Bhima: mace on armour | FS-703595 + FS-620355 | FS-703595 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-620355 CC-BY 4.0 (credit: marb7e; in CREDITS.md) | metal and plates only |
| 01:18:01 | 1873 | B6 (E22-10-06) | sfx | COAT OF MAIL BREAKS: plates split | FS-492237 | FS-492237 CC-BY 4.0 (credit: SoundFlakes; in CREDITS.md) | plate break; metal only, never flesh |
| 01:18:02 | 1874 | B6 (E22-10-06) | sfx | Mail rings and small plates scatter and tinkle onto the ground | FS-481924 + FS-486295 | FS-481924 CC0; FS-486295 CC0 | 481924 chain rattle cut short + 486295 plates clattering, 78.1-79.4 |
| 01:18:07 | 1879 | B6 (E22-10-06) | foley | Bhima falls into the dust | FS-792414 + FS-651500 + FS-675887 | FS-792414 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-651500 CC0; FS-675887 CC0 | armoured body fall, dust cloud |
| 01:18:14 | 1886 | B6 (E22-10-06) | sfx | Last loose rings tinkle in the settling dust | DESIGN | n/a (to be recorded/designed: own work, CC0 on release) | DESIGN: 337854 + 337848 pitched up 5-9 st, 4 single tinkles 78.6-79.6 |
| 01:19:00 | 1896 | B6 (E22-10-06) | vo-efforts | Duryodhana's leonine roar (canon line 146) | FS-265554 + FS-621340 | FS-265554 CC0; FS-621340 CC0 | 265554 lead, 621340 for the tail; the loudest voice in the duel |
| 01:19:05 | 1901 | B6 (E22-10-06) | ambience | Watchers: Pandava side groan, Kaurava-leaning kings shout | FS-764142 + FS-764054 | FS-764142 CC0; FS-764054 CC0 | both at -8 dB, crossfade |
| 01:20:12 to 01:21:07 | 1932, 1951 | B6 (E22-10-06) | foley | Duryodhana footfall x2 (B6 step-back-D) | FS-836025 + FS-545511 | FS-836025 CC0; FS-545511 CC0 | lighter, quicker: 836025 or 545511 alternating; no sub layer |
| 01:21:00 | 1944 | B6 (E22-10-06) | ambience | Apsaras and the denizens of heaven cry out (uproar in the welkin) | FS-789290 | FS-789290 CC-BY 4.0 (credit: Matio888; in CREDITS.md) | choir layer only, from the choir passage, high-passed 300 Hz, far reverb, -16 dB; or DESIGN from 607205 if 789290 fights the score |
| 01:21:00 | 1944 | B6 (E22-10-06) | sfx | Celestial shimmer: flower shower begins (lighter than sc14-04) | FS-875778 + FS-436421 | FS-875778 CC0; FS-436421 CC-BY 4.0 (credit: Glen_Hoban; in CREDITS.md) | same shimmer ids as the episode; fade in over 1.5 s to -14 dB relative to music |
| 01:21:12 | 1956 | B6 (E22-10-06) | foley | Petals landing softly on dust and armour | DESIGN | n/a (to be recorded/designed: own work, CC0 on release) | DESIGN: tiny paper/petal drops recorded on a cloth (RECORD on sai's PC), 10-15 soft ticks 81.5-88 |
| 01:23:00 | 1992 | B6 (E22-10-06) | ambience | Wind turns sweet (the fragrance) | FS-726317 | FS-726317 CC0 | lift 2 dB, low-pass 6 kHz |
| 01:25:12 | 2052 | B6 (E22-10-06) | foley | Bhima wipes his face with his hand and cloth | FS-503265 | FS-503265 CC0 | dry cloth, no wet sound (canon blood not shown or heard) |
| 01:25:19 | 2059 | B6 (E22-10-06) | vo-efforts | Bhima breath, slow, through the teeth | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: Bhima actor |
| 01:27:00 | 2088 | B6 (E22-10-06) | foley | Bhima pushes up from the ground: sand and broken mail | FS-571945 + FS-791127 + FS-481924 | FS-571945 CC0; FS-791127 CC-BY 4.0 (credit: Artninja; in CREDITS.md); FS-481924 CC0 | 481924 very low: a few loose rings |
| 01:28:00 to 01:28:14 | 2112, 2126 | B6 (E22-10-06) | foley | Bhima footfall (rises and plants) x2 (B6 rise-B) | FS-637550 + FS-810709 | FS-637550 CC0; FS-810709 CC-BY 4.0 (credit: Artninja; in CREDITS.md) | heavy: 637550 pitched -3 st + 810709 sub thump at -10 dB; Bhima always lower and longer than Duryodhana |
| 01:28:00 | 2112 | B6 (E22-10-06) | vo-efforts | Bhima rising breath (resolve) | RECORD | n/a (to be recorded/designed: own work, CC0 on release) | RECORD: Bhima actor, rising inhale, no roar (keep the roar for sc11) |
| 01:29:12 | 2148 | B6 (E22-10-06) | ambience | Out: wind + shimmer tail to the cut at 90.0 | FS-726317 + FS-875778 | FS-726317 CC0; FS-875778 CC0 | no hard out; tails cross the cut into sc11 |
## Mix notes (battle)

Levels are relative to the music bus at 0 dB (the score's loudest drum passage).

- **Clashes and blows:** the loudest things in the scene, +3 dB over music; music is fully out at every clash (dry), back in only between exchanges. Peak limit -1 dBTP.
- **Thunderclap at 9.0:** -2 dB under the metal; the metal transient leads by about 10 ms (trim the crack's front), the thunder carries the tail for 3 s.
- **Whooshes:** -6 dB; wind-ups longer and lower for Bhima.
- **Footfalls:** -12 dB (Bhima's sub layer another -10 dB under his step); sand scuffs -18 dB.
- **Roars:** Bhima at 10.2 -3 dB; Duryodhana's leonine roar at 79.0 is the loudest voice in the duel (0 dB).
- **Watchers:** murmur bed -24 dB, reactions -10 to -6 dB, always ducked 8 dB under a clash.
- **Wind bed:** -28 dB throughout, gusts to -22 dB.
- **Where silence lands:**
  1. 28.0-30.0: the ring hushes before B3; only two breaths and the wind.
  2. **38.0-40.5: the drop.** The head blow lands, music cuts on frame 912, and nothing is left but the helmet ring decaying and wind at -32 dB. Bhima does not move, so there is no footfall or breath until 41.5. The watchers' wonder comes back at 40.5.
  3. 51.0-51.2: a tiny breath of air while Duryodhana is in the air, before the hurled mace hits the ground.
  4. 78.6-81.0: after the mail breaks, only loose rings tinkle and the roar; the shimmer fades in from 81.0 to -14 dB under the music.
- **Reverb:** open ground, short slap from the watchers' ring only (about 60 ms pre-delay, 0.8 s tail, -20 dB wet). No hall reverb.

## Freesound ids used (battle)

| Freesound id | name | author | licence | credit needed | uses |
|---|---|---|---|---|---|
| FS-836025 | Steps on dirt | HarmonicMess | CC0 | no | 97 |
| FS-545511 | Steps - Dirt.wav | kr-sound | CC0 | no | 97 |
| FS-637550 | footsteps shoes dirt walk.flac | kyles | CC0 | no | 70 |
| FS-810709 | custom_monster_footstep_sound_Super_Shredder_variant_0113202 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 70 |
| FS-571945 | Footsteps_Sand_1 | Joao_Janz | CC0 | no | 10 |
| FS-791127 | Armor_plates_clanking_sounds_03062025 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 8 |
| FS-777675 | custom_leo_heavy_sword_swing_reverse_doppler_ringouts_sounds | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 7 |
| FS-425855 | swipes and whooshes boompole low slow and long swings stereo | Soundholder | CC-BY 3.0 | yes (listed in CREDITS.md) | 6 |
| FS-827311 | stick_or_cane_whoosh_sound_09222025 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 6 |
| FS-675887 | S09-17 Mountain climbing; much dirt debris & clothing rustle | craigsmith | CC0 | no | 6 |
| FS-703595 | heavy_hard_metal_resonant_impact.wav | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 5 |
| FS-766658 | murmuring | blaastaal | CC0 | no | 4 |
| FS-504289 | Boots Dirt Foot Slide  2_6 | Joao_Janz | CC0 | no | 4 |
| FS-504381 | Boots Gravel Feet Slide  1_7 | Joao_Janz | CC0 | no | 4 |
| FS-651500 | DCA Heavy Ground Attack.aif | darcyadam | CC0 | no | 4 |
| FS-726317 | wind 6 | ZIP.Creates | CC0 | no | 3 |
| FS-764102 | CRWDReac_Crowd Gasping In Surprise, Voiced 02_ShaneVincent_G | ShangusBurger | CC0 | no | 3 |
| FS-621340 | Male Yelling out a War Cry 3 - WITHOUT reverb.wav | WelvynZPorterSamples | CC0 | no | 3 |
| FS-620355 | Whoosh+Sword_Hit Armor.wav | marb7e | CC-BY 4.0 | yes (listed in CREDITS.md) | 3 |
| FS-486295 | R27-37-Metal Clanks and Hits.wav | craigsmith | CC0 | no | 3 |
| FS-764054 | CRWDCele_Large Crowd, Unison Surprise, Cheering_ShaneVincent | ShangusBurger | CC0 | no | 3 |
| FS-711106 | Wind on bushes with muffled gust of wind, twig branch, close | felix.blume | CC0 | no | 2 |
| FS-851339 | heavy_whoosh_sword_clash_attack_04192026 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 2 |
| FS-699984 | heavy_sword_hit_w_ringout_01142023.mp3 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 2 |
| FS-265554 | Studio roar | AugustSandberg | CC0 | no | 2 |
| FS-503265 | walking_forest_dirt_track_foley_trousers_rustle.wav | nickmaysoundmusic | CC0 | no | 2 |
| FS-403313 | Bump against metal plate 03 170704_1197.wav | klankbeeld | CC-BY 4.0 | yes (listed in CREDITS.md) | 2 |
| FS-621416 | Hurt01.mp3 | Pogtavia | CC-BY 4.0 | yes (listed in CREDITS.md) | 2 |
| FS-764142 | CRWDAngr_Booing, Angry_ShaneVincent_GSC24_MSDEC-MKH435-Spiri | ShangusBurger | CC0 | no | 2 |
| FS-792414 | custom_TMNT_2012_style_body_fall_and_crash_03142025 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 2 |
| FS-481924 | R26-19-Foley Chains.wav | craigsmith | CC0 | no | 2 |
| FS-875778 | Voices from Your Soul – Ethereal Ambient Soundscape with Bre | bassimat | CC0 | no | 2 |
| FS-371353 | Iron Hits.wav | Mrthenoronha | CC0 | no | 1 |
| FS-732989 | Huge Thunder Crack [MS] with declipper | -CASK- | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-337832 | long-metal-hit-01.wav | newagesoup | CC0 | no | 1 |
| FS-248150 | Deepest Boom Yet | hykenfreak | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-784593 | chain_swing_sounds_and_whooshes_01092025 | Artninja | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-492230 | Bludgeon Throwing.wav | SoundFlakes | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-695383 | Male Attack Grunt 8.wav | F.M.Audio | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-337856 | med-metal-hit-07.wav | newagesoup | CC0 | no | 1 |
| FS-151201 | balfron thunder M.wav | hokstnator | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-675058 | S06-14 Large group of men cheer clap and whistle; then boo;  | craigsmith | CC0 | no | 1 |
| FS-492237 | Shield Breaking With Bludgeon.wav | SoundFlakes | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-789290 | Epic Soundtrack with Choir and Strings for Video Games | Matio888 | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
| FS-436421 | SingingBowl_#84.mp3 | Glen_Hoban | CC-BY 4.0 | yes (listed in CREDITS.md) | 1 |
## Gaps (RECORD / DESIGN)

- **RECORD:** all breaths and efforts for Bhima and Duryodhana (5.5, 5.7, 11.5, 28.5, 41.5, 85.8, 88.0); optional replacement roars with the VO actors. Close mic, dry, no groans of pain.
- **DESIGN:** spark fizz at 9.04 (granulated FS-337854); sala-tree wood groan at 71.5 (FS-141580 pitched -12 st); loose-ring tinkles 78.6 (FS-337854 + FS-337848 pitched up); petals landing 81.5-88 (record paper or petals dropped on cloth).
- The helmet at 38.0 and 68.0 assumes helmets in the costume design. If there is none, use FS-718749 (low thump) + FS-248150 instead, still no crack.
