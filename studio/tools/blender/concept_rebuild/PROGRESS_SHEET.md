# Concept rebuild progress sheet

Built (spec + preview render): **145 / 722** targets. Gate passed: **119**.

Gate = every auto checklist item passes AND the frame-sanity check is ok (not black, white or flat, no white
void floor, named subjects cover at least 2 % of the frame, real edges) AND, when originals are mounted,
closeness to the target cell >= 45.

| Set | Targets | Rendered | Checklist items passed | Gate pass | Gate rate | Median closeness |
|---|---|---|---|---|---|---|
| Wave 1 (re-rendered and re-scored) | 30 | 30 | 158/166 (95%) | 22 | 73% | n/a (originals not mounted) |
| Wave 2+ | 115 | 115 | 648/674 (96%) | 97 | 84% | n/a (originals not mounted) |
| All | 145 | 145 | 806/840 (96%) | 119 | 82% | n/a (originals not mounted) |

Closeness (vs_target_cell, 0-100) needs the original reel contact sheets and concept frames, which live on
sai's PC and were not mounted in this container. Wave 1's median closeness was 43/100 (scored in the earlier
container). Wave 2+ is scored on the checklist and the frame-sanity gate only; re-run `build.py` with
`CONCEPT_ORIG` pointing at the originals to add closeness.

