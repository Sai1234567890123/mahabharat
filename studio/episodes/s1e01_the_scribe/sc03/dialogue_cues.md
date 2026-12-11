# S1E01 `sc03` dialogue and lip-sync cue sheet (story scenes 10-15)

Draft by Claude, 2026-12-11. Nothing is recorded yet (pipeline step 7: sai records, Claude syncs).

- **Timing:** `In`/`Out` are seconds on the `sc03` timeline (V01 starts at 0.0; total 228 s, 24 fps). Shot-relative time
  in brackets. First guesses; re-time to the take.
- **Language:** Hindi VO, English subtitles in the edit (never in frame). English keeps Ganguli's words, trimmed.
  Shakuntala's four court lines are sai's locked set **1, 3, 7, 10** (`../shakuntala_lines.md`), quoted exactly.
- **Sanskrit:** used only where marked (the sky voice in V30, optionally Shakuntala's line 10 in V28 and a short
  blessing in V15). **The repo holds only the English Ganguli text.** Every Sanskrit line below is marked
  "Sanskrit wording: to be verified against a critical-edition Sanskrit text; meaning verified against Ganguli line N".
  None of it was checked against a Sanskrit source here.
- **Names in Hindi VO:** दुष्यन्त (Dushyant, "DOOSH-yunt"), शकुन्तला ("shuh-KOON-tuh-laa"), कण्व ("KUN-vuh"),
  सर्वदमन ("SUR-vuh-duh-mun"), भरत ("BHUH-rut"), पौरव ("POW-ruv"), मेनका ("MAY-nuh-kaa"), विश्वामित्र ("vish-VAA-mit-ruh").
- **Rhubarb:** `rhubarb -r phonetic -f json -o <shot>_<n>.json <shot>_<n>.wav` per line. Shapes: A closed (m, b, p and
  the aspirated ph/bh), B slight (most consonants, i/ee), C open (e, ai), D wide (aa), E round (o, au), F pucker (u, oo,
  v/w), G teeth on lip (true f only), H tongue (l), X rest.
- **No lip-sync:** the sky voice (V30, no visible shape), Vyasa's VO in V35 (except a loose sync if his face reads in
  0-3 s), and the ascetics' chorus in V18 (loose sync on the two nearest faces only).

## Scene 10 Menaka and Viswamitra (V01-V06): no dialogue

Shakuntala's telling is carried by picture and music. Breath and effort only:

| Shot | In-Out | Who | Sound |
|---|---|---|---|
| V02 | 5.0-11.0 | @viswamitra | Very slow nasal breath, one cycle across the shot (penance). No mouth movement. |
| V03 | 11.0-17.0 | @menaka | A soft startled intake as the veil lifts (15.2, 6 frames); mouth opens to C, closes. |
| V04 | 17.0-22.0 | @viswamitra | One long exhale, the first in years (19.0-21.4); lips part to B, no voice. |
| V06 | 27.0-33.0 | @menaka | No sound from her; the baby's small breath only. |

## Scene 11 Guarded by Birds (V07-V10)

### V09 Kanwa names her (shot 45.0-50.0)

- **In-Out:** 45.5-49.2 (0.5-4.2)
- **Who:** `@kanwa`, old, warm, almost a whisper; smiling on the name.
- **English subtitle:** Because she was guarded in the wilderness by Sakuntas, she shall be named Sakuntala. (Ganguli 8904-8906)
- **Hindi:** वन के एकांत में शकुन्त पक्षियों ने इसकी रक्षा की, इसलिए इसका नाम शकुन्तला होगा।
- **Roman:** Van ke ekaant mein shakunt pakshiyon ne iski raksha ki, isliye iska naam Shakuntala hoga.
- **Rhubarb notes:** "Van" F into D; "pakshiyon" A, E; "naam" D then A on the closing m; "Shakuntala" F on "kun", H on "la", D held 4 frames; "hoga" E.
- **Breath/effort:** wet breath from the river ablution before the line (45.2).

### V10 "I regard Kanwa as my father" (shot 50.0-55.0)

