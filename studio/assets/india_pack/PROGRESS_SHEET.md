# India pack: progress sheet

Built on 11 Dec 2026 with Blender 5.3 (PyPI `bpy==5.3.1`) on CPU, no cloud spend. Every row has a GLB in
`<kit>/glb/` and a front / three-quarter / top check render in `<kit>/previews/`. Each kit's `README.md` has the
rebuild commands and known limits, and `kit_index.json` has the per-asset data (size, materials, notes).

## Summary

| Kit | Assets | Triangles (all) | GLB size |
|---|---:|---:|---:|
| [Architecture](architecture/README.md) | 80 | 809,490 | 28.3 MB |
| [Weapons and conches](props_weapons/README.md) | 73 | 553,846 | 14.0 MB |
| [Vehicles, regalia and targets](props_vehicles/README.md) | 35 | 437,866 | 20.5 MB |
| [Vessels and ritual](props_vessels_ritual/README.md) | 94 | 672,264 | 18.2 MB |
| **Total** | **282** | **2,473,466** | **81.0 MB** |

Shader notes: every material is a plain Principled BSDF from the palette in `lib/ipk.py` (base colour,
roughness, metallic; flames and embers are emissive), so it survives GLB export. Carving is geometry; there are
no UVs or image textures yet.

## Worlds and FX

| Folder | Pieces | Placements | Renders |
|---|---:|---:|---|
| `world/unbuilt_worlds/exile_camps/` | 23 | 1034 | Exile_camp_dusk.jpg, Exile_lake_morning.jpg |
| `world/unbuilt_worlds/hastinapur/` | 87 | 4519 | hastinapur_city_street.jpg, hastinapur_city_wide.jpg, hastinapur_ghats.jpg, hastinapur_sabha.jpg |
| `world/unbuilt_worlds/hill_kingdoms/` | 21 | 3093 | Hill_gorge_bridge.jpg, Hill_valley_wide.jpg, Hill_village_lane.jpg |
| `world/unbuilt_worlds/mathura/` | 42 | 1459 | Mathura_arena.jpg, Mathura_dawn.jpg, Mathura_gate.jpg |
| `world/unbuilt_worlds/panchala/` | 53 | 2267 | Panchala_city.jpg, Panchala_under_fish.jpg, Panchala_wide.jpg |
| `world/unbuilt_worlds/vishvarupa/` | 11 | 38 | Vishvarupa_oblique.jpg, Vishvarupa_upward.jpg, Vishvarupa_wide_symmetric.jpg |
| `studio/fx/dwaraka_water/` | ocean + surge + flood node groups | 240 frames | dwaraka_water_contact_sheet.jpg (12 keys) |

## Architecture (80)

