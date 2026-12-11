# India pack: period Indian architecture kit

Modular, game- and render-ready architecture for the Mahabharata series: Kuru red-buff sandstone and
Hastinapur white marble with carved gold, Panchala swayamvara pavilion, sabha throne, gateways, walls and forts,
ghats and stepwells, gurukul huts and carved woodwork. Everything is our own procedural design, built with
Blender 5.3 `bpy` from the generator scripts in this folder (no external models, textures or references).

**80 pieces, 809,490 triangles in total, 28.3 MB of GLB.** Every piece has `glb/<Name>.glb`,
`previews/<Name>.jpg` (front | three-quarter | top, 1080 x 360) and a row in `kit_index.json`
(name, tris, size_m, glb, preview, materials, notes, build_s).
`previews/_KitAssembly_Demo.jpg` shows pillars, beams, ceilings, floor slabs, plinth runs and a stair snapped
together on the 3 m grid; `previews/_PalaceFacade_Demo.jpg` shows five PalaceBay modules tiled into one front; `PalaceCorner_Tower_*` turns a facade round a corner.

## Conventions

- Metres, Z up, front toward -Y, one joined mesh per piece named `SM_<Name>`, plain Principled materials
  named `M_<palette>` (no image textures), pivot at the base centre.
- Base on Z=0, with these deliberate exceptions: `Ceiling_3m_*` and `MandapaRoof_Module_Sand` put the bearing
  face at Z=0 (their hanging lotus drops below it); `Beam_3m_*` and `Simhasana_Gold` have a 5 mm
  soffit/foot detail below Z=0.
- **Grid: 3 m.** Kuru pillars (`PillarPurnaghata`, `PillarFlutedLotus`, `PillarBandedKirti`) are 4.5 m to the
  top of the cross bracket; `PillarSlender` is 3.0 m. `Beam_3m` sits on the bracket tops between two pillars,
  `Ceiling_3m` on four beams (pillar top + 0.6 m), `Floor_3m` tiles between pillar centres.
  `Plinth_Run` (3 m) and `Stair_Balustrade` (3 x 3 m) are both 1.5 m high, so the stair lands on the plinth.
  `Wall_Straight` is 6 m and butts into `Wall_CornerTower`; `Ghat_*` and `Kund_*` are 6 x 6 m and tile.
  The swayamvara `Mandapa16` puts its 16 pillars on a 3 m grid (4 x 4 bays, centres at +-6 m).
- Materials follow `studio/bible.md`: sandstone (Kuru red-buff), marble (Hastinapur white), gold #D9A21B with
  black enamel #14110E (`lacquer_blk`), teak and sal for timber, mud, thatch and bamboo for the ashram.
  Sandstone/marble pairs are the same geometry in the two schemes (marble gets gold trim).