- **In-Out:** 50.4-54.4 (0.4-4.4)
- **Who:** `@shakuntala`, back in the present, plain and unashamed.
- **English subtitle:** Not knowing my real father, I regard Kanwa as my father. (8913-8914)
- **Hindi:** अपने जन्मदाता पिता को न जानकर, मैं कण्व को ही अपना पिता मानती हूँ।
- **Roman:** Apne janmadaata pita ko na jaankar, main Kanva ko hi apna pita maanti hoon.
- **Rhubarb notes:** "Apne" A; "janmadaata" A (m) into D; "pita" A; "maanti" A D; "hoon" F, hold to the cut.

## Scene 12 The Promise (V11-V16)

### V11 The Gandharva proposal (shot 55.0-65.0)

1. **In-Out:** 55.2-57.8 (0.2-2.8). **Who:** `@dushmanta`, plain and direct.
   - **English:** Be my wife, O beautiful one, according to the Gandharva form. (8929-8934)
   - **Hindi:** हे सुंदरी, गान्धर्व विधि से मेरी पत्नी बन जाओ।
   - **Roman:** He sundari, Gaandharva vidhi se meri patni ban jaao.
   - **Rhubarb:** "sundari" F; "Gaandharva" D, F; "meri" A; "patni" A; "ban" A; "jaao" D into E.
2. **In-Out:** 58.2-61.6 (3.2-6.6). **Who:** `@shakuntala`, glancing to the path.
   - **English:** My father hath gone to bring fruit. Wait but a moment; he will bestow me on thee. (8939-8940)
   - **Hindi:** मेरे पिता फल लेने गए हैं। थोड़ी देर ठहरिए, वे स्वयं मुझे आपको सौंपेंगे।
   - **Roman:** Mere pita phal lene gaye hain. Thodi der thahariye, ve svayam mujhe aapko saunpenge.
   - **Rhubarb:** "Mere pita phal" A A A (ph is aspirated p); "lene" H; "svayam" ends A; "mujhe" A F; "saunpenge" E then A.
3. **In-Out:** 62.0-64.6 (7.0-9.6). **Who:** `@dushmanta`.
   - **English:** According to the ordinance, thou canst certainly bestow thyself. (8947-8948)
   - **Hindi:** शास्त्र के अनुसार तुम स्वयं अपना दान कर सकती हो।
   - **Roman:** Shaastra ke anusaar tum svayam apna daan kar sakti ho.
   - **Rhubarb:** "Shaastra" D; "tum" A; "svayam apna" A A; "daan" D; "ho" E.

### V12 Her condition (shot 65.0-72.0)

- **In-Out:** 65.4-71.4 (0.4-6.4)
- **Who:** `@shakuntala`, even, slow, each clause weighed; hand raised on "vachan".
- **English subtitle:** Promise truly: the son that shall be begotten on me shall become thy heir-apparent. This, O king, is my fixed resolve. (8969-8971)
- **Hindi:** सच्चा वचन दीजिए: मुझसे जो पुत्र होगा, वही आपका युवराज बनेगा। राजन्, यही मेरा अटल निश्चय है।
- **Roman:** Sachcha vachan deejiye: mujhse jo putra hoga, vahi aapka yuvraaj banega. Raajan, yahi mera atal nishchay hai.
- **Rhubarb notes:** "vachan" F; "mujhse" A F; "putra" A F; "aapka" D A; "yuvraaj" F D; "banega" A; "mera" A; "atal" H at the end.
- **Breath/effort:** inhale before "Sachcha" (65.1); a pause of 8 frames before "Raajan".

### V13 "Let it be so" (shot 72.0-77.0)

- **In-Out:** 72.3-76.2 (0.3-4.2)
- **Who:** `@dushmanta`, immediate, no pause before he answers ("without taking time to consider", 8976).
- **English subtitle:** Let it be so. I will take thee with me to my capital. I tell thee truly. (8977-8978)
- **Hindi:** ऐसा ही हो। मैं तुम्हें अपने साथ अपनी राजधानी ले चलूँगा। मैं सच कहता हूँ।
- **Roman:** Aisa hi ho. Main tumhein apne saath apni raajdhaani le chaloonga. Main sach kehta hoon.
- **Rhubarb notes:** "Aisa" C; "ho" E; "tumhein" A; "apne" A; "raajdhaani" D D; "chaloonga" H F; "hoon" F.

