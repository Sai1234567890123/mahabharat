# Concept rebuild progress sheet

Built (spec + preview render): **722 / 722** targets. Gate passed: **722**.

Gate = every auto checklist item passes AND the frame-sanity check is ok (not black, white or flat, no white
void floor, named subjects cover at least 2 % of the frame, real edges) AND, when originals are mounted,
closeness to the target cell >= 45.

| Set | Targets | Rendered | Checklist items passed | Gate pass | Gate rate | Median closeness |
|---|---|---|---|---|---|---|
| Wave 1 (re-rendered and re-scored 13 Dec) | 30 | 30 | 166/166 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 2+ (re-scored 13 Dec) | 115 | 115 | 673/673 (100%) | 115 | 100% | n/a (originals not mounted) |
| Wave 6 (g42 agent) | 60 | 60 | 358/358 (100%) | 60 | 100% | n/a (originals not mounted) |
| Wave 7 (g42 agent) | 30 | 30 | 183/183 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 8 (g42 agent) | 30 | 30 | 179/179 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 9 (g42 agent) | 30 | 30 | 183/183 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 10 (g42 agent) | 30 | 30 | 180/180 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 11 (g42 agent) | 30 | 30 | 176/176 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 12 (g42 agent) | 30 | 30 | 171/171 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 13 (g42 agent) | 9 | 9 | 52/52 (100%) | 9 | 100% | n/a (originals not mounted) |
| Wave 14 (g42 agent) | 30 | 30 | 185/185 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 15 (g42 agent) | 30 | 30 | 171/171 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 16 (g42 agent) | 30 | 30 | 175/175 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 17 (g42 agent) | 30 | 30 | 175/175 (100%) | 30 | 100% | n/a (originals not mounted) |
| Wave 18 (g42 agent) | 35 | 35 | 208/208 (100%) | 35 | 100% | n/a (originals not mounted) |
| Wave 19 (g42 agent) | 173 | 173 | 906/906 (100%) | 173 | 100% | n/a (originals not mounted) |
| All | 722 | 722 | 4141/4141 (100%) | 722 | 100% | n/a (originals not mounted) |

Closeness (vs_target_cell, 0-100) needs the original reel contact sheets and concept frames, which live on
sai's PC and were not mounted in this container. Wave 1's median closeness was 43/100 (scored in the earlier
container). Wave 2+ is scored on the checklist and the frame-sanity gate only; re-run `build.py` with
`CONCEPT_ORIG` pointing at the originals to add closeness.

