# Score plan: cue sheet and temp score for the two choreography sequences

Covers sequence A, "The Mace Duel" (S6E22 sc10, 90 s), and sequence B, "Brihannala's Lesson" (S4E15 sc03, expanded shot E15-03-01, 75 s). Both run at 24 fps. Timecodes are `mm:ss.ff`, where `ff` is the frame (00-23) inside the second.

**The final score has to be original.** It will be composed and recorded for the series. The generated tracks listed below are temp only. They lock timing for the animators, the animatic and the edit, and must be replaced before release. Do not put any commercial or film recording under the animatic, not even as temp.

- Temp generator: `studio/choreography/music/gen_temp_score.py` (numpy + stdlib only; it uses no samples and downloads nothing). Run `python3 gen_temp_score.py [out_dir]`.
- Temp audio: `/mnt/project-files/choreography/audio/score/` holds `battle_temp.wav` (90.0 s), `dance_temp.wav` (75.0 s) and `dance_click.wav` (75.0 s). All three are 48 kHz, 16-bit stereo. The audio is original generated material, CC0 by the author's choice. See README.txt in that folder.
- Sources this plan follows: `studio/episodes/s6e22_the_mace/sound_cues.md` (global rules and sc10) and `studio/episodes/s4e15_the_year_in_disguise/sound_cues.md` (sc03).

## Rules carried over from the episode sound cues

1. **No gore in sound.** There are no bone cracks, flesh hits or blood sounds anywhere. Mace-on-mace and mace-on-armour hits are allowed. The music never "sweetens" a body hit either. Every hit point below is dry.
2. **Two hard silences in S6E22.** The episode's only two cuts to total silence are sc02-04 (the water seals over Duryodhana) and sc11-05 (the black frame of the thigh blow). Sc10 therefore has no total silence. When the music drops out in sc10, ambience, crowd, Foley and SFX carry on. That keeps the two real silences special.
3. **Sc10 music only between exchanges.** War drums play between the exchanges, and every clash plays dry (music out, SFX alone).
4. **Celestial shimmer.** The same soft chorus and bowl/bell layer sits under both flower showers. In sc10-06 it is the lighter version; the full version is in sc14-04. The temp track has its own synthesised version; the edit's register picks are FS-875778 and FS-436421.
5. **Sc03 lesson.** The episode cue asks for a "tabla theka with ankle bells". The expanded lesson keeps that colour, but the brief fixes an 8-beat Adi-tala-like grid. Mridangam or tabla both work, and ankle bells should be kept in the final mix. The episode's later "tabla stops dead when Kichaka sees her" happens after this shot and is not part of this cue.

## A. The Mace Duel (S6E22 sc10), 90 s

**Palette:** large war drums (nagara and dundubhi, taiko-weight), conch (shankh), metal (bowed and struck cymbal or gong), a low tanpura-style drone on C with a sub-octave, and the celestial shimmer (soft chorus, small bells and a bowl) for the flowers. There is no melody instrument, because the drums, the conch and the drone carry the scene.
**Mode:** the drone stays on Sa (temp: C, 130.8 Hz, with the sub on 65.4 Hz). The conch sits around B-flat to A-flat, against the drone, for friction. If the composer wants a raga colour, use a dark, heavy one, such as **Todi** (Carnatic Hanumatodi or Hindustani Miyan ki Todi, with flat re, ga and dha), only in drone inflections and the conch's bend, never as a tune.
**Tala:** the circling uses a 7-beat **Misra Chapu** feel (3+2+2) at 84 BPM, so one cycle is 5.0 s, which keeps it uneven and prowling. The exchanges drive in straight 8ths at 120 BPM.
**Dynamics:** the score builds in waves. It is loudest just before each clash and then cut off. The peaks are 00:08 (first clash), 01:11 (before the fall) and 01:28 (the rise).

### Hit points (music DRY: out from 0.35 s before to 0.6 s after)