### Pillars (3 m grid)

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_PillarBandedKirti_Marble` | 6,760 | 1.6 x 1 x 4.5 | 0.22 | Banded shaft (square/octagon/16 sections with dentil bands), square cushion capital, heavy block bracket with stylised glory-mask bosses front and back. Top 4.5 m. White marble with carved-gold trim. |
| `IPK_Arch_PillarBandedKirti_Sand` | 6,760 | 1.6 x 1 x 4.5 | 0.22 | Banded shaft (square/octagon/16 sections with dentil bands), square cushion capital, heavy block bracket with stylised glory-mask bosses front and back. Top 4.5 m. Red-buff Kuru sandstone. |
| `IPK_Arch_PillarFlutedLotus_Marble` | 6,548 | 1.44 x 1.44 x 4.5 | 0.16 | Fluted round shaft on a round moulded base, bead bands, bell-shaped inverted-lotus capital with amalaka, cross bracket. Top 4.5 m. White marble with carved-gold trim. |
| `IPK_Arch_PillarFlutedLotus_Sand` | 6,548 | 1.44 x 1.44 x 4.5 | 0.16 | Fluted round shaft on a round moulded base, bead bands, bell-shaped inverted-lotus capital with amalaka, cross bracket. Top 4.5 m. Red-buff Kuru sandstone. |
| `IPK_Arch_PillarPurnaghata_Marble` | 5,896 | 1.6 x 1.6 x 4.5 | 0.17 | Kuru pillar: square->octagon->16-sided shaft, medallions, bell chains, vase-of-plenty capital, wave-roll cross bracket. Bracket top at 4.5 m, arms 1.6 m. White marble with carved-gold trim. |
| `IPK_Arch_PillarPurnaghata_Sand` | 5,896 | 1.6 x 1.6 x 4.5 | 0.17 | Kuru pillar: square->octagon->16-sided shaft, medallions, bell chains, vase-of-plenty capital, wave-roll cross bracket. Bracket top at 4.5 m, arms 1.6 m. Red-buff Kuru sandstone. |
| `IPK_Arch_PillarSlender_Marble` | 2,756 | 1 x 1 x 3 | 0.08 | Slender pavilion column: vase base, 16-sided shaft with ring band, upright lotus capital, light bracket. Top 3.0 m. White marble with carved-gold trim. |
| `IPK_Arch_PillarSlender_Sand` | 2,756 | 1 x 1 x 3 | 0.08 | Slender pavilion column: vase base, 16-sided shaft with ring band, upright lotus capital, light bracket. Top 3.0 m. Red-buff Kuru sandstone. |

### Grid connectors: beams, ceilings, floors

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Beam_3m_Marble` | 2,880 | 3 x 0.55 x 0.605 | 0.08 | Carved architrave 3.0 x 0.45 x 0.6 m (base z=0): stepped fascias with dentil and bead courses, lotus medallion, dark soffit panel. Spans two pillars on the 3 m grid; base sits on the bracket tops (4.5 m Kuru pillars, 3.0 m slender). White marble, carved-gold dentils and beads. |
| `IPK_Arch_Beam_3m_Sand` | 2,880 | 3 x 0.55 x 0.605 | 0.08 | Carved architrave 3.0 x 0.45 x 0.6 m (base z=0): stepped fascias with dentil and bead courses, lotus medallion, dark soffit panel. Spans two pillars on the 3 m grid; base sits on the bracket tops (4.5 m Kuru pillars, 3.0 m slender). Red-buff sandstone. |
| `IPK_Arch_Ceiling_3m_Marble` | 3,084 | 3 x 3 x 0.506 | 0.07 | Ceiling panel 3 x 3 m, 0.25 m thick (base z=0): three stepped coffer frames, bead border, corner rosettes, hanging inverted lotus (hangs 0.26 m below the bearing face z=0). Sits on four Beam_3m (z = pillar top + 0.6). White marble, carved-gold dentils and beads. |
| `IPK_Arch_Ceiling_3m_Sand` | 3,084 | 3 x 3 x 0.506 | 0.07 | Ceiling panel 3 x 3 m, 0.25 m thick (base z=0): three stepped coffer frames, bead border, corner rosettes, hanging inverted lotus (hangs 0.26 m below the bearing face z=0). Sits on four Beam_3m (z = pillar top + 0.6). Red-buff sandstone. |
| `IPK_Arch_Floor_3m_Marble` | 1,452 | 2.994 x 2.994 x 0.126 | 0.06 | Hastinapur sabha floor slab 3 x 3 m, 0.12 m thick: white marble with black-enamel border band edged in gold, gold corner rosettes and a central eight-petal lotus inlay (alternating gold and black petals). Tiles on the 3 m grid. |
| `IPK_Arch_Floor_3m_Sand` | 1,740 | 2.988 x 2.988 x 0.12 | 0.10 | Sandstone paving slab 3 x 3 m, 0.12 m thick: four running-bond courses of dressed slabs in mixed buff tones. Tiles on the 3 m grid. |