| Asset | Tris | Size (m) | GLB | Notes |
|---|---:|---|---|---|
| IPK_Arch_Asana_Low | 1,076 | 1.122 x 0.816 x 0.49 | `architecture/glb/IPK_Arch_Asana_Low.glb` | Low courtier asana (dice-hall / assembly seat): dark teak platform on six turned legs, ... |
| IPK_Arch_AshramHut_Rect | 8,288 | 7.7 x 7.617 x 4.755 | `architecture/glb/IPK_Arch_AshramHut_Rect.glb` | Rectangular ashram hut 6.0 x 4.2 m: mud walls with door and barred side windows, sal po... |
| IPK_Arch_AshramHut_Round | 9,212 | 7.309 x 7.381 x 5.57 | `architecture/glb/IPK_Arch_AshramHut_Round.glb` | Round gurukul hut: 2.6 m radius mud-plaster wall on a raised mud plinth, lime-wash dado... |
| IPK_Arch_AshramHut_RoundSmall | 8,282 | 5.488 x 5.549 x 5.77 | `architecture/glb/IPK_Arch_AshramHut_RoundSmall.glb` | Small round kutir (1.7 m radius, 1.8 m walls) with a steeper four-layer thatch cone: a ... |
| IPK_Arch_AshramPavilion_Open | 9,476 | 7.008 x 7.183 x 5.67 | `architecture/glb/IPK_Arch_AshramPavilion_Open.glb` | Open gurukul pavilion (yajna-shala / teaching shed) 5 x 5 m: low mud platform with lime... |
| IPK_Arch_Bastion_Round_Sand | 10,416 | 7.9 x 7.9 x 8.58 | `architecture/glb/IPK_Arch_Bastion_Round_Sand.glb` | Round fort bastion (burj), 7.2 m at the foot, battered drum in courses, arrow slits, co... |
| IPK_Arch_Beam_3m_Marble | 2,880 | 3.0 x 0.55 x 0.605 | `architecture/glb/IPK_Arch_Beam_3m_Marble.glb` | Carved architrave 3.0 x 0.45 x 0.6 m (base z=0): stepped fascias with dentil and bead c... |
| IPK_Arch_Beam_3m_Sand | 2,880 | 3.0 x 0.55 x 0.605 | `architecture/glb/IPK_Arch_Beam_3m_Sand.glb` | Carved architrave 3.0 x 0.45 x 0.6 m (base z=0): stepped fascias with dentil and bead c... |
| IPK_Arch_Bhadrasana_Teak | 3,056 | 0.832 x 0.728 x 1.12 | `architecture/glb/IPK_Arch_Bhadrasana_Teak.glb` | Courtier's bhadrasana: teak frame with turned legs and gold rings, saffron cushion, arm... |
| IPK_Arch_Ceiling_3m_Marble | 3,084 | 3.0 x 3.0 x 0.506 | `architecture/glb/IPK_Arch_Ceiling_3m_Marble.glb` | Ceiling panel 3 x 3 m, 0.25 m thick (base z=0): three stepped coffer frames, bead borde... |
| IPK_Arch_Ceiling_3m_Sand | 3,084 | 3.0 x 3.0 x 0.506 | `architecture/glb/IPK_Arch_Ceiling_3m_Sand.glb` | Ceiling panel 3 x 3 m, 0.25 m thick (base z=0): three stepped coffer frames, bead borde... |
| IPK_Arch_Chhatri_4_Sand | 5,356 | 4.3 x 4.3 x 5.829 | `architecture/glb/IPK_Arch_Chhatri_4_Sand.glb` | Square chhatri kiosk on a 3.0 m moulded plinth: 4 pillars (2.4 m), architrave with dent... |
| IPK_Arch_Chhatri_6_Marble | 5,808 | 4.7 x 5.427 x 6.057 | `architecture/glb/IPK_Arch_Chhatri_6_Marble.glb` | Hexagonal chhatri kiosk, 6 pillars, white marble with carved-gold capitals, collar and ... |
| IPK_Arch_DeepaStambha_Sand | 5,780 | 1.6 x 1.6 x 5.26 | `architecture/glb/IPK_Arch_DeepaStambha_Sand.glb` | Stone lamp tower (deepa stambha) 5.2 m: moulded square base and pedestal, tapering octa... |
| IPK_Arch_DoorFrame_Sand | 9,508 | 2.755 x 1.28 x 3.5 | `architecture/glb/IPK_Arch_DoorFrame_Sand.glb` | Same carved doorway in sandstone (shrine / palace stone doorway), no leaves. |
| IPK_Arch_DoorFrame_Teak | 9,724 | 2.755 x 1.613 x 3.5 | `architecture/glb/IPK_Arch_DoorFrame_Teak.glb` | Carved teak door frame (dvara): four stepped bands with bead and rosette courses, linte... |
| IPK_Arch_Fence_Bamboo | 900 | 3.02 x 0.141 x 1.451 | `architecture/glb/IPK_Arch_Fence_Bamboo.glb` | Ashram bamboo fence module 3.0 m (X), 1.3 m high: close-set bamboo stakes on three spli... |
| IPK_Arch_Fence_BambooGate | 984 | 3.02 x 0.712 x 1.861 | `architecture/glb/IPK_Arch_Fence_BambooGate.glb` | Fence module with a 1.4 m gate: tall sal gate posts, bamboo lintel, braced lashed leaf ... |
| IPK_Arch_Floor_3m_Marble | 1,452 | 2.994 x 2.994 x 0.126 | `architecture/glb/IPK_Arch_Floor_3m_Marble.glb` | Hastinapur sabha floor slab 3 x 3 m, 0.12 m thick: white marble with black-enamel borde... |
| IPK_Arch_Floor_3m_Sand | 1,740 | 2.988 x 2.988 x 0.12 | `architecture/glb/IPK_Arch_Floor_3m_Sand.glb` | Sandstone paving slab 3 x 3 m, 0.12 m thick: four running-bond courses of dressed slabs... |
| IPK_Arch_FortGate_Sand | 36,020 | 16.0 x 6.86 x 11.154 | `architecture/glb/IPK_Arch_FortGate_Sand.glb` | City / fort gate (pol) 15 m wide x 6 m deep: gate block with a 4.0 x 5.6 m trabeate ope... |
| IPK_Arch_Gateway_Palace_Marble | 8,692 | 9.176 x 2.728 x 11.23 | `architecture/glb/IPK_Arch_Gateway_Palace_Marble.glb` | Palace gateway in white marble with a gold arch ring and closed studded teak doors with... |
| IPK_Arch_Gateway_Palace_Sand | 5,972 | 9.176 x 2.728 x 11.23 | `architecture/glb/IPK_Arch_Gateway_Palace_Sand.glb` | Palace gateway: moulded piers with niches, horseshoe (chaitya) arch 4 m clear, spandrel... |
| IPK_Arch_Ghat_Corner | 4,752 | 5.988 x 6.0 x 3.0 | `architecture/glb/IPK_Arch_Ghat_Corner.glb` | Outer-corner ghat module 6 x 6 m: steps wrap round the -X and -Y sides, matching Straig... |
| IPK_Arch_Ghat_EndCheek | 4,324 | 6.644 x 6.35 x 3.72 | `architecture/glb/IPK_Arch_Ghat_EndCheek.glb` | Straight ghat module with a sloping cheek wall, coping and a brass-cupped lamp pillar o... |
| IPK_Arch_Ghat_InnerCorner | 4,320 | 5.988 x 5.988 x 3.0 | `architecture/glb/IPK_Arch_Ghat_InnerCorner.glb` | Inner (concave) corner for ghats round a tank: 6 x 6 m, the same 10 courses as Straight... |
| IPK_Arch_Ghat_Landing | 4,100 | 6.0 x 6.084 x 3.64 | `architecture/glb/IPK_Arch_Ghat_Landing.glb` | Paved ghat landing 6 x 6 m at 3.0 m with running-bond slabs, moulded water-side edge an... |
| IPK_Arch_Ghat_Straight | 3,780 | 5.988 x 5.988 x 3.0 | `architecture/glb/IPK_Arch_Ghat_Straight.glb` | Ghat flight module 6 x 6 m, 10 risers x 0.3 m (top 3.0 m), 0.6 m treads; staggered dres... |
| IPK_Arch_Jali_Geometric | 13,488 | 1.2 x 0.16 x 2.743 | `architecture/glb/IPK_Arch_Jali_Geometric.glb` | Carved teak jali screen 1.2 x 2.1 m (+ horseshoe crest): pierced diagonal lattice (diam... |
| IPK_Arch_Jali_LotusGrid | 18,336 | 1.2 x 0.16 x 2.743 | `architecture/glb/IPK_Arch_Jali_LotusGrid.glb` | Teak jali screen with a lotus grid (four-lobed piercings leaving rosette bars). |
| IPK_Arch_Jali_Rosette_Marble | 12,128 | 1.2 x 0.16 x 2.743 | `architecture/glb/IPK_Arch_Jali_Rosette_Marble.glb` | White marble stone jali screen for Hastinapur palace windows and terraces: six-lobed ro... |
| IPK_Arch_Jali_Star | 12,704 | 1.2 x 0.16 x 2.743 | `architecture/glb/IPK_Arch_Jali_Star.glb` | Sal-wood jali screen with eight-point star piercings. |
| IPK_Arch_Jharokha_Marble | 15,704 | 3.1 x 1.52 x 4.51 | `architecture/glb/IPK_Arch_Jharokha_Marble.glb` | Marble jharokha balcony with gold rail, capitals, valance and roof crest. |
| IPK_Arch_Jharokha_Sand | 15,704 | 3.1 x 1.52 x 4.51 | `architecture/glb/IPK_Arch_Jharokha_Sand.glb` | Jharokha projecting window balcony, 2.4 m wide, projects 1.1 m: back plate at y=0 to mo... |
| IPK_Arch_Kund_Corner | 3,648 | 6.0 x 6.0 x 5.1 | `architecture/glb/IPK_Arch_Kund_Corner.glb` | Stepwell (kund) outer-corner module 6 x 6 m: four 1.2 m terraces (1.5 m deep) stepping ... |
| IPK_Arch_Kund_InnerCorner | 4,080 | 6.0 x 6.0 x 5.1 | `architecture/glb/IPK_Arch_Kund_InnerCorner.glb` | Stepwell (kund) inner corner 6 x 6 m, for the four corners of a sunken square tank: ter... |
| IPK_Arch_Kund_Straight | 4,044 | 6.0 x 6.0 x 5.1 | `architecture/glb/IPK_Arch_Kund_Straight.glb` | Stepwell (kund) straight module 6 x 6 m: four terraces stepping down toward -Y with sta... |
| IPK_Arch_Mancha_Gallery_Marble | 8,208 | 6.4 x 5.0 x 6.488 | `architecture/glb/IPK_Arch_Mancha_Gallery_Marble.glb` | Marble-and-gold version of the mancha gallery with green silk cushions and a white silk... |
| IPK_Arch_Mancha_Gallery_Sand | 8,208 | 6.4 x 5.0 x 6.488 | `architecture/glb/IPK_Arch_Mancha_Gallery_Sand.glb` | Swayamvara spectator gallery (mancha) module 6.0 x 4.5 m: three 0.75 m sandstone tiers ... |
| IPK_Arch_Mandapa16_Hastina_Marble | 39,856 | 15.4 x 16.7 x 14.826 | `architecture/glb/IPK_Arch_Mandapa16_Hastina_Marble.glb` | Same pavilion in white marble with gold finials, kudu arches and ceiling lotus, black-e... |
| IPK_Arch_Mandapa16_Panchala_Sand | 39,856 | 15.4 x 16.7 x 14.826 | `architecture/glb/IPK_Arch_Mandapa16_Panchala_Sand.glb` | Swayamvara pavilion: 14.2 m moulded platform 1.2 m high with dentil course, stairs fron... |
| IPK_Arch_MandapaRoof_Module_Sand | 15,652 | 15.4 x 15.4 x 9.687 | `architecture/glb/IPK_Arch_MandapaRoof_Module_Sand.glb` | Roof-only module of the pavilion (ring beam, ceiling, tiered roof); bearing face of the... |
| IPK_Arch_PalaceBay_Arcade_Marble | 12,676 | 3.0 x 1.64 x 9.83 | `architecture/glb/IPK_Arch_PalaceBay_Arcade_Marble.glb` | Palace facade bay with an open ground floor: 1.9 x 3.1 m opening with stepped bracket c... |
| IPK_Arch_PalaceBay_Arcade_Sand | 12,676 | 3.0 x 1.64 x 9.83 | `architecture/glb/IPK_Arch_PalaceBay_Arcade_Sand.glb` | Palace facade bay with an open ground floor: 1.9 x 3.1 m opening with stepped bracket c... |
| IPK_Arch_PalaceBay_Window_Marble | 20,904 | 3.0 x 1.6 x 9.83 | `architecture/glb/IPK_Arch_PalaceBay_Window_Marble.glb` | Two-storey palace facade bay 3.0 m wide, 0.6 m wall, parapet top ~9.4 m: moulded plinth... |
| IPK_Arch_PalaceBay_Window_Sand | 20,904 | 3.0 x 1.6 x 9.83 | `architecture/glb/IPK_Arch_PalaceBay_Window_Sand.glb` | Two-storey palace facade bay 3.0 m wide, 0.6 m wall, parapet top ~9.4 m: moulded plinth... |
| IPK_Arch_PalaceCorner_Tower_Marble | 47,212 | 4.01 x 4.0 x 11.864 | `architecture/glb/IPK_Arch_PalaceCorner_Tower_Marble.glb` | Projecting palace corner tower 3 x 3 m (centre on the meeting point of two bay lines; f... |
| IPK_Arch_PalaceCorner_Tower_Sand | 47,212 | 4.01 x 4.0 x 11.864 | `architecture/glb/IPK_Arch_PalaceCorner_Tower_Sand.glb` | Projecting palace corner tower 3 x 3 m (centre on the meeting point of two bay lines; f... |
| IPK_Arch_Parapet_Run_Marble | 384 | 3.0 x 0.6 x 1.7 | `architecture/glb/IPK_Arch_Parapet_Run_Marble.glb` | Parapet strip 3.0 m, white marble with gold coping, lotus-bud merlons; back at y=0. |
| IPK_Arch_Parapet_Run_Sand | 384 | 3.0 x 0.6 x 1.7 | `architecture/glb/IPK_Arch_Parapet_Run_Sand.glb` | Parapet strip 3.0 m with coping, lotus-bud merlons and loopholes, for roofs and terrace... |
| IPK_Arch_PillarBandedKirti_Marble | 6,760 | 1.6 x 1.0 x 4.5 | `architecture/glb/IPK_Arch_PillarBandedKirti_Marble.glb` | Banded shaft (square/octagon/16 sections with dentil bands), square cushion capital, he... |
| IPK_Arch_PillarBandedKirti_Sand | 6,760 | 1.6 x 1.0 x 4.5 | `architecture/glb/IPK_Arch_PillarBandedKirti_Sand.glb` | Banded shaft (square/octagon/16 sections with dentil bands), square cushion capital, he... |
| IPK_Arch_PillarFlutedLotus_Marble | 6,548 | 1.44 x 1.44 x 4.5 | `architecture/glb/IPK_Arch_PillarFlutedLotus_Marble.glb` | Fluted round shaft on a round moulded base, bead bands, bell-shaped inverted-lotus capi... |
| IPK_Arch_PillarFlutedLotus_Sand | 6,548 | 1.44 x 1.44 x 4.5 | `architecture/glb/IPK_Arch_PillarFlutedLotus_Sand.glb` | Fluted round shaft on a round moulded base, bead bands, bell-shaped inverted-lotus capi... |
| IPK_Arch_PillarPurnaghata_Marble | 5,896 | 1.6 x 1.6 x 4.5 | `architecture/glb/IPK_Arch_PillarPurnaghata_Marble.glb` | Kuru pillar: square->octagon->16-sided shaft, medallions, bell chains, vase-of-plenty c... |
| IPK_Arch_PillarPurnaghata_Sand | 5,896 | 1.6 x 1.6 x 4.5 | `architecture/glb/IPK_Arch_PillarPurnaghata_Sand.glb` | Kuru pillar: square->octagon->16-sided shaft, medallions, bell chains, vase-of-plenty c... |
| IPK_Arch_PillarSlender_Marble | 2,756 | 1.0 x 1.0 x 3.0 | `architecture/glb/IPK_Arch_PillarSlender_Marble.glb` | Slender pavilion column: vase base, 16-sided shaft with ring band, upright lotus capita... |
| IPK_Arch_PillarSlender_Sand | 2,756 | 1.0 x 1.0 x 3.0 | `architecture/glb/IPK_Arch_PillarSlender_Sand.glb` | Slender pavilion column: vase base, 16-sided shaft with ring band, upright lotus capita... |
| IPK_Arch_Plinth_Corner_Marble | 4,004 | 2.0 x 2.0 x 1.5 | `architecture/glb/IPK_Arch_Plinth_Corner_Marble.glb` | Outer-corner pier for Plinth_Run (same profile on four faces, 2.0 m square). Place at t... |
| IPK_Arch_Plinth_Corner_Sand | 4,004 | 2.0 x 2.0 x 1.5 | `architecture/glb/IPK_Arch_Plinth_Corner_Sand.glb` | Outer-corner pier for Plinth_Run (same profile on four faces, 2.0 m square). Place at t... |
| IPK_Arch_Plinth_Run_Marble | 3,044 | 3.0 x 1.0 x 1.5 | `architecture/glb/IPK_Arch_Plinth_Run_Marble.glb` | Adhishthana moulded plinth run, 3.0 m long, 1.5 m high (top = floor level): upana, jaga... |
| IPK_Arch_Plinth_Run_Sand | 3,044 | 3.0 x 1.0 x 1.5 | `architecture/glb/IPK_Arch_Plinth_Run_Sand.glb` | Adhishthana moulded plinth run, 3.0 m long, 1.5 m high (top = floor level): upana, jaga... |
| IPK_Arch_SabhaDais_Marble | 2,148 | 7.253 x 5.457 x 1.5 | `architecture/glb/IPK_Arch_SabhaDais_Marble.glb` | Three-tier throne dais 7.2 x 5.4 m, 1.05 m high, 0.6 m treads front and sides, back flu... |
| IPK_Arch_SabhaDais_Sand | 1,460 | 6.046 x 4.854 x 1.15 | `architecture/glb/IPK_Arch_SabhaDais_Sand.glb` | Two-tier dais 6.0 x 4.8 m in Kuru sandstone (lesser court / council hall). |
| IPK_Arch_Shrine_Shikhara_Marble | 11,468 | 4.6 x 5.52 x 9.495 | `architecture/glb/IPK_Arch_Shrine_Shikhara_Marble.glb` | Marble version of the shikhara shrine with gold door frame, niche finials and crown kal... |
| IPK_Arch_Shrine_Shikhara_Sand | 11,468 | 4.6 x 5.52 x 9.495 | `architecture/glb/IPK_Arch_Shrine_Shikhara_Sand.glb` | Small curvilinear-tower (rekha) shrine: 4.6 m moulded plinth, sanctum with central offs... |
| IPK_Arch_Simhasana_Gold | 15,196 | 1.85 x 2.025 x 3.94 | `architecture/glb/IPK_Arch_Simhasana_Gold.glb` | Lion-legged throne: four turned legs with lion paws, lion-head protomes on the front le... |
| IPK_Arch_Stair_Balustrade_Marble | 6,696 | 3.14 x 3.44 x 2.978 | `architecture/glb/IPK_Arch_Stair_Balustrade_Marble.glb` | Stairway 3.0 x 3.0 m, 10 risers x 0.15 m (top 1.5 m = Plinth_Run top), climbing toward ... |
| IPK_Arch_Stair_Balustrade_Sand | 6,696 | 3.14 x 3.44 x 2.978 | `architecture/glb/IPK_Arch_Stair_Balustrade_Sand.glb` | Stairway 3.0 x 3.0 m, 10 risers x 0.15 m (top 1.5 m = Plinth_Run top), climbing toward ... |
| IPK_Arch_ThroneCanopy_Gold | 7,110 | 3.826 x 3.226 x 5.02 | `architecture/glb/IPK_Arch_ThroneCanopy_Gold.glb` | Royal throne canopy (baldachin): four turned gold posts on lotus bases (3.2 x 2.6 m, 3.... |
| IPK_Arch_ThroneDais_Assembled | 17,344 | 7.253 x 5.457 x 4.985 | `architecture/glb/IPK_Arch_ThroneDais_Assembled.glb` | Marble three-tier dais with the gold simhasana and chhatra placed at the back of the to... |
| IPK_Arch_ThroneDais_Canopy | 20,862 | 7.253 x 5.457 x 6.034 | `architecture/glb/IPK_Arch_ThroneDais_Canopy.glb` | Assembled sabha throne: 3-tier marble dais, gold simhasana (no umbrella) and the gold-a... |
| IPK_Arch_Torana_Kuru3_Marble | 23,156 | 5.4 x 0.884 x 9.501 | `architecture/glb/IPK_Arch_Torana_Kuru3_Marble.glb` | Same torana in Hastinapur white marble with carved-gold volutes, reliefs and finials. |
| IPK_Arch_Torana_Kuru3_Sand | 23,156 | 5.4 x 0.884 x 9.501 | `architecture/glb/IPK_Arch_Torana_Kuru3_Sand.glb` | Free-standing torana: panelled posts with medallion/railing reliefs, bell capitals, thr... |
| IPK_Arch_Torana_Shrine2_Sand | 16,580 | 3.6 x 0.68 x 6.415 | `architecture/glb/IPK_Arch_Torana_Shrine2_Sand.glb` | Small shrine / garden torana: two architraves, 2.4 m post centres, ~6.4 m tall. Sandstone. |
| IPK_Arch_TulsiVrindavan | 4,516 | 1.1 x 1.1 x 1.745 | `architecture/glb/IPK_Arch_TulsiVrindavan.glb` | Tulsi altar (vrindavan) 1.1 m square, 1.75 m high: moulded plinth, planter with four da... |
| IPK_Arch_Wall_CornerTower_Sand | 11,208 | 2.84 x 2.84 x 7.48 | `architecture/glb/IPK_Arch_Wall_CornerTower_Sand.glb` | Square corner tower 2.4 x 2.4 m (walk 5.9 m) with merlons on four sides and kalash corn... |
| IPK_Arch_Wall_Straight_Marble | 10,512 | 6.0 x 1.745 x 6.58 | `architecture/glb/IPK_Arch_Wall_Straight_Marble.glb` | Curtain wall module 6.0 m long x 1.2 m thick, wall-walk at 5.0 m, ashlar faces with sta... |
| IPK_Arch_Wall_Straight_Sand | 10,512 | 6.0 x 1.745 x 6.58 | `architecture/glb/IPK_Arch_Wall_Straight_Sand.glb` | Curtain wall module 6.0 m long x 1.2 m thick, wall-walk at 5.0 m, ashlar faces with sta... |
| IPK_Arch_Well_Stone | 2,472 | 3.2 x 3.2 x 2.74 | `architecture/glb/IPK_Arch_Well_Stone.glb` | Round stone well for ashram or village: 12-sided platform, kerb of 16 dressed blocks (2... |

## Weapons and conches (73)

| Asset | Tris | Size (m) | GLB | Notes |
|---|---:|---|---|---|
| IPK_Shankha_Anantavijaya | 13,580 | 0.378 x 0.171 x 0.15 | `props_weapons/glb/IPK_Shankha_Anantavijaya.glb` | Yudhishthira's Anantavijaya, 0.35 m: slender, elegant, smooth white conch with three fi... |
| IPK_Shankha_Dakshinavarti | 13,252 | 0.259 x 0.142 x 0.126 | `props_weapons/glb/IPK_Shankha_Dakshinavarti.glb` | Dakshinavarti (right-turning, mirror-coiled) sacred conch, 0.24 m, gold-mounted with ru... |
| IPK_Shankha_Devadatta | 14,560 | 0.357 x 0.207 x 0.18 | `props_weapons/glb/IPK_Shankha_Devadatta.glb` | Arjuna's Devadatta, 0.33 m: pearl-white conch with silver mouthpiece, lip and bands set... |
| IPK_Shankha_Manipushpaka | 12,798 | 0.305 x 0.181 x 0.157 | `props_weapons/glb/IPK_Shankha_Manipushpaka.glb` | Sahadeva's Manipushpaka ('jewel-flower'), 0.29 m: rose conch with gold mouthpiece, lip ... |
| IPK_Shankha_Panchajanya | 17,056 | 0.411 x 0.241 x 0.21 | `props_weapons/glb/IPK_Shankha_Panchajanya.glb` | Krishna's Panchajanya, 0.38 m: large white coiled conch, gold mouthpiece and canal cap,... |
| IPK_Shankha_Paundra | 15,872 | 0.562 x 0.324 x 0.272 | `props_weapons/glb/IPK_Shankha_Paundra.glb` | Bhima's Paundra, 0.52 m: huge, heavy, rough-ribbed conch with big shoulder knobs and pl... |
| IPK_Shankha_Stand_Cushion | 14,320 | 0.336 x 0.336 x 0.192 | `props_weapons/glb/IPK_Shankha_Stand_Cushion.glb` | Gold-mounted dakshinavarti conch on a red silk cushion on a brass plate. Treasury / cor... |
| IPK_Shankha_Stand_Kurma | 11,978 | 0.232 x 0.256 x 0.202 | `props_weapons/glb/IPK_Shankha_Stand_Kurma.glb` | Temple conch resting on a brass kurma (tortoise) stand. Shrine / puja dressing. |
| IPK_Shankha_Sughosha | 13,326 | 0.305 x 0.181 x 0.157 | `props_weapons/glb/IPK_Shankha_Sughosha.glb` | Nakula's Sughosha, 0.29 m: cream conch with silver mouthpiece, lip and a pearl-set silv... |
| IPK_Shankha_Temple | 10,598 | 0.232 x 0.135 x 0.114 | `props_weapons/glb/IPK_Shankha_Temple.glb` | Plain temple / household conch, 0.22 m, with a brass mouthpiece. Puja and court dressing. |
| IPK_Wpn_Ankusha_Mahout | 2,566 | 0.114 x 0.066 x 0.77 | `props_weapons/glb/IPK_Wpn_Ankusha_Mahout.glb` | Working mahout's ankusha, 0.77 m: teak shaft, iron spike, hook and ferrules, rope grip. |
| IPK_Wpn_Ankusha_Royal | 3,206 | 0.114 x 0.066 x 0.77 | `props_weapons/glb/IPK_Wpn_Ankusha_Royal.glb` | Royal elephant goad (ankusha), 0.77 m: ivory shaft with gold bands, lotus collar set wi... |
| IPK_Wpn_Arrow_Anjalika | 1,340 | 0.128 x 0.037 x 1.086 | `props_weapons/glb/IPK_Wpn_Arrow_Anjalika.glb` | Arjuna's Anjalika arrow, 1.1 m: broad two-lobed steel head (the 'joined hands') on a go... |
| IPK_Wpn_Arrow_Ardhachandra | 1,072 | 0.09 x 0.03 x 0.914 | `props_weapons/glb/IPK_Wpn_Arrow_Ardhachandra.glb` | Ardhachandra (half-moon) arrow, 0.95 m: steel crescent blade with forward horns, reed s... |
| IPK_Wpn_Arrow_Barbed | 694 | 0.038 x 0.03 x 0.955 | `props_weapons/glb/IPK_Wpn_Arrow_Barbed.glb` | Barbed (karni) arrow: leaf head with back-swept barbs, dark shield-cut fletching. |
| IPK_Wpn_Arrow_Bundle | 22,992 | 0.993 x 0.113 x 0.117 | `props_weapons/glb/IPK_Wpn_Arrow_Bundle.glb` | Supply bundle of 30 arrows (mixed heads) lying on the ground, tied with three rope band... |
| IPK_Wpn_Arrow_Gold | 894 | 0.041 x 0.035 x 0.961 | `props_weapons/glb/IPK_Wpn_Arrow_Gold.glb` | Royal / divine arrow: black-lacquer shaft with gold bands, gold leaf head and nock, lon... |
| IPK_Wpn_Arrow_Nagastra | 2,576 | 0.06 x 0.039 x 1.046 | `props_weapons/glb/IPK_Wpn_Arrow_Nagastra.glb` | Karna's serpent arrow (nagastra / Ashvasena): cobra-hood head with ruby eyes and gold h... |
| IPK_Wpn_Arrow_Needle | 538 | 0.034 x 0.03 x 0.968 | `props_weapons/glb/IPK_Wpn_Arrow_Needle.glb` | Suchimukha (needle) arrow: square bodkin point for armour, grey fletching. |
| IPK_Wpn_Arrow_Sheaf | 10,288 | 0.103 x 0.109 x 0.976 | `props_weapons/glb/IPK_Wpn_Arrow_Sheaf.glb` | Bundle of 13 mixed arrows tied with cord, nocks down, standing on Z=0. Armoury and char... |
| IPK_Wpn_Arrows_Spent | 4,388 | 1.66 x 1.372 x 0.668 | `props_weapons/glb/IPK_Wpn_Arrows_Spent.glb` | Kurukshetra ground dressing: 14 spent arrows stuck in the earth at battle angles over 1... |
| IPK_Wpn_Bow_Bamboo | 2,052 | 0.043 x 0.246 x 1.649 | `props_weapons/glb/IPK_Wpn_Bow_Bamboo.glb` | Plain bamboo self-bow, 1.6 m, D-shaped, node rings, sinew-wrapped grip, horn nocks. For... |
| IPK_Wpn_Bow_Composite | 4,028 | 0.053 x 0.219 x 1.609 | `props_weapons/glb/IPK_Wpn_Bow_Composite.glb` | Soldier's composite recurve, 1.6 m, red-lacquered horn-and-sinew with brass bands. Army... |
| IPK_Wpn_Bow_Composite_Broken | 3,644 | 1.605 x 0.798 x 0.053 | `props_weapons/glb/IPK_Wpn_Bow_Composite_Broken.glb` | Red-lacquer composite bow snapped in two, string cut and curled, lying on the ground. F... |
| IPK_Wpn_Bow_Gandiva | 4,628 | 0.061 x 0.261 x 2.182 | `props_weapons/glb/IPK_Wpn_Bow_Gandiva.glb` | Arjuna's Gandiva: 2.1 m strung recurve, dark horn limbs, gold bindings and lotus-bud ti... |
| IPK_Wpn_Bow_Sharanga | 4,780 | 0.061 x 0.261 x 2.19 | `props_weapons/glb/IPK_Wpn_Bow_Sharanga.glb` | Krishna's Sharanga bow, 2.1 m strung recurve: deep blue enamel limbs, heavy gold bindin... |
| IPK_Wpn_Bow_Vijaya | 5,936 | 0.131 x 0.265 x 2.112 | `props_weapons/glb/IPK_Wpn_Bow_Vijaya.glb` | Karna's Vijaya: 2.0 m strung recurve in black enamel and gold, rayed sun discs (geometr... |
| IPK_Wpn_Bow_Vijaya_Broken | 5,600 | 1.866 x 0.789 x 0.131 | `props_weapons/glb/IPK_Wpn_Bow_Vijaya_Broken.glb` | Black-and-gold bow (Vijaya build) snapped below the grip, string cut, lying on the grou... |
| IPK_Wpn_Chakra_Battle | 3,840 | 0.304 x 0.048 x 0.304 | `props_weapons/glb/IPK_Wpn_Chakra_Battle.glb` | Battle chakra, 0.3 m: iron spoked discus with 24 saw teeth and a brass hub. Army throwi... |
| IPK_Wpn_Chakra_Sudarshana | 9,240 | 0.41 x 0.061 x 0.41 | `props_weapons/glb/IPK_Wpn_Chakra_Sudarshana.glb` | Sudarshana chakra, 0.41 m: gold discus with a 54-tooth serrated blade rim, twelve turne... |
| IPK_Wpn_Chakram_Ring | 2,016 | 0.28 x 0.009 x 0.28 | `props_weapons/glb/IPK_Wpn_Chakram_Ring.glb` | Chakram: flat steel throwing ring, 0.28 m, sharpened outer edge, brass inner bead. |
| IPK_Wpn_Debris_Kurukshetra | 30,314 | 2.711 x 1.795 x 0.303 | `props_weapons/glb/IPK_Wpn_Debris_Kurukshetra.glb` | Kurukshetra aftermath patch, about 2.6 x 1.8 m: a hide dhal face-up and a bronze dhal f... |
| IPK_Wpn_Dhal_Bronze | 8,836 | 0.558 x 0.117 x 0.558 | `props_weapons/glb/IPK_Wpn_Dhal_Bronze.glb` | Bronze dhal, 0.56 m: four gold bosses, a rayed gold sun boss, raised concentric rings, ... |
| IPK_Wpn_Dhal_Cane | 11,236 | 0.498 x 0.1 x 0.498 | `props_weapons/glb/IPK_Wpn_Dhal_Cane.glb` | Woven cane dhal, 0.5 m, rope bindings and small iron bosses. Foot soldiers and forest f... |
| IPK_Wpn_Dhal_Hide | 5,188 | 0.518 x 0.111 x 0.518 | `props_weapons/glb/IPK_Wpn_Dhal_Hide.glb` | Dhal of dark buffalo hide, 0.52 m, four brass bosses and a brass rim; hand loops and pa... |
| IPK_Wpn_Dhal_Royal | 9,340 | 0.602 x 0.131 x 0.602 | `props_weapons/glb/IPK_Wpn_Dhal_Royal.glb` | Royal dhal, 0.6 m: black enamel with carved gold rings, rim, lotus centre, four gold bo... |
| IPK_Wpn_Gada_Bhima | 9,052 | 0.475 x 0.475 x 1.72 | `props_weapons/glb/IPK_Wpn_Gada_Bhima.glb` | Bhima's gada, 1.65 m: huge plain iron head with eight bronze-toned raised ribs, iron sh... |
| IPK_Wpn_Gada_Bronze | 6,968 | 0.291 x 0.291 x 1.47 | `props_weapons/glb/IPK_Wpn_Gada_Bronze.glb` | Generic warrior's gada, 1.3 m: ribbed bronze head, teak shaft, brass collars. Army line... |
| IPK_Wpn_Gada_Duryodhana | 8,404 | 0.385 x 0.386 x 1.695 | `props_weapons/glb/IPK_Wpn_Gada_Duryodhana.glb` | Duryodhana's gada, 1.55 m: fluted gold head with a ruby-studded equator band, lotus-pet... |
| IPK_Wpn_Gada_Kaumodaki | 11,988 | 0.383 x 0.383 x 1.695 | `props_weapons/glb/IPK_Wpn_Gada_Kaumodaki.glb` | Krishna's Kaumodaki gada, 1.55 m: gold head with blue-enamel rib strips and a pearl-set... |
| IPK_Wpn_Gada_Training | 5,572 | 0.315 x 0.3 x 1.422 | `props_weapons/glb/IPK_Wpn_Gada_Training.glb` | Wooden training gada (practice mace for the gurukul / akhara), 1.3 m, sal wood with an ... |
| IPK_Wpn_Hala_Balarama | 2,064 | 0.591 x 0.06 x 1.741 | `props_weapons/glb/IPK_Wpn_Hala_Balarama.glb` | Balarama's hala (plough weapon), 1.75 m: teak staff with gold bands and a forward-angle... |
| IPK_Wpn_Khadga_Broad | 2,128 | 0.181 x 0.076 x 0.962 | `props_weapons/glb/IPK_Wpn_Khadga_Broad.glb` | Broad khadga, 0.95 m: straight double-edged blade widening to a rounded spoon tip, bras... |
| IPK_Wpn_Khadga_Curved | 1,920 | 0.171 x 0.076 x 1.007 | `props_weapons/glb/IPK_Wpn_Khadga_Curved.glb` | Gently curved khadga (nistrimsha), 1.0 m, bronze hilt; a period curve, not a later talwar. |
| IPK_Wpn_Khadga_Nandaka | 2,064 | 0.211 x 0.092 x 1.027 | `props_weapons/glb/IPK_Wpn_Khadga_Nandaka.glb` | Krishna's Nandaka sword, 1.0 m: straight pointed polished blade, wide gold hilt with a ... |
| IPK_Wpn_Khadga_Royal | 2,224 | 0.201 x 0.084 x 0.962 | `props_weapons/glb/IPK_Wpn_Khadga_Royal.glb` | Royal khadga: broad spoon-tipped blade with a gold hilt, red silk grip and ruby studs. ... |
| IPK_Wpn_Khadga_Straight | 1,920 | 0.161 x 0.076 x 1.027 | `props_weapons/glb/IPK_Wpn_Khadga_Straight.glb` | Soldier's straight pointed khadga, 1.0 m, dark iron hilt. |
| IPK_Wpn_Mudgara | 2,584 | 0.162 x 0.17 x 0.945 | `props_weapons/glb/IPK_Wpn_Mudgara.glb` | Mudgara war club, 0.94 m: swelling sal-wood club with iron rings and studs, rope grip. ... |
| IPK_Wpn_Parashu_Parashurama | 1,922 | 0.538 x 0.073 x 1.37 | `props_weapons/glb/IPK_Wpn_Parashu_Parashurama.glb` | Parashurama's parashu, 1.3 m: great crescent steel blade with a back spike, gold collar... |
| IPK_Wpn_Parashu_Soldier | 1,468 | 0.319 x 0.067 x 1.026 | `props_weapons/glb/IPK_Wpn_Parashu_Soldier.glb` | Soldier's battle axe, 1.0 m, iron crescent head, sal-wood haft. |
| IPK_Wpn_Pasha_Divine | 17,046 | 0.83 x 0.349 x 0.059 | `props_weapons/glb/IPK_Wpn_Pasha_Divine.glb` | Divine pasha (Varuna's / Yama's noose): gold and red-silk twisted cord, gold ring, five... |
| IPK_Wpn_Pasha_Rope | 16,446 | 0.825 x 0.343 x 0.059 | `props_weapons/glb/IPK_Wpn_Pasha_Rope.glb` | Pasha (noose / lasso) lying coiled on the ground: twisted two-strand rope coil, running... |
| IPK_Wpn_Quiver_ArjunaSteel | 9,096 | 0.177 x 0.177 x 0.951 | `props_weapons/glb/IPK_Wpn_Quiver_ArjunaSteel.glb` | Arjuna's quiver in the web-series armour colours: silver-steel body, gold lotus rim and... |
| IPK_Wpn_Quiver_Chariot_Sun | 10,324 | 0.284 x 0.224 x 1.068 | `props_weapons/glb/IPK_Wpn_Quiver_Chariot_Sun.glb` | Karna's chariot quiver: black-enamel box with gold straps and bands, rayed gold sun on ... |
| IPK_Wpn_Quiver_Chariot_Teak | 9,812 | 0.284 x 0.224 x 1.068 | `props_weapons/glb/IPK_Wpn_Quiver_Chariot_Teak.glb` | Chariot quiver (ratha tuna), 1.0 m with arrows: tapered teak box with brass straps, ban... |
| IPK_Wpn_Quiver_EnamelGold | 8,324 | 0.177 x 0.177 x 0.95 | `props_weapons/glb/IPK_Wpn_Quiver_EnamelGold.glb` | Karna's quiver: black enamel with gold lotus rim and bands, a rayed gold sun plaque, ru... |
| IPK_Wpn_Quiver_Leather | 6,332 | 0.143 x 0.154 x 0.896 | `props_weapons/glb/IPK_Wpn_Quiver_Leather.glb` | Plain soldier's rawhide quiver with cord bindings and 10 grey-fletched arrows. |
| IPK_Wpn_Quiver_LeatherGold | 9,096 | 0.177 x 0.177 x 0.951 | `props_weapons/glb/IPK_Wpn_Quiver_LeatherGold.glb` | Arjuna's inexhaustible quiver (akshaya tuni): tooled leather, gold lotus rim and bands ... |
| IPK_Wpn_Rack_Gada | 26,472 | 1.72 x 0.7 x 1.25 | `props_weapons/glb/IPK_Wpn_Rack_Gada.glb` | Heavy sal-wood gada rack: Bhima's gada on the low cradles, Duryodhana's and a bronze ga... |
| IPK_Wpn_Rack_Spears | 14,746 | 1.539 x 0.36 x 2.867 | `props_weapons/glb/IPK_Wpn_Rack_Spears.glb` | Sal-wood spear rack, 1.5 m wide: brass cups in the plinth and a notched top rail holdin... |
| IPK_Wpn_Sharashayya | 3,806 | 2.065 x 1.023 x 0.758 | `props_weapons/glb/IPK_Wpn_Sharashayya.glb` | Bhishma's sharashayya (bed of arrows), 1.9 x 0.6 m: 170 low-poly arrows driven into the... |
| IPK_Wpn_Spear_Kunta | 1,504 | 0.064 x 0.045 x 2.765 | `props_weapons/glb/IPK_Wpn_Spear_Kunta.glb` | Kunta lance, 2.8 m: long leaf blade on a teak shaft with brass collars and an iron butt... |
| IPK_Wpn_Spear_Kunta_Broken | 1,528 | 2.304 x 0.485 x 0.059 | `props_weapons/glb/IPK_Wpn_Spear_Kunta_Broken.glb` | Kunta lance snapped in two with a splintered break, both pieces lying on the ground. |
| IPK_Wpn_Spear_Shakti | 2,010 | 0.106 x 0.106 x 2.355 | `props_weapons/glb/IPK_Wpn_Spear_Shakti.glb` | Shakti spear, 2.3 m: wavy flame-shaped steel head on a gold socket, red tassel, red-lac... |
| IPK_Wpn_Spear_Tomara | 1,016 | 0.052 x 0.051 x 1.805 | `props_weapons/glb/IPK_Wpn_Spear_Tomara.glb` | Tomara javelin, 1.8 m: slim iron head, small brass bell, bamboo shaft. |
| IPK_Wpn_Spear_Vasavi | 2,146 | 0.124 x 0.106 x 2.515 | `props_weapons/glb/IPK_Wpn_Spear_Vasavi.glb` | Karna's Vasavi Shakti (Indra's spear), 2.5 m: large wavy flame blade all in gold, tripl... |
| IPK_Wpn_Stand_Bow | 14,508 | 2.182 x 0.532 x 1.33 | `props_weapons/glb/IPK_Wpn_Stand_Bow.glb` | Teak bow stand, 1.3 m wide x 1.33 m, three peg pairs holding the bamboo bow, Vijaya and... |
| IPK_Wpn_Stand_Bow_Empty | 1,892 | 1.3 x 0.532 x 1.33 | `props_weapons/glb/IPK_Wpn_Stand_Bow_Empty.glb` | The same teak bow stand without bows (pegs at 0.40, 0.72 and 1.04 m) for loading bows i... |
| IPK_Wpn_Stand_Swords | 21,656 | 1.138 x 0.571 x 1.31 | `props_weapons/glb/IPK_Wpn_Stand_Swords.glb` | Teak sword stand with backboard: straight, royal and curved khadgas on pegs, a bronze a... |
| IPK_Wpn_Trishul_Battle | 2,252 | 0.261 x 0.061 x 1.825 | `props_weapons/glb/IPK_Wpn_Trishul_Battle.glb` | Plain iron battle trishul, 1.8 m, sal-wood shaft. |
| IPK_Wpn_Trishul_Shiva | 3,064 | 0.303 x 0.114 x 1.825 | `props_weapons/glb/IPK_Wpn_Trishul_Shiva.glb` | Trishul, 1.85 m: steel trident with flame-curved side prongs, gold socket, a small dama... |
| IPK_Wpn_Vajra_Bronze | 7,032 | 0.102 x 0.102 x 0.34 | `props_weapons/glb/IPK_Wpn_Vajra_Bronze.glb` | Ritual / temple vajra in bronze, 0.34 m, eight prongs per end. Shrine and yajna dressing. |
| IPK_Wpn_Vajra_Indra | 4,888 | 0.07 x 0.07 x 0.3 | `props_weapons/glb/IPK_Wpn_Vajra_Indra.glb` | Indra's vajra, 0.30 m: gold, double-ended, four curved prongs per end closing on a cent... |

## Vehicles, regalia and targets (35)

| Asset | Tris | Size (m) | GLB | Notes |
|---|---:|---|---|---|
| IPK_Prop_Dundubhi | 4,396 | 1.235 x 1.235 x 1.088 | `props_vehicles/glb/IPK_Prop_Dundubhi.glb` | Dundubhi war drum: bronze kettle 1.15 m across with a hide head, leather V-lacing, on a... |
| IPK_Prop_RathaWheel_Broken | 4,874 | 1.839 x 1.748 x 0.417 | `props_vehicles/glb/IPK_Prop_RathaWheel_Broken.glb` | Shattered ratha wheel lying almost flat: a 55-degree arc of felloe and tyre gone, snapp... |
| IPK_Prop_RathaWheel_Spare | 5,440 | 1.728 x 0.4 x 1.728 | `props_vehicles/glb/IPK_Prop_RathaWheel_Spare.glb` | Spare royal ratha wheel (same as the rigged chariot's): 1.72 m, 16 black-enamel spokes,... |
| IPK_Prop_TackRack_Harness | 9,930 | 2.134 x 0.7 x 2.09 | `props_vehicles/glb/IPK_Prop_TackRack_Harness.glb` | Stable tack rack (teak, 1.9 m wide) holding one chariot horse's harness: bridle with re... |
| IPK_Prop_TempleCartWheel | 7,552 | 2.208 x 0.788 x 2.208 | `props_vehicles/glb/IPK_Prop_TempleCartWheel.glb` | Temple-cart (ratha yatra) wheel, 2.2 m, 0.34 m thick felloe, 16 turned spokes, brass ro... |
| IPK_Reg_Chamara | 5,838 | 0.282 x 0.284 x 1.253 | `props_vehicles/glb/IPK_Reg_Chamara.glb` | Chamara fly-whisk: white yak-tail plume on a turned gold handle with ruby bands, 1.2 m,... |
| IPK_Reg_Chhatra_Attendant | 5,428 | 1.48 x 1.48 x 3.04 | `props_vehicles/glb/IPK_Reg_Chhatra_Attendant.glb` | Smaller saffron attendant's parasol on a teak staff with brass fittings, 2.7 m. |
| IPK_Reg_Chhatra_Royal | 7,340 | 2.14 x 2.14 x 3.86 | `props_vehicles/glb/IPK_Reg_Chhatra_Royal.glb` | Royal chhatra: white silk umbrella 2.1 m across with 16 gold ribs, scalloped rim, doubl... |
| IPK_Reg_Chhatra_Tiered | 14,448 | 1.94 x 1.94 x 4.08 | `props_vehicles/glb/IPK_Reg_Chhatra_Tiered.glb` | Three-tiered state umbrella (emperor's coronation / court): white silk tiers with gold ... |
| IPK_Reg_Dhvaja_Arjuna | 6,364 | 2.065 x 0.7 x 6.22 | `props_vehicles/glb/IPK_Reg_Dhvaja_Arjuna.glb` | Arjuna's standard: deep green silk (#1F5A3C) with a crowned geometric gold ape-head bad... |
| IPK_Reg_Dhvaja_Bhishma | 4,728 | 2.164 x 0.7 x 6.62 | `props_vehicles/glb/IPK_Reg_Dhvaja_Bhishma.glb` | Bhishma's standard: white silk with a gold palmyra palm and five silver stars, silver p... |
| IPK_Reg_Dhvaja_Drona | 4,684 | 1.967 x 0.7 x 6.22 | `props_vehicles/glb/IPK_Reg_Dhvaja_Drona.glb` | Drona's standard: deep saffron silk with a gold kamandalu (water pot) on a stepped alta... |
| IPK_Reg_Dhvaja_Duryodhana | 6,644 | 2.065 x 0.7 x 6.22 | `props_vehicles/glb/IPK_Reg_Dhvaja_Duryodhana.glb` | Duryodhana's standard: crimson silk with a gold cobra (flat coil, rising neck, spread h... |
| IPK_Reg_Dhvaja_Karna | 4,036 | 2.065 x 0.7 x 6.22 | `props_vehicles/glb/IPK_Reg_Dhvaja_Karna.glb` | Karna's standard: saffron silk (#E9982A) with a gold sun disc and rays on both faces. R... |
| IPK_Reg_Dhvaja_Yudhishthira | 4,488 | 2.065 x 0.7 x 6.42 | `props_vehicles/glb/IPK_Reg_Dhvaja_Yudhishthira.glb` | Yudhishthira's standard: white silk with a gold crescent moon ringed by nine graha stud... |
| IPK_Tgt_ArcheryButt | 1,032 | 1.2 x 1.108 x 1.772 | `props_vehicles/glb/IPK_Tgt_ArcheryButt.glb` | Practice butt for the Kuru tournament grounds: straw bale target with an earth-red and ... |
| IPK_Tgt_Bird_Branch | 15,752 | 3.331 x 2.246 x 4.314 | `props_vehicles/glb/IPK_Tgt_Bird_Branch.glb` | Drona's tournament test: carved wooden kite painted cream and chestnut with black wing ... |
| IPK_Tgt_Swayamvara_Fish | 8,348 | 1.995 x 1.995 x 6.117 | `props_vehicles/glb/IPK_Tgt_Swayamvara_Fish.glb` | Draupadi's swayamvara target: carved gilded fish (black-enamel scale bands, enamel eyes... |
| IPK_Veh_Doli_Bridal | 19,762 | 1.27 x 4.18 x 2.22 | `props_vehicles/glb/IPK_Veh_Doli_Bridal.glb` | Bridal doli: open red-lacquer car 1.5 m long with gold balustrade, pink silk canopy wit... |
| IPK_Veh_Howdah_Royal | 6,798 | 1.55 x 1.877 x 2.63 | `props_vehicles/glb/IPK_Veh_Howdah_Royal.glb` | Royal elephant howdah: saddle-curved base, black-enamel walls with gold rosettes and a ... |
| IPK_Veh_Howdah_Silver | 6,798 | 1.55 x 1.877 x 2.63 | `props_vehicles/glb/IPK_Veh_Howdah_Silver.glb` | Silver and red-lacquer howdah with a white silk canopy (same generator). |
| IPK_Veh_Howdah_War | 10,956 | 1.54 x 2.432 x 3.04 | `props_vehicles/glb/IPK_Veh_Howdah_War.glb` | Fighting howdah for a war elephant: no canopy; black-enamel walls raised with bronze ar... |
| IPK_Veh_Palki_Royal | 16,558 | 1.474 x 4.88 x 3.39 | `props_vehicles/glb/IPK_Veh_Palki_Royal.glb` | Royal palki: enclosed teak cabin 2.2 m long with gold posts, enamel panels and rosettes... |
| IPK_Veh_Palki_Travel | 16,494 | 1.361 x 4.68 x 3.04 | `props_vehicles/glb/IPK_Veh_Palki_Travel.glb` | Everyday travel palki (same cabin generator): teak and wicker, cotton curtains, low lea... |
| IPK_Veh_Ratha_Arjuna | 31,744 | 2.99 x 6.482 x 7.124 | `props_vehicles/glb/IPK_Veh_Ratha_Arjuna.glb` | Arjuna's ratha (Kapidhvaja, Nandighosha): silver-steel wheels, posts and pole with gold... |
| IPK_Veh_Ratha_Bhishma | 35,612 | 3.055 x 6.482 x 7.324 | `props_vehicles/glb/IPK_Veh_Ratha_Bhishma.glb` | Bhishma's ratha: silver and ivory with gold rails and rosettes, ivory pole and spokes, ... |
| IPK_Veh_Ratha_Karna | 34,888 | 3.055 x 6.286 x 6.724 | `props_vehicles/glb/IPK_Veh_Ratha_Karna.glb` | Karna's ratha (Jaitra-style): gold with red-lacquer panels, gold-dark spokes, saffron b... |
| IPK_Veh_Ratha_Plain | 17,556 | 2.99 x 5.685 x 4.824 | `props_vehicles/glb/IPK_Veh_Ratha_Plain.glb` | Plain wooden ratha for rank-and-file warriors: sal wood, wicker side panels, 12-spoke w... |
| IPK_Veh_Ratha_Processional | 38,498 | 2.99 x 6.272 x 6.924 | `props_vehicles/glb/IPK_Veh_Ratha_Processional.glb` | Processional / coronation ratha (Yudhishthira's abhisheka, Krishna's peace mission): th... |
| IPK_Veh_Ratha_Royal | 28,316 | 2.99 x 6.272 x 6.724 | `props_vehicles/glb/IPK_Veh_Ratha_Royal.glb` | Royal war ratha: carved gold with black enamel, 16-spoke wheels (1.72 m) with iron tyre... |
| IPK_Veh_Ratha_Uttara | 23,416 | 2.99 x 5.778 x 5.524 | `props_vehicles/glb/IPK_Veh_Ratha_Uttara.glb` | Uttara's lighter chariot (Virata): open brass lattice car, red lacquer wheels (1.44 m),... |
| IPK_Veh_Shakata_Hooded | 9,460 | 2.2 x 4.905 x 2.001 | `props_vehicles/glb/IPK_Veh_Shakata_Hooded.glb` | Hooded bullock cart: 12-spoke wooden wheels (1.44 m), arched wicker hood on bamboo hoop... |
| IPK_Veh_Shakata_Open | 7,144 | 2.2 x 4.905 x 1.404 | `props_vehicles/glb/IPK_Veh_Shakata_Open.glb` | Bullock cart (shakata), open bed: solid three-plank wheels with iron tyres (1.32 m), ba... |
| IPK_Veh_Yuga_Plain2 | 4,112 | 1.598 x 0.474 x 0.499 | `props_vehicles/glb/IPK_Veh_Yuga_Plain2.glb` | Plain two-horse yoke for the wooden ratha or a supply chariot: sal-wood beam 1.5 m, two... |
| IPK_Veh_Yuga_Royal4 | 8,432 | 2.995 x 0.497 x 0.544 | `props_vehicles/glb/IPK_Veh_Yuga_Royal4.glb` | Royal four-horse yoke (yuga) as on the rigged rathas, unhitched and resting on its sadd... |

## Vessels and ritual (94)

| Asset | Tris | Size (m) | GLB | Notes |
|---|---:|---|---|---|
| IPK_Dice_Bolster_Blue | 2,280 | 0.898 x 0.231 x 0.231 | `props_vessels_ritual/glb/IPK_Dice_Bolster_Blue.glb` | Long blue silk bolster (0.8 m) with gold bands. |
| IPK_Dice_Bolster_Red | 2,280 | 0.718 x 0.211 x 0.211 | `props_vessels_ritual/glb/IPK_Dice_Bolster_Red.glb` | Masnad bolster (0.62 m), red silk, gathered ends, gold bands and tassels. |
| IPK_Dice_Chaupar_Cloth | 1,932 | 0.932 x 0.932 x 0.008 | `props_vessels_ritual/glb/IPK_Dice_Chaupar_Cloth.glb` | Chaupar cloth board (0.89 m cross): red silk, 3 x 8 squares per arm in saffron/green/co... |
| IPK_Dice_Chaupar_WithPieces | 6,924 | 0.932 x 0.932 x 0.043 | `props_vessels_ritual/glb/IPK_Dice_Chaupar_WithPieces.glb` | Chaupar cloth with sixteen turned gotis (red, green, blue, saffron) mid-game. |
| IPK_Dice_Cushion_Green | 1,928 | 0.732 x 0.732 x 0.11 | `props_vessels_ritual/glb/IPK_Dice_Cushion_Green.glb` | Square floor cushion, deep green silk (Pandava side), gold piping. |
| IPK_Dice_Cushion_Red | 1,928 | 0.732 x 0.732 x 0.11 | `props_vessels_ritual/glb/IPK_Dice_Cushion_Red.glb` | Square floor cushion (0.72 m), red silk with gold piping and corner tassels. |
| IPK_Dice_Cushion_Saffron | 1,928 | 0.732 x 0.732 x 0.11 | `props_vessels_ritual/glb/IPK_Dice_Cushion_Saffron.glb` | Square floor cushion, saffron silk with red piping. |
| IPK_Dice_GameTable_Dressed | 14,800 | 1.016 x 1.016 x 0.289 | `props_vessels_ritual/glb/IPK_Dice_GameTable_Dressed.glb` | Gaming table set for the dice game: chaupar cloth, sixteen pieces and three pasa dice. |
| IPK_Dice_GameTable_Low | 5,440 | 1.016 x 1.016 x 0.247 | `props_vessels_ritual/glb/IPK_Dice_GameTable_Low.glb` | Low gaming table (1.0 x 1.0 x 0.26 m): black enamel top, gold rim, gold inlay and studs... |
| IPK_Dice_Pasa_Set3 | 2,844 | 0.159 x 0.096 x 0.015 | `props_vessels_ritual/glb/IPK_Dice_Pasa_Set3.glb` | Three ivory pasa dice as thrown (different faces up). |
| IPK_Dice_Pasa_Shakuni | 3,612 | 0.159 x 0.097 x 0.016 | `props_vessels_ritual/glb/IPK_Dice_Pasa_Shakuni.glb` | Shakuni's dice: three bone pasa with gold end caps and rings. |
| IPK_Dice_Pasa_Single | 948 | 0.073 x 0.021 x 0.015 | `props_vessels_ritual/glb/IPK_Dice_Pasa_Single.glb` | One pasa die: elongated four-sided ivory/bone bar (72 x 14.5 mm), domed ends, black pip... |
| IPK_Dice_Seat_Gaddi | 8,760 | 1.16 x 0.86 x 0.346 | `props_vessels_ritual/glb/IPK_Dice_Seat_Gaddi.glb` | Royal floor seat: 1.1 x 0.8 m red gaddi on a white sheet, saffron back bolster and two ... |
| IPK_Dice_Seat_Gaddi_Green | 8,760 | 1.16 x 0.86 x 0.346 | `props_vessels_ritual/glb/IPK_Dice_Seat_Gaddi_Green.glb` | Floor seat in green with white bolsters (Pandava side of the dice hall). |
| IPK_Hh_ButterChurn | 12,848 | 0.376 x 0.574 x 1.29 | `props_vessels_ritual/glb/IPK_Hh_ButterChurn.glb` | Vrindavan butter churn: terracotta dahi pot of curd, mathani staff with star head, chur... |
| IPK_Hh_Chheenka_ButterPot | 9,580 | 0.262 x 0.261 x 1.005 | `props_vessels_ritual/glb/IPK_Hh_Chheenka_ButterPot.glb` | Chheenka rope sling from a ceiling hook cradling a cloth-covered butter pot (makhan mat... |
| IPK_Hh_GrainBasket_Empty | 17,796 | 0.548 x 0.549 x 0.315 | `props_vessels_ritual/glb/IPK_Hh_GrainBasket_Empty.glb` | Large empty woven cane basket (0.52 m dia, 0.31 m tall). |
| IPK_Hh_GrainBasket_Lentil | 20,628 | 0.328 x 0.329 x 0.137 | `props_vessels_ritual/glb/IPK_Hh_GrainBasket_Lentil.glb` | Small shallow woven basket of red lentils (masoor). |
| IPK_Hh_GrainBasket_Rice | 20,628 | 0.468 x 0.469 x 0.222 | `props_vessels_ritual/glb/IPK_Hh_GrainBasket_Rice.glb` | Round woven cane basket (0.45 m) heaped with rice; checker-weave relief, bound rim. |
| IPK_Hh_GrainBasket_Wheat | 20,628 | 0.388 x 0.389 x 0.253 | `props_vessels_ritual/glb/IPK_Hh_GrainBasket_Wheat.glb` | Taller woven basket heaped with wheat grain. |
| IPK_Hh_KhalBatta_Stone | 2,420 | 0.201 x 0.199 x 0.186 | `props_vessels_ritual/glb/IPK_Hh_KhalBatta_Stone.glb` | Stone khal-batta mortar and pestle (0.2 m dia) with ground turmeric inside. |
| IPK_Hh_Ulukhal_Damodara | 4,724 | 0.472 x 0.825 x 0.49 | `props_vessels_ritual/glb/IPK_Hh_Ulukhal_Damodara.glb` | Ulukhal mortar with a rope tied round its waist and trailing (Yashoda binds Krishna, Da... |
| IPK_Hh_Ulukhal_Musal | 4,560 | 0.435 x 0.598 x 1.687 | `props_vessels_ritual/glb/IPK_Hh_Ulukhal_Musal.glb` | Ulukhal wooden mortar (0.46 m, iron bands) with a 1.45 m musal pestle leaning in it. |
| IPK_Hh_Winnow_Soop | 6,700 | 0.514 x 0.466 x 0.154 | `props_vessels_ritual/glb/IPK_Hh_Winnow_Soop.glb` | Soop winnowing tray: woven cane scoop with a raised back wall, open front lip, bound ri... |
| IPK_Hh_Winnow_Soop_Rice | 8,212 | 0.514 x 0.466 x 0.16 | `props_vessels_ritual/glb/IPK_Hh_Winnow_Soop_Rice.glb` | Soop winnowing tray with a heap of rice. |
| IPK_Rit_AartiThali | 10,520 | 0.372 x 0.372 x 0.151 | `props_vessels_ritual/glb/IPK_Rit_AartiThali.glb` | Brass aarti thali (0.37 m): two lit diyas, small purna-kalash, marigold heaps, kumkum a... |
| IPK_Rit_Bansuri | 3,484 | 0.5 x 0.029 x 0.028 | `props_vessels_ritual/glb/IPK_Rit_Bansuri.glb` | Bamboo bansuri flute (0.5 m): embouchure + 6 finger holes, red silk and gold thread bin... |
| IPK_Rit_Bansuri_Tassel | 3,752 | 0.55 x 0.129 x 0.028 | `props_vessels_ritual/glb/IPK_Rit_Bansuri_Tassel.glb` | Krishna's bansuri: 0.55 m, saffron silk bindings and a hanging silk tassel with a gold ... |
| IPK_Rit_Conch_OnStand | 5,844 | 0.2 x 0.131 x 0.171 | `props_vessels_ritual/glb/IPK_Rit_Conch_OnStand.glb` | Water shankha (0.2 m conch, whorled spire, flared aperture lip) resting on a brass crad... |
| IPK_Rit_DhoopDani | 2,156 | 0.136 x 0.306 x 0.158 | `props_vessels_ritual/glb/IPK_Rit_DhoopDani.glb` | Dhoop dani censer: footed brass bowl with a scrolled strap handle, ash and glowing coals. |
| IPK_Rit_DiyaRow7 | 5,936 | 0.732 x 0.108 x 0.05 | `props_vessels_ritual/glb/IPK_Rit_DiyaRow7.glb` | Row of seven lit clay diyas (~0.75 m) for ledges, steps and ghats. |
| IPK_Rit_Diya_Clay | 848 | 0.092 x 0.073 x 0.05 | `props_vessels_ritual/glb/IPK_Rit_Diya_Clay.glb` | Hand-pinched terracotta diya with oil, cotton wick and emissive flame (~9 cm long). |
| IPK_Rit_Diya_Clay_Unlit | 528 | 0.087 x 0.073 x 0.025 | `props_vessels_ritual/glb/IPK_Rit_Diya_Clay_Unlit.glb` | Clay diya, unlit, with oil. |
| IPK_Rit_Garland_Hanging | 18,116 | 0.485 x 0.05 x 1.025 | `props_vessels_ritual/glb/IPK_Rit_Garland_Hanging.glb` | Hanging marigold garland (~1 m drop): orange and yellow marigolds with mango leaves, re... |
| IPK_Rit_Garland_Offering | 12,536 | 0.521 x 0.436 x 0.053 | `props_vessels_ritual/glb/IPK_Rit_Garland_Offering.glb` | Closed offering garland lying flat: marigold, rose and jasmine with leaves (~0.42 m). |
| IPK_Rit_Ghanta_Hand | 3,668 | 0.095 x 0.095 x 0.223 | `props_vessels_ritual/glb/IPK_Rit_Ghanta_Hand.glb` | Puja hand bell (ghanta), brass, 0.22 m: flared bell, knopped handle, wheel finial, clap... |
| IPK_Rit_Ghanta_Temple | 4,716 | 0.332 x 0.332 x 0.949 | `props_vessels_ritual/glb/IPK_Rit_Ghanta_Temple.glb` | Large bronze temple bell (0.32 m dia) hung on an iron chain, iron clapper rod. |
| IPK_Rit_GheePot | 3,952 | 0.344 x 0.224 x 0.147 | `props_vessels_ritual/glb/IPK_Rit_GheePot.glb` | Ajyasthali: brass ghee pot filled with ghee, a sruva resting across the rim. |
| IPK_Rit_HangingLamp | 11,656 | 0.236 x 0.247 x 0.989 | `props_vessels_ritual/glb/IPK_Rit_HangingLamp.glb` | Hanging lamp: five-spout brass dish on three chains joined at a hub, hook chain to a ce... |
| IPK_Rit_HavanKund_Brick_Lit | 16,664 | 0.996 x 0.996 x 0.605 | `props_vessels_ritual/glb/IPK_Rit_HavanKund_Brick_Lit.glb` | Vedic havan kund, 1.0 m square: three stepped brick tiers (mekhala) round a 0.44 m pit;... |
| IPK_Rit_HavanKund_Copper | 7,768 | 0.32 x 0.32 x 0.251 | `props_vessels_ritual/glb/IPK_Rit_HavanKund_Copper.glb` | Portable copper havan kund: inverted stepped pyramid on four feet, small lit fire (~0.3... |
| IPK_Rit_HavanKund_Large_Lit | 26,784 | 1.596 x 1.596 x 0.863 | `props_vessels_ritual/glb/IPK_Rit_HavanKund_Large_Lit.glb` | Large royal yajna altar (1.6 m, 0.36 m tall), brick, lit: for Rajasuya / Ashvamedha sce... |
| IPK_Rit_HavanKund_Stone_Unlit | 1,908 | 1.0 x 1.0 x 0.27 | `props_vessels_ritual/glb/IPK_Rit_HavanKund_Stone_Unlit.glb` | Havan kund in dressed Kuru sandstone, three tiers, unlit: ash bed and laid samidh sticks. |
| IPK_Rit_IncenseStand | 992 | 0.14 x 0.14 x 0.237 | `props_vessels_ritual/glb/IPK_Rit_IncenseStand.glb` | Agarbatti stand: lotus-edged brass dish, central holder, five incense sticks with glowi... |
| IPK_Rit_IronStylus | 264 | 0.208 x 0.012 x 0.012 | `props_vessels_ritual/glb/IPK_Rit_IronStylus.glb` | Iron writing stylus (lekhani), 0.21 m, needle nib, brass ferrule, knob end. |
| IPK_Rit_Kamandalu_Brass | 4,526 | 0.184 x 0.231 x 0.277 | `props_vessels_ritual/glb/IPK_Rit_Kamandalu_Brass.glb` | Brass kamandalu with spout and arched brass handle. |
| IPK_Rit_Kamandalu_Gourd | 4,726 | 0.185 x 0.231 x 0.277 | `props_vessels_ritual/glb/IPK_Rit_Kamandalu_Gourd.glb` | Rishi's kamandalu of dried gourd: round body, forward spout, rope handle arching over t... |
| IPK_Rit_KushaBundle | 908 | 0.501 x 0.107 x 0.036 | `props_vessels_ritual/glb/IPK_Rit_KushaBundle.glb` | Darbha / kusha grass bundle tied in the middle, ends splayed. |
| IPK_Rit_KushaMat | 1,460 | 0.632 x 0.68 x 0.011 | `props_vessels_ritual/glb/IPK_Rit_KushaMat.glb` | Kushasana: square seat mat of laid kusha grass stalks bound by five rope ties. |
| IPK_Rit_KuthuVilakku | 5,728 | 0.211 x 0.216 x 0.461 | `props_vessels_ritual/glb/IPK_Rit_KuthuVilakku.glb` | Kuthu vilakku table lamp (0.46 m), five-spout dish, five lit wicks, lotus finial. |
| IPK_Rit_Mukut_Morpankh | 2,924 | 0.244 x 0.22 x 0.425 | `props_vessels_ritual/glb/IPK_Rit_Mukut_Morpankh.glb` | Krishna's small gold head band with gems and a lotus plaque, a peacock feather tucked i... |
| IPK_Rit_Paduka_Royal | 1,872 | 0.242 x 0.27 x 0.076 | `props_vessels_ritual/glb/IPK_Rit_Paduka_Royal.glb` | Royal paduka pair in silver with gold toe knobs. |
| IPK_Rit_Paduka_Wood | 1,872 | 0.242 x 0.27 x 0.076 | `props_vessels_ritual/glb/IPK_Rit_Paduka_Wood.glb` | Pair of wooden paduka (toe-post sandals), teak with brass toe knobs (0.27 m). |
| IPK_Rit_PalmLeaf_Bundle | 3,744 | 0.569 x 0.122 x 0.087 | `props_vessels_ritual/glb/IPK_Rit_PalmLeaf_Bundle.glb` | Pothi: 60 palm leaves (0.46 x 0.045 m) between two teak boards, red cord through two ho... |
| IPK_Rit_PalmLeaf_Bundle_Thin | 2,376 | 0.569 x 0.122 x 0.053 | `props_vessels_ritual/glb/IPK_Rit_PalmLeaf_Bundle_Thin.glb` | Thin pothi, 22 leaves, same boards and cord. |
| IPK_Rit_PalmLeaf_Loose | 360 | 0.46 x 0.045 x 0.013 | `props_vessels_ritual/glb/IPK_Rit_PalmLeaf_Loose.glb` | Single loose palm leaf with a gentle curl and three faint ruling lines (no letters). |
| IPK_Rit_PalmLeaf_Open | 3,880 | 0.533 x 0.383 x 0.058 | `props_vessels_ritual/glb/IPK_Rit_PalmLeaf_Open.glb` | Untied manuscript: leaves on the bottom board, top board set aside, five leaves fanned ... |
| IPK_Rit_PeacockFeather | 1,060 | 0.178 x 0.931 x 0.016 | `props_vessels_ritual/glb/IPK_Rit_PeacockFeather.glb` | Single peacock tail feather (0.9 m): tapering quill, fringed green vane, gold/bronze/te... |
| IPK_Rit_PeacockFeather_Vase | 9,596 | 1.133 x 0.111 x 1.066 | `props_vessels_ritual/glb/IPK_Rit_PeacockFeather_Vase.glb` | Fan of seven peacock feathers standing in a small brass vase (~1 m). |
| IPK_Rit_Samai_Bronze_Five | 21,112 | 0.505 x 0.48 x 1.474 | `props_vessels_ritual/glb/IPK_Rit_Samai_Bronze_Five.glb` | Temple samai in dark bronze, 1.45 m, four tiers (10/8/6/5 wicks), lit. |
| IPK_Rit_Samai_Tall_Brass | 16,344 | 0.369 x 0.369 x 1.211 | `props_vessels_ritual/glb/IPK_Rit_Samai_Tall_Brass.glb` | Tall floor samai lamp (1.2 m), brass: domed foot, knopped stem, three petal dishes with... |
| IPK_Rit_Samai_Tall_Unlit | 10,264 | 0.289 x 0.289 x 0.948 | `props_vessels_ritual/glb/IPK_Rit_Samai_Tall_Unlit.glb` | Smaller 0.95 m samai, wicks out: oil dishes only. |
| IPK_Rit_SamidhBundle | 1,544 | 0.399 x 0.072 x 0.072 | `props_vessels_ritual/glb/IPK_Rit_SamidhBundle.glb` | Bundle of samidh twigs (fire sticks) tied with red thread. |
| IPK_Rit_Sruk | 704 | 0.744 x 0.09 x 0.059 | `props_vessels_ritual/glb/IPK_Rit_Sruk.glb` | Sruk (juhu) offering ladle: 0.7 m carved wooden handle, beak-spouted bowl for pouring g... |
| IPK_Rit_Sruva | 568 | 0.472 x 0.056 x 0.023 | `props_vessels_ritual/glb/IPK_Rit_Sruva.glb` | Sruva: smaller wooden ladle with a round cup (ghee in it), used to take ghee from the pot. |
| IPK_Rit_Vedi_Altar | 13,732 | 2.42 x 1.386 x 0.447 | `props_vessels_ritual/glb/IPK_Rit_Vedi_Altar.glb` | Vedi: waisted raised earthen yajna altar (2.4 x 1.4 m) with clay kerb, strewn kusha and... |
| IPK_Rit_WritingDesk_Dressed | 5,908 | 0.625 x 0.38 x 0.256 | `props_vessels_ritual/glb/IPK_Rit_WritingDesk_Dressed.glb` | Writing desk dressed for Vyasa / Ganesha: tied pothi, three open leaves, iron stylus, b... |
| IPK_Rit_WritingDesk_Low | 3,336 | 0.62 x 0.38 x 0.222 | `props_vessels_ritual/glb/IPK_Rit_WritingDesk_Low.glb` | Low chowki writing desk (0.62 x 0.38 x 0.22 m), turned legs, raised lip, lacquer-red ap... |
| IPK_Rit_WritingDesk_Slant | 468 | 0.56 x 0.375 x 0.209 | `props_vessels_ritual/glb/IPK_Rit_WritingDesk_Slant.glb` | Slanted writing board on a low base with a front ledge (0.56 x 0.38 x 0.2 m). |
| IPK_Rit_Yupa_Post | 1,744 | 0.6 x 0.6 x 3.2 | `props_vessels_ritual/glb/IPK_Rit_Yupa_Post.glb` | Yupa sacrificial post (3.3 m): octagonal tapering sal shaft on an earthen footing, chas... |
| IPK_Ves_Ghada_Brass | 10,752 | 0.316 x 0.316 x 0.32 | `props_vessels_ritual/glb/IPK_Ves_Ghada_Brass.glb` | Brass water ghada (gagar) for carrying water; polished. |
| IPK_Ves_Ghada_Copper | 11,328 | 0.316 x 0.316 x 0.32 | `props_vessels_ritual/glb/IPK_Ves_Ghada_Copper.glb` | Copper water ghada: flat foot, broad shoulder, tall flared neck; hammered surface, two ... |
| IPK_Ves_Jhari_Brass | 11,196 | 0.181 x 0.319 x 0.314 | `props_vessels_ritual/glb/IPK_Ves_Jhari_Brass.glb` | Jhari / gindi spouted water pitcher, brass, 0.31 m: footed round body, S-curved spout, ... |
| IPK_Ves_Jhari_Copper | 11,196 | 0.181 x 0.319 x 0.314 | `props_vessels_ritual/glb/IPK_Ves_Jhari_Copper.glb` | Copper jhari spouted pitcher (same form). |
| IPK_Ves_Kalash_Abhisheka_Brass | 12,874 | 0.71 x 0.679 x 0.783 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Abhisheka_Brass.glb` | Large abhisheka (coronation) kalash, ~0.56 m: fluted belly, beaded repousse bands, coco... |
| IPK_Ves_Kalash_Abhisheka_Copper | 10,560 | 0.524 x 0.524 x 0.557 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Abhisheka_Copper.glb` | Large fluted copper abhisheka kalash with beaded bands, open (for pouring scenes). |
| IPK_Ves_Kalash_Abhisheka_Gold | 12,574 | 0.71 x 0.679 x 0.783 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Abhisheka_Gold.glb` | Royal gold abhisheka kalash for Yudhishthira's coronation, 12 lobes, coconut and leaves. |
| IPK_Ves_Kalash_Plain_Brass | 4,800 | 0.21 x 0.21 x 0.232 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Plain_Brass.glb` | Plain puja kalash, polished brass: round belly, narrow neck, flared lip. Hollow. |
| IPK_Ves_Kalash_Plain_Copper | 4,800 | 0.21 x 0.21 x 0.232 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Plain_Copper.glb` | Plain kalash, copper (tamra) variant. |
| IPK_Ves_Kalash_Purna_Brass | 7,114 | 0.344 x 0.329 x 0.346 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Purna_Brass.glb` | Purna-kalash: brass kalash, ten mango leaves (two rings), husked coconut, red mauli thr... |
| IPK_Ves_Kalash_Purna_Copper | 6,814 | 0.344 x 0.329 x 0.346 | `props_vessels_ritual/glb/IPK_Ves_Kalash_Purna_Copper.glb` | Purna-kalash in copper with coconut, ten mango leaves and mauli thread. |
| IPK_Ves_Lota_Brass | 5,328 | 0.126 x 0.126 x 0.116 | `props_vessels_ritual/glb/IPK_Ves_Lota_Brass.glb` | Small brass lota (~0.115 m) for achamana and offerings. |
| IPK_Ves_Lota_Copper | 4,752 | 0.122 x 0.122 x 0.116 | `props_vessels_ritual/glb/IPK_Ves_Lota_Copper.glb` | Small copper lota. |
| IPK_Ves_Matka_BlackClay | 9,504 | 0.326 x 0.328 x 0.231 | `props_vessels_ritual/glb/IPK_Ves_Matka_BlackClay.glb` | Black burnished clay pot (handi form, wide mouth) with two incised shoulder lines. |
| IPK_Ves_Matka_Terracotta_A | 13,344 | 0.344 x 0.346 x 0.346 | `props_vessels_ritual/glb/IPK_Ves_Matka_Terracotta_A.glb` | Terracotta water matka (~0.34 m), round body, rolled rim, incised bands on the shoulder... |
| IPK_Ves_Matka_Terracotta_Painted | 11,952 | 0.348 x 0.348 x 0.387 | `props_vessels_ritual/glb/IPK_Ves_Matka_Terracotta_Painted.glb` | Terracotta matka with white lime-painted bands and a clay lid. |
| IPK_Ves_PotRing_Clay | 800 | 0.217 x 0.215 x 0.058 | `props_vessels_ritual/glb/IPK_Ves_PotRing_Clay.glb` | Turned terracotta ring stand for round-bottomed pots. |
| IPK_Ves_PotRing_Rope | 3,840 | 0.216 x 0.216 x 0.037 | `props_vessels_ritual/glb/IPK_Ves_PotRing_Rope.glb` | Coiled grass pot ring (indhoni) wound with rope, ~0.21 m: seats a round-bottomed matka. |
| IPK_Ves_PotTripod | 2,292 | 0.38 x 0.4 x 0.525 | `props_vessels_ritual/glb/IPK_Ves_PotTripod.glb` | Wooden tripod water-pot stand: three splayed sal-wood legs, top ring, brace ring, rope ... |
| IPK_Ves_PotTripod_WithMatka | 15,396 | 0.38 x 0.4 x 0.868 | `props_vessels_ritual/glb/IPK_Ves_PotTripod_WithMatka.glb` | Tripod stand with a lidded terracotta matka seated in its ring (set-dressing composite). |
| IPK_Ves_StorageJar_Large | 20,696 | 0.636 x 0.637 x 0.931 | `props_vessels_ritual/glb/IPK_Ves_StorageJar_Large.glb` | Large terracotta storage jar (~0.92 m) for grain/water, applied twisted-rope bands, thi... |
| IPK_Ves_StorageJar_Lidded | 16,092 | 0.509 x 0.509 x 0.784 | `props_vessels_ritual/glb/IPK_Ves_StorageJar_Lidded.glb` | Medium storage jar (~0.75 m) with a clay lid, one rope band and red ochre painted lines. |
| IPK_Ves_Thali_Dining | 3,504 | 0.471 x 0.366 x 0.106 | `props_vessels_ritual/glb/IPK_Ves_Thali_Dining.glb` | Brass bhojan thali (0.36 m) with three katori bowls and a tumbler, empty. |
| IPK_Ves_Thali_Dining_Served | 4,820 | 0.471 x 0.366 x 0.106 | `props_vessels_ritual/glb/IPK_Ves_Thali_Dining_Served.glb` | Served brass thali: rice mound, rotis, laddus, dal, curd and ghee katoris, tumbler (fea... |