| Hit | Time | Dry window | Note |
|---|---|---|---|
| First mace clash, thunderclap and sparks | 00:09.00 | 00:08.16 - 00:09.14 | the loudest roll in the scene cuts out right before it |
| Duryodhana's blow to Bhima's head | 00:38.00 | 00:37.16 - 00:38.14 | after it, no drums until 00:45 |
| Bhima hurls his mace | 00:50.00 | 00:49.16 - 00:50.14 | |
| Kausika jump (Duryodhana leaps aside) | 00:51.00 | not dry | a high nagara flam that lifts with the jump; it is not a clash |
| Duryodhana strikes Bhima's chest | 00:53.12 | 00:53.04 - 00:54.02 | |
| Bhima strikes Duryodhana's flank | 01:03.00 | 01:02.16 - 01:03.14 | |
| Duryodhana strikes Bhima's forehead | 01:08.00 | 01:07.16 - 01:08.14 | |
| Duryodhana falls "like an uprooted sala tree" | 01:11.12 | 01:11.04 - 01:12.02 | the earth boom is SFX (FS-248150), not music |
| Duryodhana rises "like an elephant from a lake" | 01:14.00 | not dry | conch and war drum boom |
| Bhima knocked down, his mail breaks | 01:18.00 | 01:17.16 - 01:18.14 | the mail break is SFX (FS-492237) |
| Flowers fall, Apsaras cry out | from 01:21.00 | not dry | celestial shimmer |
| Bhima wipes his face and rises | 01:28.00 | not dry | boom and a short conch |

### Cue sheet

| Cue | In | Out | Shot | Music | Dynamics |
|---|---|---|---|---|---|
| 1M1 "Approach" | 00:00.00 | 00:08.16 | E22-10-01 | The drone fades in. Single dundubhi "heartbeat" booms start at 00:01.00 and speed up (about 1.25 s down to 0.32 s apart). A conch call swells from 00:01.05 to about 00:05.17. A nagara roll runs from 00:06.12 into the clash. | pp to ff |
| (dry) | 00:08.16 | 00:09.14 | E22-10-01 | **Out.** Clash, thunderclap and sparks are SFX only. | - |
| 1M2 "Recoil" | 00:09.14 | 00:15.00 | E22-10-01 | Drone back. One boom at 00:10.05 and a bowed-metal breath. | mp |
| 1M3 "Mandalas" | 00:15.00 | 00:37.16 | E22-10-02, -03 | Misra Chapu (7 beats, 84 BPM, 5 s cycles at 00:15, 00:20, 00:25, 00:30 and 00:35): a boom on beat 1, nagara strokes on 3, 4, 6 and 7. A struck-metal ping on each feint (00:18.12, 00:23.05, 00:27.14 and 00:33.10; move these to the final feint frames). A roll from 00:35.14 into the head blow. | mf, then rising |
| (dry) | 00:37.16 | 00:38.14 | E22-10-03 | **Out.** Head blow: mace-on-helmet SFX only. | - |
| 1M4 "Not an inch" | 00:38.14 | 00:45.00 | E22-10-03 | No drums. Drone plus a bowed metal swell from 00:38.17 while the watchers wonder. One boom on 00:45.00 as both settle into GUARD (the handoff pose). | p, then a single accent |
| 1M5 "The hurl" | 00:45.10 | 00:49.16 | E22-10-04 | A nagara pulse that speeds up (0.5 s to 0.08 s apart). | mp to ff |
| (dry) | 00:49.16 | 00:50.14 | E22-10-04 | **Out.** Thrown mace whoosh (SFX). | - |
| 1M6 "Kausika" | 00:51.00 | 00:53.04 | E22-10-04 | A two-stroke high nagara flam on the jump, then low boom pulses every 0.24 s from 00:51.07. | f |
| (dry) | 00:53.04 | 00:54.02 | E22-10-04 | **Out.** Chest blow: mace on mail, SFX only. | - |
| 1M7 "Stupefied" | 00:54.02 | 01:00.00 | E22-10-04 | Drone, bowed metal from 00:54.05, and slow single booms at 00:55, 00:57 and 00:59. | p |
| 1M8 "Exchanges" | 01:00.00 | 01:11.04 | E22-10-05 | Straight 8ths at 120 BPM: a boom every half note and alternating nagara strokes panned left and right. Dry at 01:03.00 and 01:08.00 as above; each phrase restarts 0.6 s after the hit, and each one is louder than the last. | f to fff |
| (dry) | 01:11.04 | 01:12.02 | E22-10-05 | **Out.** The fall: the earth boom is SFX. | - |
| 1M9 "Elephant from the lake" | 01:12.02 | 01:15.00 | E22-10-05 | A held metal breath, then a conch swell from 01:13.12 and a full boom on 01:14.00 as he rises. | p to ff |
| 1M10 "Knocked down" | 01:15.00 | 01:17.16 | E22-10-06 | The 8th-note drive returns. | ff |
| (dry) | 01:17.16 | 01:18.14 | E22-10-06 | **Out.** Bhima goes down and his mail breaks (SFX). The leonine roar (FS-265554) follows on SFX. | - |
| 1M11 "Flowers" | 01:18.14 | 01:28.00 | E22-10-06 | Drone only, then from 01:20.19 a soft "aa" chorus on Sa-Pa-Sa' with scattered small bells and a faint bowed metal from 01:21.07. This is the light version of the flower-shower shimmer, with no drums. | pp to p |
| 1M12 "He rises" | 01:28.00 | 01:30.00 | E22-10-06 | A boom and a short conch on 01:28.00, a short nagara roll that tails off, and a fade from 01:29.07. Hand over into sc11's drone (FS-473854). | f to out |

