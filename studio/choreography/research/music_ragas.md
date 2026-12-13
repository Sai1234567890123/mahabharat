# Music research: instruments, raga, tala and free recordings

For: A. "The Mace Duel" (S6E22 sc10, 90 s) and B. "Brihannala's Lesson" (S4E15 sc03, 75 s).
Checked on 2026-12-13. Candidate list: `studio/choreography/music/candidates.csv`.

## 1. What the repo already fixes

- **S6E22 sc10 (`studio/episodes/s6e22_the_mace/sound_cues.md`):** "Taiko-like war drums (FS-561075 / FS-632099) only between exchanges; every clash plays dry." Celestial shimmer (FS-875778, FS-436421) under the first flower shower. No dialogue. Global rules: **no gore in sound** (no bone cracks, flesh hits or blood sounds; mace-on-mace and mace-on-armour are fine), and the same shimmer layer is used for both flower showers (sc10-06 lighter).
- **S4E15 sc03 (`studio/episodes/s4e15_the_year_in_disguise/sound_cues.md`):** "Tabla theka with ankle bells for the lesson (FS-754070) ... the tabla stops dead when Kichaka sees her; a low drone (FS-473854)." Girls' laughter FS-678668.
- **Canon (Ganguli):** Arjuna "began giving lessons in singing and instrumental music to the daughter of Virata, her friends, and her waiting-maids" (B04-virata.txt 960-962). Before the duel "all the points of the compass were filled with the blare of conchs and the loud peals of drums and the leonine roars of heroes" (B09-shalya.txt 7386-7387). When Bhima falls, "a loud uproar was then heard in the welkin, made by the denizens of heaven and the Apsaras. A floral shower ... fell" (7710-7712).
- **Already licensed in `studio/refs/asset-catalogue/freesound_picks.csv`** (licences as recorded there): drums FS-561075 Taiko Drums (CC-BY 4.0), FS-632099 war_drums (CC0), FS-241249 solemn drum ruffle (CC0), FS-248150 Deepest Boom (CC-BY 4.0), FS-738146/738147 duggi (CC0); tabla FS-754070 kehrwa theka (CC-BY 4.0), FS-130422/130408 single tabla strokes (CC0), FS-161916/161915 bandish recordings (CC-BY 4.0); conch FS-78974, FS-570665, FS-570664 (CC0), FS-550446 damaru and conch (CC-BY 3.0); bells/drones FS-436421 singing bowl (CC-BY 4.0), FS-671260 bell (CC-BY 4.0), FS-266414 bowed cymbal drone (CC0), FS-473854 bowed drone (CC0); sarangi FS-532428 (CC-BY 4.0); claps are crowd applause only (FS-189841 etc.), so **teacher palm-claps must be recorded or Foley'd**. **Gaps:** no vina/veena, no venu (bamboo flute), no tanpura, no mridangam, no ankle bells (ghungroo) or small cymbals in the catalogue.

## 2. Instruments of the epic and the Natya Shastra