### Gateways and torana

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Gateway_Palace_Marble` | 8,692 | 9.176 x 2.728 x 11.23 | 0.31 | Palace gateway in white marble with a gold arch ring and closed studded teak doors with brass bosses. |
| `IPK_Arch_Gateway_Palace_Sand` | 5,972 | 9.176 x 2.728 x 11.23 | 0.24 | Palace gateway: moulded piers with niches, horseshoe (chaitya) arch 4 m clear, spandrels, dentil frieze, eave, merlon parapet, chaitya gable and kalash finials. Open passage 2 m deep. Sandstone. |
| `IPK_Arch_Torana_Kuru3_Marble` | 23,156 | 5.4 x 0.884 x 9.501 | 0.80 | Same torana in Hastinapur white marble with carved-gold volutes, reliefs and finials. |
| `IPK_Arch_Torana_Kuru3_Sand` | 23,156 | 5.4 x 0.884 x 9.501 | 0.80 | Free-standing torana: panelled posts with medallion/railing reliefs, bell capitals, three curved architraves with spiral end volutes, balusters between, kalash finials and sun wheel. Opening 3.6 m (post centres), ~9.6 m tall. Sandstone. |
| `IPK_Arch_Torana_Shrine2_Sand` | 16,580 | 3.6 x 0.68 x 6.415 | 0.54 | Small shrine / garden torana: two architraves, 2.4 m post centres, ~6.4 m tall. Sandstone. |

### Sabha throne, dais, canopy and seats

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Asana_Low` | 1,076 | 1.122 x 0.816 x 0.49 | 0.03 | Low courtier asana (dice-hall / assembly seat): dark teak platform on six turned legs, gold inlay, green silk mat, saffron bolster. Seat 0.3 m. |
| `IPK_Arch_Bhadrasana_Teak` | 3,056 | 0.832 x 0.728 x 1.12 | 0.09 | Courtier's bhadrasana: teak frame with turned legs and gold rings, saffron cushion, arm rails with kalash caps, low lattice back with horseshoe crest. Seat 0.42 m. |
| `IPK_Arch_SabhaDais_Marble` | 2,148 | 7.253 x 5.457 x 1.5 | 0.08 | Three-tier throne dais 7.2 x 5.4 m, 1.05 m high, 0.6 m treads front and sides, back flush; carved risers with inlay panels and gold rosettes, gilded nosings, lotus-bud corner finials. White marble. |
| `IPK_Arch_SabhaDais_Sand` | 1,460 | 6.046 x 4.854 x 1.15 | 0.05 | Two-tier dais 6.0 x 4.8 m in Kuru sandstone (lesser court / council hall). |
| `IPK_Arch_Simhasana_Gold` | 15,196 | 1.85 x 2.025 x 3.94 | 0.37 | Lion-legged throne: four turned legs with lion paws, lion-head protomes on the front legs, gold seat frame with black-enamel band and rubies, red silk cushion and bolster, scroll armrests, horseshoe backrest with enamel field and gold sun halo, chhatra parasol on a staff (3.6 m high overall). |
| `IPK_Arch_ThroneCanopy_Gold` | 7,110 | 3.826 x 3.226 x 5.02 | 0.19 | Royal throne canopy (baldachin): four turned gold posts on lotus bases (3.2 x 2.6 m, 3.6 m to the frame), gold frame, red silk cushion-dome with gold ribs and crown kalash, saffron scalloped valance, pearl and gold swags. Sits over Simhasana_Gold on the SabhaDais top tier. |
| `IPK_Arch_ThroneDais_Assembled` | 17,344 | 7.253 x 5.457 x 4.985 | 0.44 | Marble three-tier dais with the gold simhasana and chhatra placed at the back of the top tier, ready to drop into the sabha. |
| `IPK_Arch_ThroneDais_Canopy` | 20,862 | 7.253 x 5.457 x 6.034 | 0.55 | Assembled sabha throne: 3-tier marble dais, gold simhasana (no umbrella) and the gold-and-silk canopy over it. |

