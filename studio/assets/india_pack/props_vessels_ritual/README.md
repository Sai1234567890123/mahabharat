# props_vessels_ritual — vessels, yajna and puja items, lamps, manuscripts, dice hall, household (Vrindavan)

Procedural `bpy` kit for the Mahabharata series (Task 2 India pack). 94 assets, each a single joined
mesh `SM_<Name>` exported as GLB with plain PBR palette materials (`M_<name>`, no image textures), plus a
check render (front | three-quarter | top) in `previews/`. Metres, Z up, base on Z = 0, front toward -Y,
pivot at the base centre. All shapes are our own procedural designs.

Total: 94 GLBs (about 18 MB), 672k triangles over the whole kit; props range from 264 tris (iron stylus)
to 26.8k (large lit havan kund). `kit_index.json` lists every asset (name, tris, size_m, glb, preview,
materials, notes, build_s).

## Rebuild

From this folder (needs `bpy==5.3.1`, Pillow, numpy; CPU only):

```
IPK_THREADS=1 python3 gen_kalash.py      # kalash family (7)
IPK_THREADS=1 python3 gen_pots.py        # matka, ghada, lota, storage jars, pot stands (13)
IPK_THREADS=1 python3 gen_havan.py       # havan kunds, sruk/sruva, ghee pot, kusha, samidh, yupa, vedi (12)
IPK_THREADS=1 python3 gen_lamps.py       # samai, kuthu vilakku, hanging lamp, diyas, aarti thali (9)
IPK_THREADS=1 python3 gen_manuscript.py  # palm-leaf manuscripts, stylus, writing desks (8)
IPK_THREADS=1 python3 gen_dice.py        # pasa dice, chaupar cloth, game table, cushions, bolsters, gaddi (14)
IPK_THREADS=1 python3 gen_misc.py        # conch stand, ghanta bells, dhoop, incense, garlands, kamandalu, paduka (11)
IPK_THREADS=1 python3 gen_extras.py      # jhari, baskets, soop, ulukhal, khal-batta, churn, chheenka, bansuri,
                                         # peacock feathers, mukut, dining thali (20)
```

Options: `python3 gen_x.py [out_dir] [--only NameA,NameB] [--no-render]`. Each run rewrites its GLBs,
previews and its rows in `kit_index.json` (rows are merged by name). One asset builds and renders in
about 6–15 s with one thread.

Shared code: `../lib/ipk.py` (kit library, read only) and `vrlib.py` (this folder: hollow turned vessels,
leaves, flames, marigolds, coconut, grooves, hand-thrown wobble, extra palette, and the emissive fix below).

## Assets