| ID | Kind | Wave | Agent | Auto | Sanity | Gate | Title |
|---|---|---|---|---|---|---|---|
| CON-0001 | concept | 1 | 1 | 5/5 | ok | pass | Low-Angle Horse Chariot Surge Behind Wheel |
| CON-0002 | concept | 1 | 1 | 7/7 | ok | pass | Ghatotkacha Battlefield Silhouette Reveal |
| CON-0003 | concept | 1 | 1 | 6/6 | ok | pass | Colossal Vedic Gate Guardian Scale Shot |
| CON-0004 | concept | 1 | 1 | 7/7 | ok | pass | Aerial Agneyastra Descent |
| CON-0005 | concept | 1 | 1 | 4/4 | ok | pass | Armor Bracing Under Agneyastra |
| CON-0006 | concept | 1 | 1 | 4/4 | ok | pass | Divya-Drishti Tactical Storm Reveal |
| CON-0007 | concept | 1 | 1 | 6/6 | ok | pass | Vishwaroopa Silhouette Crowd Gaze |
| CON-0008 | concept | 2+ | 1 | 6/6 | ok | pass | Night War-Yajna Torch Line |
| CON-0009 | concept | 2+ | 1 | 6/6 | ok | pass | Drona Emerging Through Chariot Dust |
| CON-0010 | concept | 2+ | 1 | 7/7 | ok | pass | Moonlit Palace Hall Ambush |
| CON-0011 | concept | 2+ | 1 | 6/6 | ok | pass | Spinning Uttariya Silk Slash Trail |
| CON-0012 | concept | 2+ | 1 | 6/6 | ok | pass | Fortress Parapet Cliffside Plunge |
| CON-0013 | concept | 2+ | 1 | 6/6 | ok | pass | 360° Citadel Gopuram Orbit Reveal |
| CON-0014 | concept | 2+ | 1 | 6/6 | ok | pass | Burning Varanavata Parapet Rescue |
| CON-0015 | concept | 2+ | 1 | 6/6 | ok | pass | Night Camp Banner-Raise Crane |
| CON-0016 | concept | 2+ | 1 | 5/5 | ok | pass | Diya-to-Vasavi-Shakti Match Cut |
| CON-0017 | concept | 2+ | 1 | 5/5 | ok | pass | Shattered Sky Omen Before War |
| CON-0018 | concept | 2+ | 1 | 6/6 | ok | pass | Crimson Ash Ashwatthama Reveal |
| CON-0019 | concept | 2+ | 1 | 6/6 | ok | pass | Hastinapur Sabha Cosmic Reveal |
| CON-0020 | concept | 2+ | 1 | 4/4 | ok | pass | Corridor Gold-Ornament Catch-Lights |
| CON-0021 | concept | 2+ | 1 | 3/3 | ok | pass | Carved Sandstone Backdrop Depth |
| CON-0022 | concept | 2+ | 1 | 5/5 | ok | pass | Divyastra Radial God-Ray Detonation |
| CON-0023 | concept | 6 | 1 | 5/5 | ok | pass | Golden Astra Eye-Leading Trail |
| CON-0024 | concept | 6 | 1 | 5/5 | ok | pass | Circular Astra-Channeling Stance |
| CON-0025 | concept | 6 | 1 | 6/6 | ok | pass | Sunset Yamuna Stone Causeway |
| CON-0026 | concept | 6 | 1 | 5/5 | ok | pass | Curse Crack Propagation on Stone |
| CON-0027 | concept | 6 | 1 | 3/3 | ok | pass | Dusk Rim-Lit Portrait Reaction |
| CON-0028 | concept | 6 | 1 | 4/4 | ok | pass | Garuda Banking Through Dawn Clouds |
| CON-0029 | concept | 6 | 1 | 4/4 | ok | pass | Kurukshetra Ill-Omen Vulture Swarm |
| CON-0030 | concept | 7 | 1 | 5/5 | ok | pass | Avian Wing-Feather SSS Shader Standard |
| CON-0031 | concept | 7 | 1 | 6/6 | ok | pass | Vajra vs. Agneyastra Color Duel |
| CON-0032 | concept | 7 | 1 | 4/4 | ok | pass | Impact-Frame Starburst Flash |
| CON-0033 | concept | 8 | 1 | 5/5 | ok | pass | Forearm Energy-Gauntlet Framing |
| CON-0034 | concept | 8 | 1 | 6/6 | ok | pass | Luminous Yantra Temple Tapasya |
| CON-0035 | concept | 8 | 1 | 6/6 | ok | pass | Symmetrical Multi-Arm Vishwaroopa Unfold |
| CON-0036 | concept | 9 | 1 | 4/4 | ok | pass | Monochrome Rim Look-Dev Pass |
| CON-0037 | concept | 9 | 1 | 6/6 | ok | pass | Kiritamukuta & Pleated Silk Blueprint |
| CON-0038 | concept | 9 | 1 | 5/5 | ok | pass | Ink-Wash Parva Title Sequence |
| CON-0039 | concept | 10 | 1 | 6/6 | ok | pass | Divine Apparition Scale Hierarchy |
| CON-0040 | concept | 10 | 1 | 6/6 | ok | pass | Shami Tree Weapon Awakening |
| CON-0041 | concept | 10 | 1 | 6/6 | ok | pass | Divyastra Ground Shockwave Pulse |
| CON-0042 | concept | 11 | 1 | 6/6 | ok | pass | Real-Time EEVEE Mist Look-Dev Template |
| CON-0043 | concept | 11 | 1 | 6/6 | ok | pass | Colossal Temple-Bell Archway Fly-Through |
| CON-0044 | concept | 11 | 1 | 6/6 | ok | pass | Gopuram Corridor Earthquake Flight |
| CON-0045 | concept | 12 | 1 | 7/7 | ok | pass | City-Over-Mist Establish Push |
| CON-0046 | concept | 12 | 1 | 7/7 | ok | pass | Himalayan Fort Roof & Banner Vista |
| CON-0047 | concept | 12 | 1 | 5/5 | ok | pass | Garuda Worm's-Eye Wingspan Reveal |
| CON-0048 | concept | 13 | 1 | 6/6 | ok | pass | 2-Frame Graphic Outline Impact Cut |
| CON-0049 | concept | 19 | 1 | 4/4 | ok | pass | Alambusha / Rakshasa Commander Armor Kit |
| CON-0050 | concept | 19 | 1 | 5/5 | ok | pass | Aged Indian Bronze + Verdigris Shader |
| CON-0051 | concept | 19 | 1 | 5/5 | ok | pass | Infantry Guard Chest-Strap Silhouette |
| CON-0052 | concept | 19 | 1 | 5/5 | ok | pass | Macro War-Elephant Shoulder Grip |
| CON-0053 | concept | 19 | 1 | 5/5 | ok | pass | 90° Citadel Rampart Plunge |
| CON-0054 | concept | 19 | 1 | 5/5 | ok | pass | Shattering Pillar Whip-Pan |
| CON-0055 | concept | 19 | 1 | 5/5 | ok | pass | Pashupatastra Midnight Torana Portal |
| CON-0056 | concept | 19 | 1 | 4/4 | ok | pass | Kurukshetra Broken Gate Vigil |
| CON-0057 | concept | 19 | 1 | 4/4 | ok | pass | Episode Key-Art Poster Composition Template |
| CON-0058 | concept | 19 | 1 | 5/5 | ok | pass | 45° Canopy Sunbeam Dvaita Clearing |
| CON-0059 | concept | 19 | 1 | 5/5 | ok | pass | Glowing Messenger Sprite in Mist |
| CON-0060 | concept | 19 | 1 | 5/5 | ok | pass | Painted Multiplane Parallax Card Workflow |
| CON-0061 | concept | 19 | 1 | 5/5 | ok | pass | Draupadi / Subhadra Silk & Jewelry Palette |
| CON-0062 | concept | 19 | 1 | 5/5 | ok | pass | Palace Lounge Takia & Kalash Props |
| CON-0063 | concept | 19 | 1 | 4/4 | ok | pass | Warm Peach-Gold Subsurface Portrait Key |
| CON-0064 | concept | 19 | 1 | 4/4 | ok | pass | Arrow-Fletching Depth Lead-In |
| CON-0065 | concept | 19 | 1 | 4/4 | ok | pass | Luminous Tripundra / Tilak Bloom |
| CON-0066 | concept | 19 | 1 | 6/6 | ok | pass | Submerged Caustic God-Ray Reveal |
| CON-0067 | concept | 19 | 1 | 4/4 | ok | pass | Hollow-Tree Natural Frame Safe Haven |
| CON-0068 | concept | 19 | 1 | 5/5 | ok | pass | Overhead Maw Vault Scale Shot |
| CON-0069 | concept | 19 | 1 | 5/5 | ok | pass | Mossy Fallen-Log Chase Diagonal |
| CON-0070 | concept | 19 | 1 | 5/5 | ok | pass | Card-Based Astra & Ember Layering |
| CON-0071 | concept | 19 | 1 | 5/5 | ok | pass | Noise-Driven Bounce Light Sync |
| CON-0072 | concept | 19 | 1 | 5/5 | ok | pass | Multi-Depth VFX Card Sandwich |
| CON-0073 | concept | 19 | 1 | 5/5 | ok | pass | Symmetrical Sabha Fire-Altar Overhead |
| CON-0074 | concept | 19 | 1 | 5/5 | ok | pass | Dual-Tone Cave Fire & Smoke Rim |
| CON-0075 | concept | 19 | 1 | 6/6 | ok | pass | Sunburst Banner-Forest Army Silhouette |
| CON-0076 | concept | 19 | 1 | 6/6 | ok | pass | Over-The-Shoulder Electrified Gada Close-Up |
| CON-0077 | concept | 19 | 1 | 6/6 | ok | pass | Color-Coded Multi-Astra Sky Vortex |
| CON-0078 | concept | 19 | 1 | 5/5 | ok | pass | Mist-Separated Prabhamandala Halo |
| CON-0079 | concept | 19 | 1 | 4/4 | ok | pass | Playblast-First Heavy Wrestling Blocking |
| CON-0080 | concept | 1 | 2 | 6/6 | ok | pass | Ground-Spike Radial Knockback Beat |
| CON-0081 | concept | 1 | 2 | 4/4 | ok | pass | Low-Crouch Roar Over Downed Foe |
| CON-0082 | concept | 1 | 2 | 6/6 | ok | pass | White-Core Flame Blade Diagonal |
| CON-0083 | concept | 1 | 2 | 5/5 | ok | pass | Fractured Halo Ring Framing |
| CON-0084 | concept | 1 | 2 | 4/4 | ok | pass | Ash-Desaturated Sky Fire Contrast |
| CON-0085 | concept | 1 | 2 | 5/5 | ok | pass | Blade-Brake Cliff Friction Trails |
| CON-0086 | concept | 2+ | 2 | 5/5 | ok | pass | Aerial Town-to-Farmland Scale Layering |
| CON-0087 | concept | 2+ | 2 | 5/5 | ok | pass | Steep Canyon River Vertigo Tilt |
| CON-0088 | concept | 2+ | 2 | 6/6 | ok | pass | Two-Frame Solid-Gold Impact Silhouette |
| CON-0089 | concept | 2+ | 2 | 5/5 | ok | pass | Macro Divine Iris Glow Cut |
| CON-0090 | concept | 2+ | 2 | 6/6 | ok | pass | Anamorphic Flare Hand-Charge Beat |
| CON-0091 | concept | 2+ | 2 | 6/6 | ok | pass | Bare-Foot Scorched Gravel Ember Step |
| CON-0092 | concept | 2+ | 2 | 6/6 | ok | pass | Radial Fire-Vortex Hand Reach POV |
| CON-0093 | concept | 2+ | 2 | 5/5 | ok | pass | Monochromatic Crimson Eye-Glow Loom |
| CON-0094 | concept | 2+ | 2 | 6/6 | ok | pass | S1E01 "The Scribe" |
| CON-0095 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0096 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0097 | concept | 2+ | 2 | 6/6 | ok | pass | S1E01 hermitage forest lighting + EP01 high-velocity arrow trajectory  |
| CON-0098 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0099 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0100 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0101 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0102 | concept | 2+ | 2 | 7/7 | ok | pass | S1E01 mystical river/divine aura FX & EP01 Nagastra/water-serpent VFX  |
| CON-0103 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0104 | concept | 2+ | 2 | 6/6 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0105 | concept | 6 | 2 | 5/5 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0106 | concept | 6 | 2 | 6/6 | ok | pass | S1E01 "The Scribe" |
| CON-0107 | concept | 6 | 2 | 5/5 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0108 | concept | 6 | 2 | 7/7 | ok | pass | S1E01 "The Scribe" |
| CON-0109 | concept | 6 | 2 | 6/6 | ok | pass | Bridges S1E01 (sage gravitas/silhouette) & EP01 (dawn/counsel amidst b |
| CON-0110 | concept | 6 | 2 | 7/7 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0111 | concept | 6 | 2 | 7/7 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0112 | concept | 7 | 2 | 7/7 | ok | pass | EP01 "Arjuna vs Karna" |
| CON-0113 | concept | 7 | 2 | 6/6 | ok | pass | Astra release impact-frame flashes (e.g., Brahmastra/Pashupatastra) in |
| CON-0114 | concept | 7 | 2 | 5/5 | ok | pass | Arjuna/Karna anatomical sculpting, sacred-thread draping, and non-AI 3 |
| CON-0115 | concept | 8 | 2 | 6/6 | ok | pass | OTS bow-draw framing for Arjuna/Krishna chariot standoff against the K |
| CON-0116 | concept | 8 | 2 | 6/6 | ok | pass | Karna kavacha-kundala silhouette and foreground/background selective-c |
| CON-0117 | concept | 8 | 2 | 6/6 | ok | pass | Swargarohini / Pandava Himalayan exile establishing shot palette and a |
| CON-0118 | concept | 9 | 2 | 7/7 | ok | pass | River/water deity lookdev (Ganga/Matsya luminescence) & South Asian my |
| CON-0119 | concept | 9 | 2 | 5/5 | ok | pass | Gurukul training duel or Bhishma–Parashurama reed-field standoff stagi |
| CON-0120 | concept | 9 | 2 | 7/7 | ok | pass | Vanaparva / Khandava forest clearing background painting & multi-plane |
| CON-0121 | concept | 10 | 2 | 6/6 | ok | pass | Pacing & structural transition from Dyuta Sabhā (dice game) to Kuruksh |
| CON-0122 | concept | 10 | 2 | 6/6 | ok | pass | Karna Day 17 sunken-wheel stance, costume palette, and banner/mist com |
| CON-0123 | concept | 10 | 2 | 6/6 | ok | pass | Bhishma Parva Day 9 ("Krishna breaking his vow with the chariot wheel" |
| CON-0124 | concept | 11 | 2 | 6/6 | ok | pass | Title-card / Surya-halo iconography motif for Karna's character intro |
| CON-0125 | concept | 11 | 2 | 7/7 | ok | pass | Frontal 4-horse ratha charge composition for Arjuna's battle entry |
| CON-0126 | concept | 11 | 2 | 7/7 | ok | pass | Virata Parva solo-standoff pacing & dust-obscured whip-pan transitions |
| CON-0127 | concept | 12 | 2 | 6/6 | ok | pass | Bhagavad Gita Ch |
| CON-0128 | concept | 12 | 2 | 6/6 | ok | pass | Volumetric fog & overgrown stone-staircase depth for Vanaparva ashram  |
| CON-0129 | concept | 12 | 2 | 6/6 | ok | pass | Painterly *Arcane*-style shader/lookdev & magical energy FX benchmark  |
| CON-0130 | concept | 13 | 2 | 6/6 | ok | pass | High-contrast sepia/crimson color-grade & speed-ramp combat reference |
| CON-0131 | concept | 13 | 2 | 5/5 | ok | pass | Karna POV inner-monologue / Surya-lineage motif using fiery ring-of-li |
| CON-0132 | concept | 13 | 2 | 6/6 | ok | pass | Story beat reference for Day 17 Karna vs Arjuna bow-duel (cutting Gand |
| CON-0133 | concept | 19 | 2 | 6/6 | ok | pass | Classic shot/reverse-shot dialogue & emotional beat pacing for the fin |
| CON-0134 | concept | 19 | 2 | 6/6 | ok | pass | Rapid Kurukshetra / Himalayan terrain blockout using Gaea heightmaps + |
| CON-0135 | concept | 19 | 2 | 5/5 | ok | pass | Overgrown ancient ruin / fallen colossal Asura or Yaksha statue discov |
| CON-0136 | concept | 19 | 2 | 5/5 | ok | pass | Stri Parva / Day 18 aftermath |
| CON-0137 | concept | 19 | 2 | 6/6 | ok | pass | Opening credits / Dashavatara or cosmic lineage 2.5D parallax montage  |
| CON-0138 | concept | 19 | 2 | 5/5 | ok | pass | Commander inspection / Duryodhana or Bhishma walking before the Akshau |
| CON-0139 | concept | 19 | 2 | 5/5 | ok | pass | Real-world reference for Agneyastra / burning Khandava forest / Day 14 |
| CON-0140 | concept | 19 | 2 | 5/5 | ok | pass | Hanuman on Arjuna's Kapidhwaja banner / Bhima–Hanuman Vanaparva meetin |
| CON-0141 | concept | 19 | 2 | 5/5 | ok | pass | Scale contrast between colossal Vishwaroopa torso/lotus and tiny kneel |
| CON-0142 | concept | 19 | 2 | 4/4 | ok | pass | Heavyweight physicality & foreshortening reference for Bhima or Ghatot |
| CON-0143 | concept | 19 | 2 | 5/5 | ok | pass | Aerial shockwave & lightning-trail FX for Indrastra / Vajra / Karna's  |
| CON-0144 | concept | 19 | 2 | 5/5 | ok | pass | Mantra-invocation mudra close-up (Drona/Ashwatthama invoking Brahmastr |
| CON-0145 | concept | 19 | 2 | 5/5 | ok | pass | Elemental astra clash (Varunastra tidal wave vs Parvatastra/Bhumiastra |
| CON-0146 | concept | 19 | 2 | 5/5 | ok | pass | Bhima vs Hidimba / Bakasura / Kirmira forest-ruin melee choreography & |
| CON-0147 | concept | 19 | 2 | 6/6 | ok | pass | Bhima or Ghatotkacha growing to colossal scale / tearing pillars & sha |
| CON-0148 | concept | 19 | 2 | 5/5 | ok | pass | Anamorphic 2.33:1 cel-shaded close-up framing for young Abhimanyu or N |
| CON-0149 | concept | 19 | 2 | 5/5 | ok | pass | Value-grouping & silhouette readability study for Devas/Asuras or Kuru |
| CON-0150 | concept | 19 | 2 | 6/6 | ok | pass | Divine weapon awakening / Gandiva or Sudarshana Chakra hilt-summon ins |
| CON-0151 | concept | 19 | 2 | 6/6 | ok | pass | Indra / Swarga / Khandava-Dahan confrontation staging (Arjuna & Krishn |
| CON-0152 | concept | 19 | 2 | 5/5 | ok | pass | Bhima vs Duryodhana gada/staff parry choreography & celestial cloud-ar |
| CON-0153 | concept | 19 | 2 | 5/5 | ok | pass | Agneyastra / Nakula or Satyaki sword-arc flame trail & high-speed blad |
| CON-0154 | concept | 19 | 2 | 6/6 | ok | pass | Classical Vishvaroopa color-palette, Vaijayanti-garland, and Brahma-lo |
| CON-0155 | concept | 19 | 2 | 5/5 | ok | pass | Rock-cut pillar proportions, bracket carvings, & cave-mouth bounce lig |
| CON-0156 | concept | 19 | 2 | 5/5 | ok | pass | Hoysala soapstone Krishna sculpture, makara-torana archways, and palac |
| CON-0157 | concept | 19 | 2 | 6/6 | ok | pass | Mountain-ridge / Indrakila duel staging (Arjuna vs Kirata/Shiva or Bhi |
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
| CON-0179 | concept | 6 | 3 | 5/5 | ok | pass | `FX` |
| CON-0180 | concept | 6 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0181 | concept | 6 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0182 | concept | 6 | 3 | 6/6 | ok | pass | `STORY` |
| CON-0183 | concept | 6 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0184 | concept | 6 | 3 | 5/5 | ok | pass | `STORY` |
| CON-0185 | concept | 6 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0186 | concept | 7 | 3 | 8/8 | ok | pass | `STAGING` |
| CON-0187 | concept | 7 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0188 | concept | 7 | 3 | 6/6 | ok | pass | `STORY` |
| CON-0189 | concept | 8 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0190 | concept | 8 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0191 | concept | 8 | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0192 | concept | 9 | 3 | 5/5 | ok | pass | `STAGING` |
| CON-0193 | concept | 9 | 3 | 5/5 | ok | pass | `FX` |
| CON-0194 | concept | 9 | 3 | 7/7 | ok | pass | `FX` |
| CON-0195 | concept | 10 | 3 | 4/4 | ok | pass | `STAGING` |
| CON-0196 | concept | 10 | 3 | 5/5 | ok | pass | `STAGING` |
| CON-0197 | concept | 10 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0198 | concept | 11 | 3 | 5/5 | ok | pass | `STAGING` |
| CON-0199 | concept | 11 | 3 | 5/5 | ok | pass | `STORY` |
| CON-0200 | concept | 11 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0201 | concept | 12 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0202 | concept | 12 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0203 | concept | 12 | 3 | 6/6 | ok | pass | `STAGING` |
| CON-0204 | concept | 13 | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0205 | concept | 19 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0206 | concept | 13 | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0207 | concept | 19 | 3 | 5/5 | ok | pass | `LOOK` |
| CON-0208 | concept | 19 | 3 | 6/6 | ok | pass | `LOOK` |
| CON-0209 | concept | 19 | 3 | 5/5 | ok | pass | Pipeline & lookdev benchmark for intimate tragic character duets (Dhri |
| CON-0210 | concept | 19 | 3 | 5/5 | ok | pass | Direct staging & lighting template for Karna's Ashram training / curse |
| CON-0211 | concept | 19 | 3 | 5/5 | ok | pass | Primary 2D character design, jewelry silhouette, and color-script refe |
| CON-0212 | concept | 19 | 3 | 5/5 | ok | pass | Visual blueprint for Ashwatthama's nocturnal camp slaughter (*Sauptika |
| CON-0213 | concept | 19 | 3 | 4/4 | ok | pass | Pipeline & lookdev inspiration for Shikhandi / Brihannala dance sequen |
| CON-0214 | concept | 19 | 3 | 5/5 | ok | pass | Reference for Kiratarjuniya (Shiva's manifestation before Arjuna), Ash |
| CON-0215 | concept | 19 | 3 | 6/6 | ok | pass | Acting-reference workflow for Draupadi, Kunti, Gandhari, or Krishna–Ru |
| CON-0216 | concept | 19 | 3 | 5/5 | ok | pass | Visual scale and horizon-curve staging reference for Surya's descent t |
| CON-0217 | concept | 19 | 3 | 5/5 | ok | pass | Essential staging reference for dense *Astra* arrow volleys (Arjuna vs |
| CON-0218 | concept | 19 | 3 | 5/5 | ok | pass | Narrative & structural pacing reference for opening cosmic prologues o |
| CON-0219 | concept | 19 | 3 | 5/5 | ok | pass | Gold-standard staging & pipeline blueprint for Abhimanyu's *Chakravyuh |
| CON-0220 | concept | 19 | 3 | 5/5 | ok | pass | Cost-effective, ultra-cinematic pipeline for sweeping aerial flyovers  |
| CON-0221 | concept | 19 | 3 | 4/4 | ok | pass | Production-pipeline reference for translating sharp, distinctive India |
| CON-0222 | concept | 19 | 3 | 6/6 | ok | pass | Must-adopt storyboard technique for Bhima vs |
| CON-0223 | concept | 19 | 3 | 6/6 | ok | pass | Direct FX & compositing recipe for Arjuna's *Gandiva* bow-release or B |
| CON-0224 | concept | 19 | 3 | 5/5 | ok | pass | High-priority lookdev benchmark (`@alcyde_studio` is also working on * |
| CON-0225 | concept | 19 | 3 | 4/4 | ok | pass | Practical Blender environment checklist for Kurukshetra's rolling plai |
| CON-0226 | concept | 19 | 3 | 5/5 | ok | pass | Environment & scale inspiration for Kishkindha / Gandhamadana mountain |
| CON-0227 | concept | 19 | 3 | 4/4 | ok | pass | Stylistic transition/montage language for Vidura's prophecies, Vyasa's |
| CON-0228 | concept | 19 | 3 | 6/6 | ok | pass | Composition & color-temperature template for Pandavas' Himalayan *Maha |
| CON-0229 | concept | 19 | 3 | 5/5 | ok | pass | Technical & lookdev target for Gandhamadana foothill settlements, Vira |
| CON-0230 | concept | 19 | 3 | 5/5 | ok | pass | Direct staging checklist for secret night-tent intrigues (Shakuni & Du |
| CON-0231 | concept | 19 | 3 | 4/4 | ok | pass | Emotional beats & animatic-look reference for Hastinapur's generationa |
| CON-0232 | concept | 19 | 3 | 5/5 | ok | pass | Architectural & mechanical design inspiration for Maya Danava's *Maya- |
| CON-0233 | concept | 19 | 3 | 5/5 | ok | pass | High-impact stylized sequence lookdev for *Panchajanya* conch-blow war |
| CON-0234 | concept | 19 | 3 | 5/5 | ok | pass | Reference for celestial *astra* detonations (Agneyastra / Brahmastra)  |
| CON-0235 | concept | 19 | 3 | 4/4 | ok | pass | Establishing shot template for Hastinapura or Indraprastha royal templ |
| CON-0236 | concept | 19 | 3 | 4/4 | ok | pass | Visual benchmark for divine manifestation beats—Krishna revealing his  |
| CON-0237 | concept | 1 | 4 | 6/6 | ok | pass | Opening cosmic prologue ("Narayana on the cosmic ocean") or Arjuna's a |
| CON-0238 | concept | 1 | 4 | 5/5 | ok | pass | Reference for Draupadi Swayamvara / Yudhishthira's Rajasuya Yajna asse |
| CON-0239 | concept | 1 | 4 | 6/6 | ok | pass | Pre-vis inspiration for Rakshasa/Asura cosmic threat sequences (Ghatot |
| CON-0240 | concept | 1 | 4 | 6/6 | ok | pass | Iconic establishing shot for nocturnal ritual scenes—Duryodhana's nigh |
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
| CON-0260 | concept | 6 | 4 | 7/7 | ok | pass | Staging & mist-lighting reference for Bhima or Ghatotkacha leaping acr |
| CON-0261 | concept | 6 | 4 | 7/7 | ok | pass | Key visual benchmark for Krishna's effortless grace amidst lethal dang |
| CON-0262 | concept | 6 | 4 | 5/5 | ok | pass | Camera-focus grammar for Drona's gurukul archery trials (Arjuna vs |
| CON-0263 | concept | 6 | 4 | 6/6 | ok | pass | Extraordinary stylistic blueprint for *Bhagavad Gita* / *Brahmastra* d |
| CON-0264 | concept | 6 | 4 | 6/6 | ok | pass | Visual reference for Krishna's cosmic scale in *Vishwaroopam* or *Nara |
| CON-0265 | concept | 6 | 4 | 6/6 | ok | pass | Costume, armor-plate detailing, and commanding antagonist framing for  |
| CON-0266 | concept | 6 | 4 | 7/7 | ok | pass | Direct blocking diagram for *Gita Upadesha* / *Vishwaroopam*: keeping  |
| CON-0267 | concept | 7 | 4 | 7/7 | ok | pass | Scale & compositing reference for Bhima uprooting massive sal trees /  |
| CON-0268 | concept | 7 | 4 | 6/6 | ok | pass | Visual device for *astras* or patron-deity manifestations—e.g., Bhima  |
| CON-0269 | concept | 7 | 4 | 6/6 | ok | pass | Exact composition reference for Krishna's *Vishwaroopa* warning inside |
| CON-0270 | concept | 8 | 4 | 6/6 | ok | pass | Rapid pre-vis pipeline & mood reference for nocturnal *Vanaparva* mons |
| CON-0271 | concept | 8 | 4 | 6/6 | ok | pass | Ideal lightweight art-direction pipeline for interactive Mahabharata p |
| CON-0272 | concept | 8 | 4 | 6/6 | ok | pass | Costume, ornate breastplate/mukut filigree, and gilded chariot craftsm |
| CON-0273 | concept | 9 | 4 | 7/7 | ok | pass | Direct staging blueprint for Dhrishtadyumna, Nakula, or Abhimanyu cava |
| CON-0274 | concept | 9 | 4 | 7/7 | ok | pass | Outstanding low-cost, ultra-authentic stylistic choice for flashbacks, |
| CON-0275 | concept | 9 | 4 | 6/6 | ok | pass | Production pipeline reference for augmenting real Western Ghats / Hima |
| CON-0276 | concept | 10 | 4 | 7/7 | ok | pass | Gold-standard combat pacing and camera-whip reference for Bhima vs |
| CON-0277 | concept | 10 | 4 | 7/7 | ok | pass | Core animation-timing & weight reference for Bhima's heavy *gada* slam |
| CON-0278 | concept | 10 | 4 | 7/7 | ok | pass | Speed-ramp & river-skimming camera reference for agile divine entrance |
| CON-0279 | concept | 11 | 4 | 6/6 | ok | pass | Direct Blender rigging technique for animating Krishna's flowing locks |
| CON-0280 | concept | 11 | 4 | 6/6 | ok | pass | Editing rhythm & graphic-ink lookdev for Ashwatthama's Rudra-possessed |
| CON-0281 | concept | 11 | 4 | 6/6 | ok | pass | Quiet palace-chamber lighting & cultural-musical interlude aesthetic f |
| CON-0282 | concept | 12 | 4 | 6/6 | ok | pass | World-building & prop-density blueprint for Dwaraka's coastal ports, I |
| CON-0283 | concept | 12 | 4 | 6/6 | ok | pass | Conceptual reference for surreal camera-dive transitions (e.g., diving |
| CON-0284 | concept | 12 | 4 | 6/6 | ok | pass | Essential budget-saver for rapid-cut duel sequences (Bhima vs |
| CON-0285 | concept | 13 | 4 | 7/7 | ok | pass | Directly applicable to Kurukshetra formation reveals, Draupadi Swayamv |
| CON-0286 | concept | 19 | 4 | 5/5 | ok | pass | Strong previs pipeline for massive recurring setpieces (Hastinapura Ra |
| CON-0287 | concept | 19 | 4 | 5/5 | ok | pass | Ideal look-dev benchmark for non-photorealistic stylized mythological  |
| CON-0288 | concept | 19 | 4 | 5/5 | ok | pass | Directly usable for Ashwatthama's Brahmashira aftermath, Ghatotkacha's |
| CON-0289 | concept | 19 | 4 | 5/5 | ok | pass | Essential surface-material and costume-relief reference for Hastinapur |
| CON-0290 | concept | 19 | 4 | 6/6 | ok | pass | Visual template for Bhishma's or Krishna's cosmic scale reveals, Arjun |
| CON-0291 | concept | 19 | 4 | 5/5 | ok | pass | Reference for how a single narrow shaft of warm sun/divine light cutti |
| CON-0292 | concept | 19 | 4 | 5/5 | ok | pass | Pacing and tonal reference for transitional montage beats between war  |
| CON-0293 | concept | 19 | 4 | 5/5 | ok | pass | Apply warm oil-lamp halation and organic grain to intimate night-camp  |
| CON-0294 | concept | 19 | 4 | 5/5 | ok | pass | Strong establishing-shot blueprint for Vanaparva exile arrivals, Vidur |
| CON-0295 | concept | 19 | 4 | 5/5 | ok | pass | Prime real-world topography reference for Rishi Ashrama hilltops, Chit |
| CON-0296 | concept | 19 | 4 | 5/5 | ok | pass | Visual anchor for peaceful civic & market life in Hastinapura, Virata  |
| CON-0297 | concept | 19 | 4 | 5/5 | ok | pass | Reference for stylized flashback/lore recaps (recounting Karna's three |
| CON-0298 | concept | 19 | 4 | 5/5 | ok | pass | Lighting lesson (what to improve): balance cool moonlight with warm ca |
| CON-0299 | concept | 19 | 4 | 6/6 | ok | pass | Iconic compositional blueprint for Abhimanyu's Chakravyuh last stand—p |
| CON-0300 | concept | 19 | 4 | 5/5 | ok | pass | Practical lighting cue for Astra mantra-transmission scenes (Drona/Par |
| CON-0301 | concept | 19 | 4 | 4/4 | ok | pass | Powerful tonal counterpoint for Shakuni's or Krishna's quiet strategic |
| CON-0302 | concept | 19 | 4 | 6/6 | ok | pass | Color-contrast trick for hero-tracking in chaotic wide battles: keep e |
| CON-0303 | concept | 19 | 4 | 4/4 | ok | pass | Costume-jewelry craft reference for Angaraj Karna's sunburst filigree  |
| CON-0304 | concept | 19 | 4 | 5/5 | ok | pass | Strong title-card / poster-frame composition for Karna's introduction— |
| CON-0305 | concept | 19 | 4 | 4/4 | ok | pass | Clean warm-foreground vs |
| CON-0306 | concept | 19 | 4 | 5/5 | ok | pass | Poetic framing device for Karna's birth prologue: combining a top-down |
| CON-0307 | concept | 19 | 4 | 6/6 | ok | pass | Kinetic framing reference for forest hunts or cavalry skirmishes—shoot |
| CON-0308 | concept | 19 | 4 | 4/4 | ok | pass | Blocking cue for Rangabhoomi / Sabha confrontations—intercutting tight |
| CON-0309 | concept | 19 | 4 | 4/4 | ok | pass | Emotional restraint cue for post-battle mourning or Karna's death—stay |
| CON-0310 | concept | 19 | 4 | 4/4 | ok | pass | Minimalist lesson for night-council scenes (Duryodhana-Shakuni-Karna p |
| CON-0311 | concept | 19 | 4 | 4/4 | ok | pass | Set-dressing and costume texture reference for Panchala's Swayamvara h |
| CON-0312 | concept | 19 | 4 | 6/6 | ok | pass | Superb keyframe template for Ashwatthama's nocturnal Shiva temple invo |
| CON-0313 | concept | 19 | 4 | 4/4 | ok | pass | Eyeline-staging reference for the Matsya-yantra Swayamvaram—shooting f |
| CON-0314 | concept | 19 | 4 | 4/4 | ok | pass | Character-design & lighting reference for elder Rishis (Parashurama, V |
| CON-0315 | concept | 1 | 5 | 7/7 | ok | pass | Brilliant visual motif for Karna–Arjuna duality: contrasting cool slat |
| CON-0316 | concept | 1 | 5 | 6/6 | ok | pass | Look-dev inspiration for lyrical dream sequences, Ganga–Shantanu roman |
| CON-0317 | concept | 1 | 5 | 4/4 | ok | pass | Visual shorthand for moral corruption in the Dyut Sabha: dropping half |
| CON-0318 | concept | 1 | 5 | 5/5 | ok | pass | Extraordinary real-world volumetric lighting reference for pre-dawn Ku |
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
| CON-0330 | concept | 2+ | 5 | 6/6 | ok | pass | Reference for Day 14 night-battle Astra beam clashes (Ghatotkacha vs |
| CON-0331 | concept | 2+ | 5 | 5/5 | ok | pass | Minor inspiration only for 2D stylized parallax Vanavas forest mood bo |
| CON-0332 | concept | 2+ | 5 | 6/6 | ok | pass | Timing and wall-shatter reference for Bhima or Ghatotkacha delivering  |
| CON-0333 | concept | 2+ | 5 | 6/6 | ok | pass | Not suitable for visual/lookdev reference; only basic weight-shift mec |
| CON-0334 | concept | 6 | 5 | 6/6 | ok | pass | Great Blender View-Layer + Grease Pencil FX compositing method for sty |
| CON-0335 | concept | 6 | 5 | 5/5 | ok | pass | Minimal workflow value overall, though frames 003-007 (sunlit overgrow |
| CON-0336 | concept | 6 | 5 | 5/5 | ok | pass | Rapid Dev/QA clay-shaded look-dev breakdown method in UE5 for checking |
| CON-0337 | concept | 6 | 5 | 6/6 | ok | pass | Maya Sabha optical-illusion corridors, Ashwatthama's nocturnal Shiva t |
| CON-0338 | concept | 6 | 5 | 7/7 | ok | pass | Multi-biome lookdev benchmark for Kurukshetra dawn/dusk mist (092-100) |
| CON-0339 | concept | 6 | 5 | 6/6 | ok | pass | Color-script and scale-blocking reference for Indraprastha/Hastinapura |
| CON-0340 | concept | 6 | 5 | 6/6 | ok | pass | Palette, textile, and foliage reference for palace wall fresco texture |
| CON-0341 | concept | 7 | 5 | 6/6 | ok | pass | Minimal direct use; reminds us to save clay-to-final progression passe |
| CON-0342 | concept | 7 | 5 | 5/5 | ok | pass | Useful scale and lighting transition reference for Pushpaka Vimana or  |
| CON-0343 | concept | 7 | 5 | 6/6 | ok | pass | Minimal direct value; planar shockwave fracturing concept could inspir |
| CON-0344 | concept | 8 | 5 | 6/6 | ok | pass | Great reference for Hastinapura Sabha / palace corridor arrivals, sole |
| CON-0345 | concept | 8 | 5 | 7/7 | ok | pass | Useful camera-tracking and river-spray reference for young Krishna/Bal |
| CON-0346 | concept | 8 | 5 | 6/6 | ok | pass | Minor prop-modeling reference only (creating stylized Padma/lotus asse |
| CON-0347 | concept | 9 | 5 | 6/6 | ok | pass | Clean shot-progression template for Shiva's third-eye/Pashupata awaken |
| CON-0348 | concept | 9 | 5 | 6/6 | ok | pass | Strong lighting and silhouette reference for Ashwatthama's night raid  |
| CON-0349 | concept | 9 | 5 | 7/7 | ok | pass | Pre-vis and combat blocking blueprint for fast melee duels (Bhima vs D |
| CON-0350 | concept | 10 | 5 | 6/6 | ok | pass | Color-script and trailer-editing inspiration for contrasting Hastinapu |
| CON-0351 | concept | 10 | 5 | 6/6 | ok | pass | Ideal template for transitioning between 2D stylized storyboards/memor |
| CON-0352 | concept | 10 | 5 | 6/6 | ok | pass | Direct 3D Blender+UE5 pipeline blueprint for divine weapon/energy abso |
| CON-0353 | concept | 11 | 5 | 5/5 | ok | pass | Color and lighting arc reference for Arjuna's Vishada Yoga despair—dar |
| CON-0354 | concept | 11 | 5 | 5/5 | ok | pass | Direct architectural kitbash and lighting reference for Hastinapura/In |
| CON-0355 | concept | 11 | 5 | 6/6 | ok | pass | Environment mood and aerial drone camera choreography for Pandava Vana |
| CON-0356 | concept | 12 | 5 | 5/5 | ok | pass | Direct visual pacing and colossal scale-reveal storyboard for the Bhag |
| CON-0357 | concept | 12 | 5 | 5/5 | ok | pass | Look-dev and shot-pacing template for Pandava pilgrimage along Ganga g |
| CON-0358 | concept | 12 | 5 | 4/4 | ok | pass | Facial animation reference for expressive elder monologues (Vyasa, Bhi |
| CON-0359 | concept | 13 | 5 | 6/6 | ok | pass | Prime duel-staging blueprint for Kurukshetra climax battles (Arjuna vs |
| CON-0360 | concept | 19 | 5 | 6/6 | ok | pass | Action-timing and montage template for Drona's Gurukul martial trainin |
| CON-0361 | concept | 19 | 5 | 5/5 | ok | pass | Visual pacing blueprint for spiritual mentor counsel (Krishna/Vyasa) c |
| CON-0362 | concept | 19 | 5 | 7/7 | ok | pass | Premier stylized 3D look-dev and camera-blocking reference for heroic  |
| CON-0363 | concept | 19 | 5 | 7/7 | ok | pass | Story beat pacing and traditional costume reference for Shakuni, Gandh |
| CON-0364 | concept | 19 | 5 | 6/6 | ok | pass | Directly actionable UE5 Sequencer pre-vis workflow for rapidly blockin |
| CON-0365 | concept | 19 | 5 | 5/5 | ok | pass | Negligible direct utility; essentially an off-axis talking-head reel w |
| CON-0366 | concept | 19 | 5 | 6/6 | ok | pass | Gold-standard direct lookdev blueprint for Krishna's blue skin shader, |
| CON-0367 | concept | 19 | 5 | 5/5 | ok | pass | Direct natural reference for Vrindavan monsoon forest depth, mist laye |
| CON-0368 | concept | 19 | 5 | 6/6 | ok | pass | High-value concepting pipeline for generating consistent orthogonal tu |
| CON-0369 | concept | 19 | 5 | 7/7 | ok | pass | Superb staging blueprint for the Rangabhoomi Tournament (Karna/Arjuna  |
| CON-0370 | concept | 19 | 5 | 6/6 | ok | pass | Useful pacing and elemental match-cut transition reference for a Panda |
| CON-0371 | concept | 19 | 5 | 6/6 | ok | pass | Directly inspiring for dark Kurukshetra night-warfare (Ghatotkacha/Ash |
| CON-0372 | concept | 19 | 5 | 5/5 | ok | pass | Ideal visual reference for Pandava Vanavasam (exile), Arjuna's Himalay |
| CON-0373 | concept | 19 | 5 | 6/6 | ok | pass | Reference for poetic lyric-video interludes or episode outro montages  |
| CON-0374 | concept | 19 | 5 | 6/6 | ok | pass | Direct blueprint for night war-camp Astra invocations (e.g., Arjuna su |
| CON-0375 | concept | 19 | 5 | 6/6 | ok | pass | Useful as a pre-production workflow reference for organizing character |
| CON-0376 | concept | 19 | 5 | 6/6 | ok | pass | Prime choreography blueprint for divine Astra duels (Arjuna vs |
| CON-0377 | concept | 19 | 5 | 6/6 | ok | pass | Ideal visual template for Bhima or Hanuman battlefield entrances, divi |
| CON-0378 | concept | 19 | 5 | 5/5 | ok | pass | Good reference for stylized Rakshasa/Asura or mace-wielding brute idle |
| CON-0379 | concept | 19 | 5 | 6/6 | ok | pass | Excellent 2D pre-vis/animatic study for psychological duel beats (e.g. |
| CON-0380 | concept | 19 | 5 | 6/6 | ok | pass | Directly applicable Blender combat-blocking pipeline for 1-vs-many Mah |
| CON-0381 | concept | 19 | 5 | 6/6 | ok | pass | Gold-standard motion reference for Bhima or Duryodhana heavy gada comb |
| CON-0382 | concept | 19 | 5 | 5/5 | ok | pass | Creative look-dev reference for bright surreal illusion/vision sequenc |
| CON-0383 | concept | 19 | 5 | 5/5 | ok | pass | Reference for Pandava Vanavasam (forest exile) travel montages, sacred |
| CON-0384 | concept | 19 | 5 | 7/7 | ok | pass | Template for a celestial Vimana or Gandharva sky-beast gliding silentl |
| CON-0385 | concept | 19 | 5 | 6/6 | ok | pass | Blueprint for Hastinapura Sabha character introductions (Bhishma, Vidu |
| CON-0386 | concept | 19 | 5 | 6/6 | ok | pass | Prime Blender/UE5 environment lookdev reference for Hastinapura, Indra |
| CON-0387 | concept | 19 | 5 | 5/5 | ok | pass | Great shader and layout reference for Indraprastha's Maya Sabha (Palac |
| CON-0388 | concept | 19 | 5 | 5/5 | ok | pass | Core color-script & lookdev workflow: validate every episode shot in B |
| CON-0389 | concept | 19 | 5 | 5/5 | ok | pass | Visual motif for Maya Sabha's disorienting hall of mirrors/illusions,  |
| CON-0390 | concept | 19 | 5 | 5/5 | ok | pass | Primary animation/mocap reference for Krishna Raas-leela, Apsara/Gandh |
| CON-0391 | concept | 19 | 5 | 5/5 | ok | pass | Prop and surface-detail reference for ancient carved granite temple al |
| CON-0392 | concept | 19 | 5 | 7/7 | ok | pass | Authentic Indian mountain geography reference for Gandhamadana, Sahyad |
| REF-0001 | reel | 2+ | 1 | 6/6 | ok | pass | Architectural landmark reference for royal Hastinapura/Indraprastha ga |
| REF-0002 | reel | 2+ | 1 | 6/6 | ok | pass | Minimal direct fit (sci-fi mecha); only the fiery orange vs cyan storm |
| REF-0003 | reel | 2+ | 1 | 6/6 | ok | pass | Low utility (mostly app UI screen recording); warm amber smoke backlig |
| REF-0004 | reel | 2+ | 1 | 6/6 | ok | pass | Stylistic combat choreography reference for anime-inspired Arjuna arro |
| REF-0005 | reel | 2+ | 1 | 5/5 | ok | pass | Gold-tier camera staging blueprint for Draupadi Vastraharan or Kunti/G |
| REF-0006 | reel | 2+ | 1 | 6/6 | ok | pass | Minor inspiration for Ashwatthama or Karna dark-aura weapon reveal pac |
| REF-0007 | reel | 6 | 1 | 6/6 | ok | pass | Direct Indian 3D mythology aesthetic benchmark — look-dev target for o |
| REF-0008 | reel | 6 | 1 | 6/6 | ok | pass | Low priority (live-action MCU); concentric golden ring martial motion  |
| REF-0009 | reel | 6 | 1 | 7/7 | ok | pass | High-value emotional + VFX reference for Bal-Krishna/Yamuna scenes: gl |
| REF-0010 | reel | 6 | 1 | 5/5 | ok | pass | Direct Blender-to-UE5 production template for Garuda aerial chase scen |
| REF-0011 | reel | 6 | 1 | 6/6 | ok | pass | Reference for stylized Indrastra (lightning Astra) strikes, impact-fra |
| REF-0012 | reel | 7 | 1 | 6/6 | ok | pass | Minimal relevance; only minor mechanical inspiration for symmetrical m |
| REF-0013 | reel | 7 | 1 | 6/6 | ok | pass | Reference for classical Indian silhouette proportions, Devi/Rishi cost |
| REF-0014 | reel | 7 | 1 | 6/6 | ok | pass | Direct S1E01 Naimisharanya hermitage/sacred banyan tree reference for  |
| REF-0015 | reel | 8 | 1 | 7/7 | ok | pass | Strong blueprint for aerial scale contrast (hero vs. colossal temples/ |
| REF-0016 | reel | 8 | 1 | 6/6 | ok | pass | First half (001-061) useful for gentle aerial push-in over palace/temp |
| REF-0017 | reel | 8 | 1 | 6/6 | ok | pass | Direct asset-lookdev reference for Asuras/Rakshasas (Hidimba, Bakasura |
| REF-0018 | reel | 9 | 1 | 6/6 | ok | pass | Low relevance due to modern skyscraper setting; only minor framing tak |
| REF-0019 | reel | 9 | 1 | 5/5 | ok | pass | Great lighting and framing blueprint for ruined temple gates, nocturna |
| REF-0020 | reel | 9 | 1 | 6/6 | ok | pass | Excellent lookdev reference for S1E01 hermitage/forest (Naimisharanya  |
| REF-0021 | reel | 10 | 1 | 6/6 | ok | pass | Shader and costume lookdev reference for Draupadi/Lakshmi divine portr |
| REF-0022 | reel | 10 | 1 | 6/6 | ok | pass | Direct blueprint for Krishna's Sudarshana Chakra framing/throw choreog |
| REF-0023 | reel | 10 | 1 | 6/6 | ok | pass | Reference for Bhima vs Bakasura/Hidimba rakshasa scale contrast, fores |
| REF-0024 | reel | 11 | 1 | 6/6 | ok | pass | Core optimization workflow for Mahabharata battles: use animated 2D FX |
| REF-0025 | reel | 11 | 1 | 6/6 | ok | pass | Minor inspiration for Kurukshetra teaser trailer title-card pacing and |
| REF-0026 | reel | 11 | 1 | 7/7 | ok | pass | Color-coding moodboard for divine astras (gold gada, fire trishul, blu |
| REF-0027 | reel | 12 | 1 | 6/6 | ok | pass | Top-tier fight-previs reference for Bhima or Rakshasa brutal melee com |
| REF-0028 | reel | 12 | 1 | 6/6 | ok | pass | Color/value reference for Agneyastra flaming sword blades and dark arm |
| REF-0029 | reel | 12 | 1 | 6/6 | ok | pass | Vertical camera blocking reference for Arjuna/mountain-cliff ascents,  |
| REF-0030 | reel | 19 | 1 | 6/6 | ok | pass | Timing and VFX reference for audio-synced astra charge-ups, 2-frame B& |
| REF-0031 | reel | 19 | 1 | 6/6 | ok | pass | Brahmastra / Narayanastra impact-frame flashes and Ashwatthama's noctu |
| REF-0032 | reel | 19 | 1 | 6/6 | ok | pass | Hastinapura palace courtyard / Indraprastha ceremonial colonnade estab |
| REF-0034 | reel | 19 | 1 | 6/6 | ok | pass | Bheema/Duryodhana celestial Gada hero-prop lookdev, divine weapon reve |
| REF-0035 | reel | 19 | 1 | 5/5 | ok | pass | Vanaparva forest exile sanctuary, hidden riverside ghat ruins, or Pand |
| REF-0036 | reel | 19 | 1 | 6/6 | ok | pass | Ekalavya / Arjuna bamboo-forest archery/blade mastery pacing, or Krish |
| REF-0041 | reel | 19 | 1 | 6/6 | ok | pass | Ganga riverbank rituals (Bhishma/Shantanu or Karna's morning Surya Arg |
| REF-0042 | reel | 19 | 1 | 6/6 | ok | pass | Direct lookdev & painterly shader inspiration for Ganga descent / Bhag |
| REF-0043 | reel | 19 | 1 | 6/6 | ok | pass | Rigging/compositing pipeline discipline for stylized 2D-feel 3D lookde |
| REF-0044 | reel | 19 | 1 | 5/5 | ok | pass | Direct Blender Geometry Nodes blueprint for Hastinapura, Dwaraka, or M |
| REF-0046 | reel | 19 | 1 | 6/6 | ok | pass | Prime reference for Bhima's wrathful vow / Ghatotkacha night battle /  |
| REF-0049 | reel | 19 | 1 | 7/7 | ok | pass | Blueprint for assembling modular Kurukshetra/ashram pavilions in UE5 a |
| REF-0050 | reel | 19 | 1 | 5/5 | ok | pass | Direct stylized VFX reference for Agneyastra ignition, Drona/Ashwattha |
| REF-0054 | reel | 19 | 1 | 6/6 | ok | pass | Pacing and shot-progression template for Kurukshetra intro trailers: a |
| REF-0057 | reel | 19 | 1 | 4/4 | ok | pass | Useful only for stylized character title-card / motion-comic recap int |
| REF-0059 | reel | 19 | 1 | 6/6 | ok | pass | Top-tier lookdev and staging reference for divine forest episodes (Van |
| REF-0062 | reel | 19 | 1 | 7/7 | ok | pass | Direct lookdev and 2.5D matte-painting reference for peaceful Vana Par |
| REF-0063 | reel | 19 | 1 | 6/6 | ok | pass | High-value costume, color-script, and iconography reference for Surya  |
| REF-0065 | reel | 17 | 1 | 6/6 | ok | pass | Choreography and scale-contrast staging for unequal warrior duels (e.g |
| REF-0066 | reel | 19 | 1 | 5/5 | ok | pass | High-value Blender 5.1 pipeline blueprint showing how painterly shader |
| REF-0068 | reel | 19 | 1 | 6/6 | ok | pass | Gold-standard timing, smear, and elemental contrast reference for Indr |
| REF-0069 | reel | 19 | 1 | 6/6 | ok | pass | Staging template for celestial warriors or astras struck down over Kur |
| REF-0072 | reel | 19 | 1 | 6/6 | ok | pass | Blocking reference for aerial Astra exchanges (Arjuna vs Karna) and dr |
| REF-0074 | reel | 17 | 1 | 6/6 | ok | pass | Direct blueprint for Kurukshetra war-elephant charges (Bhagadatta's Su |
| REF-0076 | reel | 19 | 1 | 5/5 | ok | pass | Direct look-dev and transition reference for Krishna's Vishwaroopa cos |
| REF-0077 | reel | 17 | 1 | 7/7 | ok | pass | Good format for short-form lore explainers comparing Astra physics (Ag |
| REF-0078 | reel | 19 | 1 | 5/5 | ok | pass | Directly fits Ganesha as the Scribe of the Mahabharata—ideal stylized  |
| REF-0079 | reel | 17 | 1 | 7/7 | ok | pass | Strong single-take action blocking for Bhima or Parashurama knocking a |
| REF-0080 | reel | 17 | 1 | 6/6 | ok | pass | Gold-standard timing and posing reference for agile heroes (young Arju |
| REF-0082 | reel | 17 | 1 | 4/4 | ok | pass | Directly usable for Krishna revealing the universe in his palm/mouth ( |
| REF-0083 | reel | 17 | 1 | 7/7 | ok | pass | Ready-made Blender look-dev template for solemn moments—Arjuna in Kuru |
| REF-0085 | reel | 17 | 1 | 6/6 | ok | pass | Nighttime Vanaparva forest-exile or pre-war camp dialogue around a fir |
| REF-0086 | reel | 17 | 1 | 6/6 | ok | pass | Staging blueprint for an Astra-to-Astra deadlock (Arjuna vs. Karna or  |
| REF-0088 | reel | 17 | 1 | 6/6 | ok | pass | Night or supernatural Kurukshetra duel (Ghatotkacha vs. Karna or dark  |
| REF-0090 | reel | 17 | 1 | 5/5 | ok | pass | Template for grand palace/sabha moments (Draupadi Vastraharan or Krish |
| REF-0092 | reel | 17 | 1 | 6/6 | ok | pass | Direct S1E01/EP01 Kurukshetra dawn bridge: exhausted Arjuna/Karna in b |
| REF-0096 | reel | 17 | 1 | 6/6 | ok | pass | Staging blueprint for Krishna and Arjuna's Kapidhwaja chariot charging |
| REF-0098 | reel | 2+ | 2 | 6/6 | ok | pass | Reference for Day 14 night-battle Astra beam clashes (Ghatotkacha vs.  |
| REF-0099 | reel | 2+ | 2 | 7/7 | ok | pass | Great staging lesson for an unflinching warrior (Bhishma or Abhimanyu) |
| REF-0100 | reel | 2+ | 2 | 7/7 | ok | pass | Direct EP01 Kurukshetra/Rangabhoomi Karna reference: macro iris reflec |
| REF-0101 | reel | 2+ | 2 | 6/6 | ok | pass | Fast, high-style pipeline for Mahabharata lore/Sutradhar narration pro |
| REF-0102 | reel | 2+ | 2 | 6/6 | ok | pass | Divine astra invocation inside Maya Sabha, underground Lakshagriha esc |
| REF-0103 | reel | 2+ | 2 | 6/6 | ok | pass | Minor inspiration only for 2D stylized parallax Vanavas forest mood bo |
| REF-0104 | reel | 6 | 2 | 7/7 | ok | pass | Direct 3-stage pipeline template (storyboard -> 3D proxy blocking -> c |
| REF-0108 | reel | 2+ | 2 | 6/6 | ok | pass | Timing and wall-shatter reference for Bhima or Ghatotkacha delivering  |
| REF-0109 | reel | 2+ | 2 | 4/4 | ok | pass | Procedural stylized fire shader/sprite blueprint for Agni manifestatio |
| REF-0112 | reel | 6 | 2 | 7/7 | ok | pass | Core hybrid pipeline reference for Mahabharata battles (Karna vs. Arju |
| REF-0113 | reel | 6 | 2 | 7/7 | ok | pass | Not suitable for visual/lookdev reference; only basic weight-shift mec |
| REF-0114 | reel | 6 | 2 | 7/7 | ok | pass | Strong staging and cutting rhythm for Kaurava Sabha intimidation, Bhis |
| REF-0116 | reel | 6 | 2 | 7/7 | ok | pass | Ideal blocking reference for Vanavas forest duels (Bhima vs. Hidimba/K |
| REF-0117 | reel | 7 | 2 | 5/5 | ok | pass | Directly applicable virtual-camera workflow for Mahabharata aerial cha |
| REF-0118 | reel | 7 | 2 | 6/6 | ok | pass | Combat timing and low-angle intimidation staging for Bhima vs. Jarasan |
| REF-0119 | reel | 7 | 2 | 5/5 | ok | pass | Static title-card or poster pose reference for Arjuna or Karna kneelin |
| REF-0120 | reel | 8 | 2 | 6/6 | ok | pass | Strong Blender biome-building workflow for Vanaparva/Panchavati forest |
| REF-0121 | reel | 8 | 2 | 6/6 | ok | pass | Prime color-script and painterly-3D lookdev reference for Dwarka twili |
| REF-0122 | reel | 8 | 2 | 6/6 | ok | pass | Directly applicable to Mahabharata mythic scale: Sudarshana/Astra gold |
| REF-0123 | reel | 9 | 2 | 6/6 | ok | pass | Ideal Previs-to-Final production blueprint for high-speed Kurukshetra  |
| REF-0125 | reel | 9 | 2 | 7/7 | ok | pass | Blueprint for ominous Kansa/Duryodhana/Shishupala dark-court throne ro |
| REF-0129 | reel | 9 | 2 | 6/6 | ok | pass | Great Blender View-Layer + Grease Pencil FX compositing method for sty |
| REF-0130 | reel | 10 | 2 | 5/5 | ok | pass | Mood/creature reference for Asura/Rakshasa swarms (Ghatotkacha's night |
| REF-0131 | reel | 10 | 2 | 5/5 | ok | pass | Minimal workflow value overall, though frames 003-007 (sunlit overgrow |
| REF-0132 | reel | 10 | 2 | 5/5 | ok | pass | Primary architectural reference for Hastinapura/Indraprastha stone sab |
| REF-0133 | reel | 11 | 2 | 6/6 | ok | pass | Fast World Shader template for Kurukshetra dawn/dusk skyboxes without  |
| REF-0134 | reel | 11 | 2 | 5/5 | ok | pass | Rapid Dev/QA clay-shaded look-dev breakdown method in UE5 for checking |
| REF-0135 | reel | 11 | 2 | 7/7 | ok | pass | Direct visual & pacing blueprint for Kurukshetra chariot dialogue beat |
| REF-0140 | reel | 12 | 2 | 6/6 | ok | pass | Adopts 4-view neutral-grey character sheet discipline + explicit 21:9  |
| REF-0141 | reel | 12 | 2 | 6/6 | ok | pass | Inspiration for ancient Yantra/Maya-Sabha automatons, carved stone Yak |
| REF-0142 | reel | 12 | 2 | 6/6 | ok | pass | Tone & blocking reference for Karna's sun-emblem armor, tragic night p |
| REF-0143 | reel | 17 | 2 | 6/6 | ok | pass | Authentic Telugu/Indian classical anatomy, crown/jewelry design, saree |
| REF-0146 | reel | 17 | 2 | 6/6 | ok | pass | Template for Maya-Sabha illusion transitions, fierce Kali/Shiva/Bhaira |
| REF-0147 | reel | 17 | 2 | 5/5 | ok | pass | Actionable mocap-to-3D pipeline for classical dance/mudra sequences (A |
| REF-0148 | reel | 17 | 2 | 6/6 | ok | pass | Maya Sabha optical-illusion corridors, Ashwatthama's nocturnal Shiva t |
| REF-0149 | reel | 17 | 2 | 5/5 | ok | pass | Shiva Tandava / Kiratarjuniya duel (Arjuna vs Shiva), Pashupatastra in |
| REF-0150 | reel | 17 | 2 | 6/6 | ok | pass | Direct workflow reference for filming classical Bharatanatyam/Odissi r |
| REF-0155 | reel | 17 | 2 | 6/6 | ok | pass | Multi-biome lookdev benchmark for Kurukshetra dawn/dusk mist (092-100) |
| REF-0162 | reel | 17 | 2 | 6/6 | ok | pass | Color-script and scale-blocking reference for Indraprastha/Hastinapura |
| REF-0163 | reel | 17 | 2 | 7/7 | ok | pass | Direct template for Suryadev's celestial chariot (Karna's divine herit |
| REF-0173 | reel | 17 | 2 | 6/6 | ok | pass | Gold-standard 2D previs & camera-blocking grammar for Astra clashes (A |
| REF-0176 | reel | 17 | 2 | 5/5 | ok | pass | Direct visual blueprint for Krishna's Vishwaroopa / cosmic eye reveal  |
| REF-0178 | reel | 17 | 2 | 6/6 | ok | pass | Palette, textile, and foliage reference for palace wall fresco texture |
| REF-0180 | reel | 17 | 2 | 5/5 | ok | pass | Directly transferable 3D Blender cel-shaded previs pipeline for outnum |
| REF-0182 | reel | 17 | 2 | 6/6 | ok | pass | Minimal direct use; reminds us to save clay-to-final progression passe |
| REF-0183 | reel | 17 | 2 | 5/5 | ok | pass | High-value technique for massive Hastinapura/Indraprastha palace skyli |
| REF-0195 | reel | 17 | 2 | 5/5 | ok | pass | Useful scale and lighting transition reference for Pushpaka Vimana or  |
| REF-0196 | reel | 17 | 2 | 6/6 | ok | pass | Direct pipeline reference for Gaea-to-Blender/UE5 terrain erosion, tal |
| REF-0197 | reel | 18 | 2 | 5/5 | ok | pass | Strong template for Pandava Vanavasa forest hermitages, Rishi ashram c |
| REF-0198 | reel | 18 | 2 | 6/6 | ok | pass | Mood/value-contrast reference for bleak post-war Kurukshetra twilight  |
| REF-0199 | reel | 18 | 2 | 5/5 | ok | pass | Directly inspiring for Mahabharata opening credits, cosmic Vishvarupa/ |
| REF-0200 | reel | 18 | 2 | 6/6 | ok | pass | Gold-standard UE5 staging blueprint for Kurukshetra Akshauhini army fo |
| REF-0201 | reel | 18 | 2 | 6/6 | ok | pass | Premier UE5 environment benchmark for Pandava forest sanctuaries, over |
| REF-0202 | reel | 18 | 2 | 3/3 | ok | pass | Useful visual-motif reference for EP01 Karna hero silhouette, solar ka |
| REF-0203 | reel | 18 | 2 | 7/7 | ok | pass | Direct FX reference for Agneyastra barrages, burning Kurukshetra chari |
| REF-0206 | reel | 18 | 2 | 5/5 | ok | pass | Reference for celestial binding astras (Nagapasha/Brahmastra light-rin |
| REF-0207 | reel | 18 | 2 | 5/5 | ok | pass | Direct tonal and compositional moodboard for Krishna's Vishwaroopa Dar |
| REF-0208 | reel | 18 | 2 | 6/6 | ok | pass | Exact shot-by-shot blueprint for Mahabharat EP01 climax (Day 17 Karna' |
| REF-0209 | reel | 18 | 2 | 6/6 | ok | pass | Directly transferable archery staging and close-up bow-mechanics gramm |
| REF-0210 | reel | 18 | 2 | 6/6 | ok | pass | Direct EP01 emotional reference for Arjuna's tearful reluctance, Krish |
| REF-0211 | reel | 18 | 2 | 6/6 | ok | pass | Staging reference for colossal divine/asura manifestations (Ghatotkach |
| REF-0212 | reel | 18 | 2 | 6/6 | ok | pass | Gold-standard reference for character weight, anticipation, overlappin |
| REF-0213 | reel | 18 | 2 | 6/6 | ok | pass | Direct VFX and combat-choreography inspiration for celestial astra due |
| REF-0215 | reel | 18 | 2 | 7/7 | ok | pass | Strong stylistic shader benchmark for Arcane-style 3D Mahabharata rend |
| REF-0216 | reel | 18 | 2 | 5/5 | ok | pass | Minimal direct value; planar shockwave fracturing concept could inspir |
| REF-0217 | reel | 18 | 2 | 7/7 | ok | pass | Strong blueprint for Astras clashing (e.g., Varunastra water vortex &  |
| REF-0218 | reel | 1 | 3 | 7/7 | ok | pass | Direct staging & timing reference for EP01 mounted archery: Karna/Arju |
| REF-0221 | reel | 2+ | 3 | 6/6 | ok | pass | Great reference for Hastinapura Sabha / palace corridor arrivals, sole |
| REF-0222 | reel | 2+ | 3 | 7/7 | ok | pass | Useful camera-tracking and river-spray reference for young Krishna/Bal |
| REF-0223 | reel | 2+ | 3 | 4/4 | ok | pass | Minor prop-modeling reference only (creating stylized Padma/lotus asse |
| REF-0225 | reel | 2+ | 3 | 7/7 | ok | pass | Excellent melee combat blocking and impact-crater reference for night/ |
| REF-0226 | reel | 2+ | 3 | 7/7 | ok | pass | Gold-standard visual/staging template for Mahabharata: Kurukshetra gol |
| REF-0227 | reel | 2+ | 3 | 7/7 | ok | pass | Directly adaptable for Bhima or Abhimanyu smashing enemy chariots/armi |
| REF-0228 | reel | 6 | 3 | 7/7 | ok | pass | Great mood, lighting, and restraint reference for Karna vs Arjuna / Bh |
| REF-0231 | reel | 6 | 3 | 6/6 | ok | pass | Great lookdev benchmark for Kurukshetra war-council storyboards, dawn  |
| REF-0232 | reel | 6 | 3 | 7/7 | ok | pass | Direct blueprint for Astra invocation (Brahmastra, Gandiva arrow charg |
| REF-0233 | reel | 6 | 3 | 6/6 | ok | pass | Direct staging and scale benchmark for Indra descending at Khandava Da |
| REF-0235 | reel | 6 | 3 | 7/7 | ok | pass | Strong camera and choreography reference for Bhishma vs Parashurama, K |
| REF-0236 | reel | 7 | 3 | 7/7 | ok | pass | Premier VFX benchmark for Agneyastra (fire weapon), Ashwatthama's Nara |
| REF-0237 | reel | 7 | 3 | 7/7 | ok | pass | Clean shot-progression template for Shiva's third-eye/Pashupata awaken |
| REF-0238 | reel | 7 | 3 | 8/8 | ok | pass | Direct compositional, color-script, and reveal-pacing blueprint for th |
| REF-0239 | reel | 8 | 3 | 7/7 | ok | pass | Primary architectural reference for Rishi cave hermitages, Vyasadeva's |
| REF-0240 | reel | 8 | 3 | 5/5 | ok | pass | Gold-standard trim and ornament reference for Indraprastha's Maya Sabh |
| REF-0241 | reel | 8 | 3 | 6/6 | ok | pass | Top benchmark for Krishna's dusk-blue skin + golden eyes/tilak lookdev |
| REF-0242 | reel | 9 | 3 | 7/7 | ok | pass | Ideal blocking/scale reference for Bhima or Ghatotkacha tanking coloss |
| REF-0244 | reel | 9 | 3 | 4/4 | ok | pass | Directly usable for EP01 Gita lyric/caption cards, YouTube Shorts/Reel |
| REF-0246 | reel | 9 | 3 | 7/7 | ok | pass | Blueprint for Arjuna vs Karna or Bhishma vs Parashurama archery-vs-mel |
| REF-0247 | reel | 10 | 3 | 6/6 | ok | pass | Great inspiration for stylized EP title sequences, Chakravyuha/cosmic  |
| REF-0251 | reel | 10 | 3 | 6/6 | ok | pass | Direct staging/lighting template for giant Astra/Vishvarupa scale cont |
| REF-0253 | reel | 10 | 3 | 6/6 | ok | pass | Strong lighting and silhouette reference for Ashwatthama's night raid  |
| REF-0254 | reel | 11 | 3 | 6/6 | ok | pass | Useful only as promotional teaser/trailer hype-edit style for Mahabhar |
| REF-0256 | reel | 11 | 3 | 6/6 | ok | pass | Top-tier template for young Pandavas' forest encounters (Hidimba/Bakas |
| REF-0257 | reel | 11 | 3 | 5/5 | ok | pass | Direct crowd-staging and dusty golden-hour atmospheric blueprint for K |
| REF-0258 | reel | 12 | 3 | 5/5 | ok | pass | Useful mainly for Mahabharata character-intro social promos/shorts (Pa |
| REF-0259 | reel | 12 | 3 | 5/5 | ok | pass | Optional stylized look-dev inspiration for surreal Maya/illusion seque |
| REF-0260 | reel | 12 | 3 | 6/6 | ok | pass | Direct blueprint for celestial summons (Indra/Airavata, divine chariot |
| REF-0261 | reel | 18 | 3 | 6/6 | ok | pass | Strong staging and VFX reference for Arjuna/Karna multi-arrow Astra vo |
| REF-0262 | reel | 18 | 3 | 6/6 | ok | pass | Pre-vis and combat blocking blueprint for fast melee duels (Bhima vs D |
| REF-0263 | reel | 18 | 3 | 7/7 | ok | pass | Color-script and trailer-editing inspiration for contrasting Hastinapu |
| REF-0264 | reel | 18 | 3 | 6/6 | ok | pass | Color and mood inspiration for calm nocturnal riverside beats (e.g., K |
| REF-0266 | reel | 18 | 3 | 6/6 | ok | pass | Directly applicable rigging workflow for keeping cavalry riders locked |
| REF-0267 | reel | 18 | 3 | 7/7 | ok | pass | Essential EP01 combat VFX recipe: 2-3 frame inverted B&W/gold impact f |
| REF-0268 | reel | 18 | 3 | 5/5 | ok | pass | Direct Blender 3D look-dev and anatomy benchmark for Arjuna/Karna/Rama |
| REF-0269 | reel | 18 | 3 | 7/7 | ok | pass | Direct EP01 Kurukshetra sequence blueprint: blazing sun establisher, K |
| REF-0270 | reel | 18 | 3 | 5/5 | ok | pass | Minor pose/framing inspiration for EP01 Karna title card or stylized f |
| REF-0271 | reel | 18 | 3 | 6/6 | ok | pass | Direct environmental, fog, river-shading, and stone-temple framing ref |
| REF-0272 | reel | 18 | 3 | 7/7 | ok | pass | Strong color-script and 2D/NPR VFX inspiration for Ganga/riverine orig |
| REF-0273 | reel | 18 | 3 | 6/6 | ok | pass | Top-tier staging, spacing, and silhouette blueprint for Mahabharata gu |
| REF-0274 | reel | 18 | 3 | 7/7 | ok | pass | Direct pipeline lookdev benchmark for Vana Parva / forest exile sequen |
| REF-0275 | reel | 18 | 3 | 6/6 | ok | pass | Direct structural & pacing blueprint for S1E01/EP01 Mahabharat teaser  |
| REF-0276 | reel | 18 | 3 | 6/6 | ok | pass | Karna tragic arc & Kurukshetra Day 17 climax mood progression (Kavach- |
| REF-0277 | reel | 18 | 3 | 6/6 | ok | pass | Iconic Bhishma-Vadha / Day 9 beat where Krishna breaks his vow and cha |
| REF-0278 | reel | 18 | 3 | 6/6 | ok | pass | Great inspiration for animated episode title/end-credit craft sequence |
| REF-0279 | reel | 16 | 3 | 6/6 | ok | pass | Core choreography & lighting target for Arjuna / Karna chariot clash d |
| REF-0280 | reel | 16 | 3 | 6/6 | ok | pass | Direct shot-blocking and formation blueprint for EP01 Virata/Kurukshet |
| REF-0281 | reel | 16 | 3 | 6/6 | ok | pass | Premier conceptual reference for Krishna's Vishwaroopa sequence: swirl |
| REF-0282 | reel | 16 | 3 | 6/6 | ok | pass | Useful layout and modularity blueprint for S1E01 ancient ashram/temple |
| REF-0283 | reel | 16 | 3 | 6/6 | ok | pass | Direct look-dev and action-choreography North Star for our Mahabharata |
| REF-0284 | reel | 16 | 3 | 6/6 | ok | pass | Strong look-dev benchmark for Kurukshetra dusk battles and Karna's whe |
| REF-0285 | reel | 16 | 3 | 6/6 | ok | pass | Cleanest direct storyboard/look-dev reference for EP01 Karna's final s |
| REF-0286 | reel | 16 | 3 | 5/5 | ok | pass | Useful acting/expression library for EP01 Karna vs Arjuna dialogue ten |
| REF-0287 | reel | 16 | 3 | 6/6 | ok | pass | Direct narrative beat-sheet for EP01 Karna-Arjuna climax: chariot chak |
| REF-0288 | reel | 16 | 3 | 5/5 | ok | pass | Invaluable technical workflow blueprint showing how Blender 3D proxy b |
| REF-0289 | reel | 16 | 3 | 6/6 | ok | pass | Best-in-class pre-vis & staging guide for Vana Parva / nocturnal Kuruk |
| REF-0290 | reel | 16 | 3 | 6/6 | ok | pass | Ideal VFX compositing blueprint for celestial Astra speed-dashes (Arju |
| REF-0291 | reel | 16 | 3 | 6/6 | ok | pass | Reference for stylized cosmic clash cuts (e.g., Ashwatthama's rage or  |
| REF-0292 | reel | 16 | 3 | 6/6 | ok | pass | Essential workflow for expansive outdoor Mahabharata locales (Kurukshe |
| REF-0293 | reel | 16 | 3 | 6/6 | ok | pass | Directly usable for Arjuna's pilgrimage shrines, Bhima's Gandhamadana  |
| REF-0294 | reel | 16 | 3 | 6/6 | ok | pass | Top-tier inspiration for Astra invocations (Arjuna's Gandiva arrow rai |
| REF-0295 | reel | 16 | 3 | 6/6 | ok | pass | Great reference for dynamic travel/chase sequences in Himalayan foothi |
| REF-0296 | reel | 16 | 3 | 6/6 | ok | pass | Strong architectural/terrain benchmark for remote Himalayan hermitages |
| REF-0297 | reel | 16 | 3 | 5/5 | ok | pass | Direct storyboard & camera-blocking playbook for our Mahabharata serie |
| REF-0298 | reel | 2+ | 4 | 4/4 | ok | pass | Authentic Mahabharata character-arc rhythm and iconography for Bhishma |
| REF-0299 | reel | 2+ | 4 | 7/7 | ok | pass | Strong environment lookdev for secret underground temples, Nagaloka/Pa |
| REF-0300 | reel | 2+ | 4 | 5/5 | ok | pass | Only usable as typography inspiration for minimalist gold-on-black epi |
| REF-0301 | reel | 2+ | 4 | 6/6 | ok | pass | Ideal blueprint for Kurukshetra Astra clashes (e.g., Ashwatthama's Bra |
| REF-0302 | reel | 2+ | 4 | 7/7 | ok | pass | Direct architectural reference for Hastinapura/Indraprastha palace cou |
| REF-0303 | reel | 2+ | 4 | 7/7 | ok | pass | Prime benchmark for Mahabharata 3D series look-dev: Bhishma/Drona/Arju |
| REF-0304 | reel | 2+ | 4 | 5/5 | ok | pass | Mood and shader inspiration for Vishwaroopa / opening title sequence c |
| REF-0305 | reel | 6 | 4 | 7/7 | ok | pass | Direct crowd composition, costume, crown, and warm-palette lighting re |
| REF-0306 | reel | 6 | 4 | 7/7 | ok | pass | Strong look-dev reference for Krishna's Vishwaroopa / cosmic form, Sud |
| REF-0307 | reel | 6 | 4 | 6/6 | ok | pass | Useful night-lighting and camera-tilt reference for sacred temple exte |
| REF-0308 | reel | 6 | 4 | 7/7 | ok | pass | Great scale and dark-wood PBR shader reference for wooden palace inter |
| REF-0309 | reel | 6 | 4 | 6/6 | ok | pass | High-value modular environment kitbashing reference for ancient Bharat |
| REF-0310 | reel | 7 | 4 | 7/7 | ok | pass | Color, textile, jewelry, and material-density bible for Hastinapura/In |
| REF-0311 | reel | 7 | 4 | 7/7 | ok | pass | Direct architectural & sculptural kitbash reference for ancient temple |
| REF-0312 | reel | 7 | 4 | 7/7 | ok | pass | Lighting and scale blueprint for subterranean Naga-loka / Patala scene |
| REF-0313 | reel | 8 | 4 | 6/6 | ok | pass | Modular architectural kit reference for Hastinapura/Indraprastha templ |
| REF-0314 | reel | 8 | 4 | 6/6 | ok | pass | Premier lighting & camera-composition reference for Mahabharata temple |
| REF-0315 | reel | 8 | 4 | 6/6 | ok | pass | Direct environment & lighting template for Himalayan hermitages (Badar |
| REF-0316 | reel | 9 | 4 | 7/7 | ok | pass | Scale and shader reference for sacred river gorges—Ganga descending th |
| REF-0317 | reel | 9 | 4 | 6/6 | ok | pass | Ideal visual template for Swarga/Indraloka approaches, Mount Meru foot |
| REF-0318 | reel | 9 | 4 | 7/7 | ok | pass | Direct composition, shader, and camera-choreography blueprint for Kris |
| REF-0319 | reel | 10 | 4 | 6/6 | ok | pass | Power-awakening beat blueprint for Hanuman on Arjuna's banner, Ashwatt |
| REF-0320 | reel | 10 | 4 | 6/6 | ok | pass | Look-dev reference for title-sequence stone reliefs, Hastinapur memori |
| REF-0321 | reel | 10 | 4 | 7/7 | ok | pass | Aerial/superhuman feat staging for Bhima or Hanuman cameos, celestial  |
| REF-0322 | reel | 11 | 4 | 6/6 | ok | pass | Direct blueprint for Indra's Vajra, Arjun's Pashupatastra ground impac |
| REF-0323 | reel | 11 | 4 | 6/6 | ok | pass | End-to-end Blender-to-UE5 modular assembly workflow for Hastinapur, In |
| REF-0324 | reel | 11 | 4 | 6/6 | ok | pass | Combat staging reference for Bhima vs Bakasura/Jarasandha, Ghatotkacha |
| REF-0325 | reel | 12 | 4 | 6/6 | ok | pass | Blueprint for Maya Sabha / Indraprastha architectural reveals and glow |
| REF-0326 | reel | 12 | 4 | 5/5 | ok | pass | Exact visual template for Ashwatthama, Yudhishthira, or Krishna walkin |
| REF-0327 | reel | 12 | 4 | 6/6 | ok | pass | Reference standard for Arjun's storm-chariot arrival, Ghatotkacha or B |
| REF-0328 | reel | 14 | 4 | 6/6 | ok | pass | Prime hero look-dev for Krishna (skin tone, saffron silk, peacock crow |
| REF-0329 | reel | 14 | 4 | 6/6 | ok | pass | Literal Adi Parva scene (Drona & crocodile test)—directly usable as st |
| REF-0330 | reel | 14 | 4 | 7/7 | ok | pass | Useful style reference for stylized prologue/recap sequences blending  |
| REF-0331 | reel | 14 | 4 | 7/7 | ok | pass | Direct inspiration for Krishna's Vishvarupa or Gita cosmic-eye transit |
| REF-0332 | reel | 14 | 4 | 7/7 | ok | pass | Strong shot-list and staging template for Kurukshetra hero entrances a |
| REF-0333 | reel | 14 | 4 | 7/7 | ok | pass | Directly usable composition template for Episode 11/Bhagavad Gita Vish |
| REF-0334 | reel | 14 | 4 | 7/7 | ok | pass | Great camera-reveal choreography (shallow-DOF foreground -> character  |
| REF-0335 | reel | 14 | 4 | 7/7 | ok | pass | High-value VFX and camera-blocking reference for divine astra activati |
| REF-0336 | reel | 14 | 4 | 7/7 | ok | pass | Direct blueprint for Episode: Krishna Shanti Doot (Udyoga Parva) in Ha |
| REF-0337 | reel | 14 | 4 | 7/7 | ok | pass | Directly applicable Blender + AI-mesh hybrid workflow for prototyping  |
| REF-0338 | reel | 14 | 4 | 7/7 | ok | pass | Highly useful rapid-prototyping or stylized-episode technique for pala |
| REF-0339 | reel | 14 | 4 | 6/6 | ok | pass | Top-tier art-direction and lookdev bible for our Mahabharata series: a |
| REF-0340 | reel | 14 | 4 | 6/6 | ok | pass | Direct staging and lighting blueprint for Kurukshetra battle formation |
| REF-0341 | reel | 14 | 4 | 6/6 | ok | pass | Blueprint for stylized 2D shadow-puppet flashback cutscenes (explainin |
| REF-0342 | reel | 14 | 4 | 6/6 | ok | pass | Workflow for adding distant Himalayan hermitages, Indraprastha cliff f |
| REF-0343 | reel | 14 | 4 | 6/6 | ok | pass | Direct combat choreography & camera reference for Bhima vs. Jarasandha |
| REF-0344 | reel | 14 | 4 | 6/6 | ok | pass | Ideal combat timing and smear-arc reference for Bhima/Duryodhana heavy |
| REF-0345 | reel | 14 | 4 | 6/6 | ok | pass | Premier lookdev and mood reference for Krishna character shading, Vrin |
| REF-0346 | reel | 14 | 4 | 5/5 | ok | pass | Directly solves stylized hair clump bounce for Krishna's curls, Sage V |
| REF-0347 | reel | 14 | 4 | 6/6 | ok | pass | Powerful stylized visual mode for divine visions (Arjuna receiving Pas |
| REF-0348 | reel | 14 | 4 | 5/5 | ok | pass | High-value aesthetic reference for opulent Hastinapura/Indraprastha pa |
| REF-0349 | reel | 14 | 4 | 6/6 | ok | pass | Complete world-building visual bible for establishing Hastinapura, Ind |
| REF-0350 | reel | 14 | 4 | 6/6 | ok | pass | Template for Parva hero/Astra introduction cards (Pandavas, Kauravas,  |
| REF-0351 | reel | 14 | 4 | 6/6 | ok | pass | Directly applicable to Kurukshetra duels and Astra clashes to save ren |
| REF-0352 | reel | 14 | 4 | 6/6 | ok | pass | Blueprint for Kurukshetra Vyuha wide shots and army standoffs—ensuring |
| REF-0353 | reel | 14 | 4 | 5/5 | ok | pass | Validates scripted gray-box Blender blocking for massive Kurukshetra a |
| REF-0354 | reel | 14 | 4 | 5/5 | ok | pass | Useful narrative pacing and graphic diagramming reference for philosop |
| REF-0355 | reel | 14 | 4 | 6/6 | ok | pass | Direct 3D benchmark for Mahabharata warriors, cloth-simmed dhotis/cloa |
| REF-0356 | reel | 14 | 4 | 6/6 | ok | pass | Reference for Hastinapura/Indraprastha carved plinths, Sabha architect |
| REF-0357 | reel | 14 | 4 | 6/6 | ok | pass | Mood and scale blueprint for Parva chapter title cards and divine invo |
| REF-0358 | reel | 15 | 4 | 6/6 | ok | pass | Color/lighting reference for twilight/nocturnal processions or evening |
| REF-0359 | reel | 15 | 4 | 6/6 | ok | pass | Direct montage & symbolic shot template for series opening titles or r |
| REF-0360 | reel | 15 | 4 | 5/5 | ok | pass | Reference for aged Banaras stone ghat surfaces, natural saffron asceti |
| REF-0361 | reel | 15 | 4 | 6/6 | ok | pass | Directly inspires golden-hour Hastinapur/Indraprastha establishing sho |
| REF-0362 | reel | 15 | 4 | 6/6 | ok | pass | Ideal real-world terrain reference for Rishyamukha/Gandhamadana mounta |
| REF-0363 | reel | 15 | 4 | 6/6 | ok | pass | Strong architectural and daily-life reference for Gurukul weapon drill |
| REF-0364 | reel | 2+ | 5 | 6/6 | ok | pass | Useful pose and silhouette reference for Karna's final chariot-wheel d |
| REF-0365 | reel | 2+ | 5 | 6/6 | ok | pass | Direct costume and VFX reference for Karna's golden Kavach-Kundal ches |
| REF-0366 | reel | 2+ | 5 | 6/6 | ok | pass | Gold-standard Kurukshetra visual target for chariot cavalry charges, f |
| REF-0367 | reel | 2+ | 5 | 6/6 | ok | pass | Strong color-script reference for Kunti's moonlit Ganges abandonment o |
| REF-0368 | reel | 2+ | 5 | 5/5 | ok | pass | Not usable for ancient Mahabharata assets or costumes (modern thriller |
| REF-0369 | reel | 2+ | 5 | 5/5 | ok | pass | Excellent concept-art and color-script reference for Karna's chariot-w |
| REF-0370 | reel | 2+ | 5 | 3/3 | ok | pass | Reference for Karna character close-up facial rig tests, crown gold PB |
| REF-0371 | reel | 6 | 5 | 5/5 | ok | pass | Useful for designing Surya-origin title motifs, glowing skin birthmark |
| REF-0372 | reel | 6 | 5 | 5/5 | ok | pass | Dialogue lip-sync timing and subtle head-motion reference for emotiona |
| REF-0373 | reel | 6 | 5 | 6/6 | ok | pass | Strong pose, silhouette, and lighting-key reference for Karna storyboa |
| REF-0374 | reel | 6 | 5 | 6/6 | ok | pass | Direct blueprint for Kurukshetra/training action blocking: horseback a |
| REF-0375 | reel | 6 | 5 | 6/6 | ok | pass | Excellent multi-character reaction-cut pacing template for the Rangabh |
| REF-0376 | reel | 7 | 5 | 5/5 | ok | pass | Directly demonstrates effective contrast between quiet B&W Krishna–Kar |
| REF-0377 | reel | 7 | 5 | 6/6 | ok | pass | Good reference for pacing quiet, non-combat emotional beats—moonlit so |
| REF-0378 | reel | 7 | 5 | 6/6 | ok | pass | Essential reference for Draupadi Swayamvaram arena layout, Matsya Yant |
| REF-0379 | reel | 8 | 5 | 6/6 | ok | pass | Rich concept-art board for Kurukshetra war mood keys: backlit 4-horse  |
| REF-0380 | reel | 8 | 5 | 6/6 | ok | pass | Use the tight eye-line reaction triangle (hero, Draupadi, Krishna) and |
| REF-0381 | reel | 8 | 5 | 5/5 | ok | pass | Reference for Karna's inner Surya-tej awakening (eye-fire glow) and dr |
| REF-0382 | reel | 9 | 5 | 6/6 | ok | pass | Great structural template for an episodic recap or Karna-vs-Arjuna the |
| REF-0383 | reel | 9 | 5 | 6/6 | ok | pass | Prime inspiration for stylized painterly lore prologues, Shiva-Parvati |
| REF-0384 | reel | 9 | 5 | 7/7 | ok | pass | Reference for circular Sabha hall spatial layout (095-099) and aggress |
| REF-0385 | reel | 10 | 5 | 6/6 | ok | pass | Direct lighting and fog-density benchmark for sacred yajna, Ganga aart |
| REF-0386 | reel | 10 | 5 | 7/7 | ok | pass | Useful reference for Surya-chakra arena architecture, golden armor gle |
| REF-0387 | reel | 10 | 5 | 7/7 | ok | pass | Strong color-contrast benchmark between royal-blue war-council night s |
| REF-0388 | reel | 11 | 5 | 5/5 | ok | pass | Ideal template for transitioning between 2D stylized storyboards/memor |
| REF-0389 | reel | 11 | 5 | 6/6 | ok | pass | Direct 3D Blender+UE5 pipeline blueprint for divine weapon/energy abso |
| REF-0390 | reel | 11 | 5 | 6/6 | ok | pass | Color and lighting arc reference for Arjuna's Vishada Yoga despair—dar |
| REF-0391 | reel | 12 | 5 | 6/6 | ok | pass | Direct architectural kitbash and lighting reference for Hastinapura/In |
| REF-0392 | reel | 12 | 5 | 6/6 | ok | pass | Environment mood and aerial drone camera choreography for Pandava Vana |
| REF-0393 | reel | 12 | 5 | 5/5 | ok | pass | Direct visual pacing and colossal scale-reveal storyboard for the Bhag |
| REF-0394 | reel | 15 | 5 | 5/5 | ok | pass | Look-dev and shot-pacing template for Pandava pilgrimage along Ganga g |
| REF-0395 | reel | 13 | 5 | 4/4 | ok | pass | Facial animation reference for expressive elder monologues (Vyasa, Bhi |
| REF-0396 | reel | 15 | 5 | 5/5 | ok | pass | Prime duel-staging blueprint for Kurukshetra climax battles (Arjuna vs |
| REF-0397 | reel | 15 | 5 | 6/6 | ok | pass | Action-timing and montage template for Drona's Gurukul martial trainin |
| REF-0398 | reel | 15 | 5 | 5/5 | ok | pass | Visual pacing blueprint for spiritual mentor counsel (Krishna/Vyasa) c |
| REF-0399 | reel | 15 | 5 | 5/5 | ok | pass | Premier stylized 3D look-dev and camera-blocking reference for heroic  |
| REF-0400 | reel | 15 | 5 | 5/5 | ok | pass | Story beat pacing and traditional costume reference for Shakuni, Gandh |
| REF-0401 | reel | 15 | 5 | 6/6 | ok | pass | Directly actionable UE5 Sequencer pre-vis workflow for rapidly blockin |
| REF-0402 | reel | 15 | 5 | 5/5 | ok | pass | Negligible direct utility; essentially an off-axis talking-head reel w |
| REF-0403 | reel | 15 | 5 | 7/7 | ok | pass | Gold-standard direct lookdev blueprint for Krishna's blue skin shader, |
| REF-0404 | reel | 15 | 5 | 6/6 | ok | pass | Direct natural reference for Vrindavan monsoon forest depth, mist laye |
| REF-0405 | reel | 15 | 5 | 6/6 | ok | pass | High-value concepting pipeline for generating consistent orthogonal tu |
| REF-0406 | reel | 15 | 5 | 6/6 | ok | pass | Superb staging blueprint for the Rangabhoomi Tournament (Karna/Arjuna  |
| REF-0407 | reel | 15 | 5 | 5/5 | ok | pass | Useful pacing and elemental match-cut transition reference for a Panda |
| REF-0408 | reel | 15 | 5 | 5/5 | ok | pass | Directly inspiring for dark Kurukshetra night-warfare (Ghatotkacha/Ash |
| REF-0409 | reel | 15 | 5 | 6/6 | ok | pass | Ideal visual reference for Pandava Vanavasam (exile), Arjuna's Himalay |
| REF-0410 | reel | 15 | 5 | 5/5 | ok | pass | Reference for poetic lyric-video interludes or episode outro montages  |
| REF-0411 | reel | 15 | 5 | 6/6 | ok | pass | Direct blueprint for night war-camp Astra invocations (e.g., Arjuna su |
| REF-0412 | reel | 15 | 5 | 5/5 | ok | pass | Useful as a pre-production workflow reference for organizing character |
| REF-0413 | reel | 15 | 5 | 6/6 | ok | pass | Prime choreography blueprint for divine Astra duels (Arjuna vs. Karna, |
| REF-0414 | reel | 15 | 5 | 6/6 | ok | pass | Ideal visual template for Bhima or Hanuman battlefield entrances, divi |
| REF-0415 | reel | 15 | 5 | 7/7 | ok | pass | Good reference for stylized Rakshasa/Asura or mace-wielding brute idle |
| REF-0416 | reel | 15 | 5 | 7/7 | ok | pass | Excellent 2D pre-vis/animatic study for psychological duel beats (e.g. |
| REF-0417 | reel | 15 | 5 | 6/6 | ok | pass | Directly applicable Blender combat-blocking pipeline for 1-vs-many Mah |
| REF-0418 | reel | 15 | 5 | 5/5 | ok | pass | Gold-standard motion reference for Bhima or Duryodhana heavy gada comb |
| REF-0419 | reel | 16 | 5 | 6/6 | ok | pass | Creative look-dev reference for bright surreal illusion/vision sequenc |
| REF-0420 | reel | 16 | 5 | 6/6 | ok | pass | Reference for Pandava Vanavasam (forest exile) travel montages, sacred |
| REF-0421 | reel | 16 | 5 | 7/7 | ok | pass | Template for a celestial Vimana or Gandharva sky-beast gliding silentl |
| REF-0422 | reel | 16 | 5 | 7/7 | ok | pass | Blueprint for Hastinapura Sabha character introductions (Bhishma, Vidu |
| REF-0423 | reel | 16 | 5 | 6/6 | ok | pass | Prime Blender/UE5 environment lookdev reference for Hastinapura, Indra |
| REF-0424 | reel | 16 | 5 | 5/5 | ok | pass | Great shader and layout reference for Indraprastha's Maya Sabha (Palac |
| REF-0425 | reel | 16 | 5 | 5/5 | ok | pass | Core color-script & lookdev workflow: validate every episode shot in B |
| REF-0426 | reel | 16 | 5 | 6/6 | ok | pass | Visual motif for Maya Sabha's disorienting hall of mirrors/illusions,  |
| REF-0427 | reel | 16 | 5 | 5/5 | ok | pass | Primary animation/mocap reference for Krishna Raas-leela, Apsara/Gandh |
| REF-0428 | reel | 16 | 5 | 4/4 | ok | pass | Prop and surface-detail reference for ancient carved granite temple al |
| REF-0429 | reel | 16 | 5 | 7/7 | ok | pass | Authentic Indian mountain geography reference for Gandhamadana, Sahyad |
