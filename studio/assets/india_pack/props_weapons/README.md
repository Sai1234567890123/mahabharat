# props_weapons: Mahabharata weapons, conches and armoury dressing

73 game/render-ready assets (553,846 triangles in all), built procedurally with Blender 5.3 `bpy`
on top of the kit library (`../lib/ipk.py`) and this folder's helper `wlib.py`. Every asset has a
GLB in `glb/`, a check render in `previews/` (three views tiled, 1080 x 360) and a row in
`kit_index.json` (name, tris, size, materials, notes). All designs are our own, in the bible's look
(carved gold with black enamel, warm metals, plain Principled materials; no image textures).
`overview.jpg` is a contact sheet of every asset's three-quarter view, in index order.

## Conventions

* Metres, Z up, front toward -Y, one joined mesh per asset named `SM_<asset>`, materials `M_<name>`
  (plain base colour / roughness / metallic values that survive GLB export).
* Hand-held long weapons (bows, arrows, gadas, swords, spears, trishuls, axes, ankusha, hala,
  mudgara) stand upright along +Z with the **pivot at the grip** (arrows: at the nock; vajra: at the
  centre of its grip), so they drop straight into a hand socket. Bows: limbs in the YZ plane, string
  toward +Y. Shields: face toward -Y, pivot at the hand loops.
* Conches, quivers, stands, racks and ground dressing rest on Z=0 with the pivot at the base centre.
  Conches lie on their back, aperture up, mouthpiece (apex) toward +X.