### V14 The king's promise of an escort (shot 77.0-83.0)

- **In-Out:** 77.2-80.8 (0.2-3.8)
- **Who:** `@dushmanta`, calling back over his shoulder while walking (mid-wide: sync the jaw, not the lips).
- **English subtitle:** I shall send thee my troops of four classes for thy escort, and take thee to my capital. (8981-8983)
- **Hindi:** मैं तुम्हारे लिए अपनी चतुरंगिणी सेना भेजूँगा, और तुम्हें अपनी राजधानी ले जाऊँगा।
- **Roman:** Main tumhaare liye apni chaturangini sena bhejoonga, aur tumhein apni raajdhaani le jaaoonga.
- **Rhubarb notes:** wide shot, so jaw only: D on "aa" vowels, F on "oo".
- **Breath/effort:** walking breath; a troubled exhale at 81.5 when he looks back.

### V15 Kanwa knows all (shot 83.0-91.0)

- **In-Out:** 85.2-90.6 (2.2-7.6)
- **Who:** `@kanwa`, gentle, certain, pleased.
- **English subtitle:** What thou hast done today has not destroyed thy virtue. The son born of thee shall be mighty and illustrious in this world. (8998-9006)
- **Hindi:** आज तुमने जो किया, उससे तुम्हारा धर्म नष्ट नहीं हुआ। तुमसे जो पुत्र होगा, वह इस संसार में महाबली और यशस्वी होगा।
- **Roman:** Aaj tumne jo kiya, usse tumhaara dharm nasht nahin hua. Tumse jo putra hoga, vah is sansaar mein mahaabali aur yashasvi hoga.
- **Optional Sanskrit opener** (added; a common blessing formula, not a Ganguli line), said before the Hindi at 84.4-85.0:
  - **Devanagari:** शुभं भवतु।
  - **IAST:** śubhaṃ bhavatu
  - **Phonetic:** SHOO-bhum BHUH-vuh-too ("may it be well")
  - **Status:** Sanskrit wording: to be verified against a critical-edition Sanskrit text; meaning verified against Ganguli line 8997-8998 (he "was pleased" and blesses her). It is our formula, so its verdict is **added**.
- **Rhubarb notes:** "Aaj" D; "dharm" ends A; "putra" A F; "mahaabali" A D A H; "hoga" E; if the Sanskrit opener is used: "śubhaṃ" F into A, "bhavatu" A F.
- **Breath/effort:** a tired out-breath as he sets the fruit basket down (83.6).

### V16 The boon (shot 91.0-97.0)

- **In-Out:** 94.0-96.8 (3.0-5.8)
- **Who:** `@shakuntala`, kneeling, looking up; quiet.
- **English subtitle:** Grant that the Paurava kings may ever be virtuous, and never be deprived of their thrones. (9024-9026)
- **Hindi:** वरदान दीजिए कि पौरव राजा सदा धर्मात्मा रहें और कभी राज्य से वंचित न हों।
- **Roman:** Varadaan deejiye ki Paurav raaja sada dharmaatma rahein aur kabhi raajya se vanchit na hon.
- **Rhubarb notes:** "Varadaan" F D; "Paurav" A E F; "dharmaatma" A D A; "kabhi" A (bh); "vanchit" F.

## Scene 13 The Boy Who Tamed Lions (V17-V20)

### V17 (shot 97.0-104.0): no lines

- **@bharata_boy:** a run of laughter (98.0-99.6), a grunt of effort as he loops the vine on the tiger (102.4). Mouth: D on the laugh, A-B on the grunt.

### V18 Sarvadamana (shot 104.0-109.0)