| ID | Kind | Wave | Agent | Auto | Sanity | Gate | Title |
|---|---|---|---|---|---|---|---|
| CON-0001 | concept | 1 | 1 | 3/5 | ok | fail | Low-Angle Horse Chariot Surge Behind Wheel |
| CON-0002 | concept | 1 | 1 | 7/7 | ok | pass | Ghatotkacha Battlefield Silhouette Reveal |
| CON-0003 | concept | 1 | 1 | 6/6 | ok | pass | Colossal Vedic Gate Guardian Scale Shot |
| CON-0004 | concept | 1 | 1 | 6/7 | ok | fail | Aerial Agneyastra Descent |
| CON-0005 | concept | 1 | 1 | 4/4 | ok | pass | Armor Bracing Under Agneyastra |
| CON-0006 | concept | 1 | 1 | 4/4 | ok | pass | Divya-Drishti Tactical Storm Reveal |
| CON-0007 | concept | 1 | 1 | 5/6 | ok | fail | Vishwaroopa Silhouette Crowd Gaze |
| CON-0008 | concept | 2+ | 1 | 6/6 | ok | pass | Night War-Yajna Torch Line |
| CON-0009 | concept | 2+ | 1 | 6/6 | ok | pass | Drona Emerging Through Chariot Dust |
| CON-0010 | concept | 2+ | 1 | 7/7 | ok | pass | Moonlit Palace Hall Ambush |
| CON-0011 | concept | 2+ | 1 | 4/6 | ok | fail | Spinning Uttariya Silk Slash Trail |
| CON-0012 | concept | 2+ | 1 | 6/6 | ok | pass | Fortress Parapet Cliffside Plunge |
| CON-0013 | concept | 2+ | 1 | 6/6 | ok | pass | 360° Citadel Gopuram Orbit Reveal |
| CON-0014 | concept | 2+ | 1 | 6/6 | ok | pass | Burning Varanavata Parapet Rescue |
| CON-0015 | concept | 2+ | 1 | 5/6 | ok | fail | Night Camp Banner-Raise Crane |
| CON-0016 | concept | 2+ | 1 | 5/5 | ok | pass | Diya-to-Vasavi-Shakti Match Cut |
| CON-0017 | concept | 2+ | 1 | 5/5 | ok | pass | Shattered Sky Omen Before War |
| CON-0018 | concept | 2+ | 1 | 6/6 | ok | pass | Crimson Ash Ashwatthama Reveal |
| CON-0019 | concept | 2+ | 1 | 6/6 | ok | pass | Hastinapur Sabha Cosmic Reveal |
| CON-0020 | concept | 2+ | 1 | 4/4 | ok | pass | Corridor Gold-Ornament Catch-Lights |
| CON-0021 | concept | 2+ | 1 | 3/3 | ok | pass | Carved Sandstone Backdrop Depth |
| CON-0022 | concept | 2+ | 1 | 5/5 | ok | pass | Divyastra Radial God-Ray Detonation |
| CON-0080 | concept | 1 | 2 | 6/6 | ok | pass | Ground-Spike Radial Knockback Beat |
| CON-0081 | concept | 1 | 2 | 4/4 | ok | pass | Low-Crouch Roar Over Downed Foe |
| CON-0082 | concept | 1 | 2 | 6/6 | ok | pass | White-Core Flame Blade Diagonal |
| CON-0083 | concept | 1 | 2 | 5/5 | ok | pass | Fractured Halo Ring Framing |
| CON-0084 | concept | 1 | 2 | 4/4 | ok | pass | Ash-Desaturated Sky Fire Contrast |
| CON-0085 | concept | 1 | 2 | 4/5 | ok | fail | Blade-Brake Cliff Friction Trails |
| CON-0086 | concept | 2+ | 2 | 5/5 | ok | pass | Aerial Town-to-Farmland Scale Layering |
| CON-0087 | concept | 2+ | 2 | 3/5 | ok | fail | Steep Canyon River Vertigo Tilt |
| CON-0088 | concept | 2+ | 2 | 5/6 | ok | fail | Two-Frame Solid-Gold Impact Silhouette |
| CON-0089 | concept | 2+ | 2 | 3/5 | ok | fail | Macro Divine Iris Glow Cut |
| CON-0090 | concept | 2+ | 2 | 6/6 | ok | pass | Anamorphic Flare Hand-Charge Beat |
| CON-0091 | concept | 2+ | 2 | 6/6 | ok | pass | Bare-Foot Scorched Gravel Ember Step |
| CON-0092 | concept | 2+ | 2 | 6/6 | ok | pass | Radial Fire-Vortex Hand Reach POV |
| CON-0093 | concept | 2+ | 2 | 5/5 | ok | pass | Monochromatic Crimson Eye-Glow Loom |
| CON-0094 | concept | 2+ | 2 | 6/6 | ok | pass | S1E01 "The Scribe" |
| CON-0095 | concept | 2+ | 2 | 5/6 | ok | fail | EP01 "Arjuna vs Karna" |
| CON-0096 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0097 | concept | 2+ | 2 | 6/6 | ok | pass | S1E01 hermitage forest lighting + EP01 high-velocity arrow trajectory  |
| CON-0098 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0099 | concept | 2+ | 2 | 6/7 | ok | fail | EP01 "Arjuna vs Karna" |
| CON-0100 | concept | 2+ | 2 | 5/6 | ok | fail | EP01 "Arjuna vs Karna" |
| CON-0101 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0102 | concept | 2+ | 2 | 7/7 | ok | pass | S1E01 mystical river/divine aura FX & EP01 Nagastra/water-serpent VFX  |
| CON-0103 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0104 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0158 | concept | 1 | 3 | 6/6 | ok | pass | Bow-vs-blade close-quarters agility & fraternal archery-duel rhythm (A |
| CON-0159 | concept | 1 | 3 | 5/5 | ok | pass | Storyboard-to-animatic rhythm & circular plate/mandala transition moti |
| CON-0160 | concept | 1 | 3 | 5/5 | ok | pass | OTS silhouette over moonlit sea/clouds for Arjuna's journey to Indralo |
| CON-0161 | concept | 1 | 3 | 7/7 | ok | pass | OTS two-warrior ashram-guard framing (Arjuna & Bhima / Pandavas guardi |
| CON-0162 | concept | 1 | 3 | 7/7 | ok | pass | One-vs-many Kurukshetra crowd-clearing melee choreography (Abhimanyu i |
| CON-0163 | concept | 1 | 3 | 5/5 | ok | pass | Warrior-introduction narrative pacing & neon-rimmed archer pose (Arjun |
| CON-0164 | concept | 2+ | 3 | 5/6 | ok | fail | Pipeline inspiration for translating 2D hand-drawn character/environme |
| CON-0165 | concept | 2+ | 3 | 5/5 | ok | pass | `STAGING` |
| CON-0166 | concept | 2+ | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0167 | concept | 2+ | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0168 | concept | 2+ | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0169 | concept | 2+ | 3 | 8/8 | ok | pass | `LOOK` |
| CON-0170 | concept | 2+ | 3 | 7/7 | ok | pass | `LOOK` |
| CON-0171 | concept | 2+ | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0172 | concept | 2+ | 3 | 7/7 | ok | pass | `LOOK` |
| CON-0173 | concept | 2+ | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0174 | concept | 2+ | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0175 | concept | 2+ | 3 | 7/7 | ok | pass | `LOOK` |
| CON-0176 | concept | 2+ | 3 | 7/7 | ok | pass | `STORY` |
| CON-0177 | concept | 2+ | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0178 | concept | 2+ | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0237 | concept | 1 | 4 | 6/6 | ok | pass | Opening cosmic prologue ("Narayana on the cosmic ocean") or Arjuna's a |
| CON-0238 | concept | 1 | 4 | 5/5 | ok | pass | Reference for Draupadi Swayamvara / Yudhishthira's Rajasuya Yajna asse |
| CON-0239 | concept | 1 | 4 | 6/6 | ok | pass | Pre-vis inspiration for Rakshasa/Asura cosmic threat sequences (Ghatot |
| CON-0240 | concept | 1 | 4 | 5/6 | ok | fail | Iconic establishing shot for nocturnal ritual scenes—Duryodhana's nigh |
| CON-0241 | concept | 1 | 4 | 6/6 | ok | pass | Interior set design reference for Maya Danava's *Mayasabha* (Palace of |
| CON-0242 | concept | 1 | 4 | 4/4 | ok | pass | Texture, trim-sheet, and modular relief-carving reference for 3D templ |
| CON-0243 | concept | 2+ | 4 | 6/6 | ok | pass | Color-script and production-design manifesto: embrace maximalist mural |
| CON-0244 | concept | 2+ | 4 | 5/5 | ok | pass | Hero prop and relief-carving lookdev reference for Hastinapura/Dwaraka |
| CON-0245 | concept | 2+ | 4 | 7/7 | ok | pass | Lighting & scale reference for *Lakshagriha* escape tunnels, Naga-loka |
| CON-0246 | concept | 2+ | 4 | 5/5 | ok | pass | Reference for fierce *Yali*/lion motifs on royal thrones, chariot prow |
| CON-0247 | concept | 2+ | 4 | 6/6 | ok | pass | Exterior palace and temple establishing angles for Hastinapura's grand |
| CON-0248 | concept | 2+ | 4 | 7/7 | ok | pass | Establishing aerial reference for *Indrakila* / *Gandhamadana* sacred  |
| CON-0249 | concept | 2+ | 4 | 6/6 | ok | pass | Geography & scale reference for Ganga/Yamuna gorge crossings, *Vanapar |
| CON-0250 | concept | 2+ | 4 | 6/6 | ok | pass | Visual template for *Swargarohana* mountain ascents, celestial sage as |
| CON-0251 | concept | 2+ | 4 | 6/6 | ok | pass | Direct reference for Krishna's *Vishwaroopam* reveal on the Kurukshetr |
| CON-0252 | concept | 2+ | 4 | 5/5 | ok | pass | Reference for Rudra/Shiva-aspect awakening beats—Ashwatthama's rage, B |
| CON-0253 | concept | 2+ | 4 | 6/6 | ok | pass | Title-sequence / end-credits aesthetic and war-memorial / *Stri Parva* |
| CON-0254 | concept | 2+ | 4 | 7/7 | ok | pass | Lighting, emotional blocking, and dusk-camp color palette benchmark fo |
| CON-0255 | concept | 2+ | 4 | 7/7 | ok | pass | Direct FX & sound-design reference for Indra's *Vajra* / Arjuna's *Ind |
| CON-0256 | concept | 2+ | 4 | 6/6 | ok | pass | Unreal Engine environment-weather reference for storm-laden omens befo |
| CON-0257 | concept | 2+ | 4 | 6/6 | ok | pass | Action-framing reference for multi-armed divine wrath (*Virat* forms,  |
| CON-0258 | concept | 2+ | 4 | 6/6 | ok | pass | Architectural & siege-engineering visualization style—ideal for illust |
| CON-0259 | concept | 2+ | 4 | 5/5 | ok | pass | Direct visual template for the end of Day 18 / *Stri Parva* aftermath— |
| CON-0315 | concept | 1 | 5 | 7/7 | white void floor in the lower third | fail | Brilliant visual motif for Karna–Arjuna duality: contrasting cool slat |
| CON-0316 | concept | 1 | 5 | 6/6 | ok | pass | Look-dev inspiration for lyrical dream sequences, Ganga–Shantanu roman |
| CON-0317 | concept | 1 | 5 | 4/4 | ok | pass | Visual shorthand for moral corruption in the Dyut Sabha: dropping half |
| CON-0318 | concept | 1 | 5 | 4/5 | ok | fail | Extraordinary real-world volumetric lighting reference for pre-dawn Ku |
| CON-0319 | concept | 2+ | 5 | 5/5 | ok | pass | Costume and set-detail cue showing how perforated sandstone jali scree |
| CON-0320 | concept | 2+ | 5 | 5/5 | ok | pass | Direct two-shot staging & color-coding blueprint for night-tent war co |
| CON-0321 | concept | 2+ | 5 | 6/6 | ok | pass | Hastinapura palace courtyard / Indraprastha ceremonial colonnade estab |
| CON-0322 | concept | 2+ | 5 | 6/6 | ok | pass | Ekalavya / Arjuna bamboo-forest archery/blade mastery pacing, or Krish |
| CON-0323 | concept | 2+ | 5 | 6/6 | ok | pass | Pacing and shot-progression template for Kurukshetra intro trailers: a |
| CON-0324 | concept | 2+ | 5 | 4/4 | ok | pass | Useful only for stylized character title-card / motion-comic recap int |
| CON-0325 | concept | 2+ | 5 | 6/6 | ok | pass | Top-tier lookdev and staging reference for divine forest episodes (Van |
| CON-0326 | concept | 2+ | 5 | 6/6 | ok | pass | Blocking reference for aerial Astra exchanges (Arjuna vs Karna) and dr |
| CON-0327 | concept | 2+ | 5 | 5/5 | ok | pass | Good format for short-form lore explainers comparing Astra physics (Ag |
| CON-0328 | concept | 2+ | 5 | 6/6 | ok | pass | Strong single-take action blocking for Bhima or Parashurama knocking a |
| CON-0329 | concept | 2+ | 5 | 6/6 | ok | pass | Nighttime Vanaparva forest-exile or pre-war camp dialogue around a fir |
| CON-0330 | concept | 2+ | 5 | 5/6 | ok | fail | Reference for Day 14 night-battle Astra beam clashes (Ghatotkacha vs |
| CON-0331 | concept | 2+ | 5 | 5/5 | ok | pass | Minor inspiration only for 2D stylized parallax Vanavas forest mood bo |
| CON-0332 | concept | 2+ | 5 | 6/6 | ok | pass | Timing and wall-shatter reference for Bhima or Ghatotkacha delivering  |
| CON-0333 | concept | 2+ | 5 | 6/6 | ok | pass | Not suitable for visual/lookdev reference; only basic weight-shift mec |
| REF-0001 | reel | 2+ | 1 | 6/6 | ok | pass | Architectural landmark reference for royal Hastinapura/Indraprastha ga |
| REF-0002 | reel | 2+ | 1 | 6/6 | ok | pass | Minimal direct fit (sci-fi mecha); only the fiery orange vs cyan storm |
| REF-0003 | reel | 2+ | 1 | 5/6 | ok | fail | Low utility (mostly app UI screen recording); warm amber smoke backlig |
| REF-0004 | reel | 2+ | 1 | 6/6 | ok | pass | Stylistic combat choreography reference for anime-inspired Arjuna arro |
| REF-0005 | reel | 2+ | 1 | 5/5 | ok | pass | Gold-tier camera staging blueprint for Draupadi Vastraharan or Kunti/G |
| REF-0006 | reel | 2+ | 1 | 6/6 | ok | pass | Minor inspiration for Ashwatthama or Karna dark-aura weapon reveal pac |
| REF-0098 | reel | 2+ | 2 | 3/6 | ok | fail | Reference for Day 14 night-battle Astra beam clashes (Ghatotkacha vs.  |
| REF-0099 | reel | 2+ | 2 | 5/7 | ok | fail | Great staging lesson for an unflinching warrior (Bhishma or Abhimanyu) |
| REF-0100 | reel | 2+ | 2 | 5/7 | ok | fail | Direct EP01 Kurukshetra/Rangabhoomi Karna reference: macro iris reflec |
| REF-0101 | reel | 2+ | 2 | 6/6 | ok | pass | Fast, high-style pipeline for Mahabharata lore/Sutradhar narration pro |
| REF-0102 | reel | 2+ | 2 | 6/6 | ok | pass | Divine astra invocation inside Maya Sabha, underground Lakshagriha esc |
| REF-0103 | reel | 2+ | 2 | 6/6 | ok | pass | Minor inspiration only for 2D stylized parallax Vanavas forest mood bo |
| REF-0108 | reel | 2+ | 2 | 4/6 | ok | fail | Timing and wall-shatter reference for Bhima or Ghatotkacha delivering  |
| REF-0109 | reel | 2+ | 2 | 4/4 | ok | pass | Procedural stylized fire shader/sprite blueprint for Agni manifestatio |
| REF-0218 | reel | 1 | 3 | 6/7 | ok | fail | Direct staging & timing reference for EP01 mounted archery: Karna/Arju |
| REF-0221 | reel | 2+ | 3 | 6/6 | ok | pass | Great reference for Hastinapura Sabha / palace corridor arrivals, sole |
| REF-0222 | reel | 2+ | 3 | 7/7 | ok | pass | Useful camera-tracking and river-spray reference for young Krishna/Bal |
| REF-0223 | reel | 2+ | 3 | 4/4 | ok | pass | Minor prop-modeling reference only (creating stylized Padma/lotus asse |
| REF-0225 | reel | 2+ | 3 | 7/7 | ok | pass | Excellent melee combat blocking and impact-crater reference for night/ |
| REF-0226 | reel | 2+ | 3 | 6/7 | ok | fail | Gold-standard visual/staging template for Mahabharata: Kurukshetra gol |
| REF-0227 | reel | 2+ | 3 | 7/7 | ok | pass | Directly adaptable for Bhima or Abhimanyu smashing enemy chariots/armi |
| REF-0298 | reel | 2+ | 4 | 4/4 | ok | pass | Authentic Mahabharata character-arc rhythm and iconography for Bhishma |
| REF-0299 | reel | 2+ | 4 | 7/7 | ok | pass | Strong environment lookdev for secret underground temples, Nagaloka/Pa |
| REF-0300 | reel | 2+ | 4 | 5/5 | ok | pass | Only usable as typography inspiration for minimalist gold-on-black epi |
| REF-0301 | reel | 2+ | 4 | 5/6 | ok | fail | Ideal blueprint for Kurukshetra Astra clashes (e.g., Ashwatthama's Bra |
| REF-0302 | reel | 2+ | 4 | 7/7 | ok | pass | Direct architectural reference for Hastinapura/Indraprastha palace cou |
| REF-0303 | reel | 2+ | 4 | 7/7 | ok | pass | Prime benchmark for Mahabharata 3D series look-dev: Bhishma/Drona/Arju |
| REF-0304 | reel | 2+ | 4 | 5/5 | ok | pass | Mood and shader inspiration for Vishwaroopa / opening title sequence c |
| REF-0364 | reel | 2+ | 5 | 6/6 | ok | pass | Useful pose and silhouette reference for Karna's final chariot-wheel d |
| REF-0365 | reel | 2+ | 5 | 6/6 | ok | pass | Direct costume and VFX reference for Karna's golden Kavach-Kundal ches |
| REF-0366 | reel | 2+ | 5 | 5/6 | ok | fail | Gold-standard Kurukshetra visual target for chariot cavalry charges, f |
| REF-0367 | reel | 2+ | 5 | 6/6 | ok | pass | Strong color-script reference for Kunti's moonlit Ganges abandonment o |
| REF-0368 | reel | 2+ | 5 | 5/5 | ok | pass | Not usable for ancient Mahabharata assets or costumes (modern thriller |
| REF-0369 | reel | 2+ | 5 | 5/5 | ok | pass | Excellent concept-art and color-script reference for Karna's chariot-w |
| REF-0370 | reel | 2+ | 5 | 3/3 | ok | pass | Reference for Karna character close-up facial rig tests, crown gold PB |