### Swayamvara pavilion (mandapa) and galleries

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Mancha_Gallery_Marble` | 8,208 | 6.4 x 5 x 6.488 | 0.27 | Marble-and-gold version of the mancha gallery with green silk cushions and a white silk canopy bordered in green. |
| `IPK_Arch_Mancha_Gallery_Sand` | 8,208 | 6.4 x 5 x 6.488 | 0.27 | Swayamvara spectator gallery (mancha) module 6.0 x 4.5 m: three 0.75 m sandstone tiers rising toward +Y (arena on the -Y side) with carved panel-and-rosette fronts, gilt rail on turned balusters, red silk cushions and bolsters, gilt poles with kalash tops carrying a red silk canopy with a saffron border, gold line and roundels, with a scalloped valance. Tiles along X. |
| `IPK_Arch_Mandapa16_Hastina_Marble` | 39,856 | 15.4 x 16.7 x 14.826 | 1.34 | Same pavilion in white marble with gold finials, kudu arches and ceiling lotus, black-enamel coffers. |
| `IPK_Arch_Mandapa16_Panchala_Sand` | 39,856 | 15.4 x 16.7 x 14.826 | 1.34 | Swayamvara pavilion: 14.2 m moulded platform 1.2 m high with dentil course, stairs front and back with kalash cheeks, 16 perimeter pillars on a 3 m grid (12 m clear centre), ring beam, coffered ceiling with hanging lotus, four-tier pyramidal roof with eaves, kudu arches and corner kalash, bell crown with amalaka. Sandstone. |
| `IPK_Arch_MandapaRoof_Module_Sand` | 15,652 | 15.4 x 15.4 x 9.687 | 0.45 | Roof-only module of the pavilion (ring beam, ceiling, tiered roof); bearing face of the ring beam at z=0 (the ceiling lotus hangs 0.56 m below): set it on any 4 x 4-bay ring of 4.5 m kit pillars (pillar centres at +-6 m). |

### Palace facade bays + corner tower

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_PalaceBay_Arcade_Marble` | 12,676 | 3 x 1.64 x 9.83 | 0.46 | Palace facade bay with an open ground floor: 1.9 x 3.1 m opening with stepped bracket capitals and a cusped valance (walk-through), same upper storey, eave and parapet as PalaceBay_Window. Hastinapur white marble with carved-gold trim. |
| `IPK_Arch_PalaceBay_Arcade_Sand` | 12,676 | 3 x 1.64 x 9.83 | 0.46 | Palace facade bay with an open ground floor: 1.9 x 3.1 m opening with stepped bracket capitals and a cusped valance (walk-through), same upper storey, eave and parapet as PalaceBay_Window. Kuru red-buff sandstone. |
| `IPK_Arch_PalaceBay_Window_Marble` | 20,904 | 3 x 1.6 x 9.83 | 0.74 | Two-storey palace facade bay 3.0 m wide, 0.6 m wall, parapet top ~9.4 m: moulded plinth band, half pilasters on the edges (bays tile along X), ground-floor jali window on a bracketed sill with a small eave and lamp niches, string course with dentils, upper jali window with a cusped head, bracketed chhajja, lotus-bud merlon parapet. Hastinapur white marble with carved-gold trim. |
| `IPK_Arch_PalaceBay_Window_Sand` | 20,904 | 3 x 1.6 x 9.83 | 0.74 | Two-storey palace facade bay 3.0 m wide, 0.6 m wall, parapet top ~9.4 m: moulded plinth band, half pilasters on the edges (bays tile along X), ground-floor jali window on a bracketed sill with a small eave and lamp niches, string course with dentils, upper jali window with a cusped head, bracketed chhajja, lotus-bud merlon parapet. Kuru red-buff sandstone. |
| `IPK_Arch_PalaceCorner_Tower_Marble` | 47,212 | 4.01 x 4 x 11.864 | 1.65 | Projecting palace corner tower 3 x 3 m (centre on the meeting point of two bay lines; faces -Y and +X carry the PalaceBay_Window elevation 1.2 m forward of the bays), roof slab with merlon parapets and a chhatri on top (~13 m). PalaceBay rows butt into its -X and +Y faces (mirror it for the opposite corner). Hastinapur white marble with carved-gold trim. |
| `IPK_Arch_PalaceCorner_Tower_Sand` | 47,212 | 4.01 x 4 x 11.864 | 1.65 | Projecting palace corner tower 3 x 3 m (centre on the meeting point of two bay lines; faces -Y and +X carry the PalaceBay_Window elevation 1.2 m forward of the bays), roof slab with merlon parapets and a chhatri on top (~13 m). PalaceBay rows butt into its -X and +Y faces (mirror it for the opposite corner). Kuru red-buff sandstone. |