- **In-Out:** 104.3-107.0 (0.3-3.0)
- **Who:** the asylum's ascetics (group; no cast tag), two or three voices together, chant-like.
- **English subtitle:** Let him be called Sarvadamana, the subduer of all. (9053-9054)
- **Hindi:** यह सब जीवों का दमन करता है, इसलिए इसका नाम सर्वदमन हो!
- **Roman:** Yah sab jeevon ka daman karta hai, isliye iska naam Sarvadaman ho!
- **Rhubarb notes:** loose sync on the two nearest faces only: A on "sab", "daman", "naam"; E on "ho".

### V19 Kanwa sends her to her husband (shot 109.0-115.0)

- **In-Out:** 109.4-114.6 (0.4-5.6)
- **Who:** `@kanwa`, a command to his disciples, kind but final.
- **English subtitle:** Bear ye without delay this Sakuntala with her son from this abode to that of her husband. (9058-9060)
- **Hindi:** शिष्यो, बिना देर किए शकुन्तला और इसके पुत्र को इसके पति के घर पहुँचा दो।
- **Roman:** Shishyo, bina der kiye Shakuntala aur iske putra ko iske pati ke ghar pahuncha do.
- **Rhubarb notes:** "Shishyo" E; "bina" A; "putra" A F; "pati" A; "pahuncha" A F D; "do" E.
- **Breath/effort:** Shakuntala's small breath in at 112.0 (she tightens her hold on the boy's hand); no voice.

## Scene 14 The King Who Forgot (V21-V28)

Screen direction: Shakuntala and the boy LEFT facing right, Dushmanta RIGHT facing left.

### V22 Shakuntala line 1 (shot 126.0-132.0)

- **In-Out:** 126.6-131.0 (0.6-5.0)
- **Who:** `@shakuntala`, even, formal, carrying across the hall.
- **English subtitle:** This is thy son, O king! Let him be installed as thy heir-apparent. (9072-9073)
- **Hindi:** राजन्, यह आपका पुत्र है। इसे युवराज के पद पर अभिषिक्त कीजिए।
- **Roman:** Raajan, yah aapka putra hai. Ise yuvraaj ke pad par abhishikt keejiye.
- **Rhubarb notes:** "Raajan" D; "aapka" D A; "putra" A F; "yuvraaj" F D; "pad par" A A; "abhishikt" A (bh).
- **Breath/effort:** inhale at 126.3 after the bow.

### V23 Dushmanta's first denial (shot 132.0-137.0), proposed

- **In-Out:** 133.0-136.8 (1.0-4.8)
- **Who:** `@dushmanta`, flat, cold, deliberate. **Proposed by Claude; sai to confirm.** If the one-line lock stands,
  this shot plays silent and the cue is dropped.
- **English subtitle:** I do not remember anything. Who art thou? Go or stay or do as thou pleasest. (9080-9083)
- **Hindi:** मुझे कुछ भी स्मरण नहीं। तुम कौन हो? जाओ, रहो, जो चाहो करो।
- **Roman:** Mujhe kuchh bhi smaran nahin. Tum kaun ho? Jaao, raho, jo chaaho karo.
- **Rhubarb notes:** "Mujhe" A F; "bhi" A; "smaran" A; "Tum" A; "kaun ho" E E; "chaaho" D E; "karo" E, then X and hold.

### V24 Like a wooden post (shot 137.0-141.0): no line

- **@shakuntala:** a held breath (137.0-139.0), lips pressed (A), a tremor on the lower lip (139.2-139.8, alternate A and X
  on twos), then one controlled breath out through the nose (140.2-141.0). No voice.

### V25 Shakuntala line 3 (shot 141.0-151.0)

