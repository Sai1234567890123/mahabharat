# World concept art with Nano Banana 3: paste-ready prompts for every Mahabharat world

Written 10 Dec 2026 for sai (Gemini app, Google AI Pro). This is the same method we used for Hastinapur
(`world/ASSEMBLY_METHOD.md`, `HASTINAPUR_CITY_PLAN.md`), upgraded for Nano Banana 3 (NB3), and extended to all
21 worlds the 24-episode series plan needs (`studio/series_plan.md`).

The order for every world is always the same:

1. **Concept pack** (this file, part 3): 8 images per world. Pick the best, fix with NB3 edits, lock it.
2. **Kit sheet**: one image that breaks the locked concept into numbered buildable pieces.
3. **Asset isolation**: one transparent-background image per piece, ready for TRELLIS.2.
4. **3D**: TRELLIS.2 for carved/organic pieces, Blender scripts for architecture and repeated kit.
5. **Blender**: clean-up, scale, materials, export FBX.
6. **Unreal 5.8**: assemble the level, Megascans from the bucket, NB3 matte layers as far plates.
7. **Check**: screenshot against the locked concept, score, fix the biggest gap, repeat.

Part 4 explains steps 2 to 7 in detail. Part 5 covers the asset sheets for the full library.

---

## Part 1. What is new in Nano Banana 3 and how we use each feature

Nano Banana 3 launched on 8 Dec 2026 in the Gemini app, Flow, AI Studio and Antigravity. These are the features
that matter for us, and where this pack uses them.

| NB3 feature | What it does | How we use it here |
|---|---|---|
| **Multiple reference images, style and subject consistency** | Keeps a style, a character or a place consistent across a set of images | Attach the same 3 style references to every prompt of a world, so all 8 images of a world look like one film. Attach the locked wide shot to every later prompt of that world. |
| **Multi-turn edits that keep the rest unchanged** | Change one thing per turn, the rest of the picture stays | Lighting variants (dawn, noon, sunset, night, storm) are made as edit turns of the locked wide, so the layout never drifts. |
| **Select (tap, doodle or describe an object) and Erase** | Change or remove one object only | Fix a wrong dome, remove a modern-looking object, add a statue, without regenerating. |
| **Hex-code recolour** | Recolour an object to an exact hex | Lock the bible palette: marble `#EFE6D2`, gold `#D9A532`, Pandava saffron `#E8871E`, Kaurava red `#7A1A12`. |
| **Layers** (split a flat image into background, objects and text, with the hidden parts filled in) | Turns one painting into separate plates | Split each locked wide into sky / far city / mid / foreground layers. The far layers become painted matte plates in Unreal (bible rule: "mid ground is 3D, far ground is paint"). |
| **Transparent background** | Any subject cut out on transparency | Asset isolation images for TRELLIS.2 (cleaner than "white background"; no shadow to remove). |
| **Upscale to 4K and 8K** (native 1K/2K) | High-res output | Matte plates and sky domes at 8K; concept frames and kit sheets at 4K; TRELLIS inputs at 2K (TRELLIS.2 does not need more). |
| **Resize / aspect ratios** 16:9, 4:3, 1:1, 3:4, 9:16 | Reframe an image | 16:9 for wides, 9:16 for the Shorts safe check, 1:1 for asset isolation. |
| **Legible text in images** | Clean labels | Kit sheets and plan maps get numbered labels, so each piece has an id that matches the asset register. Never use text in story frames. |
| **Saved custom style with `@mention`** (Gemini app editor) | Save colours and fonts as a reusable style | Save the palette as `@mahabharat` once (part 2), then add `@mahabharat` to a Restyle edit when a frame drifts off palette. |
| **Up to 10 variations per prompt** (Pro) | More takes per prompt | Ask for 4 to 10 variations of each wide, keep 1. |
| **SynthID and C2PA credentials** | Invisible watermark on every image | Fine for concept art. Keep the original NB3 files in the log; final frames are our own renders, not NB3 images. |