### Vessels

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| IPK_Ves_Ghada_Brass | 10,752 | 0.32/0.32/0.32 | gen_pots.py | Brass water ghada (gagar) for carrying water; polished. |
| IPK_Ves_Ghada_Copper | 11,328 | 0.32/0.32/0.32 | gen_pots.py | Copper water ghada: flat foot, broad shoulder, tall flared neck; hammered surface, two applied rings. |
| IPK_Ves_Jhari_Brass | 11,196 | 0.18/0.32/0.31 | gen_extras.py | Jhari / gindi spouted water pitcher, brass, 0.31 m: footed round body, S-curved spout, bud lid, loop handle. |
| IPK_Ves_Jhari_Copper | 11,196 | 0.18/0.32/0.31 | gen_extras.py | Copper jhari spouted pitcher (same form). |
| IPK_Ves_Kalash_Abhisheka_Brass | 12,874 | 0.71/0.68/0.78 | gen_kalash.py | Large abhisheka (coronation) kalash, ~0.56 m: fluted belly, beaded repousse bands, coconut and mango leaves. |
| IPK_Ves_Kalash_Abhisheka_Copper | 10,560 | 0.52/0.52/0.56 | gen_kalash.py | Large fluted copper abhisheka kalash with beaded bands, open (for pouring scenes). |
| IPK_Ves_Kalash_Abhisheka_Gold | 12,574 | 0.71/0.68/0.78 | gen_kalash.py | Royal gold abhisheka kalash for Yudhishthira's coronation, 12 lobes, coconut and leaves. |
| IPK_Ves_Kalash_Plain_Brass | 4,800 | 0.21/0.21/0.23 | gen_kalash.py | Plain puja kalash, polished brass: round belly, narrow neck, flared lip. Hollow. |
| IPK_Ves_Kalash_Plain_Copper | 4,800 | 0.21/0.21/0.23 | gen_kalash.py | Plain kalash, copper (tamra) variant. |
| IPK_Ves_Kalash_Purna_Brass | 7,114 | 0.34/0.33/0.35 | gen_kalash.py | Purna-kalash: brass kalash, ten mango leaves (two rings), husked coconut, red mauli thread, kumkum/turmeric dots. |
| IPK_Ves_Kalash_Purna_Copper | 6,814 | 0.34/0.33/0.35 | gen_kalash.py | Purna-kalash in copper with coconut, ten mango leaves and mauli thread. |
| IPK_Ves_Lota_Brass | 5,328 | 0.13/0.13/0.12 | gen_pots.py | Small brass lota (~0.115 m) for achamana and offerings. |
| IPK_Ves_Lota_Copper | 4,752 | 0.12/0.12/0.12 | gen_pots.py | Small copper lota. |
| IPK_Ves_Matka_BlackClay | 9,504 | 0.33/0.33/0.23 | gen_pots.py | Black burnished clay pot (handi form, wide mouth) with two incised shoulder lines. |
| IPK_Ves_Matka_Terracotta_A | 13,344 | 0.34/0.35/0.35 | gen_pots.py | Terracotta water matka (~0.34 m), round body, rolled rim, incised bands on the shoulder; hollow. |
| IPK_Ves_Matka_Terracotta_Painted | 11,952 | 0.35/0.35/0.39 | gen_pots.py | Terracotta matka with white lime-painted bands and a clay lid. |
| IPK_Ves_PotRing_Clay | 800 | 0.22/0.21/0.06 | gen_pots.py | Turned terracotta ring stand for round-bottomed pots. |
| IPK_Ves_PotRing_Rope | 3,840 | 0.22/0.22/0.04 | gen_pots.py | Coiled grass pot ring (indhoni) wound with rope, ~0.21 m: seats a round-bottomed matka. |
| IPK_Ves_PotTripod | 2,292 | 0.38/0.40/0.53 | gen_pots.py | Wooden tripod water-pot stand: three splayed sal-wood legs, top ring, brace ring, rope lashings (~0.53 m). |
| IPK_Ves_PotTripod_WithMatka | 15,396 | 0.38/0.40/0.87 | gen_pots.py | Tripod stand with a lidded terracotta matka seated in its ring (set-dressing composite). |
| IPK_Ves_StorageJar_Large | 20,696 | 0.64/0.64/0.93 | gen_pots.py | Large terracotta storage jar (~0.92 m) for grain/water, applied twisted-rope bands, thick rolled rim. |
| IPK_Ves_StorageJar_Lidded | 16,092 | 0.51/0.51/0.78 | gen_pots.py | Medium storage jar (~0.75 m) with a clay lid, one rope band and red ochre painted lines. |
| IPK_Ves_Thali_Dining | 3,504 | 0.47/0.37/0.11 | gen_extras.py | Brass bhojan thali (0.36 m) with three katori bowls and a tumbler, empty. |
| IPK_Ves_Thali_Dining_Served | 4,820 | 0.47/0.37/0.11 | gen_extras.py | Served brass thali: rice mound, rotis, laddus, dal, curd and ghee katoris, tumbler (feast scenes). |