### Plinths, stairs, walls and fortification

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Bastion_Round_Sand` | 10,416 | 7.9 x 7.9 x 8.58 | 0.43 | Round fort bastion (burj), 7.2 m at the foot, battered drum in courses, arrow slits, corbelled ring, merlon parapet ring, walk at 7.0 m. Red-buff sandstone. |
| `IPK_Arch_FortGate_Sand` | 36,020 | 16 x 6.86 x 11.154 | 1.47 | City / fort gate (pol) 15 m wide x 6 m deep: gate block with a 4.0 x 5.6 m trabeate opening on stepped corbels, closed iron-studded teak doors with straps, ashlar faces, window gallery with small eaves over the gate, string course, lotus-bud merlon parapets (walk 7.5 m), two round battered flanking bastions with arrow slits and merlon rings, each crowned by a small chhatri. Wall_Straight modules (walk 5.0 m) butt in at x = +-7.5. Red-buff sandstone. |
| `IPK_Arch_Parapet_Run_Marble` | 384 | 3 x 0.6 x 1.7 | 0.02 | Parapet strip 3.0 m, white marble with gold coping, lotus-bud merlons; back at y=0. |
| `IPK_Arch_Parapet_Run_Sand` | 384 | 3 x 0.6 x 1.7 | 0.02 | Parapet strip 3.0 m with coping, lotus-bud merlons and loopholes, for roofs and terraces; back at y=0. |
| `IPK_Arch_Plinth_Corner_Marble` | 4,004 | 2 x 2 x 1.5 | 0.09 | Outer-corner pier for Plinth_Run (same profile on four faces, 2.0 m square). Place at the corner; runs butt into its sides. Hastinapur white marble, carved-gold trim. |
| `IPK_Arch_Plinth_Corner_Sand` | 4,004 | 2 x 2 x 1.5 | 0.09 | Outer-corner pier for Plinth_Run (same profile on four faces, 2.0 m square). Place at the corner; runs butt into its sides. Red-buff Kuru sandstone. |
| `IPK_Arch_Plinth_Run_Marble` | 3,044 | 3 x 1 x 1.5 | 0.07 | Adhishthana moulded plinth run, 3.0 m long, 1.5 m high (top = floor level): upana, jagati with lotus-petal course, rounded kumuda, kantha recess with pilasters and inlaid panels, bead course, pattika. Back face at y=0, projects 1.0 m toward -Y. Tiles along X. Hastinapur white marble, carved-gold trim. |
| `IPK_Arch_Plinth_Run_Sand` | 3,044 | 3 x 1 x 1.5 | 0.07 | Adhishthana moulded plinth run, 3.0 m long, 1.5 m high (top = floor level): upana, jagati with lotus-petal course, rounded kumuda, kantha recess with pilasters and inlaid panels, bead course, pattika. Back face at y=0, projects 1.0 m toward -Y. Tiles along X. Red-buff Kuru sandstone. |
| `IPK_Arch_Stair_Balustrade_Marble` | 6,696 | 3.14 x 3.44 x 2.978 | 0.21 | Stairway 3.0 x 3.0 m, 10 risers x 0.15 m (top 1.5 m = Plinth_Run top), climbing toward +Y; sloping balustrades with turned balusters, rail, newel posts with kalash finials. Hastinapur white marble, carved-gold trim. |
| `IPK_Arch_Stair_Balustrade_Sand` | 6,696 | 3.14 x 3.44 x 2.978 | 0.21 | Stairway 3.0 x 3.0 m, 10 risers x 0.15 m (top 1.5 m = Plinth_Run top), climbing toward +Y; sloping balustrades with turned balusters, rail, newel posts with kalash finials. Red-buff Kuru sandstone. |
| `IPK_Arch_Wall_CornerTower_Sand` | 11,208 | 2.84 x 2.84 x 7.48 | 0.57 | Square corner tower 2.4 x 2.4 m (walk 5.9 m) with merlons on four sides and kalash corner finials; Wall_Straight modules butt into its faces. Red-buff sandstone. |
| `IPK_Arch_Wall_Straight_Marble` | 10,512 | 6 x 1.745 x 6.58 | 0.57 | Curtain wall module 6.0 m long x 1.2 m thick, wall-walk at 5.0 m, ashlar faces with staggered joints, battered footing, string course, parapet with lotus-bud merlons and loophole slots on the outer (-Y) face. Tiles along X; butts into Wall_CornerTower. Hastinapur white marble, carved-gold trim. |
| `IPK_Arch_Wall_Straight_Sand` | 10,512 | 6 x 1.745 x 6.58 | 0.57 | Curtain wall module 6.0 m long x 1.2 m thick, wall-walk at 5.0 m, ashlar faces with staggered joints, battered footing, string course, parapet with lotus-bud merlons and loophole slots on the outer (-Y) face. Tiles along X; butts into Wall_CornerTower. Red-buff Kuru sandstone. |

### Kiosks, shrine, balcony

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Chhatri_4_Sand` | 5,356 | 4.3 x 4.3 x 5.829 | 0.17 | Square chhatri kiosk on a 3.0 m moulded plinth: 4 pillars (2.4 m), architrave with dentils, sloping eave on struts, drum, ribbed dome with a lotus-petal collar, amalaka and kalash. Red-buff sandstone. |
| `IPK_Arch_Chhatri_6_Marble` | 5,808 | 4.7 x 5.427 x 6.057 | 0.18 | Hexagonal chhatri kiosk, 6 pillars, white marble with carved-gold capitals, collar and kalash; ribbed dome. Plinth apothem 1.7 m. |
| `IPK_Arch_Jharokha_Marble` | 15,704 | 3.1 x 1.52 x 4.51 | 0.54 | Marble jharokha balcony with gold rail, capitals, valance and roof crest. |
| `IPK_Arch_Jharokha_Sand` | 15,704 | 3.1 x 1.52 x 4.51 | 0.54 | Jharokha projecting window balcony, 2.4 m wide, projects 1.1 m: back plate at y=0 to mount on a wall; balcony floor at z=1.42 (base z=0 is the tip of the corbel finials), stepped corbels, jali parapet, 4 slender columns with cusped valance, eave and curved roof with kalash. |
| `IPK_Arch_Shrine_Shikhara_Marble` | 11,468 | 4.6 x 5.52 x 9.495 | 0.42 | Marble version of the shikhara shrine with gold door frame, niche finials and crown kalash. |
| `IPK_Arch_Shrine_Shikhara_Sand` | 11,468 | 4.6 x 5.52 x 9.495 | 0.42 | Small curvilinear-tower (rekha) shrine: 4.6 m moulded plinth, sanctum with central offsets and niches, dark doorway with trim, 9-storey curved tower with central bands and corner amalakas, crown amalaka and kalash, 2-pillar front porch and steps. Door faces -Y. |

