# S1E01 `sc01` dialogue and lip-sync cue sheet (story scenes 01-06)

Draft by prasanna agent, 2026-12-11. Nothing is recorded yet (pipeline step 7: sai records, Claude syncs).

- **Timing:** `In`/`Out` are seconds on the `sc01` timeline (S01 starts at 0.0; total 72 s, 24 fps). Shot-relative
  time in brackets. First guesses at a slow, sacred pace (about 2.5 words a second); re-time to the take.
- **Language:** Hindi VO, English subtitles in the edit (never in frame). Subtitles keep Ganguli's wording, trimmed.
  Hindi lines are our translation of Ganguli's meaning (no Sanskrit in this folder, apart from "Om").
- **Names in Hindi VO:** Vyasa **व्यास** ("VYAA-s"); Ganesha **गणेश** ("guh-NAYSH"); Brahma **ब्रह्मा** ("BRUH-maa").
- **Rhubarb:** per line on the clean take, phonetic recognizer:
  `rhubarb -r phonetic -f json -o <shot>_<n>.json <shot>_<n>.wav`. Mouth shapes as in `../sc02/dialogue_cues.md`.
- **Fit:** three shots are too short for their lines at this pace (S04, S06, S07). See "Timing problems" at the end;
  `layout.md` proposes the fix. The cues below use the trimmed lines that fit the current 72 s cut.

## Scene 01 The Poem With No Writer (S01-S02)

No dialogue. Breath only: S02 6.0-11.0 (0-5), one slow exhale through the nose as his eyes open (1.2).

## Scene 02 Brahma Comes (S03-S04)

S03 11.0-18.0: no words. Footsteps on packed earth as Vyasa walks round (3.0-6.5); a soft breath as he bows (2.0).

### S04 "By me a poem hath been composed" (shot 18.0-26.0)

**Line 1, on screen, lip-sync**
- **In-Out:** 18.3-21.6 (0.3-3.6)
- **Who:** `@vyasa`, to Brahma's face, warm and quiet, not proud.
- **English subtitle:** O divine Brahma, by me a poem hath been composed. (Ganguli 428-429, trimmed)
- **Hindi:** हे भगवन् ब्रह्मा, मैंने एक काव्य रचा है।
- **Roman:** He Bhagvan Brahma, maine ek kaavya racha hai.
- **Rhubarb notes:** "Bhagvan" A on bh then D; "Brahma" A on b, hold D on "maa"; "kaavya" D; ends on B ("hai").

**VO under the three flashes** (21.6-24.0): no line, or a whispered list in a later version (stars, ocean, war).

**Line 2, on screen, lip-sync**
- **In-Out:** 24.0-26.0 (6.0-8.0), carries over the cut if the take runs long.
- **English subtitle:** No writer of this work is to be found on earth. (444-446)
- **Hindi:** पर इसे लिखने वाला पृथ्वी पर कोई नहीं।
- **Roman:** Par ise likhne vaala prithvi par koi nahin.
- **Rhubarb notes:** A on "Par", "prithvi" A then B, "koi" E, ends on a held B ("nahin"), mouth stays slightly open.

## Scene 03 "Think of Ganesa" (S05)

### S05 (shot 26.0-31.0)
- **In-Out:** 26.4-30.2 (0.4-4.2), then a single bell (4.4).
- **Who:** `@brahma`, on screen. Four faces: only the front face's mouth moves; the other three stay still.
- **English subtitle:** Let Ganesa be thought of, O Muni, for the purpose of writing the poem. (456-457)
- **Hindi:** हे मुनि, इस काव्य को लिखने के लिए गणेश का स्मरण करो।
- **Roman:** He muni, is kaavya ko likhne ke liye Ganesh ka smaran karo.
- **Rhubarb notes:** "muni" A then F; "Ganesh" C; "smaran" A on m; ends on E ("karo"), hold E as the light withdraws.

## Scene 04 The Condition (S06-S09)

### S06 (shot 31.0-37.0)
- **In-Out:** 34.2-36.8 (3.2-5.8), after Ganesha has appeared and sat.
- **Who:** `@vyasa`, on screen, hands joined.
- **English subtitle:** O guide of the Ganas! be thou the writer of the Bharata. (465-466, trimmed)
- **Hindi:** हे गणनायक! आप भारत के लेखक बनिए।
- **Roman:** He Gananaayak! Aap Bhaarat ke lekhak baniye.
- **Rhubarb notes:** "Aap" D then A (p); "Bhaarat" A on bh then D; ends on B ("baniye").

### S07 (shot 37.0-43.0): three lines in 6 s (see timing problems)
| # | In-Out | Who | English subtitle (Ganguli) | Hindi | Roman |
|---|---|---|---|---|---|
| 1 | 37.2-40.0 (0.2-3.0) | `@ganesha` | I will write, provided my pen do not for a moment cease. (471-472, trimmed) | मैं लिखूँगा, यदि मेरी लेखनी एक क्षण भी न रुके। | Main likhoonga, yadi meri lekhani ek kshan bhi na ruke. |
| 2 | 40.1-42.2 (3.1-5.2) | `@vyasa` | Wherever thou dost not comprehend, cease to write. (473-474, trimmed) | जहाँ समझ न आए, वहाँ लिखना रोक देना। | Jahaan samajh na aaye, vahaan likhna rok dena. |
| 3 | 42.3-43.0 (5.3-6.0), rings into S08 | `@ganesha` | Om. (475) | ॐ | Om |

Rhubarb notes: Ganesha's trunk hides most of the mouth; sync the jaw and cheeks, A on "Main", F on "likhoonga", E then
A (closed, humming) on "Om", held 12 frames. Vyasa's line ends on B ("dena"), then rest X.

### S08, S09 (43.0-54.0)
No words. S09: one held breath before the snap (49.8), a sharp ivory crack (50.0), then the stylus resumes (50.2).

## Scene 05 The Knots (S10, 54.0-60.0)
No words. Stylus stops (55.5); Ganesha's slow "hmm" of thought (55.8-56.6, mouth closed, A); Vyasa's quiet
smile-breath through the nose (57.0); the stylus starts again (58.2).

## Scene 06 The Lamp (S11-S12, 60.0-72.0)
No words. Drone and chord only; one distant conch at 69.5.

## Timing problems (for sai)

At this pace the full Ganguli lines need: S04 about 8.5 s of speech in an 8 s shot that also holds three 1.5 s
flashes; S06 about 9 s (full request, 465-467) in 6 s; S07 about 10 s in 6 s. The trimmed lines above fit. If sai
wants the full lines, `layout.md` proposes S04 10 s, S06 8 s, S07 10 s (runtime 72 s to 80 s).
