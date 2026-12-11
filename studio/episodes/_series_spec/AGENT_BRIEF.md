# Series spec brief (Task 3, 2026-12-11)

Shared rules for every agent writing episode specs (`S1E02` to `S7E24`), finishing S1E01 sc02/sc03, or writing cast passports.
Branch: `claude/duet-t3-series-episodes-cast`. Repo root: `/home/claude/mahabharat`.

## Folder limits (hard)

Write ONLY inside `studio/episodes/` and `studio/cast/`. Never touch `studio/tools/`, `studio/assets/`, `docs/`, `world/`,
`studio/refs/`, `mahabharat-research/` (read-only for you). Never touch another agent's episode folder or cast folder.
Do not run git commands (the lead commits). No network installs. No paid APIs, no image or video generation.

## Canon sources (read, cite, never invent)

- Text: Ganguli translation, `mahabharat-research/source/Bxx-*.txt`. Cite LINE NUMBERS in that file, found with `grep -n`.
- Chapter map: `mahabharat-research/db/chapters.csv` (chapter_id, start_line, end_line, summary); scenes and shots in
  `db/scenes.csv`, `db/shots.csv` (have `source_line`). Use these to find ranges fast, then read the text itself.
- Series bible: `studio/bible.md` (style, Never rules), `mahabharat-research/BIBLE.md` (characters, places, timeline),
  `studio/series_plan.md` (episode list, key scenes, chapter ids), `studio/pipeline.md`, `docs/NEXT_TASKS.md` (Decisions A-E).
- Model to copy for format: `studio/episodes/s1e01_the_scribe/canon_check.md`, `.../sc01/shots.json`,
  `studio/episodes/ep01_arjuna_vs_karna/shots.json` (route fields), `studio/cast/krishna/passport.md`.

Verdicts: **canon** (in Ganguli as shown), **dramatised** (Ganguli event, staged or compressed by us), **added** (not in
Ganguli, kept on purpose), **changed** (differs from Ganguli). Any popular TV/folk version that Ganguli does not have
(e.g. Draupadi's "blind man's son" taunt, Karna rejected at the swayamvara for caste in the exact TV form, Krishna
sending the sari visibly, Ekalavya's statue worship details, Shakuni's dice made of his father's bones, Barbarika,
Kalidasa's ring) must NOT be staged as canon. Log each such myth you meet in your episode's `canon_check.md` under
"TV and folk myths kept out" with the Ganguli line that shows what really happens. The lead merges them into
`studio/episodes/CANON_WARNINGS.md`.

## Production locks (Decision A, 9 Dec 2026, sai)

- `route: "ai"` (Wan 2.2 / LTX image-to-video, driven by our own render or locked key frame) is ALLOWED ONLY when
  `shot_type` is one of `establishing_wide`, `crowd`, `sky`, `water`.
- Every hero close-up, dialogue, action, combat, astra, sacred/divine or emotional shot is `route: "3d"`
  (Blender 5.3 + Unreal 5.8). Tool lock: Blender 5.3, UE 5.8.
- Every `ai` shot needs a `route_note` saying what render or key frame drives it and what stays 3D on top.
- Bible Never rules: no gore (deaths shown by light, silhouette, sound), no real-actor likeness, no text in frame,
  no crowds in close shots, no Western fantasy armour, no stirrups or horned saddles, Vedic-era material culture.
- Screen direction must be stated per scene for any confrontation (who is LEFT facing right).

## Episode folder layout (S1E02..S7E24)

`studio/episodes/s<S>e<EE>_<slug>/` (season one digit, episode two digits, e.g. `s2e06_house_of_lac`). Files:

1. `episode.md`: title, season/episode, logline (1-2 lines), runtime target (about 1200 s), source chapters with line
   ranges, scene breakdown table (13 to 15 scenes: Sc, Title, What we show, Ganguli lines, Verdict, World, Dur s),
   cast list (tags), worlds used, 9:16 Shorts plan (which scenes release as Shorts), open questions for sai.
2. `shots.json`: the episode production spec (schema below). Anchor shots: 4 to 6 per scene, so 55 to 85 per episode.
   Each anchor shot is a real shot card (it expands to 3-5 cuts at animatic). Sum of shot `dur` must be within 10%
   of `runtime_s`; shots inside a scene sum to that scene's `dur_s`.
3. `canon_check.md`: same format as S1E01's: scene table with lines and verdicts, the key quotes (short, verbatim, with
   line numbers), "Notes on things people expect but Ganguli does not have", "TV and folk myths kept out", period and
   look checklist for the episode, new characters needed (passports), sign-off boxes (unticked; sai signs).