### Ritual, lamps, manuscripts, puja

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| IPK_Rit_AartiThali | 10,520 | 0.37/0.37/0.15 | gen_lamps.py | Brass aarti thali (0.37 m): two lit diyas, small purna-kalash, marigold heaps, kumkum and turmeric bowls, rice. |
| IPK_Rit_Bansuri | 3,484 | 0.50/0.03/0.03 | gen_extras.py | Bamboo bansuri flute (0.5 m): embouchure + 6 finger holes, red silk and gold thread bindings. |
| IPK_Rit_Bansuri_Tassel | 3,752 | 0.55/0.13/0.03 | gen_extras.py | Krishna's bansuri: 0.55 m, saffron silk bindings and a hanging silk tassel with a gold bead. |
| IPK_Rit_Conch_OnStand | 5,844 | 0.20/0.13/0.17 | gen_misc.py | Water shankha (0.2 m conch, whorled spire, flared aperture lip) resting on a brass cradle stand. |
| IPK_Rit_DhoopDani | 2,156 | 0.14/0.31/0.16 | gen_misc.py | Dhoop dani censer: footed brass bowl with a scrolled strap handle, ash and glowing coals. |
| IPK_Rit_DiyaRow7 | 5,936 | 0.73/0.11/0.05 | gen_lamps.py | Row of seven lit clay diyas (~0.75 m) for ledges, steps and ghats. |
| IPK_Rit_Diya_Clay | 848 | 0.09/0.07/0.05 | gen_lamps.py | Hand-pinched terracotta diya with oil, cotton wick and emissive flame (~9 cm long). |
| IPK_Rit_Diya_Clay_Unlit | 528 | 0.09/0.07/0.03 | gen_lamps.py | Clay diya, unlit, with oil. |
| IPK_Rit_Garland_Hanging | 18,116 | 0.48/0.05/1.02 | gen_misc.py | Hanging marigold garland (~1 m drop): orange and yellow marigolds with mango leaves, red tassel. |
| IPK_Rit_Garland_Offering | 12,536 | 0.52/0.44/0.05 | gen_misc.py | Closed offering garland lying flat: marigold, rose and jasmine with leaves (~0.42 m). |
| IPK_Rit_Ghanta_Hand | 3,668 | 0.10/0.10/0.22 | gen_misc.py | Puja hand bell (ghanta), brass, 0.22 m: flared bell, knopped handle, wheel finial, clapper. |
| IPK_Rit_Ghanta_Temple | 4,716 | 0.33/0.33/0.95 | gen_misc.py | Large bronze temple bell (0.32 m dia) hung on an iron chain, iron clapper rod. |
| IPK_Rit_GheePot | 3,952 | 0.34/0.22/0.15 | gen_havan.py | Ajyasthali: brass ghee pot filled with ghee, a sruva resting across the rim. |
| IPK_Rit_HangingLamp | 11,656 | 0.24/0.25/0.99 | gen_lamps.py | Hanging lamp: five-spout brass dish on three chains joined at a hub, hook chain to a ceiling hook (~1 m drop). |
| IPK_Rit_HavanKund_Brick_Lit | 16,664 | 1.00/1.00/0.60 | gen_havan.py | Vedic havan kund, 1.0 m square: three stepped brick tiers (mekhala) round a 0.44 m pit; ash bed, samidh crib, emissive embers and flame tongues. |
| IPK_Rit_HavanKund_Copper | 7,768 | 0.32/0.32/0.25 | gen_havan.py | Portable copper havan kund: inverted stepped pyramid on four feet, small lit fire (~0.36 m incl. flames). |
| IPK_Rit_HavanKund_Large_Lit | 26,784 | 1.60/1.60/0.86 | gen_havan.py | Large royal yajna altar (1.6 m, 0.36 m tall), brick, lit: for Rajasuya / Ashvamedha scenes. |
| IPK_Rit_HavanKund_Stone_Unlit | 1,908 | 1.00/1.00/0.27 | gen_havan.py | Havan kund in dressed Kuru sandstone, three tiers, unlit: ash bed and laid samidh sticks. |
| IPK_Rit_IncenseStand | 992 | 0.14/0.14/0.24 | gen_misc.py | Agarbatti stand: lotus-edged brass dish, central holder, five incense sticks with glowing tips. |
| IPK_Rit_IronStylus | 264 | 0.21/0.01/0.01 | gen_manuscript.py | Iron writing stylus (lekhani), 0.21 m, needle nib, brass ferrule, knob end. |
| IPK_Rit_Kamandalu_Brass | 4,526 | 0.18/0.23/0.28 | gen_misc.py | Brass kamandalu with spout and arched brass handle. |
| IPK_Rit_Kamandalu_Gourd | 4,726 | 0.18/0.23/0.28 | gen_misc.py | Rishi's kamandalu of dried gourd: round body, forward spout, rope handle arching over the mouth. |
| IPK_Rit_KushaBundle | 908 | 0.50/0.11/0.04 | gen_havan.py | Darbha / kusha grass bundle tied in the middle, ends splayed. |
| IPK_Rit_KushaMat | 1,460 | 0.63/0.68/0.01 | gen_havan.py | Kushasana: square seat mat of laid kusha grass stalks bound by five rope ties. |
| IPK_Rit_KuthuVilakku | 5,728 | 0.21/0.22/0.46 | gen_lamps.py | Kuthu vilakku table lamp (0.46 m), five-spout dish, five lit wicks, lotus finial. |
| IPK_Rit_Mukut_Morpankh | 2,924 | 0.24/0.22/0.42 | gen_extras.py | Krishna's small gold head band with gems and a lotus plaque, a peacock feather tucked in at the front. |
| IPK_Rit_Paduka_Royal | 1,872 | 0.24/0.27/0.08 | gen_misc.py | Royal paduka pair in silver with gold toe knobs. |
| IPK_Rit_Paduka_Wood | 1,872 | 0.24/0.27/0.08 | gen_misc.py | Pair of wooden paduka (toe-post sandals), teak with brass toe knobs (0.27 m). |
| IPK_Rit_PalmLeaf_Bundle | 3,744 | 0.57/0.12/0.09 | gen_manuscript.py | Pothi: 60 palm leaves (0.46 x 0.045 m) between two teak boards, red cord through two holes, wound round, tail with a bone peg. |
| IPK_Rit_PalmLeaf_Bundle_Thin | 2,376 | 0.57/0.12/0.05 | gen_manuscript.py | Thin pothi, 22 leaves, same boards and cord. |
| IPK_Rit_PalmLeaf_Loose | 360 | 0.46/0.04/0.01 | gen_manuscript.py | Single loose palm leaf with a gentle curl and three faint ruling lines (no letters). |
| IPK_Rit_PalmLeaf_Open | 3,880 | 0.53/0.38/0.06 | gen_manuscript.py | Untied manuscript: leaves on the bottom board, top board set aside, five leaves fanned out, cord coiled. |
| IPK_Rit_PeacockFeather | 1,060 | 0.18/0.93/0.02 | gen_extras.py | Single peacock tail feather (0.9 m): tapering quill, fringed green vane, gold/bronze/teal/blue eye. |
| IPK_Rit_PeacockFeather_Vase | 9,596 | 1.13/0.11/1.07 | gen_extras.py | Fan of seven peacock feathers standing in a small brass vase (~1 m). |
| IPK_Rit_Samai_Bronze_Five | 21,112 | 0.51/0.48/1.47 | gen_lamps.py | Temple samai in dark bronze, 1.45 m, four tiers (10/8/6/5 wicks), lit. |
| IPK_Rit_Samai_Tall_Brass | 16,344 | 0.37/0.37/1.21 | gen_lamps.py | Tall floor samai lamp (1.2 m), brass: domed foot, knopped stem, three petal dishes with 8/6/5 lit wicks (emissive teardrop flames), lotus-bud finial. |
| IPK_Rit_Samai_Tall_Unlit | 10,264 | 0.29/0.29/0.95 | gen_lamps.py | Smaller 0.95 m samai, wicks out: oil dishes only. |
| IPK_Rit_SamidhBundle | 1,544 | 0.40/0.07/0.07 | gen_havan.py | Bundle of samidh twigs (fire sticks) tied with red thread. |
| IPK_Rit_Sruk | 704 | 0.74/0.09/0.06 | gen_havan.py | Sruk (juhu) offering ladle: 0.7 m carved wooden handle, beak-spouted bowl for pouring ghee into the fire. |
| IPK_Rit_Sruva | 568 | 0.47/0.06/0.02 | gen_havan.py | Sruva: smaller wooden ladle with a round cup (ghee in it), used to take ghee from the pot. |
| IPK_Rit_Vedi_Altar | 13,732 | 2.42/1.39/0.45 | gen_havan.py | Vedi: waisted raised earthen yajna altar (2.4 x 1.4 m) with clay kerb, strewn kusha and a lit brick fire pit at the east end. |
| IPK_Rit_WritingDesk_Dressed | 5,908 | 0.62/0.38/0.26 | gen_manuscript.py | Writing desk dressed for Vyasa / Ganesha: tied pothi, three open leaves, iron stylus, black clay ink pot. |
| IPK_Rit_WritingDesk_Low | 3,336 | 0.62/0.38/0.22 | gen_manuscript.py | Low chowki writing desk (0.62 x 0.38 x 0.22 m), turned legs, raised lip, lacquer-red apron with gold studs. |
| IPK_Rit_WritingDesk_Slant | 468 | 0.56/0.38/0.21 | gen_manuscript.py | Slanted writing board on a low base with a front ledge (0.56 x 0.38 x 0.2 m). |
| IPK_Rit_Yupa_Post | 1,744 | 0.60/0.60/3.20 | gen_havan.py | Yupa sacrificial post (3.3 m): octagonal tapering sal shaft on an earthen footing, chashala ring capital, kusha girdle, red cloth band (Ashvamedha / yajna grounds). |

