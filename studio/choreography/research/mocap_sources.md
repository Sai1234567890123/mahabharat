# Free motion capture: sources, licences, picks

For the two choreography sequences: "The Mace Duel" (S6E22 sc10, beats B1-B6) and "Brihannala's Lesson" (S4E15 sc03, beats D1-D5). Licence pages were checked on 2026-12-13 through web search and page fetches. Quotes are short extracts from those pages. Where a page could not be read, it says so.

The repo rule (docs/RULES.md): allowed are **CC0, CC-BY, Mixamo, the Epic Content License, Fab Standard**. Never NC, ND or SA.

Status words used here and in `mocap/clip_picks.csv`:
- **OK**: licence is on the list.
- **FLAG**: free and allows commercial use, but the licence is not one of the listed ones. sai decides.
- **EXCLUDED**: NC, ND, SA, research-only or no licence. Do not use.
- **CAPTURE**: nothing suitable exists; record it with the repo's FreeMoCap pipeline.

## 1. Licence check

| Source | What the licence page says | Status | Sign-in? |
|---|---|---|---|
| **100STYLE** (Mason, Starke, Komura 2022), 100 locomotion styles, XSens BVH at 60 fps | Zenodo record: "Creative Commons Attribution 4.0 International". Project page: "This work is licensed under a Creative Commons Attribution 4.0 International License." [zenodo.org/records/8127870](https://zenodo.org/records/8127870), [ianxmason.com/100style](https://www.ianxmason.com/100style/) | **OK** (CC BY: give the credit line) | No |
| **Mixamo** (Adobe) | "You can use both characters and animations royalty free for personal, commercial, and non-profit projects". "Mixamo is available free for anyone with an Adobe ID". [helpx.adobe.com Mixamo FAQ](https://helpx.adobe.com/en/creative-cloud/faq/mixamo-faq.html) | **OK** (Mixamo is on the list). Keep raw Mixamo files out of the public repo: use them only inside renders and shots. | **Yes**: Adobe ID, sai's step |
| **CMU Graphics Lab Motion Capture Database** | CMU's terms as quoted on the 4TU FBX mirror: "This data is free for use in research projects. You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form." Credit asked: "The data used in this project was obtained from mocap.cs.cmu.edu." The CMU site's own pages could not be read here ([resources page](https://mocap.cs.cmu.edu/resources.php) gave no terms text). [data.4tu.nl FBX conversion](https://data.4tu.nl/datasets/0448aab2-3332-449f-a8e2-d208cb58c7df) | **FLAG**: allows commercial products, but it is CMU's own wording, not CC. sai decides. If allowed, don't put raw BVH files in the public repo (that would be redistribution). | No |
| **AIST++** (Google) / **AIST Dance Video DB** | AIST++: "The annotations are licensed by Google LLC under CC BY 4.0 license." ([overview](https://google.github.io/aistplusplus_dataset/factsfigures.html)). But the download page says: "Before the downloading, please make sure you have read and agree with the Terms of Use of the AIST Dance Video Database." Those terms: "free to use for research purposes"; if it "or any output developed or obtained through its use ... is subsequently incorporated into ... you must ... enter into a commercial license agreement with AIST". ([AIST terms](https://aistdancedb.ongaaccel.jp/terms_of_use/)) | **EXCLUDED** (commercial use needs a paid AIST agreement). Also street-dance genres, not useful here. | No |
| **Bandai Namco Research Motiondataset** | "Bandai-Namco-Research-Motiondataset-1: CC BY-NC 4.0", "...-2: CC BY-NC 4.0". [GitHub README](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md) | **EXCLUDED** (NC). A pity: it has sword and fight styles. | No |
| **HDM05** (MPI) | "licensed under a Creative Commons Attribution-ShareAlike 3.0 Unported License"; aims to "supply free motion capture data for research purposes". [resources.mpi-inf.mpg.de/HDM05](https://resources.mpi-inf.mpg.de/HDM05) | **EXCLUDED** (SA) | No |
| **KIT Whole-Body Motion DB / KIT Motion-Language** | FAQ: "Downloading files ... requires a account. Registration is free". No content licence stated; the only licence named (GPL) is for the MMM code. [FAQ](https://motion-database.humanoids.kit.edu/faq/) | **EXCLUDED** (no licence for the data = no permission). | Yes |
| **LAFAN1** (Ubisoft La Forge) | "This dataset can be used under the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International Public License". [GitHub](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) | **EXCLUDED** (NC, ND) | No |
| **Motorica Dance Dataset** | "free to use for research purposes"; "Use for commercial purposes is not permitted without prior written consent." [repo mirror](https://github-users.yhajoa.workers.dev/simonalexanderson/MotoricaDanceDataset) | **EXCLUDED** | No |
| **ActorCore free motions** (Reallusion) | Only a news report could be read: "The free assets are licensed for commercial use", and for games "apply to Reallusion for a mass distribution licence". Reallusion's own licence page was not checked. [CG Channel](https://www.cgchannel.com/?p=121885) | **FLAG** (Reallusion's own EULA, not on the list; unverified) | Yes (Reallusion account) |
| **Rokoko free motions** | News: "The free moves are licensed for use in commercial projects." Rokoko terms: the licence "is limited to the period in which you have an Account"; "you may not reproduce, distribute, sublicense ... any Rokoko Asset"; no AI/ML training. [CG Channel](https://www.cgchannel.com/2020/03/get-150-free-mocap-moves-from-rokokos-motion-library), [Rokoko terms](https://www.rokoko.com/studio-term-of-use) | **FLAG**, leaning exclude: the right ends when the account ends, which doesn't fit a public, monetised series. | Yes (Rokoko Studio account) |
| **Truebones free packs** | The Gumroad page shows no licence text ("Now you can grab 4 FREE MOCAP files..."). [Gumroad](https://truebones.gumroad.com/p/free-4-mocap-files-in-fbx-bvh-and-i-clone-format) | **EXCLUDED** until a written licence is seen. | Gumroad checkout with email |
| **Indian classical dance: IIT Kharagpur Bharatanatyam adavu (Kinect)** | "Copyright © 2017 / All Rights Reserved By CSE Dept., IIT Kharagpur"; no open licence; Kinect skeletons, not mocap. [cse.iitkgp.ac.in](https://cse.iitkgp.ac.in/resgrp/hci/Video%20Data.html) | **EXCLUDED** | No |
| **Indian classical dance: "bharatnatyam_adavus" (Hugging Face)** | Video only (162 clips), licence tag "cc-by-nc-nd-4.0". [huggingface.co](https://huggingface.co/datasets/vibhuti16/bharatnatyam_adavus) | **EXCLUDED** (video, NC, ND) | No |

**Result:** the only free mocap that fits the rule with no sign-in is **100STYLE (CC BY 4.0)**. Mixamo is allowed but needs sai's Adobe sign-in. CMU is the big useful extra if sai accepts its own terms. No open-licence Indian classical dance mocap was found.

Credit line to put in the end credits if 100STYLE is used: *"100STYLE dataset by Ian Mason, Sebastian Starke and Taku Komura, CC BY 4.0."* If CMU is approved: *"The data used in this project was obtained from mocap.cs.cmu.edu."*

## 2. The repo's own capture pipeline

`studio/tools/moves_automation/` turns two phones (60 fps, landscape, about 90 degrees apart, about 3 m away, a ChArUco calibration clip, one clap per take) into FreeMoCap 3-D points, then `retarget_core.py` cleans them (gaps, outliers, smoothing, bone lengths, floor, foot lock, hand anchors) and `retarget_freemocap_10moves.py` bakes Rigify FK actions and checks them against `moves_map.py`. `CHARUCO_CHECKLIST.md` is the shoot checklist: print FreeMoCap's own board at 100 % scale, lock 60 fps, no stabilisation, tape a floor mark, whole body in both frames, a stick in the hand as the prop. The new takes below should follow that checklist exactly; each new move needs an entry in a copy of `moves_map.py` (folder name, phases, hand anchors).

## 3. Picks per beat

Exact rows: `studio/choreography/mocap/clip_picks.csv`. 100STYLE names follow `<Style>_<Type>.bvh`, Type = FW/BW/FR/BR (forwards/backwards walk/run), SW/SR (sidestep walk/run), ID (idle), TR1-3 (transitions). Not every style has every type, so the script reports missing names. CMU descriptions come from a mirror of CMU's index ([gbionics/cmu-fbx metadata](https://huggingface.co/datasets/gbionics/cmu-fbx/blob/main/metadata.csv)); check them on mocap.cs.cmu.edu before use.

**Battle (Mace Duel)**
- B1 charge and clash: 100STYLE `Heavyset_FW` (approach), `Heavyset_FR` (charge). FLAG: CMU `16_08` "run/jog, sudden stop", `124_07` "Baseball Swing" (two-handed clash proxy). The clash and recoil themselves are CAPTURE.
- B2 mandalas: 100STYLE `Heavyset_SW`, `BentKnees_SW` (sidestep circling, bent onto the 1.75 m circle; mirror for direction), `Lunge_FW` (feints), `Heavyset_BW` (receding).
- B3 head strike at 38.0 s, Bhima unmoved: 100STYLE `Heavyset_ID` under a locked GUARD. Mixamo (sign-in) "Great Sword Slash" as an overhead two-handed proxy. FLAG: CMU `86_04` (chopping segment). Real strike: CAPTURE.
- B4 hurl, Kausika jump, chest strike: 100STYLE `TwoFootJump_FW` turned sideways, `Stiff_ID` (stupefied). FLAG: CMU `141_05` "Jump Sideways" (or `143_07` "Jumping Sideways"), `111_33` "Throwing". Two-handed hurl: CAPTURE.
- B5 flank strike, knees, fall, rise: FLAG: CMU `124_07` (side swing), `90_16` "fall on face", `140_01` "Get Up Face Down", `139_16` "Get Up From Ground". Mixamo (sign-in): a kneel or fall-to-knees clip (find by searching "kneel").
- B6 knock-down, roar, rise: 100STYLE `BeatChest_ID` (roar torso, add head and jaw keys). FLAG: CMU `90_18` "RugPullFall", `140_08` "Get Up From Ground Laying on Back". Face wipe: keyframe (no blood).

**Dance (Brihannala's Lesson)**
- D1 invocation: 100STYLE `Proud_ID` as a standing base only. Eyes, neck and hastas: CAPTURE plus keyframed hand poses.
- D2 teaching phrase: 100STYLE `GracefulArms_FW` as a placeholder only. The phrase, the slip and the correction: CAPTURE.
- D3 formations: 100STYLE `TogetherStep_SW`, `Tiptoe_FW` for travel between line, V and circle (path-follow, 2-3 frame offsets per girl).
- D4 climax: 100STYLE `SpinClock_ID` / `SpinAntiClock` for turns. Footwork and the final pose on the sam at 70.0 s: CAPTURE.
- D5 tableau: CAPTURE or keyframe.

**Honest gaps.** No allowed source has (a) a heavy two-handed mace or club (swings, guard, hurl, hit-and-hold), (b) Indian classical dance: hastas, eye and neck movements, adavu footwork, or (c) a roar. Ballet clips (CMU subject 05) and salsa (60, 61) are the wrong style and are not picked. These have to be captured.

## 4. FreeMoCap shot list (sai's shoot)

Props: a weighted stick about 150 cm long (a broom handle with about 2-3 kg taped near one end, for Bhima's octagonal mace; tape the "head" end with bright tape so it reads in both phones). Use the same stick for Duryodhana and scale it to 140 cm in Blender. Clap at the start of every take. Bare feet, fitted clothes, sleeves above the wrist. A 96 BPM click from a phone speaker for the dance takes.

| Take | Name | Performer notes | Length |
|---|---|---|---|
| CAP-MACE-01 | Guard hold | Mace two-handed, head near the right shoulder, knees bent, weight centred. Breathe, small weight shifts. | 8 s |
| CAP-MACE-02 | Carry-run into clash | 4 heavy running steps holding the mace high, both hands; meet an imaginary mace at head height, recoil 2 steps back. | 6 s |
| CAP-MACE-03 | Overhead strike | From guard, two-handed overhead downward strike to head height (stop above an imagined head), return to guard. 3 times. | 10 s |
| CAP-MACE-04 | Side swing (flank) | Horizontal two-handed swing at waist height from right to left, follow-through, recover. Both sides. | 10 s |
| CAP-MACE-05 | Chest jab-strike | Short, straight two-handed thrust to chest height after landing from a side jump. | 6 s |
| CAP-MACE-06 | Hurl | Two-handed overhead throw forward, the stick released (throw onto a mattress), stand empty-handed. | 6 s |
| CAP-MACE-07 | Kausika jump aside | Side jump about 1 m to the left with the mace held, land in a crouch, strike. Mirror take too. | 6 s each |
| CAP-MACE-08 | Take a hit, stand firm | Receive an imagined head blow: tiny head and torso give, no step; eyes fixed. | 5 s |
| CAP-MACE-09 | Hit to the knees, rise | Flank hit, drop to both knees on a mat, rise with the mace and strike forward. | 8 s |
| CAP-MACE-10 | Fall like a tree | Stiff forward fall onto a crash mat (safety first: soft landing, hands down), pause, heavy rise like "an elephant from a lake". | 10 s |
| CAP-MACE-11 | Knocked down, wipe, rise | Fall onto the back on the mat, wipe the face with the forearm, rise slowly to guard. | 12 s |
| CAP-MACE-12 | Roar | Mace raised in one hand, chest out, head back, roar (voice optional). | 5 s |
| CAP-DANCE-01 | Invocation stillness | Stand, palms together, absolute stillness, then eyes left-right and a neck glide. | 10 s |
| CAP-DANCE-02 | Time-keeping claps | Brihannala's palm claps on counts 1, 3, 5, 7 at 96 BPM, reciting syllables. | 10 s |
| CAP-DANCE-03 | Hasta set A | Pataka, Tripataka, Ardhachandra, Kartarimukha, each held 2 counts; close to the camera for the hands. | 16 s |
| CAP-DANCE-04 | Hasta set B | Mayura, Alapadma, Shikhara, Hamsasya, each held 2 counts. | 16 s |
| CAP-DANCE-05 | Teaching phrase | One 8-count phrase (aramandi half-sit, arms in a clean line, one step out and back) at 96 BPM. | 10 s |
| CAP-DANCE-06 | Phrase, mirrored | The same phrase as the pupil sees it (mirror image). | 10 s |
| CAP-DANCE-07 | The slip | Same phrase with the right arm line dropping on count 5; stop, correct the elbow line slowly. | 10 s |
| CAP-DANCE-08 | Phrase at double speed | The phrase at 192 BPM counting, for D3. | 10 s |
| CAP-DANCE-09 | Footwork | Flat-foot stamps (tatta adavu style) in time, 16 counts, then faster. | 10 s |
| CAP-DANCE-10 | Turns | Two full turns in place, arms open, settling into aramandi. | 8 s |
| CAP-DANCE-11 | Final pose on the sam | Footwork into a held final pose landing exactly on a clap (the sam). | 8 s |
| CAP-DANCE-12 | Tableau hold | Brihannala's proud stillness, a small nod, hands together. | 6 s |

Style and safety notes for the dance takes: teacher and pupil only, modest posture, no hip-focused moves, joy and discipline. FreeMoCap's hand points are noisy, so hastas should be finished as keyframed hand poses in a pose library, using CAP-DANCE-03/04 as timing and arm-line reference.

## 5. Fetching

`studio/choreography/mocap/fetch_free_mocap.py` (Python stdlib only, run on sai's PC):

```
python fetch_free_mocap.py --out D:/mocap_free --dry-run   # the plan
python fetch_free_mocap.py --out D:/mocap_free             # 100STYLE zip from Zenodo, extracts the 15 picked BVHs, writes LICENCES.txt
python fetch_free_mocap.py --out D:/mocap_free --include-flag   # only after sai approves FLAG licences (CMU rows still need a URL filled in)
```

Mixamo, ActorCore and Rokoko rows are skipped with a message, because they need sai's own sign-in. The 100STYLE archive is large (the full dataset); the script keeps only the picked clips unless `--keep-archives` is given. Keep `--out` outside the public repo.