## B. Brihannala's Lesson (S4E15 sc03, E15-03-01), 75 s

**Palette:** veena (lead), bansuri or venu flute (second voice), mridangam (or tabla, per the episode cue), small hand cymbals (nattuvangam talam), Brihannala's palm claps and recited syllables (sollukattu), a tanpura drone on Sa, and ankle bells (the dancers' Foley, plus a ghungroo layer in the final mix).
**Raga:** a bright daytime raga. The first choice is **Bilahari** (Carnatic, a morning raga, joyful; ascending S R2 G3 P D2 S, descending S N3 D2 P M1 G3 R2 S). Alternatives are Mohanam (pentatonic and simple to teach), or Hindustani Bilawal or Deshkar if the series goes the tabla route. The temp is in Bilahari-like colours on D (Sa = 146.8 Hz). The emotional brief is joy, discipline and skill. Nothing in the music is seductive or languid, and the tempo stays crisp.
**Tala:** Adi-like 8 beats (laghu 4 + drutam 2 + drutam 2). The kriya is a clap on 1, finger counts on 2-4, a clap on 5, a wave on 6, a clap on 7 and a wave on 8.
**Grid:** 96 BPM. A beat is 0.625 s (15 frames) and a cycle is 5.0 s (120 frames). The sam (count 1) falls at 00:00, 00:05, 00:10 ... 01:10. From 00:40 the phrase goes to double speed (second speed: the same 8-beat cycle with twice the strokes and notes per beat). The tempo does NOT change.

### Cue sheet