### Dice hall

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| IPK_Dice_Bolster_Blue | 2,280 | 0.90/0.23/0.23 | gen_dice.py | Long blue silk bolster (0.8 m) with gold bands. |
| IPK_Dice_Bolster_Red | 2,280 | 0.72/0.21/0.21 | gen_dice.py | Masnad bolster (0.62 m), red silk, gathered ends, gold bands and tassels. |
| IPK_Dice_Chaupar_Cloth | 1,932 | 0.93/0.93/0.01 | gen_dice.py | Chaupar cloth board (0.89 m cross): red silk, 3 x 8 squares per arm in saffron/green/cotton, blue castle squares with gold crosses, black-and-gold home, gold hem and tassels. Thin geometry, lies flat. |
| IPK_Dice_Chaupar_WithPieces | 6,924 | 0.93/0.93/0.04 | gen_dice.py | Chaupar cloth with sixteen turned gotis (red, green, blue, saffron) mid-game. |
| IPK_Dice_Cushion_Green | 1,928 | 0.73/0.73/0.11 | gen_dice.py | Square floor cushion, deep green silk (Pandava side), gold piping. |
| IPK_Dice_Cushion_Red | 1,928 | 0.73/0.73/0.11 | gen_dice.py | Square floor cushion (0.72 m), red silk with gold piping and corner tassels. |
| IPK_Dice_Cushion_Saffron | 1,928 | 0.73/0.73/0.11 | gen_dice.py | Square floor cushion, saffron silk with red piping. |
| IPK_Dice_GameTable_Dressed | 14,800 | 1.02/1.02/0.29 | gen_dice.py | Gaming table set for the dice game: chaupar cloth, sixteen pieces and three pasa dice. |
| IPK_Dice_GameTable_Low | 5,440 | 1.02/1.02/0.25 | gen_dice.py | Low gaming table (1.0 x 1.0 x 0.26 m): black enamel top, gold rim, gold inlay and studs, gold turned legs. |
| IPK_Dice_Pasa_Set3 | 2,844 | 0.16/0.10/0.01 | gen_dice.py | Three ivory pasa dice as thrown (different faces up). |
| IPK_Dice_Pasa_Shakuni | 3,612 | 0.16/0.10/0.02 | gen_dice.py | Shakuni's dice: three bone pasa with gold end caps and rings. |
| IPK_Dice_Pasa_Single | 948 | 0.07/0.02/0.01 | gen_dice.py | One pasa die: elongated four-sided ivory/bone bar (72 x 14.5 mm), domed ends, black pips 1-2-5-6. |
| IPK_Dice_Seat_Gaddi | 8,760 | 1.16/0.86/0.35 | gen_dice.py | Royal floor seat: 1.1 x 0.8 m red gaddi on a white sheet, saffron back bolster and two side bolsters. |
| IPK_Dice_Seat_Gaddi_Green | 8,760 | 1.16/0.86/0.35 | gen_dice.py | Floor seat in green with white bolsters (Pandava side of the dice hall). |