### Water: ghats and stepwell

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_Ghat_Corner` | 4,752 | 5.988 x 6 x 3 | 0.26 | Outer-corner ghat module 6 x 6 m: steps wrap round the -X and -Y sides, matching Straight modules on +X/+Y. |
| `IPK_Arch_Ghat_EndCheek` | 4,324 | 6.644 x 6.35 x 3.72 | 0.22 | Straight ghat module with a sloping cheek wall, coping and a brass-cupped lamp pillar on the +X end (end of a run). |
| `IPK_Arch_Ghat_InnerCorner` | 4,320 | 5.988 x 5.988 x 3 | 0.24 | Inner (concave) corner for ghats round a tank: 6 x 6 m, the same 10 courses as Straight but L-shaped so the steps fall toward -X and -Y into the corner; joins a Straight run on its -X side and a 90-degree turned run on its -Y side. |
| `IPK_Arch_Ghat_Landing` | 4,100 | 6 x 6.084 x 3.64 | 0.21 | Paved ghat landing 6 x 6 m at 3.0 m with running-bond slabs, moulded water-side edge and two bollards; fits behind or between flights. |
| `IPK_Arch_Ghat_Straight` | 3,780 | 5.988 x 5.988 x 3 | 0.21 | Ghat flight module 6 x 6 m, 10 risers x 0.3 m (top 3.0 m), 0.6 m treads; staggered dressed sandstone blocks with bevelled arrises, water-stained lowest two courses. Tiles along X. |
| `IPK_Arch_Kund_Corner` | 3,648 | 6 x 6 x 5.1 | 0.20 | Stepwell (kund) outer-corner module 6 x 6 m: four 1.2 m terraces (1.5 m deep) stepping down toward -X and -Y with staggered 4-step flights that zigzag, coping on every edge, water-stained lowest course, top kerb at 4.8 m. |
| `IPK_Arch_Kund_InnerCorner` | 4,080 | 6 x 6 x 5.1 | 0.22 | Stepwell (kund) inner corner 6 x 6 m, for the four corners of a sunken square tank: terraces step down toward -X and -Y into the corner with staggered flights on both faces; joins Kund_Straight runs on its -X side (as is) and -Y side (turned 90 degrees). |
| `IPK_Arch_Kund_Straight` | 4,044 | 6 x 6 x 5.1 | 0.22 | Stepwell (kund) straight module 6 x 6 m: four terraces stepping down toward -Y with staggered flights; tiles along X and meets Kund_Corner. |

### Gurukul / ashram

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_AshramHut_Rect` | 8,288 | 7.7 x 7.617 x 4.755 | 0.29 | Rectangular ashram hut 6.0 x 4.2 m: mud walls with door and barred side windows, sal post-and-plate frame, ridge on king posts, bamboo rafters, layered gable thatch extended over a front veranda on bamboo posts, ridge bundle with rope ties, wattle gables. |
| `IPK_Arch_AshramHut_Round` | 9,212 | 7.309 x 7.381 x 5.57 | 0.32 | Round gurukul hut: 2.6 m radius mud-plaster wall on a raised mud plinth, lime-wash dado and terracotta band, sal door frame and half-open plank door, bamboo rafters on a wall plate, four-layer conical thatch with combed straw ridges and 0.95 m overhang, rope bands and bound top-knot. |
| `IPK_Arch_AshramHut_RoundSmall` | 8,282 | 5.488 x 5.549 x 5.77 | 0.28 | Small round kutir (1.7 m radius, 1.8 m walls) with a steeper four-layer thatch cone: a student's or hermit's hut. |
| `IPK_Arch_AshramPavilion_Open` | 9,476 | 7.008 x 7.183 x 5.67 | 0.45 | Open gurukul pavilion (yajna-shala / teaching shed) 5 x 5 m: low mud platform with lime-wash skirt, 8 sal posts on stone pads, timber plates and tie, bamboo hip rafters, four-sided layered thatch (combed straw ridges) with straw fringe and bound top-knot, central three-tier brick havan kund with ash pit, palm-leaf mats for students. |
| `IPK_Arch_Fence_Bamboo` | 900 | 3.02 x 0.141 x 1.451 | 0.03 | Ashram bamboo fence module 3.0 m (X), 1.3 m high: close-set bamboo stakes on three split-bamboo rails, sal end posts. Tiles along X. |
| `IPK_Arch_Fence_BambooGate` | 984 | 3.02 x 0.712 x 1.861 | 0.04 | Fence module with a 1.4 m gate: tall sal gate posts, bamboo lintel, braced lashed leaf standing ajar. Same 3.0 m length as Fence_Bamboo. |
| `IPK_Arch_TulsiVrindavan` | 4,516 | 1.1 x 1.1 x 1.745 | 0.12 | Tulsi altar (vrindavan) 1.1 m square, 1.75 m high: moulded plinth, planter with four dark lamp niches and kalash marks, horn finials, stylised tulsi shrub with marigold flowers, lit terracotta diya in the front niche. |
| `IPK_Arch_Well_Stone` | 2,472 | 3.2 x 3.2 x 2.74 | 0.10 | Round stone well for ashram or village: 12-sided platform, kerb of 16 dressed blocks (2.0 m across) with coping, dark shaft mouth (the module stops at ground level; sink it into terrain or add a shaft), sal A-frame with a turned pulley, rope and a terracotta pot. |

