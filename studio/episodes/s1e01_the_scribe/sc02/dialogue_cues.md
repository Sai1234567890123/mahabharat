# S1E01 `sc02` dialogue and lip-sync cue sheet (story scenes 07-09)

Draft by Claude, 2026-12-11. Nothing is recorded yet (pipeline step 7: sai records, Claude syncs).

- **Timing:** `In`/`Out` are seconds on the `sc02` timeline (shot H01 starts at 0.0; total 85 s, 24 fps). The shot-relative
  time is in brackets. Times are first guesses for the record; re-time to the take.
- **Language:** Hindi VO, English subtitles in the edit (never in frame). English subtitles keep Ganguli's wording,
  trimmed. Hindi lines are our translation of Ganguli's meaning (no Sanskrit in this folder).
- **Names in Hindi VO:** Dushmanta is said **दुष्यन्त** (Dushyant, "DOOSH-yunt"); Kanwa **कण्व** ("KUN-vuh");
  Shakuntala **शकुन्तला** ("shuh-KOON-tuh-laa"). The cast tag stays `@dushmanta` (Ganguli's spelling).
- **Rhubarb:** run per line on the clean take with the phonetic recognizer, which does not depend on English:
  `rhubarb -r phonetic -f json -o <shot>_<n>.json <shot>_<n>.wav`. Mouth shapes: A closed (m, b, p, and Hindi ph/bh,
  which are aspirated stops, not f), B slight open (most consonants, ee/i), C open (e, ai), D wide (aa), E round (o, au),
  F pucker (oo, u, w/v), G teeth on lip (true f/v only, rare in Hindi), H tongue (l), X rest. Notes below flag the
  shapes that carry each line so the animator can check Rhubarb's pass by eye.
- **Characters on screen with a visible mouth:** lines on H07, H09-H13 need lip-sync. Everything else is ambience.

## Scene 07 The Hunter King (H01-H04)

No dialogue. Effort and breath only:

| Shot | In-Out | Who | Sound |
|---|---|---|---|
| H02 | 7.0-12.0 (0-5) | @dushmanta | One short push of breath as he steps up onto the chariot (0.6 s); nostril breath under the wheels. |
| H04 | 18.0-25.0 (0-7) | @dushmanta | Inhale on the draw (0.0-1.2), held breath to the release, short "hm" of effort on release (2.0); no shout. |

## Scene 08 Kanwa's Hermitage (H05-H08)

### H07 "Stay ye here" (shot 37.0-44.0)

- **In-Out:** 37.3-42.0 (0.3-5.0)
- **Who:** `@dushmanta`, projected outdoors to the halted army, firm, not shouting.
- **English subtitle:** I shall go to behold the mighty ascetic of Kasyapa's race. Stay ye here until my return! (Ganguli 8687-8689)
- **Hindi:** मैं कश्यप-वंश के उस महान तपस्वी के दर्शन करने जा रहा हूँ। जब तक मैं न लौटूँ, तुम सब यहीं ठहरो!
- **Roman:** Main Kashyap-vansh ke us mahaan tapasvi ke darshan karne jaa raha hoon. Jab tak main na lautoon, tum sab yaheen thahro!
- **Rhubarb notes:** opens on A ("Main" m) into C; "mahaan" A then hold D on "aan"; "tapasvi" A on p; "lautoon" ends on a long F; "thahro" ends on E, hold E 3 frames before he turns.
- **Breath/effort:** inhale before the line (37.0); a short exhale at 42.2 as he lifts the circlet off.

### H08 (shot 44.0-51.0)

No line. Background chant bed (Rik and Saman) is not lip-synced; the Brahmanas are in the mid ground.

## Scene 09 The Maiden (H09-H13)

### H09 "What ho!" (shot 51.0-56.0)

- **In-Out:** 53.0-54.3 (2.0-3.3); echo (SFX, no mouth) 54.4-55.4.
- **Who:** `@dushmanta`, called toward the empty hut.
- **English subtitle:** What ho! Who is here? (8755-8756)
- **Hindi:** अरे! यहाँ कौन है?
- **Roman:** Are! Yahaan kaun hai?
- **Rhubarb notes:** "Are" C; "yahaan" D; "kaun" E into F; "hai" C. Short line: check the D on "haan" is not lost.
- **Breath/effort:** inhale 52.6; mouth closes to X during the echo.

### H10 "I await your commands" (shot 56.0-62.0)

- **In-Out:** 59.0-61.9 (3.0-5.9)
- **Who:** `@shakuntala`, calm, warm, unafraid; a host speaking to a guest.
- **English subtitle:** What must be done, O king? I await your commands. (8763-8764)
- **Hindi:** कहिए राजन्, क्या करना है? मैं आपकी आज्ञा की प्रतीक्षा में हूँ।
- **Roman:** Kahiye raajan, kya karna hai? Main aapki aagya ki prateeksha mein hoon.
- **Rhubarb notes:** "raajan" D; "Main" A; "aapki" D then A on p; "prateeksha" A then B (ee); "hoon" F, hold.
- **Breath/effort:** a small breath at 58.8 as she straightens from setting the water down.

### H11 Where is Kanwa? (shot 62.0-71.0)

1. **In-Out:** 62.3-65.8 (0.3-3.8). **Who:** `@dushmanta`, respectful.
   - **English:** I have come to worship the highly-blessed Rishi Kanwa. Where has the illustrious Rishi gone? (8765-8767)
   - **Hindi:** मैं पूज्य महर्षि कण्व की वंदना करने आया हूँ। वे कहाँ गए हैं?
   - **Roman:** Main poojya Maharshi Kanva ki vandana karne aaya hoon. Ve kahaan gaye hain?
   - **Rhubarb:** "poojya" A into F; "Maharshi" A; "vandana" F (v) into D; "kahaan" D.
2. **In-Out:** 66.2-70.6 (4.2-8.6). **Who:** `@shakuntala`, smiling, pointing to the path.
   - **English:** My illustrious father hath gone away from the asylum to fetch fruit. Wait but a moment and thou wilt see him. (8771-8773)
   - **Hindi:** मेरे पूज्य पिता फल लाने आश्रम से बाहर गए हैं। बस थोड़ी देर ठहरिए, वे आते ही होंगे।
   - **Roman:** Mere poojya pita phal laane aashram se baahar gaye hain. Bas thodi der thahariye, ve aate hi honge.
   - **Rhubarb:** "Mere" A; "pita" A; "phal" A (aspirated p, not G) then H on l; "laane" H into D; "aashram" ends A; "honge" E.
- **Breath/effort:** a light laugh-breath from Shakuntala before line 2 (66.0).

### H12 "Thou hast stolen my heart" (shot 71.0-76.0)

- **In-Out:** 71.4-75.6 (0.4-4.6)
- **Who:** `@dushmanta`, low, surprised at himself; not a seducer's tone.
- **English subtitle:** Who art thou, and whose daughter? At the very first glance thou hast stolen my heart. (8782-8786)
- **Hindi:** तुम कौन हो? किसकी पुत्री हो? पहली ही दृष्टि में तुमने मेरा मन हर लिया है।
- **Roman:** Tum kaun ho? Kiski putri ho? Pehli hi drishti mein tumne mera man har liya hai.
- **Rhubarb notes:** "Tum" ends A; "kaun ho" E E; "putri" A into F; "Pehli" A then H; "mera man" A A; "liya" H.
- **Breath/effort:** a held breath before "Pehli" (73.4), 6 frames.

### H13 Kanwa's daughter (shot 76.0-85.0)

1. **In-Out:** 76.2-78.8 (0.2-2.8). **Who:** `@shakuntala`, smiling.
   - **English:** O Dushmanta, I am the daughter of the illustrious ascetic Kanwa. (8787-8789)
   - **Hindi:** दुष्यन्त, मैं महातपस्वी कण्व की पुत्री हूँ।
   - **Roman:** Dushyant, main mahaatapasvi Kanva ki putri hoon.
   - **Rhubarb:** "Dushyant" F on "Du"; "main" A; "mahaatapasvi" A D A; "putri hoon" A F F.
2. **In-Out:** 79.0-82.3 (3.0-6.3). **Who:** `@dushmanta`, doubtful, leaning in.
   - **English:** An ascetic of rigid vows can never fall off. How hast thou been born as his daughter? (8793-8798)
   - **Hindi:** कठोर व्रत वाला तपस्वी अपने व्रत से कभी नहीं डिगता। फिर तुम उनकी पुत्री कैसे हुईं?
   - **Roman:** Kathor vrat waala tapasvi apne vrat se kabhi nahin digta. Phir tum unki putri kaise huin?
   - **Rhubarb:** "Kathor" E; "vrat" F; "waala" F into D, H; "apne" A; "Phir" A; "kaise" C.
3. **In-Out:** 82.6-84.8 (6.6-8.8). **Who:** `@shakuntala`, sitting, beginning a story (hand-off to the `sc03` flashback).
   - **English:** Hear, O king, how I became the daughter of the Muni. (8802-8803)
   - **Hindi:** सुनिए राजन्, मैं मुनि की पुत्री कैसे बनी।
   - **Roman:** Suniye raajan, main muni ki putri kaise bani.
   - **Rhubarb:** "Suniye" F; "raajan" D; "main muni" A A F; "bani" A; end on X (closed, calm) as the drone enters.
- **Breath/effort:** she settles onto the stool with a soft exhale at 82.4.
