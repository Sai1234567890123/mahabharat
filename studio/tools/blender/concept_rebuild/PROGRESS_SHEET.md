# Concept rebuild progress sheet

Built (spec + preview render): **57 / 722** targets. Gate passed: **38**.

Gate = every auto checklist item passes AND the frame-sanity check is ok (not black, white or flat, no white
void floor, named subjects cover at least 2 % of the frame, real edges) AND, when originals are mounted,
closeness to the target cell >= 45.

| Set | Targets | Rendered | Checklist items passed | Gate pass | Gate rate | Median closeness |
|---|---|---|---|---|---|---|
| Wave 1 (re-rendered and re-scored) | 30 | 30 | 158/166 (95%) | 23 | 77% | n/a (originals not mounted) |
| Wave 2+ | 37 | 27 | 136/155 (88%) | 15 | 56% | n/a (originals not mounted) |
| All | 67 | 57 | 294/321 (92%) | 38 | 67% | n/a (originals not mounted) |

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
| CON-0009 | concept | 2+ | 1 | 5/6 | ok | fail | Drona Emerging Through Chariot Dust |
| CON-0010 | concept | 2+ | 1 | 6/7 | ok | fail | Moonlit Palace Hall Ambush |
| CON-0011 | concept | 2+ | 1 | 6/6 | ok | pass | Spinning Uttariya Silk Slash Trail |
| CON-0012 | concept | 2+ | 1 | - | not rendered | - | Fortress Parapet Cliffside Plunge |
| CON-0013 | concept | 2+ | 1 | - | not rendered | - | 360° Citadel Gopuram Orbit Reveal |
| CON-0080 | concept | 1 | 2 | 6/6 | ok | pass | Ground-Spike Radial Knockback Beat |
| CON-0081 | concept | 1 | 2 | 4/4 | ok | pass | Low-Crouch Roar Over Downed Foe |
| CON-0082 | concept | 1 | 2 | 5/6 | ok | fail | White-Core Flame Blade Diagonal |
| CON-0083 | concept | 1 | 2 | 5/5 | ok | pass | Fractured Halo Ring Framing |
| CON-0084 | concept | 1 | 2 | 4/4 | ok | pass | Ash-Desaturated Sky Fire Contrast |
| CON-0085 | concept | 1 | 2 | 3/5 | ok | fail | Blade-Brake Cliff Friction Trails |
| CON-0086 | concept | 2+ | 2 | 5/5 | ok | pass | Aerial Town-to-Farmland Scale Layering |
| CON-0087 | concept | 2+ | 2 | 4/5 | ok | fail | Steep Canyon River Vertigo Tilt |
| CON-0088 | concept | 2+ | 2 | 4/6 | ok | fail | Two-Frame Solid-Gold Impact Silhouette |
| CON-0089 | concept | 2+ | 2 | 5/5 | ok | pass | Macro Divine Iris Glow Cut |
| CON-0090 | concept | 2+ | 2 | 5/6 | ok | fail | Anamorphic Flare Hand-Charge Beat |
| CON-0091 | concept | 2+ | 2 | 6/6 | ok | pass | Bare-Foot Scorched Gravel Ember Step |
| CON-0158 | concept | 1 | 3 | 6/6 | ok | pass | Bow-vs-blade close-quarters agility & fraternal archery-duel rhythm (A |
| CON-0159 | concept | 1 | 3 | 5/5 | ok | pass | Storyboard-to-animatic rhythm & circular plate/mandala transition moti |
| CON-0160 | concept | 1 | 3 | 5/5 | ok | pass | OTS silhouette over moonlit sea/clouds for Arjuna's journey to Indralo |
| CON-0161 | concept | 1 | 3 | 7/7 | ok | pass | OTS two-warrior ashram-guard framing (Arjuna & Bhima / Pandavas guardi |
| CON-0162 | concept | 1 | 3 | 7/7 | ok | pass | One-vs-many Kurukshetra crowd-clearing melee choreography (Abhimanyu i |
| CON-0163 | concept | 1 | 3 | 5/5 | ok | pass | Warrior-introduction narrative pacing & neon-rimmed archer pose (Arjun |
| CON-0164 | concept | 2+ | 3 | 6/6 | ok | pass | Pipeline inspiration for translating 2D hand-drawn character/environme |
| CON-0165 | concept | 2+ | 3 | 5/5 | ok | pass | `STAGING` |
| CON-0166 | concept | 2+ | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0167 | concept | 2+ | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0168 | concept | 2+ | 3 | - | not rendered | - | `LOOK` |
| CON-0237 | concept | 1 | 4 | 6/6 | ok | pass | Opening cosmic prologue ("Narayana on the cosmic ocean") or Arjuna's a |
| CON-0238 | concept | 1 | 4 | 5/5 | ok | pass | Reference for Draupadi Swayamvara / Yudhishthira's Rajasuya Yajna asse |
| CON-0239 | concept | 1 | 4 | 6/6 | ok | pass | Pre-vis inspiration for Rakshasa/Asura cosmic threat sequences (Ghatot |
| CON-0240 | concept | 1 | 4 | 5/6 | ok | fail | Iconic establishing shot for nocturnal ritual scenes—Duryodhana's nigh |
| CON-0241 | concept | 1 | 4 | 6/6 | ok | pass | Interior set design reference for Maya Danava's *Mayasabha* (Palace of |
| CON-0242 | concept | 1 | 4 | 4/4 | ok | pass | Texture, trim-sheet, and modular relief-carving reference for 3D templ |
| CON-0243 | concept | 2+ | 4 | 6/6 | ok | pass | Color-script and production-design manifesto: embrace maximalist mural |
| CON-0244 | concept | 2+ | 4 | 5/5 | ok | pass | Hero prop and relief-carving lookdev reference for Hastinapura/Dwaraka |
| CON-0245 | concept | 2+ | 4 | 6/7 | ok | fail | Lighting & scale reference for *Lakshagriha* escape tunnels, Naga-loka |
| CON-0246 | concept | 2+ | 4 | 5/5 | ok | pass | Reference for fierce *Yali*/lion motifs on royal thrones, chariot prow |
| CON-0247 | concept | 2+ | 4 | - | not rendered | - | Exterior palace and temple establishing angles for Hastinapura's grand |
| CON-0248 | concept | 2+ | 4 | - | not rendered | - | Establishing aerial reference for *Indrakila* / *Gandhamadana* sacred  |
| CON-0315 | concept | 1 | 5 | 7/7 | white void floor in the lower third | fail | Brilliant visual motif for Karna–Arjuna duality: contrasting cool slat |
| CON-0316 | concept | 1 | 5 | 6/6 | ok | pass | Look-dev inspiration for lyrical dream sequences, Ganga–Shantanu roman |
| CON-0317 | concept | 1 | 5 | 4/4 | ok | pass | Visual shorthand for moral corruption in the Dyut Sabha: dropping half |
| CON-0318 | concept | 1 | 5 | 5/5 | ok | pass | Extraordinary real-world volumetric lighting reference for pre-dawn Ku |
| CON-0319 | concept | 2+ | 5 | 5/5 | ok | pass | Costume and set-detail cue showing how perforated sandstone jali scree |
| CON-0320 | concept | 2+ | 5 | 5/5 | ok | pass | Direct two-shot staging & color-coding blueprint for night-tent war co |
| CON-0321 | concept | 2+ | 5 | 5/6 | ok | fail | Hastinapura palace courtyard / Indraprastha ceremonial colonnade estab |
| REF-0001 | reel | 2+ | 1 | 5/6 | ok | fail | Architectural landmark reference for royal Hastinapura/Indraprastha ga |
| REF-0002 | reel | 2+ | 1 | - | not rendered | - | Minimal direct fit (sci-fi mecha); only the fiery orange vs cyan storm |
| REF-0003 | reel | 2+ | 1 | - | not rendered | - | Low utility (mostly app UI screen recording); warm amber smoke backlig |
| REF-0098 | reel | 2+ | 2 | 3/6 | ok | fail | Reference for Day 14 night-battle Astra beam clashes (Ghatotkacha vs.  |
| REF-0099 | reel | 2+ | 2 | 5/7 | ok | fail | Great staging lesson for an unflinching warrior (Bhishma or Abhimanyu) |
| REF-0100 | reel | 2+ | 2 | 2/6 | ok | fail | Direct EP01 Kurukshetra/Rangabhoomi Karna reference: macro iris reflec |
| REF-0218 | reel | 1 | 3 | 7/7 | ok | pass | Direct staging & timing reference for EP01 mounted archery: Karna/Arju |
| REF-0221 | reel | 2+ | 3 | 6/6 | ok | pass | Great reference for Hastinapura Sabha / palace corridor arrivals, sole |
| REF-0298 | reel | 2+ | 4 | 3/4 | ok | fail | Authentic Mahabharata character-arc rhythm and iconography for Bhishma |
| REF-0299 | reel | 2+ | 4 | - | not rendered | - | Strong environment lookdev for secret underground temples, Nagaloka/Pa |
| REF-0300 | reel | 2+ | 4 | - | not rendered | - | Only usable as typography inspiration for minimalist gold-on-black epi |
| REF-0364 | reel | 2+ | 5 | - | not rendered | - | Useful pose and silhouette reference for Karna's final chariot-wheel d |