4. `sound_cues.md`: per scene cue sheet: music cue (drone, drums, conch, silence), ambience, SFX with Freesound ids from
   `studio/refs/asset-catalogue/freesound_picks.csv` (`FS-<id>`), Foley, VO/dialogue lines (who, line, approx seconds,
   Ganguli line), and lip-sync notes. Dialogue is subtitled in the edit, never baked into frames.

## shots.json schema (episode level)

```json
{
  "episode": "s2e06_house_of_lac",
  "season": 2, "ep": 6,
  "title": "The House of Lac",
  "runtime_s": 1200,
  "aspect": "16:9 with 9:16 safe centre band",
  "source": "Ganguli, Adi Parva (mahabharat-research/source/B01-adi.txt) lines A-B",
  "location": "default location text for prompts",
  "scenes": [
    {"id": "sc01", "title": "...", "dur_s": 80, "lines": "5501-5560", "verdict": "canon",
     "matched_ue5_world": "/Game/Hastinapur/L_Hastinapur", "world_code": "HST",
     "location": "...", "screen_direction": "Pandavas LEFT facing right; Purochana RIGHT"}
  ],
  "shots": [
    {"id": "E06-01-01", "scene": "sc01", "dur": 16,
     "chars": ["@yudhishthira", "@kunti"],
     "beat": "hook|setup|reaction|twist|accident|action|resolution|transition",
     "shot_type": "establishing_wide|crowd|sky|water|wide_action|medium|two_shot|over_shoulder|hero_closeup|insert|action|sacred",
     "panel": "short_snake_case_label",
     "camera": "Extreme wide, 24mm, slow push-in",
     "lens_mm": 24, "camera_move": "slow push-in",
     "action": "the one action",
     "frame": "the calm starting picture (for frame prompts)",
     "motion": ["0-6s: ...", "6-16s: ..."],
     "sound": "...",
     "dialogue": [{"who": "@vidura", "line": "English subtitle line", "lang": "hi", "lines": "5620"}],
     "grade": "S|A|B|C",
     "route": "3d|ai",
     "route_note": "only required for ai",
     "matched_ue5_world": "/Game/...",
     "assets": {"megascans": ["MS-xxxxxxxx"], "sketchfab": ["SK-..."], "freesound": ["FS-123"],
                "polyhaven": ["PO-..."], "ambientcg": ["AM-..."], "mixamo": ["MX-..."], "built": ["SM_krk_conch", "UE-...", "FX-..."], "india_pack": ["kalash"], "planned": ["PLAN-045"]},
     "ref": "",
     "canon": {"lines": "5501-5512", "verdict": "canon"}
    }
  ]
}
```

- `chars` use `@tag` = folder name in `studio/cast/` (e.g. `@bhishma`, `@draupadi`, `@devavrata_young`). If a character
  has no passport yet, still tag it and list it in `episode.md` under "Passports needed". Animals and crowds are NOT tags.
- `matched_ue5_world` values: `/Game/Kurukshetra/L_Kurukshetra`, `/Game/Hastinapur/L_Hastinapur`,
  `/Game/Cities/Dwaraka/L_Dwaraka`, `/Game/ForestRuins/L_ForestRuins`, or a NEW world named in Task 2's plan
  `/Game/Unbuilt/L_<Name>` (Hastinapur sabha uses L_Hastinapur; new: L_Panchala, L_Mathura, L_HillKingdoms,
  L_ExileCamps, L_Vishvarupa, L_Hermitage, L_Varanavata, L_Khandava, L_MayaSabha, L_Virata, L_Himalaya, L_Ganga).
  Mark new worlds in `episode.md` "Worlds needed".