- **In-Out:** 141.5-150.4 (0.5-9.4)
- **Who:** `@shakuntala`, starts low and hurt, ends cold and certain; never shouting.
- **English subtitle:** Knowing everything, O monarch, how thou, like an inferior person, thus say that thou knowest it not? Thy heart is a witness to the truth or falsehood of this matter. (9091-9093)
- **Hindi:** राजन्, सब कुछ जानते हुए भी आप एक साधारण मनुष्य की तरह क्यों कहते हैं कि आप नहीं जानते? इस बात के सच-झूठ का साक्षी आपका अपना हृदय है।
- **Roman:** Raajan, sab kuchh jaante hue bhi aap ek saadhaaran manushya ki tarah kyon kehte hain ki aap nahin jaante? Is baat ke sach-jhooth ka saakshi aapka apna hriday hai.
- **Rhubarb notes:** "sab" A; "saadhaaran" D D; "manushya" A F; "kyon" E; "jhooth" F; "saakshi" D; "aapka apna" D A A; "hriday" B, end on X.
- **Breath/effort:** a sharp inhale before "Is baat" (146.4); this is the turn from hurt to judgement.

### V26 Shakuntala line 7 (shot 151.0-159.0)

- **In-Out:** 151.4-158.4 (0.4-7.4)
- **Who:** `@shakuntala`, quieter, the wound showing; no tears fall.
- **English subtitle:** What sinful act did I do, of old, in some other life that I was in infancy cast away by my parents and at present am cast away by thee! (9189-9191)
- **Hindi:** पिछले जन्म में मैंने कौन-सा पाप किया था, कि बचपन में माता-पिता ने मुझे त्याग दिया, और आज आप मुझे त्याग रहे हैं!
- **Roman:** Pichhle janm mein maine kaun-sa paap kiya tha, ki bachpan mein maata-pita ne mujhe tyaag diya, aur aaj aap mujhe tyaag rahe hain!
- **Rhubarb notes:** "Pichhle" A H; "janm" ends A; "paap" A D A; "bachpan" A A; "maata-pita" A D A; "mujhe" A F; "tyaag" D.
- **Breath/effort:** a catch in the breath after "tyaag diya" (155.2, 5 frames).

### V27 "Go withersoever thou choosest" (shot 159.0-164.0)

- **In-Out:** 159.6-162.6 (0.6-3.6)
- **Who:** `@dushmanta`, the locked one line (9213-9214); dismissive, looking away at the end.
- **English subtitle:** I don't know thee. Go withersoever thou choosest. (9213-9214)
- **Hindi:** मैं तुम्हें नहीं जानता। जहाँ चाहो, चली जाओ।
- **Roman:** Main tumhein nahin jaanta. Jahaan chaaho, chali jaao.
- **Rhubarb notes:** "Main tumhein" A A; "jaanta" D; "Jahaan" D; "chali" H; "jaao" D E.

### V28 Shakuntala line 10 (shot 164.0-176.0)