### Lamp tower

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_DeepaStambha_Sand` | 5,780 | 1.6 x 1.6 x 5.26 | 0.18 | Stone lamp tower (deepa stambha) 5.2 m: moulded square base and pedestal, tapering octagonal shaft with seven rings of eight lamp brackets and cups, lotus capital, brass crown lamp with a ghee flame (emissive). For ghats, temple and palace courts. |

### Carved woodwork and stone screens

| Asset | Tris | Size X x Y x Z (m) | GLB (MB) | Notes |
|---|---:|---|---:|---|
| `IPK_Arch_DoorFrame_Sand` | 9,508 | 2.755 x 1.28 x 3.5 | 0.27 | Same carved doorway in sandstone (shrine / palace stone doorway), no leaves. |
| `IPK_Arch_DoorFrame_Teak` | 9,724 | 2.755 x 1.613 x 3.5 | 0.28 | Carved teak door frame (dvara): four stepped bands with bead and rosette courses, lintel medallion, projecting cornice with volute ends and kalash crest, pot bases, threshold and half-moon step; two plank leaves standing open. Opening 1.2 x 2.25 m. |
| `IPK_Arch_Jali_Geometric` | 13,488 | 1.2 x 0.16 x 2.743 | 0.39 | Carved teak jali screen 1.2 x 2.1 m (+ horseshoe crest): pierced diagonal lattice (diamond piercings), moulded frame with dark fillets, bead course, lotus boss and finial. |
| `IPK_Arch_Jali_LotusGrid` | 18,336 | 1.2 x 0.16 x 2.743 | 0.63 | Teak jali screen with a lotus grid (four-lobed piercings leaving rosette bars). |
| `IPK_Arch_Jali_Rosette_Marble` | 12,128 | 1.2 x 0.16 x 2.743 | 0.43 | White marble stone jali screen for Hastinapur palace windows and terraces: six-lobed rosette piercings on a 0.2 m grid, gold fillets, boss and finial. Same 1.2 x 2.1 m frame as the teak screens. |
| `IPK_Arch_Jali_Star` | 12,704 | 1.2 x 0.16 x 2.743 | 0.43 | Sal-wood jali screen with eight-point star piercings. |

## Rebuild

From the repo root (Blender 5.3 as the PyPI module `bpy==5.3.1`, Pillow; CPU; about 10 s per piece):

```bash
cd studio/assets/india_pack/architecture
for g in gen_pillars gen_gateways gen_throne gen_canopy gen_pavilion gen_mancha gen_palace gen_grid gen_fort gen_fortgate gen_kiosks \
         gen_ghats gen_ashram gen_ashram2 gen_misc gen_woodwork; do
  IPK_THREADS=1 python3 $g.py            # [out_dir] [--only Name1,Name2] [--no-render]