### Household / Vrindavan

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| IPK_Hh_ButterChurn | 12,848 | 0.38/0.57/1.29 | gen_extras.py | Vrindavan butter churn: terracotta dahi pot of curd, mathani staff with star head, churning rope, rope loop to a wooden post (1.29 m). |
| IPK_Hh_Chheenka_ButterPot | 9,580 | 0.26/0.26/1.00 | gen_extras.py | Chheenka rope sling from a ceiling hook cradling a cloth-covered butter pot (makhan matki), ~1 m drop. |
| IPK_Hh_GrainBasket_Empty | 17,796 | 0.55/0.55/0.32 | gen_extras.py | Large empty woven cane basket (0.52 m dia, 0.31 m tall). |
| IPK_Hh_GrainBasket_Lentil | 20,628 | 0.33/0.33/0.14 | gen_extras.py | Small shallow woven basket of red lentils (masoor). |
| IPK_Hh_GrainBasket_Rice | 20,628 | 0.47/0.47/0.22 | gen_extras.py | Round woven cane basket (0.45 m) heaped with rice; checker-weave relief, bound rim. |
| IPK_Hh_GrainBasket_Wheat | 20,628 | 0.39/0.39/0.25 | gen_extras.py | Taller woven basket heaped with wheat grain. |
| IPK_Hh_KhalBatta_Stone | 2,420 | 0.20/0.20/0.19 | gen_extras.py | Stone khal-batta mortar and pestle (0.2 m dia) with ground turmeric inside. |
| IPK_Hh_Ulukhal_Damodara | 4,724 | 0.47/0.82/0.49 | gen_extras.py | Ulukhal mortar with a rope tied round its waist and trailing (Yashoda binds Krishna, Damodara lila). |
| IPK_Hh_Ulukhal_Musal | 4,560 | 0.43/0.60/1.69 | gen_extras.py | Ulukhal wooden mortar (0.46 m, iron bands) with a 1.45 m musal pestle leaning in it. |
| IPK_Hh_Winnow_Soop | 6,700 | 0.51/0.47/0.15 | gen_extras.py | Soop winnowing tray: woven cane scoop with a raised back wall, open front lip, bound rim (0.5 m). |
| IPK_Hh_Winnow_Soop_Rice | 8,212 | 0.51/0.47/0.16 | gen_extras.py | Soop winnowing tray with a heap of rice. |