- **In-Out:** 164.4-175.0 (0.4-11.0)
- **Who:** `@shakuntala`, clear authority, slow, the climax of the scene.
- **English subtitle:** Truth is God himself; Truth is the highest vow. Therefore, violate not thy pledge, O monarch! ... this son of mine shall rule the whole Earth surrounded by the four seas. (9269-9275)
- **Hindi:** सत्य ही परब्रह्म है, सत्य ही सबसे बड़ा व्रत है। इसलिए राजन्, अपना वचन मत तोड़िए! ... मेरा यह पुत्र चारों समुद्रों से घिरी सारी पृथ्वी पर राज करेगा।
- **Roman:** Satya hi parabrahm hai, satya hi sabse bada vrat hai. Isliye raajan, apna vachan mat todiye! ... Mera yah putra chaaron samudron se ghiri saari prithvi par raaj karega.
- **Optional Sanskrit** (sai's choice: speak it before the Hindi, or keep Hindi only; adds about 5 s, so V28 would need 15-16 s):
  - **Devanagari:** राजन् सत्यं परं ब्रह्म सत्यं च समयः परः। मा त्याक्षीः समयं राजन् सत्यं संगतमस्तु ते॥
  - **IAST:** rājan satyaṃ paraṃ brahma satyaṃ ca samayaḥ paraḥ / mā tyākṣīḥ samayaṃ rājan satyaṃ saṃgatam astu te
  - **Phonetic:** RAA-jun SUT-yum PUH-rum BRUH-muh, SUT-yum chuh SUH-muh-yuh PUH-ruh; MAA TYAAK-shee SUH-muh-yum RAA-jun, SUT-yum SUM-guh-tum US-too tay
  - **Status:** Sanskrit wording: to be verified against a critical-edition Sanskrit text; meaning verified against Ganguli line 9269-9271 ("Truth is God himself; Truth is the highest vow. Therefore, violate not thy pledge, O monarch! Let Truth and thee be even united.").
- **Rhubarb notes:** "Satya" B; "parabrahm" A A, end A; "sabse bada" A A D; "vrat" F; "apna vachan mat" A F A; "Mera" A; "putra" A F; "samudron" A F E; "prithvi par" A A; "raaj" D, hold 4 frames; Sanskrit: "brahma" A, "samayaḥ" A, "mā" A into D.
- **Breath/effort:** a full inhale at 164.1; a 10-frame pause at the "..." (168.9-169.3); she turns on the last word.

## Scene 15 The Voice From Heaven (V29-V35)

### V29 (shot 176.0-180.0): no line

Footsteps only; the boy's quick steps beside hers.

### V30 The voice from the sky (shot 180.0-194.0), no lip-sync

- **In-Out:** 180.4-193.6 (0.4-13.6)
- **Who:** `voice_from_sky` (no cast tag, no visible form: 9281). Deep, clear, neither male nor female; two voices an
  octave apart, mixed as one, dry and close (not reverb-heavy).
- **English subtitle:** The mother is but the sheath of flesh; the son sprung from the father is the father himself. Cherish thy son, O Dushmanta, and insult not Sakuntala. Sakuntala hath spoken the truth. This thy son shall be known by the name of Bharata. (9283-9294)
- **Hindi (Option A, Hindi only, about 13 s):** माता तो केवल देह का आवरण है; पिता से जन्मा पुत्र पिता ही है। दुष्यन्त, अपने पुत्र का भरण करो, शकुन्तला का अपमान मत करो। शकुन्तला ने सत्य कहा है। हमारे वचन से तुम इसका भरण करोगे, इसलिए तुम्हारा यह पुत्र भरत नाम से जाना जाएगा।
- **Roman:** Maata to keval deh ka aavaran hai; pita se janma putra pita hi hai. Dushyant, apne putra ka bharan karo, Shakuntala ka apmaan mat karo. Shakuntala ne satya kaha hai. Hamaare vachan se tum iska bharan karoge, isliye tumhaara yah putra Bharat naam se jaana jaayega.
- **Option B (Sanskrit, with the Hindi line "शकुन्तला ने सत्य कहा है" between the verses; about 14 s):**
  1. **Devanagari:** माता भस्त्रा पितुः पुत्रो येन जातः स एव सः। भरस्व पुत्रं दुष्यन्त मावमंस्थाः शकुन्तलाम्॥
     - **IAST:** mātā bhastrā pituḥ putro yena jātaḥ sa eva saḥ / bharasva putraṃ duṣyanta māvamaṃsthāḥ śakuntalām
     - **Phonetic:** MAA-taa BHUS-traa PI-tooh POO-tro, YAY-nuh JAA-tuh suh AY-vuh suh; BHUH-rus-vuh POO-trum DOOSH-yun-tuh, MAA-vuh-mum-sthaah shuh-KOON-tuh-laam
     - **Status:** Sanskrit wording: to be verified against a critical-edition Sanskrit text; meaning verified against Ganguli line 9283-9285. (The critical edition is believed to spell the king Duḥṣanta; check.)
  2. **Hindi bridge:** शकुन्तला ने सत्य कहा है। (Shakuntala ne satya kaha hai.) Ganguli 9287-9288.
  3. **Devanagari:** भर्तव्योऽयं त्वया यस्माद् अस्माकं वचनादपि। तस्माद् भवत्वयं नाम्ना भरतो नाम ते सुतः॥
     - **IAST:** bhartavyo 'yaṃ tvayā yasmād asmākaṃ vacanād api / tasmād bhavatv ayaṃ nāmnā bharato nāma te sutaḥ
     - **Phonetic:** BHUR-tuv-yo-yum TVUH-yaa YUS-maad, US-maa-kum VUH-chuh-naa-duh-pee; TUS-maad BHUH-vut-vuh-yum NAAM-naa, BHUH-ruh-to NAA-muh tay SOO-tuh
     - **Status:** Sanskrit wording: to be verified against a critical-edition Sanskrit text; meaning verified against Ganguli line 9292-9294.
- **Mouth:** none. Animate the court instead: every face lifts on the first word (180.6); the king's lips part (B) on "Bharata" (192.8) as he rises.
- **Breath/effort:** no breath in the voice itself (it is not a body). Court: a collective intake at 180.5.

### V31 "I myself know this one to be my son" (shot 194.0-201.0)

- **In-Out:** 194.4-200.6 (0.4-6.6)
- **Who:** `@dushmanta`, relieved, warm, to his priests and ministers.
- **English subtitle:** I myself know this one to be my son. Had I taken him on Sakuntala's words alone, my people would have been suspicious. (9297-9300)
- **Hindi:** मैं स्वयं जानता था कि यह मेरा पुत्र है। यदि केवल शकुन्तला के कहने पर इसे अपना लेता, तो मेरी प्रजा संदेह करती।
- **Roman:** Main svayam jaanta tha ki yah mera putra hai. Yadi keval Shakuntala ke kehne par ise apna leta, to meri praja sandeh karti.
- **Rhubarb notes:** "svayam" ends A; "mera putra" A A F; "keval" H; "apna" A; "praja" A D; "sandeh" C.
- **Breath/effort:** a long relieved exhale before he speaks (194.0-194.4).

### V32 (shot 201.0-206.0): no line

- **@dushmanta:** an audible breath as he smells the boy's head (202.6). **@bharata_boy:** steady nose breathing, mouth closed (X).

### V33 To Shakuntala (shot 206.0-213.0)

- **In-Out:** 206.4-212.4 (0.4-6.4)
- **Who:** `@dushmanta`, low, only for her.
- **English subtitle:** My union with thee took place privately. Therefore I was thinking of how best to establish thy purity. (9313-9314)
- **Hindi:** हमारा मिलन एकांत में हुआ था। इसलिए मैं सोच रहा था कि सबके सामने तुम्हारी पवित्रता कैसे सिद्ध हो।
- **Roman:** Hamaara milan ekaant mein hua tha. Isliye main soch raha tha ki sabke saamne tumhaari pavitrata kaise siddh ho.
- **Rhubarb notes:** "Hamaara" A D; "milan" A H; "soch" E; "sabke saamne" A A; "pavitrata" A F; "ho" E.
- **Breath/effort:** Shakuntala's one exhale at 212.6 (nose; mouth stays X).

### V34 (shot 213.0-219.0): no line

Conch and chant (sound design, not dialogue). The boy's breath steady.

### V35 Vyasa closes (shot 219.0-228.0), VO

- **In-Out:** 220.0-226.6 (1.0-7.6)
- **Who:** `@vyasa`, VO (same voice as sc01), quiet, unhurried. Loose sync only if his mouth reads in 219.0-222.0.
- **English subtitle:** It is from that Bharata that the great race is named. This is the line that ends with the Kurus. (Ganguli 9333-9337 for the first sentence; the second is ours, **dramatised**)
- **Hindi:** उसी भरत से यह महान वंश भरतवंश कहलाया। यही वह वंश है, जिसकी कथा कुरुओं पर आकर पूरी होती है।
- **Roman:** Usi Bharat se yah mahaan vansh Bharatvansh kahlaaya. Yahi vah vansh hai, jiski katha Kuruon par aakar poori hoti hai.
- **Rhubarb notes (if synced):** "Usi" F; "Bharat" A; "mahaan" A D; "Kuruon" F F E; "poori" A F.
- **Breath/effort:** none; the stylus scratch and the fire carry the silence after 226.6.
