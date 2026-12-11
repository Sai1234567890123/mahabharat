# @duryodhana · passport v2 (series, all seasons)

Duryodhana (also Suyodhana), eldest of Dhritarashtra and Gandhari's hundred sons, "born of a portion of Kali" (B01-adi.txt 8279-8282). Born from the divided ball of flesh on the same day as Bhima, braying like an ass while jackals howled (B01 13655-13670). Proud, generous to his friends (he crowns Karna), unable to bear another's prosperity. Appears from S1E04 to S6E22; key episodes S1E05, S2E06, S3E09 (Maya's hall), S3E10 (the dice), S5E16-E17, S6E22 (the mace duel at the lake).

Model matched: `model/front_v1.png` (front T-pose; read 2026-12-11). Kept from it: the tall pointed gold crown with a rayed halo and a red-gem lotus at the brow, the strong broad face with heavy upturned black moustache and clean chin, shoulder-length black hair, the red tilak, the sculpted gold cuirass with figural relief and pauldrons, the gem-set belt plaque, the uttariya hanging over the left shoulder, the heavy jewelled necklaces, broad gold bracers, and barefoot stance. Changed on purpose: the maroon cloth becomes a deeper wine-aubergine (maroon read too close to Krishna's crimson-gold), and the armour gold is pushed to a darker red-gold with black enamel inlay so that he never reads as Karna's bright yellow gold. The model's build (heavy, powerful, slightly shorter neck) is kept.

## Descriptor (paste verbatim, never shorten)

Duryodhana, Kaurava crown prince and king in his late thirties, warm medium-brown skin, a broad handsome face with a strong straight nose, heavy-lidded proud dark eyes and arched brows, a thick black moustache curled upward at the ends and a clean-shaven chin, black hair falling to the shoulders, a red tilak line on the forehead, a tall pointed crown of dark red-gold with a rayed halo and a ruby lotus at the brow, heavy gold earrings, powerful heavy-shouldered build with a deep chest and thick muscular thighs, a sculpted red-gold cuirass with black enamel inlay and raised elephant reliefs over chest and stomach, rounded red-gold pauldrons, wide jewelled red-gold bracers and armlets set with rubies and emeralds, layered pearl and gold necklaces with a ruby pendant, a gem-set red-gold belt plaque, a deep wine-aubergine silk uttariya falling from the left shoulder to the knee, a deep-pleated wine-aubergine silk dhoti with a broad red-gold border, barefoot, a heavy round-headed iron mace with fluted red-gold bands and a leather wrist-loop resting on his right shoulder, painted 3D look with soft brush texture on skin and cloth, warm gold key light and cool blue shadow, Vedic-era material culture only.

- **Signature items:** the upturned moustache; the round fluted iron mace banded in red-gold; the wine-aubergine uttariya over the left shoulder; the jewelled-elephant standard with a hundred bells.
- **Tell:** chin up, chest forward, slow head turn; he does not look at people who laugh at him (B02-sabha.txt 4589-4591). When wounded in pride he goes very still, then speaks too politely.
- **Palette:** wine-aubergine `#4A1E3A`, red-gold `#B9772F`, black enamel `#14110E`, ruby `#9B1B30` accents. No saffron, no crimson-red dhoti, no bright yellow gold.
- **Drift check:** upturned moustache with clean chin; wine-aubergine cloth (if it reads crimson or maroon-red, re-grade); round mace head (an eight-sided head is Bhima's); tall pointed crown; red-gold, not yellow-gold.

## Costume (by age/stage of story)

| Stage | Episodes | Costume |
|---|---|---|
| Boy prince | S1E04 end, S1E05 | See Age variants. Embraces Karna and has him crowned king of Anga (B01 16170, 16196, 16230). |
| Prince and plotter | S2E06-S3E09 | Main descriptor without the cuirass: bare chest with necklaces and the uttariya worn across both shoulders. |
| Maya's hall | S3E09 | Same court look; he draws up his dhoti at a crystal floor, falls into a real pool, strikes his head on a crystal door (B02 4578-4597). Rig needs a wet-cloth variant (dark, clinging, dripping) and the dry change of clothes the servants bring (B02 4587-4588). |
| Dice hall | S3E10 | Court look plus a heavier pearl necklace; bares his left thigh to Draupadi (B02 6998-7002): staging is a gesture of pulling the dhoti hem to the knee, shown from behind or in silhouette, never explicit. |
| War and the mace duel | S5E16-S6E22 | Main descriptor. At the lake he rises "shouldering his mace of iron" (B09-shalya.txt 4322-4329) and fights "with head-gear fastened on his head, and wearing an armour made of gold" (B09 7393-7395): for S6E22 swap the crown for a close red-gold war helmet with a short crest (design) and keep the cuirass. |

## Props and weapons (canon names)

- **Mace (gada):** "heavy mace that was endued with the strength of adamant and decked with gold ... mace of iron ... heavy mace made of iron and equipped with a sling" (B09-shalya.txt 4324-4329). Design lock: round head with vertical flutes, dark iron with red-gold bands, leather wrist-loop as the "sling", total length about 140 cm. Build as `india_pack: gada`, variant `gada_duryodhana`.
- **Standard:** "On the standard decked with gold, of king Duryodhana, was an elephant adorned with gems. Tinkling with the sound of a hundred bells" (B07-drona.txt 12926-12928).
- **Conch:** Ganguli names none for him in the Gita roll (B06-bhishma.txt 3478-3486 names Bhishma's blast and the Pandava conches); if he blows one, it is unnamed and plain (design).
- **Bow:** he fights with the bow as a car-warrior throughout B06-B09; a red-gold-tipped bow is a design choice, no named bow in Ganguli.

## Voice

Hindi VO casting note: male, late thirties, rich baritone with a polished courtly finish; confident, slightly mocking, pleasant until crossed, then clipped and cold. Pace measured; he enjoys his own sentences. Never a cackling villain.

Pronunciation: Duryodhana = door-YO-dha-na (dh aspirated); Suyodhana = soo-YO-dha-na; Kaurava = KOW-ra-va; Gandhari = gaan-DHAA-ree; Anga = UNG-ga; gada = ga-DAA.

## Rig spec

- Height 186 cm (design; Arjuna reference ~180 cm; shorter than Bhima's 198 cm, taller than his brothers). Build heavy-powerful, deep chest, thick thighs (canon: "thigh ... like unto the stem of a plantain tree or the trunk of an elephant", B02 6998-7000). Head-to-body 1:7.5.
- Rigify human metarig; extra bones: `crown` and `war_helmet` swap sockets, `uttariya` chain (6 bones), `prop.R` mace socket with two-hand IK target, `necklace` (2 jiggle bones).
- Face shape keys for Rhubarb visemes A-H + X with the same names as `../arjuna/model/rig/arjuna_hero_v1.visemes.json`; add `sneer_L`, `sneer_R`, `brow_raise`, `jaw_clench`, and corrective `moustache_smile` so the moustache rides up with a smile.
- Cloth sim: silk uttariya and dhoti (light, swingy); wet-cloth variant for Maya's hall (heavy, high friction, darker albedo). Hair: shoulder-length guides, light sim.

## Age variants

### Boy prince, tournament (S1E05, about 15; age is a design choice)

Young Duryodhana, Kaurava prince of about fifteen, the same age as Bhima, warm medium-brown skin, a broad handsome face with a strong nose, proud heavy-lidded dark eyes and a faint first moustache, black hair to the nape held by a small pointed red-gold diadem with a ruby, small gold ear studs, a strong thick-set young body, red-gold armlets and a red-gold belt, a wine-aubergine cotton dhoti girded high for the arena with a red-gold border, barefoot on the sand, a practice mace of dark wood with a round fluted iron head held across his body, chin raised, painted 3D look, warm gold key and cool blue shadow, Vedic-era material culture only.

## Canon sources (Ganguli)

- Portion of Kali: B01-adi.txt 8279-8282. Birth from the pots, same day as Bhima, braying and omens: B01 13655-13670; B01 14456-14458.
- Mace pupil, jealous of Bhima: B01 15836-15838. Tournament mace bout "like two single-peaked mountains": B01 16031-16034. Embraces Karna, makes him king of Anga: B01 16170, 16196, 16230.
- Maya's hall: crystal floor, falls into the pool, struck by a crystal door, Bhima, Arjuna and the twins laugh: B02-sabha.txt 4578-4597; his jealousy: B02 4655-4665; his retelling that Draupadi "accompanied by other females joined in the laughter": B02 5002-5006.
- Bares his left thigh to Draupadi: B02 6998-7002; Bhima's vow to break it: B02 7004-7007.
- Standard (gem elephant, hundred bells): B07-drona.txt 12926-12928.
- Rises from the lake with his iron mace: B09-shalya.txt 4322-4332. Armour made of gold and head-gear for the duel: B09 7392-7397; both duellists disciples of Balarama: B09 7404.
- Not in Ganguli (design choices): his face, moustache, height, the wine-aubergine and red-gold palette, the fluted mace head, the war helmet.

## Period rules

Vedic-era dress only: unstitched dhoti and uttariya, cuirass of beaten metal over leather (sculpted relief is acceptable as ceremonial armour), no Western plate, no cape, no boots, no stirrups or saddles on his horses. Thigh-baring and the thigh blow (S6E22) are staged with silhouette, cutaway and sound only, no gore, no injury close-up.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