The Natya Shastra groups instruments into four kinds (together the *kutapa*): **tata** (strings: vina, vipanci), **sushira** (wind: venu/vamsha flute, shankha conch), **avanaddha** (skin drums: mridanga as the main drum, panava, dardura, bheri, damaru) and **ghana** (solid, struck: tala/kamsyatala cymbals, ghanta bells), the cymbals said to add colour (*rakti*) to a percussion band ([wisdomlib, Musical instruments in Sanskrit literature](https://www.wisdomlib.org/history/essay/musical-instruments-in-sanskrit-literature/d/doc1527926.html); overview: [Natya Shastra, Wikipedia](https://www.wikipedia.org/wiki/Natyasastra)). Pushkara is the Natya Shastra's name for the three-faced mridanga set, and dundubhi is the big war kettle drum of the epics; the source above does not cover those two, so treat them as uncited here and check them against Ganguli before any on-screen naming.

Mapping for the two scenes:

| Kind | Dance hall (court, teaching) | Duel field (war) |
|---|---|---|
| tata | vina melody (the teacher's instrument) | none |
| sushira | venu flute answering phrases | shankha conch at the approach only |
| avanaddha | mridanga (a mridangam stands in) carries the tala | bheri / dundubhi: big low drums (taiko as stand-in) |
| ghana | small tala cymbals and ankle bells mark the beats | one bowed-cymbal drone; bell/bowl shimmer for the heavens |

## 3. Tala: an 8-beat cycle at 96 BPM

**Adi tala** has eight aksharas (beats); its full name is chaturasra-nade chaturasra-jati triputa tala ([Adi tala, Wikipedia](https://en.wikipedia.org/wiki/Adi_tala)). It is grouped 4 + 2 + 2: one laghu (beats 1-4) and two drutams (5-6, 7-8) ([Artium Academy, Adi tala](https://artiumacademy.com/music-theory/carnatic-classical/talas/adi-tala)). The hand pattern ([Darbar, Carnatic rhythms 101](https://www.darbar.org/articles/carnatic)):

| Beat | Part | Hand action | Time in cycle at 96 BPM |
|---|---|---|---|
| 1 (sam) | laghu | clap: palm down on the thigh or palm | 0.000 s |
| 2 | laghu | touch little finger | 0.625 s |
| 3 | laghu | touch ring finger | 1.250 s |
| 4 | laghu | touch middle finger | 1.875 s |
| 5 | drutam 1 | clap | 2.500 s |
| 6 | drutam 1 | wave: turn the hand over, back of hand | 3.125 s |
| 7 | drutam 2 | clap | 3.750 s |
| 8 | drutam 2 | wave | 4.375 s |

At 96 BPM one beat is 0.625 s, so one cycle is exactly 5.0 s and the brief's sam times (0, 5, ... 70 s) hold. Audible claps fall on 1, 5 and 7 (t = 0, 2.5, 3.75 s into each cycle). For Brihannala's D1 time-keeping: claps on 1/5/7, visible finger counts and waves on the rest, recited syllables (*tha ka dhi mi*, *tha ka ja nu*) on each beat. The "double speed" from 40 s (D3) is 2 syllables per beat (8 per half-cycle), same claps. Kehrwa, the Hindustani 8-beat cycle, is what FS-754070 plays, so it fits the grid once stretched to 96 BPM.

## 4. Raga choice

Note: named ragas are many centuries younger than the epic; the Natya Shastra worked with jatis and gramas. Using a raga is creative licence, which suits a scene already marked "dramatised".

**(a) Dance lesson, daytime, joyful: Hamsadhwani** (first choice). Five notes S R2 G3 P N3, no Ma or Dha; mood "unclouded joy, auspiciousness and devotional enthusiasm"; used as an opening item "to invoke good beginnings" ([Shankar Mahadevan Academy, Hamsadhwani](https://shankarmahadevanacademy.com/raga/hamsadhwani/)). It suits the invocation (D1) and a teaching phrase that pupils can echo. The source calls it "broadly an evening raga" but "anytime" in practice. **Alternative for a strict morning lesson: Bilaval** (all natural notes, C-major-like, 6-9 am, "bright and positive mood" ([MeetKalakar, Bilaval](https://meetkalakar.com/Artipedia/Bilaval))). Hamsadhwani is a child of the same parent scale (Dheerasankarabharanam), so the composer can start in Hamsadhwani and open into the full scale for the D4 climax without a clash.

**(b) Grim duel: percussion only, plus drone.** The episode already rules melody out (drums only between exchanges, clashes dry), and canon gives conchs, drums and roars, not melody. A melody would also sweeten a scene that should feel heavy. Recommendation: no raga; a low Sa-Pa drone (tanpura pitched down, or FS-266414 bowed cymbal) under B2-B3; drums enter only in the gaps between the fixed hits (9.0, 38.0, 50.0, 51.0, 53.5, 63.0, 68.0, 71.5, 74.0, 78.0 s), never on them. If the director later wants one melodic colour for B6 (Bhima down, heavens cry out from 81 s), use a karuna (pathos) raga such as **Todi** ("sorrowful devotion") or, for a heroic turn when Bhima rises at 88 s, **Kalyani** ("heroic grandeur") ([raga-bhava list, personal site, low authority](https://sriramreddydwarampudi.github.io/%F0%9F%8E%B5Music_is_an_aid/raagas)); have the composer confirm.

## 5. Free music sources and licences

| Source | Finding | Verdict |
|---|---|---|
| Freesound | Licence is per sound and shown on each page. Verified on page: FS-153262 Tanpura 10 (CC0), FS-155491 Electronic Tanpura 2 (CC-BY 4.0), FS-754070 tabla kehrwa (CC-BY 4.0), FS-223594 Carnatic varnam in Sahana, Adi tala (CC-BY 3.0), FS-632099 (CC0), FS-561075 (CC-BY 4.0), FS-570665 conch (CC0). | Use, per item |
| Musopen | FAQ: aims to be a public domain library, but "cannot guarantee that any music uploaded by its users is, in fact, in the public domain"; recordings need separate checking ([Musopen FAQ](https://musopen.org:443/faq/)). Western classical only. | Not a candidate (no CC0/CC-BY shown, wrong idiom) |
| Pixabay Music | Own "Content License", not CC0 or CC-BY: free use, no attribution, but no standalone sale or distribution, plus trademark and misleading-use limits ([Pixabay licence summary](https://pixabay.com/pt/service/license)); YouTube Content ID claims on Pixabay tracks are reported ([Mubert blog](https://mubert.com/blog/pixabay-music-licence-content-id-claims)). | Excluded by repo rule |
| Free Music Archive, ccMixter, Internet Archive, Wikimedia Commons | Not verified this pass (the Commons file page tried did not load). Licences there vary per item, often NC or SA. | Check each item page before use |

**Excluded (never candidates):**

| Item | URL | Reason |
|---|---|---|
| CompMusic IITM mridangam stroke dataset (packs by akshaylaya, e.g. FS-229575, FS-227275) | https://freesound.org/s/229575 | CC BY-NC 3.0 (NonCommercial) |
| Pixabay Music tracks | https://pixabay.com/pt/service/license | Pixabay Content License, not CC0/CC-BY |
| Musopen recordings | https://musopen.org:443/faq/ | Public domain claim not guaranteed; not CC0/CC-BY as shown |
| Freesound 416606 (tanpura snippets) | https://freesound.org/people/luckylittleraven/sounds/416606/ | Licence not readable on the fetched page; unverified |
| Freesound 177474 VandeMatram (sarangi) | https://freesound.org/s/177474 | Licence CC-BY 4.0 is fine, but excluded for fit: a modern patriotic song in a Dvapara-yuga court |
| AI "royalty-free" libraries (ElevenLabs, Suno) | https://elevenlabs.io/music/indian-classical | Own terms, not CC0/CC-BY |

## 6. Recommendation

1. **Commission an original score** (recommended) from a composer working in Carnatic idiom, delivered as stems: drone, vina, venu, mridangam, cymbals/ankle bells, recited syllables (*konnakol*) for the dance; drum stems and a drone stem for the duel. Rights: work for hire or CC-BY-compatible licence so it can sit in a public repo's credits. Free recordings stay **temp only** (for animatic timing) except the CC0/CC-BY SFX layers the episode specs already name.
2. **Dance palette:** Hamsadhwani (opening into Bilaval/Shankarabharanam scale at D4), Adi tala at 96 BPM, 15 cycles; tanpura drone, vina lead, venu answers, mridangam, tala cymbals and ankle bells; teacher's live palm claps on beats 1, 5, 7. Temp: FS-153262 drone + FS-754070 kehrwa stretched to 96 BPM + FS-130422/130408 strokes for sam accents.
3. **Duel palette:** no raga. Conch at the approach (FS-570665), low drone, big drums only between hits (FS-632099, FS-561075, FS-241249), dry clashes, shimmer (FS-875778 + FS-436421) from 81 s. Optional Todi/Kalyani colour at 81-90 s only if the director asks.
4. **To do on sai's PC:** download FS-153262 and FS-155491 (new) and add them to `freesound_picks.csv` with credits; record Foley palm-claps and ankle bells (no suitable CC0 item found).

## Summary

- Dance: Hamsadhwani (Bilaval as morning alternative) in Adi tala at 96 BPM; claps on beats 1, 5, 7, finger counts on 2-4, waves on 6 and 8; one cycle = 5.0 s.
- Duel: percussion and drone only, no raga, drums between exchanges and dry clashes, matching the S6E22 sc10 spec and canon (conchs, drums, roars).
- Palette follows the Natya Shastra's four kinds: vina, venu/shankha, mridanga/bheri, tala cymbals/bells.
- 16 CC0/CC-BY candidates in `music/candidates.csv` (7 verified on their own page this pass, 9 from the repo catalogue); NC, Pixabay, Musopen and unverified items excluded.
- Commission an original score; use the free items as temp and for SFX layers only.