| Cue | Cycles | In | Out | Choreo beat | Music | Dynamics |
|---|---|---|---|---|---|---|
| 2M1 "Invocation" | 1-2 | 00:00.00 | 00:10.00 | D1 hall, line, stillness, then eyes, neck and hastas | Tanpura alone at the start. Brihannala's claps (kriya) and recited syllables on every beat. A slow flute alap (Sa, Ga, Pa, Dha, Pa, Ga). Talam cymbals join in cycle 2. | p |
| 2M2 "Demonstration" | 3 | 00:10.00 | 00:15.00 | D2, Brihannala demonstrates | Mridangam enters on the sam (basic Adi pattern in 8ths: thom-ki-nam-ta-dhin...). The veena plays phrase A. Syllables continue. | mf |
| 2M3 "Uttara mirrors" | 4 | 00:15.00 | 00:20.00 | D2, Uttara mirrors | Same pattern. The veena repeats phrase A slightly softer, as an echo. | mf |
| 2M4 "The slip" | 5 | 00:20.00 | 00:25.00 | D2, one slip and a quiet correction of the arm line | The mridangam drops to about 60%. The veena phrase stops halfway and a single held Pa rings. Brihannala recites the count softly. The music must not mock the slip: it simply pauses to listen. | p |
| 2M5 "Clean repeat" | 6 | 00:25.00 | 00:30.00 | D2, clean repeat | Full phrase A, full mridangam. | mf |
| 2M6 "Ensemble" | 7-8 | 00:30.00 | 00:40.00 | D3, line to V | The flute doubles the veena an octave up: phrase A in cycle 7, phrase B in cycle 8. The claps drop to a light time-keeping layer. | f |
| 2M7 "Double speed" | 9-11 | 00:40.00 | 00:55.00 | D3, V to circle, phrase at double speed | Second speed: mridangam in 16ths, veena plays phrases A and B within each cycle, talam on the half-beats. | f |
| 2M8 "Climax" | 12-13 | 00:55.00 | 01:05.00 | D4, rapid footwork and turns | As in 2M7, plus dhin accents on every beat and the flute doubling. | ff |
| 2M9 "Tihai" | 14 | 01:05.00 | 01:10.00 | D4, closing run | A tihai, the same phrase three times: 5 strokes (tha-dhin-ki-ta-thom) plus a one-eighth rest, played three times. The strokes are 8th notes (0.3125 s); the veena plays Ga-Pa-Dha-Ni-Sa' with them. The 15th stroke lands exactly on the sam at **01:10.00** (frame 1680). | ff, then crescendo |
| 2M10 "Final pose" | - | 01:10.00 | - | Final pose on the sam | All instruments hit together: thom and dhin, a clap, the talam and a bell on Sa'. | fff accent |
| 2M11 "Tableau" | 15 | 01:10.00 | 01:15.00 | D5, tableau, Brihannala's quiet pride, drift to the bedstead | The drums stop. A held flute Sa', the tanpura, and one soft bell at 01:12.12. Everything fades from 01:12.00 to nothing at 01:15.00. The bedstead gets no musical sting, because it pays off in sc07. | p to out |

### Count points for the animators (frames at 24 fps)

- Sam (count 1): every 120 frames (0, 120, 240 ... 1680).
- Each count: every 15 frames.
- Double speed (from frame 960): a sub-count every 7.5 frames. Key on 15-frame beats and put breakdowns on the 7.5 frame (round to 7 or 8 alternately).
- Tihai strokes: 65.0 s plus n x 0.3125 s for n = 0-4, 6-10 and 12-16. In frames that is 1560 plus 7.5 x n, and the last stroke is frame 1680.
- `dance_click.wav`: a 2000 Hz accent on the sam, 1500 Hz on counts 5 and 7 (the drutam claps), 1000 Hz on the other counts, and a soft 800 Hz off-beat tick from 00:40 to 01:10 to mark the double-speed section.

## Notes for the composer (final score)

- Keep every hit point and the sam grid exactly as above. The animation is keyed to them.
- Battle: record real nagara or dundubhi and shankh if possible. Leave room in the 200-800 Hz band at the hit points so the mace SFX read clearly. Keep the flower shimmer lighter than sc14-04.
- Dance: a live nattuvangam (cymbals plus sollukattu) is the heart of the scene. Brihannala's recited syllables should be performed by the voice actor cast for Brihannala, in rhythm.
- Licences: commission original music. Any library stems used must be CC0 or CC-BY only (never NC, ND or SA), in line with the repo rules.
- The temp tracks are crude synthesis: a Karplus-Strong drone and veena, modal drums, an additive conch and chorus. They show timing and texture, not the sound of the final score.