Sources: [Google blog](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/),
[Gemini app post](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/),
[DataCamp overview](https://www.datacamp.com/blog/nano-banana-3),
[9to5Google](https://9to5google.com/2026/12/08/nano-banana-3-launch/). Google has not published the maximum number of
reference images for NB3; this pack never attaches more than 6 at once, which is safe.

---

## Part 2. Set-up (do once)

### 2.1 Save the palette as a custom style

In the Gemini app image editor, save a style named **mahabharat** with these colours:
`#EFE6D2` marble, `#D9A532` gold, `#8EC5E8` sky, `#FFC27A` sun key, `#3E5A86` shadow blue, `#E8871E` saffron,
`#2E6B3F` malachite green, `#7A1A12` Kaurava red, `#B48A5A` war dust, `#0E2347` night blue, `#F3EBC7` moon.
No fonts needed (we never put text in story frames).

### 2.2 Make a Gem (optional, saves pasting)

Create a Gem called **Mahabharat World Painter** and paste the STYLE LOCK and HOUSE RULES below into its instructions.
Then each prompt in part 3 can be pasted alone. If the Gem does not make images with NB3 in your account, paste the
STYLE LOCK in front of each prompt instead.

### 2.3 STYLE LOCK (paste in front of every world prompt)

> Concept painting for an Indian epic animated series, the Mahabharata. Classical oil-painting finish with visible
> brushwork on a painted 3D world: broad soft value shapes, crisp silhouettes, soft interiors. Warm low-sun key light
> (#FFC27A) against cool blue shadow and fill (#3E5A86), shadows lean blue not brown. Very saturated but controlled
> colour: white and cream marble (#EFE6D2), polished gold leaf (#D9A532), deep green malachite (#2E6B3F), saffron
> (#E8871E) and deep red (#7A1A12) silk. Colossal mythic scale: architecture and statues tens of metres high, tiny
> people, elephants or horses for scale. Layered depth: a framed foreground (flowers, carvings, cloth, branches), a
> detailed mid ground, far layers fading into pastel haze with god rays. Ancient India, before any Islamic, colonial or
> modern architecture. Wide cinematic lens, 2.39:1 composition inside a 16:9 frame, main subject inside the centre 9:16
> band.

### 2.4 HOUSE RULES (paste at the end of every world prompt)

> Original design. No text, letters, logos, watermarks or signatures. No real people or actor likeness. No gore.
> No Western fantasy castles or armour, no onion domes of Mughal type with minarets, no glass, no electric lights, no
> concrete. No flat cartoon, no cel shading, no vector look, no plastic 3D look.

### 2.5 What to attach (references)

Only our own images go to the model (house rule in `docs/RULES.md`): sai's own concept paintings in
`studio/refs/concept/`, our renders, and our locked sheets. Never film or TV frames, never other artists' work, never
the trailer-analysis screenshots.

Every world prompt attaches **3 style references** plus the **world references** listed in its table:

| Slot | File | Why |
|---|---|---|
| S1 | `studio/refs/concept/concept_26.jpeg` (royal city painting) | Marble and gold surfaces, sky colour |
| S2 | `/mnt/project-files/keyframes_nb3/best/A02.jpg` (approved teaser key frame) | Our series light: gold key, blue shadow, dust |
| S3 | `/mnt/project-files/hastinapur_palace_pick.png` (approved Hastinapur palace) | Our architecture detail level |

From the second prompt of a world onwards, also attach **that world's locked wide (W1)** so the world stays one place.

### 2.6 How to run one world (the loop)

1. Paste W1 with S1 to S3. Ask for 4 to 10 variations. Keep the best one. That is the **locked wide**.
2. Score it: in a new chat, attach it and ask Gemini "Score this concept from 0 to 100 against the STYLE LOCK, list
   the three biggest gaps". Keep 80 and above. (Our scripted judge `gemini-4-argon` gives the same kind of score;
   expect about 5 points of swing between runs.)
3. Fix the gaps with Select and edit turns, one change per turn, saying what must stay the same.
4. Paste W2 to W8 with the locked wide attached.
5. Save every kept image to `C:\Users\dharm\Downloads\conceptartmahabharat\<world_id>\` with the file names in the
   tables, and log the prompt and score in `studio/log.md` (bible law 2: an unlogged good image cannot be made again).

---

## Part 3. The worlds

The 21 worlds below are ordered by when the series needs them. "Ep" means series-plan episode.

| # | World id | World | Ep | Status today |
|---|---|---|---|---|
| 1 | VYC | Vyasa's riverbank hermitage | 1 | Built in Blender (`world/hermitage`), look upgrade |
| 2 | KNV | Kanva's hermitage on the Malini river (Shakuntala) | 1 | New |
| 3 | HST | Hastinapur, royal capital (white marble re-skin) | 2-5, 9-10, 16, 24 | Built, re-skin owed |
| 4 | GNG | Ganga riverbank and the celestial river | 2 | New |
| 5 | KSH | Kashi swayamvara hall | 3 | New |
| 6 | ARN | The tournament arena of the princes | 5 | New |
| 7 | VNV | Varanavata, the house of lac (and Hidimba forest) | 6 | New |
| 8 | PNC | Kampilya, Drupada's swayamvara pavilion | 7 | New |
| 9 | KHD | Khandava forest and its burning | 8 | New |
| 10 | IND | Indraprastha city | 8-10 | Blender/Unreal v1-v2 exist |
| 11 | MYS | Maya Sabha, the hall of illusions and the dice hall | 9-10 | New (concepts 50, 53) |
| 12 | DWK | Dwaraka, the sea city | 8, 16 | Blender/Unreal v1-v2 exist |
| 13 | KMY | Kamyaka and Dvaita forests of exile, Yaksha lake | 11-14 | Forest ruins level exists |
| 14 | HIM | Himalaya: Indrakila (Kirata), Gandhamadana (Hanuman) | 11, 13 | New |
| 15 | NSD | Nishadha and Vidarbha (Nala and Damayanti) | 12 | New |
| 16 | SAV | Savitri's forest and Yama's road | 14 | New |
| 17 | MTS | Virata's Matsya palace and dance hall | 15 | New |
| 18 | KRK | Kurukshetra battlefield | 17-22 | Built, look pass owed |
| 19 | CMP | The war camps (Pandava and Kaurava) by night | 18-20, 23 | Partly in Kurukshetra kit |
| 20 | DVL | Dvaipayana lake (the mace duel) | 22 | New |
| 21 | CSM | Cosmic: Vishvarupa, Vyasa's vision, Svarga | 16-17, later | FX world |
| (22) | VRN | Vrindavan and Yamuna by moonlight (flashbacks, side stories) | later | Blender/Unreal v1-v2 exist |

Each world has 8 prompts:

| Code | Shot | Ratio, size | Purpose |
|---|---|---|---|
| W1 | Establishing wide | 16:9, 4K | The locked look of the world |
| W2 | Aerial plan view | 1:1, 4K | Layout for the Unreal level (numbered zones) |
| W3 | Ground-level mid shot | 16:9, 2K | What the camera sees at eye level, scale of streets and paths |
| W4 | Hero landmark close | 16:9, 2K | The most important building or object at detail level |
| W5 | Interior or second location | 16:9, 2K | The inside space scenes happen in |
| W6 | Lighting variants | 16:9, 2K, edit turns of W1 | Dawn, sunset, night, storm, as the episodes need |
| W7 | Kit sheet | 16:9, 4K | Every buildable piece, numbered, for TRELLIS.2 and Blender |
| W8 | Matte layers | Layers of W1, 8K | Sky, far, mid, foreground plates for Unreal |

W6, W7 and W8 use the same text for every world (templates at the end of part 3), with the world's own list filled in.

---

### World 1. VYC: Vyasa's hermitage (Ep 1, "The Scribe")

| Field | Value |
|---|---|
| Story use | Vyasa meditates, Brahma appears, Vyasa calls Ganesha, the condition, the broken tusk; opening of the series |
| Palette | dawn gold `#FFC27A`, shadow `#3E5A86`, river mist `#CFE0E6`, earth `#8A6A48`, Ganesha gold `#D9A532` |
| Attach | S1-S3, `world/hermitage/checks/S01_hermitage_dawn.png`, `S06_ganesha_arrives.png`, `S09_broken_tusk.png` |
| Unreal / Blender | The set already exists in Blender (`world/hermitage/hermitage_set.blend`, cameras CAM_S01 to CAM_S12). Unreal level `L_VyasaHermitage`, labels `VYCP_` / `VYC3D_`, `/Game/VyasaHermitage/` |

The set is built, so the NB3 job is a **look upgrade of the existing set**, not a new design. Attach our own check
renders and ask NB3 to keep the layout. Every prompt below starts with: "Keep the layout, camera and every object of
the attached render; repaint it as a finished concept painting."

**W1 establishing wide** (attach `S01_hermitage_dawn.png`).
> A Vedic forest hermitage on a misty riverbank at dawn: an ancient banyan with buttress roots and hanging aerial roots
> spreading its boughs over a stepped earthen fire altar (homa kunda) with curling smoke, an open-doorway thatched hut
> of kusa grass, two spotted deer grazing, two grass mats facing each other across the altar with palm-leaf manuscript
> bundles beside them, the wide river fading into mist, far hills in blue haze. The sky directly above the altar is kept
> clear and luminous (a lotus seat of light will appear there). Tiny figures only, or none.

**W2 aerial plan.**
> Top-down painted plan of the same hermitage as a production map, following the attached render: number each zone in
> small clean numerals inside white circles with a short label (1 Fire altar, 2 Vyasa's mat, 3 Ganesha's mat,
> 4 Banyan, 5 Kusa hut, 6 Deer meadow, 7 River bank, 8 Path to the forest). Painted, not a diagram.

**W3 ground-level mid** (attach `S06_ganesha_arrives.png`).
> Eye level at the edge of the clearing looking past the banyan roots toward the altar: dew on the grass, smoke curling
> in the first sunbeams, the hut on the left, the river mist behind, a soft golden glow arriving from the right edge of
> frame (where the divine scribe will step in).

**W4 hero detail** (attach `S09_broken_tusk.png`).
> Close view of the writing place: a kusa-grass mat, palm-leaf manuscript strips incised with fine lines (no readable
> letters), curled birch-bark sheets, a cast bronze stylus, a small open brass oil lamp with a tapered flame, and a
> broken ivory tusk laid across fresh leaves. Morning light raking across the surfaces. No figures.

**W5 cosmic vision** (attach `S04_cosmos_montage.png`, `S03_brahma_appears.png`).
> The sky above the hermitage opening into a vision: a vast four-faced creator figure of soft gold light seated on a
> lotus of light above the banyan, rings of sacred geometry, stars visible in the dawn sky, the hermitage tiny below.
> No detailed face (empty silhouette of light for the character pass).

**W7 kit list:** 1 sacred banyan (hero), 2 banyan root cluster, 3 aerial root curtain, 4 homa kunda fire altar,
5 kusa hut, 6 kusa mat, 7 palm-leaf manuscript bundle, 8 birch-bark sheet, 9 bronze stylus, 10 brass diya,
11 broken tusk, 12 river-bank stone set, 13 spotted deer (library, Quaternius), 14 water pot set.

### World 2. KNV: Kanva's hermitage (Ep 1, Shakuntala and Dushyanta)

| Field | Value |
|---|---|
| Story use | Dushyanta's hunt reaches the hermitage; Shakuntala, birth of Bharata |
| Palette | leaf green `#4E8A3A`, river `#6FB3B8`, thatch `#B8955A`, flower pink `#E98FA6`, sun `#FFC27A` |
| Attach | S1-S3, `studio/cast/shakuntala/*` locked sheet (if locked). Make it clearly different from Vyasa's hermitage: spring flowers, garden, more huts |
| Unreal | `L_KanvaAshram`, `KNVP_` / `KNV3D_`, `/Game/KanvaAshram/` |

**W1.**
> A peaceful forest hermitage on the bank of the clear Malini river in spring. Thatched huts on low clay plinths among
> flowering trees (ashoka, kadamba, mango in blossom), deer grazing without fear, peacocks on the roofs, a sacred fire
> altar smoking gently, young hermits carrying water pots. Morning sun through the canopy in long rays, petals in the
> air, far hills in blue haze. Tiny figures for scale.

**W2.**
> Top-down painted map of the hermitage: 1 Kanva's hut, 2 Shakuntala's hut and garden, 3 Fire altar, 4 River steps,
> 5 Deer meadow, 6 Hunting trail entrance, 7 Lotus pond, 8 Orchard. Clean numbered labels in white circles.

**W3.**
> Eye level on the forest trail where a royal hunter would enter: tall trees, hanging vines, a small stream with
> stepping stones, the hermitage huts glimpsed ahead through flowering branches, a fawn looking back.

**W4.**
> Shakuntala's garden close: a bower of jasmine and madhavi creepers over a carved wooden swing, clay water pots, a
> young mango tree being watered, a pet fawn's bowl, flower garlands drying on a line. No figures.

**W5.**
> Inside Kanva's hut: earthen floor, palm-leaf manuscripts on a low shelf, kusha-grass mats, a small fire altar, a
> water pot, light through the woven bamboo walls.

**W7 kit list:** 1 thatched hut (2 sizes), 2 clay plinth, 3 fire altar, 4 wooden swing and bower, 5 river steps,
6 kusha-grass mat, 7 clay water pot set, 8 deer (rigged later from library), 9 kadamba tree, 10 ashoka tree,
11 mango tree in blossom, 12 lotus pond edge, 13 bamboo fence, 14 garland line.

---

### World 3. HST: Hastinapur, the royal capital (white marble re-skin)

| Field | Value |
|---|---|
| Story use | Courts of Shantanu, Bhishma, Dhritarashtra; the dice-era court; Krishna's embassy; Gandhari's grief |
| Palette | marble `#EFE6D2`, gold `#D9A532`, sky `#8EC5E8`, saffron `#E8871E`, malachite `#2E6B3F` |
| Attach | S1-S3, `hastinapur_palace_pick.png`, `8_hastinapur_districts.jpg`, `studio/refs/concept/concept_26.jpeg` |
| Unreal | existing `/Game/Hastinapur/`, `HSTP_` / `HST3D_` (keep the built layout, re-skin only) |

Use the **existing city plan** (`HASTINAPUR_CITY_PLAN.md`: river, walls, gate, palace, grid). Attach
`8_hastinapur_districts.jpg` so NB3 keeps the layout and only changes the look.

**W1.**
> The royal capital Hastinapura seen from across the Ganga at golden hour: a city of white and cream marble rising in
> terraces to a vast palace crowned with gold ribbed domes and kalash finials, multi-tier shikhara temple towers,
> colossal 50 m statues of Garuda and Hanuman on plinths at the river gate, white marble ghats descending to the water,
> royal barges with saffron sails, elephants in procession along the river road. Keep the city layout of the attached
> district map exactly; change only materials and detail.

**W2.**
> Top-down painted plan of Hastinapura following the attached district map exactly: 1 Royal palace, 2 Throne hall
> (sabha), 3 Arena, 4 Temple quarter, 5 Bazaar, 6 Nobles' mansions, 7 River gate with colossal statues, 8 Ghats,
> 9 Outer walls and bastions, 10 Royal gardens. Numbered labels in white circles.

**W3.**
> The processional avenue at eye level: patterned stone floor in white, green and red inlay, rows of carved lamp
> pillars, marble mansions with jharokha balconies and hanging flower garlands, the gold-domed palace at the end of the
> avenue, a royal elephant with gold face armour walking toward camera, citizens for scale.

**W4.**
> The palace main gate close: a 30 m horseshoe arch of white marble with gold-leaf carved friezes of elephants and
> lotus, bronze doors with lion bosses, two gold Garuda guardians, saffron banners, guards for scale.

**W5.**
> The Kuru throne hall interior: green malachite columns with gold capitals, garland swags, a stepped white-marble dais
> with a gold lion throne, light shafts from high latticed windows, polished floor reflecting the columns, courtiers'
> cushions in rows.

**W7 kit list:** start from the 16 assets already in `hastinapur_asset_prompts.md` (palace, gate arch, Garuda, Ganesha,
chhatri, royal chariot, temple, mansion, royal elephant, victory column, wall section, bastion tower, throne hall, lamp
pillar, market stall, ghat steps). New pieces for the re-skin: 17 colossal Hanuman statue, 18 royal barge,
19 inlaid floor tile set (3 patterns), 20 jharokha balcony, 21 gold lion throne, 22 bronze palace door.

---

### World 4. GNG: the Ganga riverbank (Ep 2, "The River and the Vow")

| Field | Value |
|---|---|
| Story use | Ganga appears to Shantanu, the seven sons, Devavrata returned, the terrible vow |
| Palette | river jade `#5FA8A0`, divine silver `#E8F1F2`, sand `#E3CFA6`, sunset `#E8792E` |
| Attach | S1-S3, HST W1 (for the far city) |
| Unreal | `L_GangaBank`, `GNGP_` / `GNG3D_` |

**W1.**
> A wide sacred river at sunset on the edge of a royal forest: the Ganga flows broad and jade-green, mist hanging on
> the water, white sand banks with tall kasha grass in silver bloom, a single great banyan whose roots reach the water,
> stone steps with a small marble shrine, distant white towers of a royal city on the far bank. The river surface glows
> with a soft silver divine light from below. Cranes in flight.

**W2.**
> Painted map: 1 Banyan and shrine, 2 Bathing ghat, 3 Sand bank, 4 Kasha grass field, 5 Hunting road, 6 Deep pool where
> the goddess rises, 7 Far bank and city. Numbered labels in white circles.

**W3.**
> Eye level on the wet sand at the water's edge: footprints, lotus leaves, the banyan roots like pillars, a royal
> chariot parked on the road above, river mist drifting at knee height.

**W4.**
> The deep pool close: water surface rippling in concentric silver rings, lotus flowers opening, light rising from the
> depths in rays, no figure yet (empty plate for the goddess to rise into).

**W5.** (second location: Devavrata's arrow dam)
> A young archer's feat painted as a landscape: the river held back by a dense wall of arrows forming a dam across a
> narrower stretch, water piling up behind it, spray in the sunlight, forest on both banks. No figures.

**W7 kit list:** 1 great banyan (hero), 2 banyan root curtain module, 3 marble river shrine, 4 ghat steps (reuse HST),
5 kasha grass clumps, 6 lotus set, 7 arrow-dam module, 8 royal hunting chariot (reuse KRK chariot base), 9 crane (bird).

---

### World 5. KSH: Kashi swayamvara hall (Ep 3)

| Field | Value |
|---|---|
| Story use | Bhishma carries off the three princesses of Kashi |
| Palette | sandstone `#C98F5B`, indigo silk `#2D3A7A`, gold `#D9A532`, marigold `#F2A900` |
| Attach | S1-S3 |
| Unreal | `L_KashiHall`, `KSHP_` / `KSH3D_` |

**W1.**
> The holy city of Kashi on the Ganga at mid-morning: red sandstone temples and palaces packed along the river with
> steep ghats, a great open-sided swayamvara pavilion on the riverfront under a vast canopy of indigo and gold silk,
> tiers of royal seats filled with kings in coloured turbans, banners of many kingdoms, marigold garlands everywhere,
> boats crowding the river, smoke of incense.

**W2.**
> Painted plan: 1 Swayamvara pavilion, 2 Royal seat tiers, 3 Princesses' entrance, 4 River ghats, 5 Chariot yard,
> 6 Kashi palace, 7 Temple row. Numbered labels.

**W3.**
> Eye level inside the pavilion aisle: carved sandstone pillars wrapped in marigold, kings' thrones under small
> parasols on either side, a carpet of petals, the open river beyond the far columns.

**W4.**
> The princesses' entrance: a gilded torana gateway hung with bells and silk, three garlands of white jasmine waiting on
> a gold stand, lamps lit.

**W5.**
> The chariot yard behind the pavilion: rows of decorated royal chariots and horses, grooms, dust, an open road out of
> the city toward the forest (the escape route).

**W7 kit list:** 1 pavilion canopy and pillar module, 2 royal seat tier, 3 king's throne with parasol, 4 torana gateway,
5 garland stand, 6 sandstone temple (Kashi type), 7 ghat steps (sandstone variant), 8 river boat, 9 banner pole set.

---

### World 6. ARN: the tournament arena (Ep 5, "The Tournament")

| Field | Value |
|---|---|
| Story use | Drona's exhibition, Arjuna and the bird's eye, Karna enters and is crowned king of Anga |
| Palette | arena earth `#C69A62`, white marble `#EFE6D2`, gold `#D9A532`, sky `#8EC5E8` |
| Attach | S1-S3, HST W1 |
| Unreal | `L_Arena`, `ARNP_` / `ARN3D_` (outside the Hastinapur walls) |

**W1.**
> A great oval arena outside Hastinapura's walls under a bright sky: tiered stands of white marble and wooden
> galleries packed with citizens, a royal box with gold canopies for the king, queens and elders, a smooth arena floor
> of raked earth with target posts, a wooden bird on a high tree branch at one end, the white city and its gold domes
> behind. Banners of the Kuru house.

**W2.**
> Painted plan: 1 Arena floor, 2 Royal box, 3 Queens' gallery, 4 Public stands, 5 Bird target tree, 6 Weapon racks,
> 7 Competitors' gate, 8 City wall behind. Numbered labels.

**W3.**
> Eye level from the arena floor toward the royal box: the crowd rising in tiers, dust in the sunlight, archery targets
> and a mace-fight circle in the foreground.

**W4.**
> The bird target: a carved wooden bird with painted eye on the tip of a branch of a tall tree, seen from below and
> far, sky behind, a long bow on a rack in the foreground.

**W5.**
> The royal box close: gold canopy, cushioned thrones for the blind king and the blindfolded queen, a gilded pot of
> consecration water and a small crown on a stand (for Anga), white parasol.

**W7 kit list:** 1 stand tier module (marble), 2 wooden gallery module, 3 royal box with canopy, 4 target post set,
5 carved wooden bird, 6 bird tree, 7 weapon rack (bows, maces, swords), 8 consecration pot and crown stand,
9 Kuru banner set.

---

### World 7. VNV: Varanavata, the house of lac (Ep 6)

| Field | Value |
|---|---|
| Story use | The lac palace burns; escape tunnel; Hidimba forest, Vaka |
| Palette | lac red `#A2332A`, fire `#FF8A1E`, night `#0E2347`, forest `#1F3A2A` |
| Attach | S1-S3 |
| Unreal | `L_Varanavata`, `VNVP_` / `VNV3D_` |

**W1.**
> A lavish pleasure palace in the small town of Varanavata at dusk: two storeys of glossy red-lacquered wood and
> plaster, carved screens, oil lamps in every niche, a festival in the streets, the forest close behind the walls.
> Something feels wrong: walls too glossy, stacks of ghee pots, straw under the floors.

**W6 hero variant (night fire), edit turn of W1:**
> Keep the composition exactly. It is now night and the palace is burning: roaring orange flames out of every window,
> lac walls melting and dripping, sparks in a spiral to the sky, townspeople silhouetted in the street, smoke lit from
> below. No bodies.

**W2.**
> Painted plan: 1 Lac palace, 2 Secret tunnel entrance, 3 Tunnel to forest, 4 Town square, 5 Festival street,
> 6 Forest edge, 7 Ganga crossing boat. Numbered labels.

**W3.**
> Inside the escape tunnel: a low earth tunnel lit by one torch, roots in the ceiling, the glow of the fire behind.

**W4.**
> Detail of the lac wall: glossy red lacquer over straw and wood, ghee pots stacked in a hidden niche.

**W5.** (second location: Hidimba forest)
> A dark, enormous sal forest at night, trunks like pillars, a clearing with a single shaft of moonlight, glowing eyes
> in the dark, a fallen giant tree. No figures.

**W7 kit list:** 1 lac palace (hero, two variants: intact and burnt shell), 2 carved screen, 3 ghee pot stack,
4 tunnel module, 5 festival lamp string, 6 town house, 7 sal tree, 8 fallen giant tree, 9 river crossing boat.

---

### World 8. PNC: Kampilya, Drupada's swayamvara (Ep 7)

| Field | Value |
|---|---|
| Story use | Arjuna strings the great bow and hits the fish's eye through its reflection |
| Palette | Panchala white `#F2EEE6`, crimson `#B3262E`, gold `#D9A532`, water `#5FA8A0` |
| Attach | S1-S3, KSH W1 (so the two swayamvaras look different) |
| Unreal | `L_Kampilya`, `PNCP_` / `PNC3D_` |

**W1.**
> A gigantic festival pavilion at Kampilya, capital of Panchala: white stucco palaces with crimson-and-gold banners,
> concentric tiers for kings and sages, in the centre a tall pole with a turning wheel and a small golden fish on top,
> and below it a shallow square pool of water that reflects the fish. An enormous dark bow lies on a cushioned stand.
> Crowds of Brahmanas on one side, kings on the other.

**W2.** Painted plan: 1 Target pole and wheel, 2 Reflection pool, 3 Bow stand, 4 Kings' tiers, 5 Brahmanas' area,
6 Royal box of Drupada, 7 Pavilion gates. Numbered labels.

**W3.**
> Eye level from the Brahmanas' side: simple seats and deer skins, the kings' gold tiers opposite, the pole rising in
> the centre, light glinting on the pool.

**W4.**
> The target close: the turning wheel with spokes, the golden fish on top, and its reflection in the still pool below,
> seen from directly above the pool.

**W5.**
> The great bow on its stand: a huge composite bow of dark horn and gold bands, the bowstring coiled beside it, five
> iron arrows.

**W7 kit list:** 1 target pole with turning wheel, 2 golden fish, 3 reflection pool, 4 great bow and stand,
5 king's tier module (crimson), 6 Brahmanas' seating, 7 Panchala palace facade, 8 banner set.

---

### World 9. KHD: Khandava forest and the burning (Ep 8)

| Field | Value |
|---|---|
| Story use | Agni asks for the forest; Arjuna and Krishna hold back Indra's rain; Aswasena escapes |
| Palette | jungle `#1F4A2E`, fire `#FF8A1E` / `#FFF1C2`, storm `#3E4A66`, ash `#6B6460` |
| Attach | S1-S3, `L_ForestRuins_v3.png` |
| Unreal | `L_Khandava`, `KHDP_` / `KHD3D_` |

**W1.**
> An ancient primeval forest by the Yamuna, so dense and tall it looks like a green mountain range: giant trees in
> layers, mist, serpents in the branches, flocks of birds, a river along its edge with two chariots on the bank
> (tiny). Bright late morning.

**W6 hero variant (burning), edit turn of W1:**
> Keep the composition exactly. The whole forest is burning in a vast ring of fire that rises like a wall; above it a
> storm of dark clouds pours rain that never reaches the flames because a glittering canopy of arrows covers the sky;
> lightning; birds and serpents fleeing upward into the smoke.

**W2.** Painted plan: 1 Forest heart, 2 River bank, 3 Chariot positions, 4 Fire ring, 5 Serpent king's lair,
6 Escape gap in the arrows. Numbered labels.

**W3.**
> Inside the forest at eye level: buttress roots taller than a man, hanging lianas, ferns, a python coiled on a branch,
> green light.

**W4.** The serpent lair: a hollow in a giant tree full of coiled serpents with jewel-like hoods, glowing eyes.

**W5.** Ash after the fire: blackened trunks still standing, embers, grey ash like snow, a single green shoot.

**W7 kit list:** 1 giant forest tree (3 variants), 2 buttress root module, 3 liana set, 4 burnt trunk set, 5 serpent
lair tree, 6 arrow canopy FX card (2D), 7 fire wall FX card (2D), 8 river-bank chariot position props.

---

### World 10. IND: Indraprastha (Ep 8-10)

| Field | Value |
|---|---|
| Story use | The Pandavas' city carved out of the burnt forest; Rajasuya |
| Palette | pearl white `#F4F2EC`, gold `#D9A532`, lapis `#2A4D9B`, garden green `#3F8A4A` |
| Attach | S1-S3, `Indraprastha_unreal_v2_heroes.png`, HST W1 (so it reads as a newer, brighter city) |
| Unreal | existing level from `world/cities`, labels as in `ue_assemble_cities.py` |

**W1.**
> A brand-new divine city on the Yamuna, brighter and more geometric than the old capital: pearl-white walls with lapis
> blue and gold bands, hanging gardens on every terrace, canals with lotus, broad tree-lined avenues, a great Rajasuya
> sacrificial ground with altar and crowds of kings arriving with tribute, gold-roofed palaces. Morning light,
> peacocks, fountains.

**W2.** Painted plan matching our existing Indraprastha layout (attach the Unreal render): 1 Palace, 2 Maya Sabha,
3 Rajasuya ground, 4 Canal gardens, 5 City gate, 6 Markets, 7 Yamuna ghats. Numbered labels.

**W3.** Eye level on a canal avenue: lotus canals, bridges with carved railings, hanging gardens overhead, citizens.

**W4.** The Rajasuya altar: stepped brick altar in the shape of a falcon, sacrificial posts with gold bands, ghee lamps,
tribute heaps of gold and cloth around it.

**W5.** A hanging garden terrace: pergolas of flowering vines, marble pavilions, a fountain, view over the city.

**W7 kit list:** 1 palace (lapis and gold), 2 city gate, 3 canal bridge, 4 hanging garden terrace module, 5 falcon altar,
6 sacrificial post, 7 tribute heap set, 8 fountain, 9 pergola, 10 lotus canal module.

---

### World 11. MYS: Maya Sabha and the dice hall (Ep 9-10)

| Field | Value |
|---|---|
| Story use | The hall of illusions; Duryodhana falls into the water; the dice game; Draupadi's endless cloth |
| Palette | malachite `#2E6B3F`, gold `#D9A532`, crystal `#CFE8F0`, dice hall red `#7A1A12` |
| Attach | S1-S3, `studio/refs/concept/concept_50.jpeg`, `concept_53.jpeg` |
| Unreal | `L_MayaSabha`, `MYSP_` / `MYS3D_` |

**W1.**
> The Maya Sabha, a hall built by the demon architect Maya: an immense pillared hall of green malachite and gold where
> floors look like water and pools look like floors, crystal lotus ponds, columns that seem to float, walls inlaid with
> jewels showing gardens that look real, sunlight refracted into rainbows, courtiers small at the far end. Wonder and
> illusion.

**W2.** Painted plan: 1 Main hall, 2 Water-floor illusion, 3 Crystal pond, 4 False door, 5 Throne dais, 6 Dice hall,
7 Galleries. Numbered labels.

**W3.** Eye level at the illusion: a polished floor that is actually still water reflecting the columns perfectly, and
next to it a crystal floor that looks like water; impossible to tell which is which.

**W4.** A malachite column close: gold lotus capital, inlaid jewel vines, the illusion floor at its base.

**W5. The dice hall.**
> A darker, enclosed royal hall within the palace complex: deep red and gold, heavy columns, the blind king's throne,
> rows of elders, a low ivory dice board with gold inlay in the centre under a single shaft of light, dice of bone
> beside it. Oppressive, tense.

**W7 kit list:** 1 malachite column with gold capital, 2 water-floor tile, 3 crystal floor tile, 4 crystal lotus pond,
5 jewel-inlay wall panel, 6 false door, 7 throne dais, 8 dice board and dice, 9 dice hall column (red), 10 elders'
seat row.

---

### World 12. DWK: Dwaraka, the sea city (Ep 8, 16)

| Field | Value |
|---|---|
| Story use | Krishna's city; Arjuna and Subhadra; later the embassy departs from here |
| Palette | sea turquoise `#2BB3B1`, marble `#EFE6D2`, gold `#D9A532`, coral `#E8836B` |
| Attach | S1-S3, `Dwaraka_unreal_v2_heroes.png` |
| Unreal | existing level from `world/cities` |

**W1.**
> A white marble city built on islands in a turquoise sea, connected by causeways: gold-crowned temple towers and
> palaces on terraced cliffs, a great harbour with sailing ships, sea walls with lighthouse fires, waves breaking on
> the reefs, gulls, a bright blue sky with tall clouds. Keep the city layout of the attached render.

**W2.** Painted plan: 1 Krishna's palace, 2 Harbour, 3 Causeways, 4 Temple island, 5 Sea wall and lighthouse,
6 Mainland gate, 7 Gardens. Numbered labels.

**W3.** Eye level on a causeway: marble railings, the sea on both sides, ships passing, a palace ahead.

**W4.** Krishna's palace gate close: blue and gold, peacock-feather motifs, conch and discus emblems carved over the
arch.

**W5.** A sea-terrace pavilion of the palace: open marble pavilion over the waves, silk curtains, a swing, view of the
harbour at sunset.

**W7 kit list:** 1 palace (blue-gold), 2 causeway module, 3 temple tower, 4 lighthouse, 5 sea wall module, 6 sailing
ship, 7 harbour pier, 8 sea pavilion, 9 peacock gate.

---

### World 13. KMY: the forests of exile (Ep 11-14)

| Field | Value |
|---|---|
| Story use | Twelve years in the Kamyaka and Dvaita forests; the Yaksha lake; Jayadratha's abduction |
| Palette | forest `#2E5A3A`, moss `#6E8B3D`, lake `#3E7F8C`, ochre `#B8743C` |
| Attach | S1-S3, `L_ForestRuins_v3.png`, `L_ForestRuins_L4_lumen_v2_frame60.png` |
| Unreal | existing ForestRuins (UE 5.9 copy); season-1 build goes into a 5.8 level `L_Kamyaka`, `KMYP_` / `KMY3D_` |

**W1.**
> A vast old forest of exile in the rains: enormous trees, ancient overgrown temple ruins, a simple camp of the exiled
> princes with leaf huts and a sacred fire, a clear stream, mist in the canopy, monkeys and deer, a holy man arriving on
> the path. Green, wet, beautiful and lonely.

**W2.** Painted plan: 1 Pandava camp, 2 Draupadi's hut, 3 Sacred fire, 4 Stream, 5 Temple ruins, 6 Path to the lake,
7 Hunting grounds. Numbered labels.

**W3.** Eye level at the camp: leaf huts, drying cloth, bows on a rack, a cooking pot over embers, rain dripping.

**W4. The Yaksha lake.**
> A perfectly still, deep blue forest lake surrounded by white lilies and reeds, an unnaturally silent place, a crane
> standing on one leg on a stone, water so clear the bottom shows; four bows lying on the shore. No figures.

**W5.** The temple ruins: tree roots splitting carved stone, a headless statue, moss, light through a broken shikhara.

**W7 kit list:** 1 leaf hut, 2 drying cloth line, 3 bow rack, 4 cooking pot set, 5 ruined shikhara, 6 root-split
wall module, 7 lily and reed set, 8 crane, 9 lake-shore stone set. Most trees and rocks come from Megascans in the
bucket (see the asset register).

---

### World 14. HIM: the high Himalaya (Ep 11 Kirata, Ep 13 Hanuman)

| Field | Value |
|---|---|
| Story use | Arjuna's penance and fight with Shiva as a hunter (Indrakila); Bhima meets Hanuman (Gandhamadana) |
| Palette | snow `#F4F1EA`, pine `#2A4A3A`, sky `#8EC5E8`, saugandhika gold `#F2C14E` |
| Attach | S1-S3 |
| Unreal | `L_Himalaya`, `HIMP_` / `HIM3D_` |

**W1.**
> The high Himalaya above the tree line: a sharp sacred peak (Indrakila) with a ledge where an ascetic stands on one
> leg, glaciers, pine forests in the valley, a wild boar running across a snow meadow, storm clouds gathering around the
> peak with flashes of blue light.

**W2.** Painted plan: 1 Penance ledge, 2 Snow meadow (fight), 3 Pine valley, 4 Glacier, 5 Path to Gandhamadana,
6 Banana grove, 7 Lake of golden lotuses. Numbered labels.

**W3. Gandhamadana banana grove.**
> A warm hidden valley among snow peaks: a grove of giant wild banana trees, a narrow path blocked by an old monkey's
> long tail lying across it (no monkey visible, only the tail from the left edge), flowers, waterfalls.

**W4.** The lake of golden saugandhika lotuses: luminous gold flowers on a dark mountain lake, guarded by statues of
yakshas, fragrance shown as soft golden mist.

**W5.** The penance ledge close: a narrow rock shelf over the drop, ash, a single bow leaning, prayer beads, wind.

**W7 kit list:** 1 peak and cliff set, 2 penance ledge, 3 pine set (Megascans), 4 giant wild banana tree, 5 golden lotus
set, 6 yaksha guardian statue, 7 waterfall module, 8 boar (library animal).

---

### World 15. NSD: Nishadha and Vidarbha (Ep 12, Nala and Damayanti)

| Field | Value |
|---|---|
| Story use | The golden swans, Damayanti's swayamvara with gods in disguise, the dice, the forest, the return |
| Palette | swan gold `#F2D27A`, rose sandstone `#D79A82`, forest `#2E5A3A`, night `#0E2347` |
| Attach | S1-S3 |
| Unreal | `L_Nishadha`, `NSDP_` / `NSD3D_` (a side story: stylise a little more, softer, like a told tale) |

**W1.**
> A fairy-tale palace garden of Vidarbha: rose-sandstone pavilions, lotus pools with golden swans gliding, a princess's
> marble terrace hung with jasmine, kingdoms' banners for an upcoming swayamvara, soft afternoon light, slightly
> dreamlike painted haze (this world is a story told by a sage).

**W2.** Painted plan: 1 Damayanti's terrace, 2 Swan pool, 3 Swayamvara hall, 4 Nala's chariot road, 5 Forest edge,
6 Dice pavilion. Numbered labels.

**W3.** The swayamvara hall with five identical seated princes (gods disguised), seen as silhouettes against light,
one casting a shadow and the others not.

**W4.** A golden swan close: feathers like hammered gold, jewelled eye, on a lotus pool.

**W5.** The dark forest where Nala leaves Damayanti: night, a half-torn cloth on a branch, a sleeping place under a
tree, moonlight.

**W7 kit list:** 1 rose-sandstone pavilion, 2 swan pool, 3 golden swan, 4 swayamvara hall (reuse KSH with retint),
5 terrace with jasmine, 6 forest night set, 7 Nala's chariot (reuse KRK base).

---

### World 16. SAV: Savitri's forest and Yama's road (Ep 14)

| Field | Value |
|---|---|
| Story use | Satyavan dies cutting wood; Savitri follows Yama and wins him back; the Yaksha questions; Karna's gift |
| Palette | autumn forest `#8A5A2B`, Yama dusk `#3B2A4E`, soul light `#F3EBC7`, buffalo black `#1B1B1F` |
| Attach | S1-S3, KMY W1 |
| Unreal | `L_SavitriForest`, `SAVP_` / `SAV3D_` |

**W1.**
> A dry autumn forest at dusk: a woodcutter's clearing with an axe in a fallen log, a bundle of firewood, a great old
> tree; beyond it a road of pale light leads south into a deepening violet twilight where a huge black buffalo waits
> with a crowned rider holding a noose (silhouette only, far away).

**W2.** Painted plan: 1 Woodcutting clearing, 2 Hermitage of the blind king, 3 Yama's road, 4 Boundary river,
5 Return path. Numbered labels.

**W3.** Yama's road at eye level: a straight path of soft light through darkening trees, leaves falling slowly, the
buffalo's hoofprints glowing.

**W4.** The fallen log and axe close: freshly cut wood, firewood bundle, a dropped water pot.

**W5.** The boundary river of the dead: a misty grey-violet river with a stone ford, lamps floating, the far bank lost
in mist.

**W7 kit list:** 1 old forest tree, 2 log and axe, 3 firewood bundle, 4 light-road FX card (2D), 5 boundary river
module, 6 floating lamp, 7 buffalo (library animal, recoloured).

---

### World 17. MTS: Virata's Matsya palace (Ep 15, "The Year in Disguise")

| Field | Value |
|---|---|
| Story use | The Pandavas in disguise; Kichaka in the dance hall at night; Brihannala drives Uttara's chariot |
| Palette | terracotta `#C2643A`, fish blue `#3E7FA8`, lamp `#F2A23A`, cattle cream `#E6D8BE` |
| Attach | S1-S3 |
| Unreal | `L_Matsya`, `MTSP_` / `MTS3D_` |

**W1.**
> The provincial capital of the Matsya kingdom: a warm terracotta and whitewashed palace on a hill, fish emblems on
> banners, cattle herds in the pastures below, a large dance hall with a pyramid roof, a dusty road to the frontier
> where a shami tree stands alone on a cremation ground (the hidden weapons tree).

**W2.** Painted plan: 1 Palace, 2 Dance hall, 3 Kitchens (Bhima), 4 Stables (Nakula), 5 Cattle pastures,
6 Shami tree, 7 Frontier road. Numbered labels.

**W3.** Inside the dance hall by night: a polished floor, carved wooden pillars, one oil lamp, deep shadows, a large
bed-couch in the corner. Ominous.

**W4.** The shami tree: an old thorny tree, a long wrapped bundle (the hidden weapons) tied high in its branches,
vultures on a nearby branch, cremation ground stones below. No bodies.

**W5.** The royal kitchen: huge cooking fires, copper cauldrons, sacks of grain, a giant ladle.

**W7 kit list:** 1 Matsya palace, 2 dance hall, 3 kitchen set, 4 stable module, 5 shami tree with bundle, 6 cattle
(library), 7 fish banner set, 8 Uttara's chariot (reuse KRK base, retinted).

---

### World 18. KRK: Kurukshetra (Ep 17-22, the teaser)

| Field | Value |
|---|---|
| Story use | The armies, the Gita, Bhishma's fall, the Chakravyuha, the duel, the mace |
| Palette | dust `#B48A5A`, sun `#FFC37A`, shadow `#3E5A86`, Pandava saffron `#E8871E`, Kaurava red `#7A1A12` |
| Attach | S1-S3, `keyframes_nb3/best/A08.jpg`, `A21.jpg`, `studio/refs/concept/concept_34.jpeg`, `concept_42.jpeg` |
| Unreal | existing `L_Kurukshetra`, `KRKP_` / `KRK3D_` (25 hero models already built) |

The layout and 49,551 instances already exist. The NB3 job here is the **look pass the level still owes**: terrain
variation, banner lines, dust layers, the far painted plate.

**W1.**
> The plain of Kurukshetra on the morning of the war: two immense armies facing each other across a mile of trampled
> red-gold earth, Pandava host in saffron and gold on the left, Kaurava host in deep red and bronze on the right,
> formations with gaps for chariot lanes, forests of banners and parasols, war elephants with gold howdahs, a single
> chariot with white horses and a green banner with a golden ape standing out alone between the armies. Low sun,
> heavy dust, god rays, conch smoke.

**W2.** Painted plan: 1 Pandava host, 2 Kaurava host, 3 No man's land, 4 Arjuna's chariot position (Gita), 5 Bhishma's
position, 6 Camps, 7 Lake Samantapanchaka, 8 Forest edge. Numbered labels.

**W3.** Eye level inside the front line: spearmen and shields, elephants towering behind, banners snapping, dust.

**W4.** The duel ground of the teaser: a cleared ring of trampled red earth inside two halted armies, sun low behind the
Kaurava side, chariot ruts, broken arrows, a stuck chariot wheel. No figures. (Use for the teaser background plate.)

**W5.** The field at the end of the day: smoke, broken chariots, fallen banners, vultures far away, the sun setting red.
No bodies.

**W7 kit list:** compare against the 25 built hero models (`world/kurukshetra/hero`); new pieces only: 1 banner line
module, 2 parasol cluster, 3 broken banner, 4 terrain rut decal set, 5 dust-layer cards, 6 conch, 7 arrow-field
module, 8 elephant howdah (gold), 9 Lake Samantapanchaka shore.

---

### World 19. CMP: the war camps by night (Ep 18-20, 23)

| Field | Value |
|---|---|
| Story use | Karna visits Bhishma on the bed of arrows; night councils; Ashvatthama's night raid |
| Palette | night `#0E2347`, torch `#F2A23A`, moon `#F3EBC7`, tent saffron `#E8871E` / red `#7A1A12` |
| Attach | S1-S3, `world/kurukshetra/hero` war tent renders |
| Unreal | sub-level of `L_Kurukshetra`, `CMPP_` / `CMP3D_` |

**W1.**
> The Pandava war camp at night: a city of saffron-and-cream striped pavilions with gold finials, torches and cooking
> fires, horses tethered in lines, chariots parked with wheels chocked, guards on watch, smoke drifting under a full
> moon, the dark battlefield beyond.

**W2.** Painted plan: 1 Commanders' pavilion, 2 Draupadi's sons' tents, 3 Horse lines, 4 Chariot park, 5 Gate,
6 Healers' tent, 7 Bhishma's bed of arrows (between the camps). Numbered labels.

**W3.** Eye level between tents: guy ropes, torches, sleeping soldiers rolled in blankets (no wounds), an owl on a
tent pole (the omen for the night raid).

**W4. Bhishma's bed of arrows.**
> A quiet patch of battlefield at dusk, a raised bed made only of arrows standing in the earth, three arrows forming a
> pillow, a ring of torches on stands, elders' seats around it, the sky in deep orange and violet. No figure (empty plate).

**W5.** Inside the commanders' pavilion: carpets, maps drawn on cloth, weapons on stands, a single lamp, war council
cushions.

**W7 kit list:** reuse KRK war tent; new: 1 commander pavilion interior set, 2 torch stand, 3 horse line, 4 chariot
park module, 5 bed of arrows, 6 healer's tent props, 7 camp gate.

---

### World 20. DVL: Dvaipayana lake (Ep 22, "The Mace")

| Field | Value |
|---|---|
| Story use | Duryodhana hides in the lake; the mace duel; Balarama's anger |
| Palette | lake slate `#3E5A6B`, reeds `#8A8A4A`, evening `#E8792E`, mace bronze `#A0703C` |
| Attach | S1-S3, KRK W1 |
| Unreal | `L_DvaipayanaLake`, `DVLP_` / `DVL3D_` |

**W1.**
> A wide still lake at the edge of the battlefield in late afternoon: tall reeds, a stone causeway, a small ruined
> shrine on the shore, the water surface magically sealed and glassy where a warrior hides beneath, the burnt field
> and broken chariots far behind, a sandy flat ground by the shore marked out for a duel.

**W2.** Painted plan: 1 Lake, 2 Hiding place, 3 Duel ground, 4 Spectators (elders, Balarama), 5 Causeway, 6 Field
behind. Numbered labels.

**W3.** Eye level on the duel ground: sand churned by heavy feet, two great maces lying crossed, the lake behind.

**W4.** The sealed water close: glass-smooth lake with rings frozen in place, a faint shape under the surface.

**W5.** The shore at sunset after the duel: a broken mace, a fallen crown, long shadows. No body.

**W7 kit list:** 1 lake shore set, 2 reed set (Megascans), 3 stone causeway, 4 ruined shrine, 5 mace (2 designs),
6 duel ground decals, 7 spectators' platform.

---

### World 21. CSM: cosmic worlds (Ep 16-17 and later)

| Field | Value |
|---|---|
| Story use | Krishna's universal form at court and on the field; Vyasa's divine vision; later Svarga |
| Palette | cosmic indigo `#0B1030`, white-gold `#FFE9A8`, galaxy cyan `#6FC3FF`, lotus pink `#E98FA6` |
| Attach | S1-S3, `studio/concepts/directions/M_crown_v2.png` (sacred geometry look) |
| Unreal | `L_Cosmic`, mostly FX and painted plates (`studio/fx` sacred_ring style) |

**W1.**
> A cosmic space of deep indigo filled with galaxies, rivers of stars and lotus-shaped nebulae, at its centre a colossal
> radiant form made of light, whose outline contains mountains, oceans, suns and countless worlds; concentric rings of
> sacred geometry (lotus petals, triangles, circles) turn around it in white-gold light. No face details (empty
> silhouette of light for the character pass).

**W2.** A flat sacred-geometry diagram of the rings, for the FX team: 8 numbered rings from inner lotus to outer star
wheel, clean white lines on indigo, with ring numbers 1 to 8.

**W3.** The same cosmic form seen from the ground of Kurukshetra: a tiny chariot on the dusty plain, the sky torn open
into the cosmos above it.

**W4.** One ring close: a ring of thousands of tiny gold figures, weapons and suns, arranged like a mandala.

**W5. Svarga.**
> The heaven of Indra: floating islands of white cloud with gold palaces, celestial gardens with wish-fulfilling trees,
> a white elephant with many tusks, rainbows as bridges, soft infinite light.

**W7 kit list:** mostly 2D FX: 1 sacred ring set (8 rings), 2 star river cards, 3 lotus nebula plate, 4 cloud island
(3D), 5 celestial palace (3D), 6 wish-fulfilling tree (3D).

---

### World 22. VRN: Vrindavan and the Yamuna by moonlight (flashbacks, side stories)

| Field | Value |
|---|---|
| Story use | Krishna's childhood in flashbacks or memories; not in the 24-episode order, keep for later |
| Palette | night blue `#0E2347`, moon `#F3EBC7`, lamp `#F2A23A`, peacock `#1F7A8C` |
| Attach | S1-S3, `Vrindavan_unreal_v2_heroes.png` |
| Unreal | existing level from `world/cities` |

**W1.**
> The Yamuna at Vrindavan under a full moon: a broad dark-blue river with ghats of pale stone, small temples with lamps,
> kadamba trees in flower on the banks, cowherd village huts, cows resting, peacocks, fireflies, the moon reflected in
> the water, a single flute lying on a step.

W2 to W7 follow the same pattern (plan; ghat at eye level; kadamba tree close; cowherd hut interior; kit list:
1 ghat, 2 lamp temple, 3 kadamba tree, 4 village hut, 5 cow (library), 6 peacock, 7 flute, 8 butter pot set).

---

### Templates used by every world

**W6 lighting variants** (edit turns on the locked W1, one per turn; ask for 4 variations each):

> Keep the composition, every building, object and figure exactly as in this image. Change only the light and sky to:
> **(a)** first light before sunrise, cool blue world with the first pink on the highest tops, mist in the low ground;
> **(b)** noon, high sun, short shadows, clear blue sky, bright and festive;
> **(c)** sunset, sun low behind the main landmark, long blue shadows, orange haze, god rays;
> **(d)** night, full moon, oil lamps and torches lit in every window and niche, deep blue (#0E2347) shadows, warm lamp
> pools (#F2A23A);
> **(e)** storm, dark slate clouds, wind in the trees and banners, rain streaks, one shaft of light.
> Use @mahabharat colours.

Only make the variants the episodes need (each world table says which events happen there).

**W7 kit sheet** (attach the locked W1 and W4):

> A production kit sheet for the world in the attached images, for 3D modellers. On a plain warm-grey background
> (#B9B4AA), show every listed piece separately in a neat grid, each one whole, in the same three-quarter view from
> slightly above, same light from the upper left, consistent scale between pieces with a small human silhouette 1.8 m
> tall next to each piece for scale. Under each piece, a small clean label with its number and name. Pieces:
> **[paste the world's W7 kit list]**. Same style, materials and colours as the attached world painting. No other text.

**W8 matte layers** (on the locked W1, upscaled to 8K):

1. Upscale W1 to 8K.
2. Use **Layers** to split it. Ask for: sky; far layer (distant mountains, far city, haze); mid layer (main city or
   landscape); foreground layer (frame elements). NB3 fills in what was hidden behind each layer.
3. Export each layer as a transparent PNG. Name them `<world>_W8_sky.png`, `_far.png`, `_mid.png`, `_fg.png`.
4. In Unreal the sky goes on the sky dome, the far layer on a large curved card 2 to 5 km away, and the mid and
   foreground are only for reference (they are built in 3D).

---

## Part 4. From concept to Unreal, step by step (every world)

This is `world/ASSEMBLY_METHOD.md` with the NB3 upgrades. It applies to all 22 worlds.

### Step 1. Lock the concept (sai, Gemini app, free with Pro)

- W1 scored 80+, fixed with edit turns, saved to `conceptartmahabharat\<world_id>\W1_locked.png`.
- Then W2 to W8. Post the contact sheet in the thread; a lock needs sai's "yes".

### Step 2. Asset isolation for 3D (sai, Gemini app)

For every numbered piece on the W7 kit sheet that goes to TRELLIS.2 (see the route table in step 3), attach the kit
sheet and W4, and paste:

> From the attached kit sheet, draw only piece number **[N], [name]**, as a single 3D-asset reference for image-to-3D
> reconstruction: the whole object fully visible with margin, centred, three-quarter front view from slightly above,
> soft even studio light from the upper left, no ground, no shadow, no people, no text, **transparent background**.
> Same design, materials and colours as on the sheet. Crisp carved detail.

Make it **1:1 at 2K**. Save as `<world>_<NN>_<name>.png` (for example `vyc_03_writing_desk.png`), into
`conceptartmahabharat\<world_id>\assets\`. Score each one: keep 80+.

### Step 3. 3D model: choose the route per piece

| Route | Use for | Where it runs | Output |
|---|---|---|---|
| **TRELLIS.2** (image to 3D) | Statues, carved gates, animals, trees with character, the hero object of each world | Naveen's RTX 5090 in WSL2 (`NAVEEN_5090_GPU_TOOLS.md`, `trellis-5090/`), only with Naveen's go | GLB with one baked texture, 8-12 min per model |
| **Procedural Blender script** | Walls, stairs, tiers, pillars, huts, floors, repeated modules | Any PC or this cloud box (`pip install bpy`), free | Clean FBX with separate material slots |
| **Library** | Rocks, cliffs, trees, plants, ground, HDRI skies, animals, sounds | Megascans, Poly Haven, ambientCG, Quaternius in our bucket (see the asset register) | Already licensed and cooked for UE 5.8 |

TRELLIS.2 settings that worked before (`trellis_run_max.py`, `trellis-vm-setup-gotchas`): 1536 resolution; very
detailed buildings can run out of memory, so set `remesh=False` and pre-simplify. Transparent-background NB3 images
skip the background-removal step.

### Step 4. Blender clean-up (Blender 5.3, locked for season 1)

Same rules as Hastinapur:
- Real-world metres, Z up, base at Z=0, centred on the origin; front faces -Y (becomes +Y in Unreal).
- TRELLIS meshes: decimate to the budget (hero 200k faces, set piece 80k, background 20k), fix normals, re-project the
  painted texture where it smeared (as in `tools/blender/karna_texture_project.py`).
- Procedural models use only the shared slots: `MAT_Marble`, `MAT_Sandstone`, `MAT_Gold`, `MAT_Malachite`,
  `MAT_Saffron`, `MAT_Red`, `MAT_Wood`, `MAT_Bronze`, `MAT_Water` (add `MAT_Thatch`, `MAT_Snow`, `MAT_Lac` for the new
  worlds).
- One asset per file, `SM_<world>_<name>.fbx`, plus a `manifest.json` per kit folder (name, file, size, category).
- Export: selection only, mesh only, `apply_unit_scale=True`, `FBX_SCALE_UNITS`, forward -Y, up Z, face smoothing.
- Check render: one turntable contact sheet per kit, compared side by side with the W7 kit sheet.

### Step 5. Unreal 5.8 assembly

- Level `L_<World>` in `MahabharataWorld` (5.8). Content under `/Game/<World>/`. Labels `<ID>P_` (procedural) and
  `<ID>3D_` (TRELLIS) in named Outliner folders, as in the world tables.
- `assemble_proc.py`-style import: master material per slot, Nanite on, slots mapped by name.
- Library assets: copy the cooked `.uasset` folders from the bucket for this world only (the register's `world` column
  lists them).
- Place hero pieces at the W2 plan positions; scatter kits with a fixed seed.
- Sky dome = `<world>_W8_sky.png`, far card = `_far.png`, Poly Haven HDRI for light.
- Lighting from the W6 variant the episode needs (bible: gold key `#FFC27A`, blue shadow `#3E5A86`).
- Cameras: one establishing camera matching W1, one eye-level camera matching W3.

### Step 6. Check

- `HighResShot` from the W1 and W3 cameras. Put each beside its NB3 concept.
- Score twice against the concept (scores swing about 5 points). Target 60+ for a playable set, 75+ for a hero set.
- Fix the biggest gap, repeat. Record scores in the world's README.

### Step 7. Hand-over to shots

- World set + cameras go to the storyboarder (shot cards in `episodes/s<season>e<ep>_<slug>/scNN/`).
- Each shot's key frame is painted from the 3D layout by `studio/tools/iterate_keyframes.py` (NB3, as in the teaser).

### Who does what

| Step | Who | Cost |
|---|---|---|
| 1-2 concept and isolation | sai, in the Gemini app | inside the Pro plan |
| 3 TRELLIS.2 | Naveen's 5090, with Naveen's go | electricity only |
| 3 procedural, 4 Blender | Claude threads (cloud box or sai's PC) | free |
| 5-6 Unreal | Claude on sai's PC, or the 5090 for heavy levels | free |
| Scripted NB3 runs (optional, instead of the app) | `iterate_keyframes.py`-style script via Vertex | about $0.05 per 2K image; needs sai's go per run |

---

## Part 5. Asset sheets for the whole library

sai asked for picture sheets of every asset we have (about 9,000+ across all sources) with what each one is and where
it is used. The list itself is the **master asset register** (`studio/refs/asset-catalogue/master_register/`), built by
`tools/asset_register/build_register.py`. The pictures come from three places, depending on the kind of asset:

| Kind of asset | Where its picture comes from | Why |
|---|---|---|
| Library 3D scans, plants, materials, HDRIs (Megascans, Poly Haven, ambientCG, Sketchfab, Smithsonian, Quaternius) | **Rendered thumbnails** of the real asset (Blender batch render from the bucket, on the 5090 or PC), plus the source page link already in the register | An AI picture of a real scan would be a guess; the real thumbnail is exact |
| Our built models (Kurukshetra 25, Hastinapur kits, cities, hermitage, cast rigs) | Existing check renders and contact sheets, plus new turntables | Exact |
| Sounds (Freesound), animation clips (Mixamo, GASP) | Waveform card / pose strip, generated by script | They have no picture |
| **Planned assets we still have to make** (the 767 "own" slots, every W7 kit piece) | **NB3 concept sheets** (prompt below) | They do not exist yet; the NB3 sheet becomes their design |
| FX and VFX (our `studio/fx` library, Unreal VFX packs) | Frame strips from `fx_reel.py` and Niagara previews | Exact |

### NB3 asset sheet prompt (for planned assets, 12 per sheet)

Attach S1 to S3 and the world's W1. Paste:

> A clean asset catalogue sheet for an Indian epic animated series. A 4 by 3 grid of 12 separate assets on a plain
> warm-grey background (#B9B4AA), each asset whole, in three-quarter view from slightly above, same soft light from the
> upper left, consistent painted style. Under each asset a small clean label with its id and name exactly as written
> here: **[paste 12 lines "ID, name" from the register]**. No other text, no people unless the asset is a character.
> Style, materials and colours as in the attached paintings.

Make it 16:9, 4K. Name the sheet `sheet_<group>_<NN>.png`, and write the sheet name into the register's `sheet`
column for those 12 rows. At 12 per sheet, the 767 planned slots are about 64 sheets, which is well within a few
days of Gemini Pro use.

### Category overview sheets (one per category, for the big picture)

> A one-page visual overview poster of the **[category, for example "Kurukshetra war props"]** asset family for an
> Indian epic animated series: 20 to 30 representative items arranged like a museum catalogue spread on warm paper,
> grouped in rows by sub-type with small clean group headings (**[list the 3 to 5 sub-types]**), each item whole and
> labelled with its short name. Painted, consistent light. Title at the top: "**[category]**".

Use NB3's text rendering for the headings; check spelling before saving (one edit turn fixes a wrong word).