* Real-world scale (Gandiva 2.18 m strung, Bhima's gada 1.72 m, Panchajanya 0.41 m with fittings).

## How to rebuild

```
cd studio/assets/india_pack/props_weapons
export IPK_THREADS=1                 # Cycles threads for the check renders
python3 gen_bows.py                  # also: gen_arrows, gen_gadas, gen_discs, gen_blades,
python3 gen_conches.py               #       gen_tools, gen_named, gen_dressing, gen_debris
python3 gen_dressing.py --only IPK_Wpn_Rack_Gada      # one asset
python3 gen_tools.py /tmp/out --no-render             # elsewhere, GLB + index only
```

Each script takes `[out_dir] [--only A,B] [--no-render]` and updates `kit_index.json` in place
(rows are replaced by name). A full rebuild of all scripts takes about 15 to 20 minutes on one CPU thread
(about 10 s per asset including the three preview renders). `gen_named.py`, `gen_dressing.py` and
`gen_debris.py` reuse the other generators' builders, so a change to, say, the Gandiva profile in
`gen_bows.py` also flows into the bow stand and the broken bows when those scripts are re-run.

## What was built

### Bows

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Bow_Bamboo` | 2,052 | 0.04 x 0.25 x 1.65 | gen_bows.py | Plain bamboo self-bow, 1.6 m, D-shaped, node rings, sinew-wrapped grip, horn nocks. For foot soldiers, hunters and forest exile scenes. Pivot at the grip. |
| `IPK_Wpn_Bow_Composite` | 4,028 | 0.05 x 0.22 x 1.61 | gen_bows.py | Soldier's composite recurve, 1.6 m, red-lacquered horn-and-sinew with brass bands. Army-line archer bow. Pivot at the grip. |
| `IPK_Wpn_Bow_Composite_Broken` | 3,644 | 1.60 x 0.80 x 0.05 | gen_debris.py | Red-lacquer composite bow snapped in two, string cut and curled, lying on the ground. For the bow-cutting beats of the duel and for aftermath shots. |
| `IPK_Wpn_Bow_Gandiva` | 4,628 | 0.06 x 0.26 x 2.18 | gen_bows.py | Arjuna's Gandiva: 2.1 m strung recurve, dark horn limbs, gold bindings and lotus-bud tips, red silk grip, gold grip plate with green stones. Pivot at the grip, string toward +Y. |
| `IPK_Wpn_Bow_Sharanga` | 4,780 | 0.06 x 0.26 x 2.19 | gen_named.py | Krishna's Sharanga bow, 2.1 m strung recurve: deep blue enamel limbs, heavy gold bindings and lotus-bud tips, saffron silk grip, gold grip plate with pearls. Pivot at the grip. |
| `IPK_Wpn_Bow_Vijaya` | 5,936 | 0.13 x 0.27 x 2.11 | gen_bows.py | Karna's Vijaya: 2.0 m strung recurve in black enamel and gold, rayed sun discs (geometry) on the grip and both limbs. Pivot at the grip. |
| `IPK_Wpn_Bow_Vijaya_Broken` | 5,600 | 1.87 x 0.79 x 0.13 | gen_debris.py | Black-and-gold bow (Vijaya build) snapped below the grip, string cut, lying on the ground. Use only where the story calls for a royal bow broken. |

### Arrows and quivers

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Arrow_Anjalika` | 1,340 | 0.13 x 0.04 x 1.09 | gen_named.py | Arjuna's Anjalika arrow, 1.1 m: broad two-lobed steel head (the 'joined hands') on a gold neck, black shaft with gold bands, long white fletching. Nock at origin, head +Z. |
| `IPK_Wpn_Arrow_Ardhachandra` | 1,072 | 0.09 x 0.03 x 0.91 | gen_arrows.py | Ardhachandra (half-moon) arrow, 0.95 m: steel crescent blade with forward horns, reed shaft, white fletching. Nock at origin, head up (+Z). |
| `IPK_Wpn_Arrow_Barbed` | 694 | 0.04 x 0.03 x 0.95 | gen_arrows.py | Barbed (karni) arrow: leaf head with back-swept barbs, dark shield-cut fletching. |
| `IPK_Wpn_Arrow_Bundle` | 22,992 | 0.99 x 0.11 x 0.12 | gen_dressing.py | Supply bundle of 30 arrows (mixed heads) lying on the ground, tied with three rope bands. Chariot / supply-cart dressing. |
| `IPK_Wpn_Arrow_Gold` | 894 | 0.04 x 0.04 x 0.96 | gen_arrows.py | Royal / divine arrow: black-lacquer shaft with gold bands, gold leaf head and nock, long white heron (kankapatra) fletching. Use for astra close-ups. |
| `IPK_Wpn_Arrow_Nagastra` | 2,576 | 0.06 x 0.04 x 1.05 | gen_named.py | Karna's serpent arrow (nagastra / Ashvasena): cobra-hood head with ruby eyes and gold hood mark, a naga coiled four times down the black shaft, red fletching. Nock at origin, head +Z. |
| `IPK_Wpn_Arrow_Needle` | 538 | 0.03 x 0.03 x 0.97 | gen_arrows.py | Suchimukha (needle) arrow: square bodkin point for armour, grey fletching. |
| `IPK_Wpn_Arrow_Sheaf` | 10,288 | 0.10 x 0.11 x 0.98 | gen_arrows.py | Bundle of 13 mixed arrows tied with cord, nocks down, standing on Z=0. Armoury and chariot-deck dressing. |
| `IPK_Wpn_Arrows_Spent` | 4,388 | 1.66 x 1.37 x 0.67 | gen_dressing.py | Kurukshetra ground dressing: 14 spent arrows stuck in the earth at battle angles over 1.5 m, a third of them snapped. Geometry is clipped at Z=0 (place on terrain). |
| `IPK_Wpn_Quiver_ArjunaSteel` | 9,096 | 0.18 x 0.18 x 0.95 | gen_named.py | Arjuna's quiver in the web-series armour colours: silver-steel body, gold lotus rim and bands with green stones, green silk strap, 16 white-fletched arrows. |
| `IPK_Wpn_Quiver_Chariot_Sun` | 10,324 | 0.28 x 0.22 x 1.07 | gen_dressing.py | Karna's chariot quiver: black-enamel box with gold straps and bands, rayed gold sun on the front, rubies, 24 red-fletched arrows. |
| `IPK_Wpn_Quiver_Chariot_Teak` | 9,812 | 0.28 x 0.22 x 1.07 | gen_dressing.py | Chariot quiver (ratha tuna), 1.0 m with arrows: tapered teak box with brass straps, bands and lotus boss, iron mounting lugs and rings on the back (+Y), 24 arrows. Upright, base on Z=0; tilt and bolt it to the chariot side in the ratha set. |
| `IPK_Wpn_Quiver_EnamelGold` | 8,324 | 0.18 x 0.18 x 0.95 | gen_arrows.py | Karna's quiver: black enamel with gold lotus rim and bands, a rayed gold sun plaque, rubies, saffron strap and 14 red-fletched arrows. |
| `IPK_Wpn_Quiver_Leather` | 6,332 | 0.14 x 0.15 x 0.90 | gen_arrows.py | Plain soldier's rawhide quiver with cord bindings and 10 grey-fletched arrows. |
| `IPK_Wpn_Quiver_LeatherGold` | 9,096 | 0.18 x 0.18 x 0.95 | gen_arrows.py | Arjuna's inexhaustible quiver (akshaya tuni): tooled leather, gold lotus rim and bands with green stones, 16 white-fletched arrows. 0.95 m with arrows. |

### Gadas and clubs

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Gada_Bhima` | 9,052 | 0.47 x 0.47 x 1.72 | gen_gadas.py | Bhima's gada, 1.65 m: huge plain iron head with eight bronze-toned raised ribs, iron shaft, bronze collars and bands, leather grip. Pivot at the grip, head +Z. |
| `IPK_Wpn_Gada_Bronze` | 6,968 | 0.29 x 0.29 x 1.47 | gen_gadas.py | Generic warrior's gada, 1.3 m: ribbed bronze head, teak shaft, brass collars. Army lines and armoury dressing. |
| `IPK_Wpn_Gada_Duryodhana` | 8,404 | 0.39 x 0.39 x 1.70 | gen_gadas.py | Duryodhana's gada, 1.55 m: fluted gold head with a ruby-studded equator band, lotus-petal collar and crown, lotus-bud finial, black-enamel shaft with a gold spiral inlay, red silk grip. |
| `IPK_Wpn_Gada_Kaumodaki` | 11,988 | 0.38 x 0.38 x 1.70 | gen_named.py | Krishna's Kaumodaki gada, 1.55 m: gold head with blue-enamel rib strips and a pearl-set equator band, lotus collar and bud, blue-enamel shaft with gold spiral, saffron grip. |
| `IPK_Wpn_Gada_Training` | 5,572 | 0.32 x 0.30 x 1.42 | gen_gadas.py | Wooden training gada (practice mace for the gurukul / akhara), 1.3 m, sal wood with an iron band and rope grip. |
| `IPK_Wpn_Mudgara` | 2,584 | 0.16 x 0.17 x 0.94 | gen_tools.py | Mudgara war club, 0.94 m: swelling sal-wood club with iron rings and studs, rope grip. Pivot at the grip. |

### Discs and shields

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Chakra_Battle` | 3,840 | 0.30 x 0.05 x 0.30 | gen_discs.py | Battle chakra, 0.3 m: iron spoked discus with 24 saw teeth and a brass hub. Army throwing weapon. |
| `IPK_Wpn_Chakra_Sudarshana` | 9,240 | 0.41 x 0.06 x 0.41 | gen_discs.py | Sudarshana chakra, 0.41 m: gold discus with a 54-tooth serrated blade rim, twelve turned spokes, a ring of flame lobes, lotus hub with a ruby and emerald studs. Pivot at the centre, spin axis Y. |
| `IPK_Wpn_Chakram_Ring` | 2,016 | 0.28 x 0.01 x 0.28 | gen_discs.py | Chakram: flat steel throwing ring, 0.28 m, sharpened outer edge, brass inner bead. |
| `IPK_Wpn_Dhal_Bronze` | 8,836 | 0.56 x 0.12 x 0.56 | gen_discs.py | Bronze dhal, 0.56 m: four gold bosses, a rayed gold sun boss, raised concentric rings, gold rim. |
| `IPK_Wpn_Dhal_Cane` | 11,236 | 0.50 x 0.10 x 0.50 | gen_discs.py | Woven cane dhal, 0.5 m, rope bindings and small iron bosses. Foot soldiers and forest folk. |
| `IPK_Wpn_Dhal_Hide` | 5,188 | 0.52 x 0.11 x 0.52 | gen_discs.py | Dhal of dark buffalo hide, 0.52 m, four brass bosses and a brass rim; hand loops and pad on the back. Pivot at the grip, face toward -Y. |
| `IPK_Wpn_Dhal_Royal` | 9,340 | 0.60 x 0.13 x 0.60 | gen_discs.py | Royal dhal, 0.6 m: black enamel with carved gold rings, rim, lotus centre, four gold bosses and rubies. Kaurava princes, court armoury. |

### Swords, spears, trishuls, axes

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Hala_Balarama` | 2,064 | 0.59 x 0.06 x 1.74 | gen_tools.py | Balarama's hala (plough weapon), 1.75 m: teak staff with gold bands and a forward-angled beam ending in an iron ploughshare. Pivot at the grip, head +Z, share toward +X. |
| `IPK_Wpn_Khadga_Broad` | 2,128 | 0.18 x 0.08 x 0.96 | gen_blades.py | Broad khadga, 0.95 m: straight double-edged blade widening to a rounded spoon tip, brass disc-pommel hilt with bud quillons. Pivot at the grip. |
| `IPK_Wpn_Khadga_Curved` | 1,920 | 0.17 x 0.08 x 1.01 | gen_blades.py | Gently curved khadga (nistrimsha), 1.0 m, bronze hilt; a period curve, not a later talwar. |
| `IPK_Wpn_Khadga_Nandaka` | 2,064 | 0.21 x 0.09 x 1.03 | gen_named.py | Krishna's Nandaka sword, 1.0 m: straight pointed polished blade, wide gold hilt with a large disc pommel, blue-enamel grip and pearl studs. |
| `IPK_Wpn_Khadga_Royal` | 2,224 | 0.20 x 0.08 x 0.96 | gen_blades.py | Royal khadga: broad spoon-tipped blade with a gold hilt, red silk grip and ruby studs. Princes and court scenes. |
| `IPK_Wpn_Khadga_Straight` | 1,920 | 0.16 x 0.08 x 1.03 | gen_blades.py | Soldier's straight pointed khadga, 1.0 m, dark iron hilt. |
| `IPK_Wpn_Parashu_Parashurama` | 1,922 | 0.54 x 0.07 x 1.37 | gen_blades.py | Parashurama's parashu, 1.3 m: great crescent steel blade with a back spike, gold collars and ruby bosses, dark teak haft. Pivot at the grip. |
| `IPK_Wpn_Parashu_Soldier` | 1,468 | 0.32 x 0.07 x 1.03 | gen_blades.py | Soldier's battle axe, 1.0 m, iron crescent head, sal-wood haft. |
| `IPK_Wpn_Spear_Kunta` | 1,504 | 0.06 x 0.04 x 2.77 | gen_blades.py | Kunta lance, 2.8 m: long leaf blade on a teak shaft with brass collars and an iron butt spike. Infantry and chariot-side lance. |
| `IPK_Wpn_Spear_Kunta_Broken` | 1,528 | 2.30 x 0.48 x 0.06 | gen_debris.py | Kunta lance snapped in two with a splintered break, both pieces lying on the ground. |
| `IPK_Wpn_Spear_Shakti` | 2,010 | 0.11 x 0.11 x 2.35 | gen_blades.py | Shakti spear, 2.3 m: wavy flame-shaped steel head on a gold socket, red tassel, red-lacquer shaft. Karna's Vasavi Shakti stand-in. Pivot at the grip. |
| `IPK_Wpn_Spear_Tomara` | 1,016 | 0.05 x 0.05 x 1.80 | gen_blades.py | Tomara javelin, 1.8 m: slim iron head, small brass bell, bamboo shaft. |
| `IPK_Wpn_Spear_Vasavi` | 2,146 | 0.12 x 0.11 x 2.52 | gen_named.py | Karna's Vasavi Shakti (Indra's spear), 2.5 m: large wavy flame blade all in gold, triple gold collars, saffron tassel, black-enamel shaft. Pivot at the grip. |
| `IPK_Wpn_Trishul_Battle` | 2,252 | 0.26 x 0.06 x 1.82 | gen_blades.py | Plain iron battle trishul, 1.8 m, sal-wood shaft. |
| `IPK_Wpn_Trishul_Shiva` | 3,064 | 0.30 x 0.11 x 1.82 | gen_blades.py | Trishul, 1.85 m: steel trident with flame-curved side prongs, gold socket, a small damaru drum and saffron ribbons tied below the head. |

### Ankusha, pasha, vajra

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Ankusha_Mahout` | 2,566 | 0.11 x 0.07 x 0.77 | gen_tools.py | Working mahout's ankusha, 0.77 m: teak shaft, iron spike, hook and ferrules, rope grip. |
| `IPK_Wpn_Ankusha_Royal` | 3,206 | 0.11 x 0.07 x 0.77 | gen_tools.py | Royal elephant goad (ankusha), 0.77 m: ivory shaft with gold bands, lotus collar set with rubies, steel spike and recurved hook. Pivot at the grip, head +Z, hook toward +X. |
| `IPK_Wpn_Pasha_Divine` | 17,046 | 0.83 x 0.35 x 0.06 | gen_tools.py | Divine pasha (Varuna's / Yama's noose): gold and red-silk twisted cord, gold ring, five gold weights with rubies on the loop, red tassel. |
| `IPK_Wpn_Pasha_Rope` | 16,446 | 0.82 x 0.34 x 0.06 | gen_tools.py | Pasha (noose / lasso) lying coiled on the ground: twisted two-strand rope coil, running loop through an iron ring, tasselled tail. About 0.75 m across. |
| `IPK_Wpn_Vajra_Bronze` | 7,032 | 0.10 x 0.10 x 0.34 | gen_tools.py | Ritual / temple vajra in bronze, 0.34 m, eight prongs per end. Shrine and yajna dressing. |
| `IPK_Wpn_Vajra_Indra` | 4,888 | 0.07 x 0.07 x 0.30 | gen_tools.py | Indra's vajra, 0.30 m: gold, double-ended, four curved prongs per end closing on a central spike, lotus bulbs and makara knobs, ruby points. Pivot at the centre of the grip. |

### Conches (shankha)

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Shankha_Anantavijaya` | 13,580 | 0.38 x 0.17 x 0.15 | gen_conches.py | Yudhishthira's Anantavijaya, 0.35 m: slender, elegant, smooth white conch with three fine gold bands, gold mouthpiece and lip. |
| `IPK_Shankha_Dakshinavarti` | 13,252 | 0.26 x 0.14 x 0.13 | gen_conches.py | Dakshinavarti (right-turning, mirror-coiled) sacred conch, 0.24 m, gold-mounted with rubies; for shrine and treasury scenes. |
| `IPK_Shankha_Devadatta` | 14,560 | 0.36 x 0.21 x 0.18 | gen_conches.py | Arjuna's Devadatta, 0.33 m: pearl-white conch with silver mouthpiece, lip and bands set with blue lapis stones. |
| `IPK_Shankha_Manipushpaka` | 12,798 | 0.30 x 0.18 x 0.16 | gen_conches.py | Sahadeva's Manipushpaka ('jewel-flower'), 0.29 m: rose conch with gold mouthpiece, lip and band and three jewel flowers of rubies and pearls (pairs with Sughosha). |
| `IPK_Shankha_Panchajanya` | 17,056 | 0.41 x 0.24 x 0.21 | gen_conches.py | Krishna's Panchajanya, 0.38 m: large white coiled conch, gold mouthpiece and canal cap, gold lip, two gold bands following the body whorl set with rubies and emeralds. |
| `IPK_Shankha_Paundra` | 15,872 | 0.56 x 0.32 x 0.27 | gen_conches.py | Bhima's Paundra, 0.52 m: huge, heavy, rough-ribbed conch with big shoulder knobs and plain iron mouthpiece, canal cap and bands. |
| `IPK_Shankha_Stand_Cushion` | 14,320 | 0.34 x 0.34 x 0.19 | gen_dressing.py | Gold-mounted dakshinavarti conch on a red silk cushion on a brass plate. Treasury / coronation and court dressing. |
| `IPK_Shankha_Stand_Kurma` | 11,978 | 0.23 x 0.26 x 0.20 | gen_dressing.py | Temple conch resting on a brass kurma (tortoise) stand. Shrine / puja dressing. |
| `IPK_Shankha_Sughosha` | 13,326 | 0.30 x 0.18 x 0.16 | gen_conches.py | Nakula's Sughosha, 0.29 m: cream conch with silver mouthpiece, lip and a pearl-set silver band (pairs with Manipushpaka). |
| `IPK_Shankha_Temple` | 10,598 | 0.23 x 0.14 x 0.11 | gen_conches.py | Plain temple / household conch, 0.22 m, with a brass mouthpiece. Puja and court dressing. |

### Stands, racks and battlefield dressing

| Asset | Tris | Size x/y/z (m) | Script | Notes |
|---|---:|---|---|---|
| `IPK_Wpn_Debris_Kurukshetra` | 30,314 | 2.71 x 1.79 x 0.30 | gen_debris.py | Kurukshetra aftermath patch, about 2.6 x 1.8 m: a hide dhal face-up and a bronze dhal face-down, a dropped bronze gada and khadga, a snapped tomara and bamboo bow, six arrows (some snapped). |
| `IPK_Wpn_Rack_Gada` | 26,472 | 1.72 x 0.70 x 1.25 | gen_dressing.py | Heavy sal-wood gada rack: Bhima's gada on the low cradles, Duryodhana's and a bronze gada on the upper ones. Akhara / armoury dressing. |
| `IPK_Wpn_Rack_Spears` | 14,746 | 1.54 x 0.36 x 2.87 | gen_dressing.py | Sal-wood spear rack, 1.5 m wide: brass cups in the plinth and a notched top rail holding two kuntas, shakti, tomara, a battle trishul, Shiva's trishul and a parashu upright. |
| `IPK_Wpn_Sharashayya` | 3,806 | 2.06 x 1.02 x 0.76 | gen_debris.py | Bhishma's sharashayya (bed of arrows), 1.9 x 0.6 m: 170 low-poly arrows driven into the ground, fletched ends up forming a bed about 0.6 m high, with Arjuna's pillow of three gold-banded arrows at the head end (+X). No figure; clipped at Z=0. |
| `IPK_Wpn_Stand_Bow` | 14,508 | 2.18 x 0.53 x 1.33 | gen_dressing.py | Teak bow stand, 1.3 m wide x 1.33 m, three peg pairs holding the bamboo bow, Vijaya and Gandiva lying flat. Armoury / camp-tent dressing. |
| `IPK_Wpn_Stand_Bow_Empty` | 1,892 | 1.30 x 0.53 x 1.33 | gen_dressing.py | The same teak bow stand without bows (pegs at 0.40, 0.72 and 1.04 m) for loading bows in the scene. |
| `IPK_Wpn_Stand_Swords` | 21,656 | 1.14 x 0.57 x 1.31 | gen_dressing.py | Teak sword stand with backboard: straight, royal and curved khadgas on pegs, a bronze and a hide dhal leaning against the base. |

## The six named conches of the Gita

The shell is a true coiled surface (logarithmic-spiral whorls with a siphonal canal, shoulder knobs and
spiral cords; not a lathe), so each conch has a real spire, body whorl and aperture. They are told apart by
size, colour and fittings: **Panchajanya** (Krishna, largest white with gold mouthpiece, canal cap, lip
and two gem-set bands of rubies and emeralds), **Devadatta** (Arjuna, pearl-white with silver fittings and
lapis stones), **Paundra** (Bhima, huge 0.56 m rough-ribbed shell with big shoulder knobs and plain iron
fittings), **Anantavijaya** (Yudhishthira, slender smooth white with three fine gold bands),
**Sughosha** (Nakula, cream with silver and pearls) and **Manipushpaka** (Sahadeva, rose shell with gold
and three ruby-and-pearl jewel flowers). Sughosha and Manipushpaka are a deliberate pair (same build,
different colour and ornament). Two extra conches: a plain temple conch and a gold-mounted
dakshinavarti (mirror-coiled), plus two conch stands.

## Known limits

* Materials are flat values (no textures, no wood grain, no hammered-metal normal maps); the check
  renders add nothing either. Gold reads as polished; age and wear must come from look-dev.
* Conches: the aperture is the open end of the coiled tube with a thin solidified wall, so seen from the
  aperture side the canal groove shows as a long open lip rather than the narrow slit of a real
  *Turbinella*. Fine at hand-held and mid-shot distances; for extreme close-ups sculpt over the GLB.
* Bows are modelled strung (string as a straight mesh); there is no rig for drawing. The broken-bow props
  have their strings removed.
* Arrows are cheap (500 to 1,000 tris each) but bundles add up: `IPK_Wpn_Arrow_Bundle` (30 arrows) is
  about 23k tris and `IPK_Wpn_Debris_Kurukshetra` about 30k; for crowds instance `IPK_Wpn_Arrow_*` instead.
* `IPK_Wpn_Arrows_Spent` is clipped at Z=0 (open shafts at the cut); place it on flat ground or let the
  terrain cover the cuts.
* Racks and stands are single joined meshes; to pull a weapon off a rack, use the standalone asset.
* Sudarshana and the divine weapons carry no glow: the two-colour astra glow is a 2D/FX layer
  (bible, "Two-colour astra glow").