- Asset ids: pick real rows from `studio/refs/asset-catalogue/master_register/master_register.csv` (`id` column: MS- Megascans, SK- Sketchfab, FS- Freesound, PO- Poly Haven, AM- ambientCG, MX- Mixamo, PLAN- planned our-build, SM_krk_*/UE-/HST-/FX-/CAST- built; e.g.
  `MS-b8a6684c`, `FS-718749`, `PLAN-045`). Filter by its `episodes` and `worlds` columns. Use 2-6 relevant ids per
  shot. `india_pack` = short names of Task 2's planned kit (ratha, palki, kalash, matka, havan_kund, deepam,
  palm_leaf_manuscript, shankha, gada, chakra, trishul, quiver, bow_gandiva, torana, sabha_throne, ghat_steps,
  thatched_hut, carved_screen, sandstone_pillar, swayamvara_pavilion). Never invent master_register ids.
- Shot id: `E<EE>-<scene number two digits>-<shot two digits>` (e.g. `E06-03-02`).

## Passport format (studio/cast/<tag>/passport.md)

Must keep the exact heading `## Descriptor (paste verbatim, never shorten)` followed by ONE blank line and ONE paragraph
(the tools read the first paragraph). Then sections: Signature items, Tell, Drift check, Costume (by age/stage of story),
Props and weapons (with canon names), Voice (Hindi VO casting note: age, pitch, timbre, pace; Sanskrit names'
pronunciation in simple phonetics), Rig spec (height cm, build, head-to-body ratio, Rigify notes, face shape keys for
Rhubarb lip-sync A-H + X, cloth/hair sim), Age variants (each with its own one-paragraph descriptor if the character
appears at very different ages, e.g. boy/young/old), Canon sources (Ganguli file + line numbers for every physical
fact), Period rules, Status line. Status for new or upgraded passports: `v2 · text lock candidate (Claude, 2026-12-11);
sheet and sai's lock pending`. Never claim sai approved anything. Never edit a LOCKED passport (arjuna, karna, krishna,
shalya, arjuna_bare). Keep existing draft descriptors consistent: improve, do not contradict shots already written.
Physical facts not in Ganguli are design choices: say so.

## Validate before you finish

Run `python3 studio/episodes/_series_spec/validate_specs.py studio/episodes/<your_folder>` from the repo root and fix
every ERROR (warnings are fine but read them). It checks the schema, the route lock, asset ids against the master
register, line ranges inside the source file, and duration sums.

## Cast tags (use exactly these; add new ones in the same lower_snake style)

vyasa, ganesha, brahma, dushmanta, shakuntala, kanwa, bharata_boy, menaka, viswamitra, shantanu, ganga, devavrata
(young Bhishma, S1E02 only), bhishma, satyavati, amba, ambika, ambalika, dhritarashtra, gandhari, pandu, kunti, madri,
vidura, drona, kripa, ashvatthama, karna, arjuna, krishna, shalya, duryodhana, duhshasana, shakuni, yudhishthira, bhima,
nakula, sahadeva, draupadi, drupada, dhrishtadyumna, shikhandi, ekalavya, hidimba, hidimbi, ghatotkacha, vaka, purochana,
subhadra, balarama, agni, indra, maya, jarasandha, shishupala, kirata_shiva, nala, damayanti, brihadashwa, hanuman,
jayadratha, savitri, satyavan, yama, markandeya, yaksha, kichaka, virata, uttara, sudeshna, sanjaya, abhimanyu, surya,
parashurama, kritavarma, uttara_kumara (Virata prince; uttara = princess).
Karna, Arjuna, Krishna, Shalya are LOCKED heroes: use their tags, never edit their passports.