done
```

Each script writes its GLBs and previews and updates `kit_index.json` in place (rows are replaced by name).
`gen_grid.py` re-renders the two ceiling previews from below with `preview_under.py` (the standard views only
see their plain tops). `archlib.py` holds the shared mouldings, brackets, lathes, petals, jali and stair helpers
on top of `../lib/ipk.py`.

## Known limits

- Carving is geometric relief (mouldings, beads, dentils, petals, brackets, piercings), not sculpted figures:
  the glory-mask bosses, lion legs and kudu arches are stylised. Close-up hero shots will want sculpted
  inserts or normal maps.
- No UVs or textures: materials are flat colours with roughness/metal, so stone grain, weathering and dirt must
  come from the renderer (triplanar or procedural shaders) if wanted. Thatch is layered geometry with a jittered
  silhouette and straw fringes, but its surface is smooth.
- Pieces are joined static meshes; door leaves (`DoorFrame_Teak`, `Gateway_Palace_Marble`) and the fence gate
  leaf are part of the mesh and cannot swing.
- Parts of a piece intersect each other (they are not boolean-unioned), which is fine for rendering and games
  but not for 3D printing. Some hidden internal faces remain.
- The heaviest pieces are `PalaceCorner_Tower_*` (47k tris, two full bay elevations), `Mandapa16_*` (about 40k) and `FortGate_Sand` (36k); everything else is under 30k. All are under the 60k budget.
- The torana sun wheel, the chhatri domes and the jharokha's curved roof are design choices for the series'
  look rather than strict period reconstructions.