## Notes and known limits

- **Emissive look.** Flames, fire, embers use dark base colour + saturated emission (`vrlib.EMIT_FIX`,
  patched into `ipk.mat` for this folder only): fire 1.5, fire core 2.6, embers 1.2, ghee and lamp flames
  2.2. Stronger emission desaturates to pale peach under AgX, so these values keep the fire orange in the
  check renders; raise `Emission Strength` in the scene (or add a point light) for night shots. GLBs carry
  the strength through `KHR_materials_emissive_strength`.
- **No textures.** Weave, incised bands, beading, brick courses and grain are geometry; there is no painted
  detail (no manuscript script, no chaupar cloth embroidery beyond coloured squares). Fine for mid/background;
  hero close-ups would want a texture pass.
- **Static props.** Everything is a single joined mesh (no rig): the hanging lamp, temple bell and chheenka
  chains/ropes do not swing; the butter churn staff, ulukhal pestle and dice are not separate objects.
- **Flames** are solid teardrop meshes (single-sided where small); they are meant as emissive stand-ins, not
  as volumetric fire.
- **Peacock feather vanes** are thin single-sided fringe sheets (glTF `doubleSided`); the eye is stacked
  thin ovals.
- Thin parts (kusha blades, incense sticks, threads) are low-segment tubes, so they read at prop distance,
  not in macro shots.
- Garlands are strings of separate marigold heads (one joined mesh); hanging garland is in one vertical
  plane.
- The conch here is the puja water conch on a stand; the six named war conches are in the props builders'
  folders.
