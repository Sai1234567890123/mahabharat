# @agni · passport v2 (text lock candidate)

Agni, the god of fire, called Pavaka, Hutasana ("eater of the oblation") and "the smoke-bannered". In S2E08 he comes to Krishna and Arjuna at the Yamuna as a huge Brahmana, reveals himself, has Varuna arm them, and burns the Khandava forest in his full fire form. In S4E12 he is one of the four Lokapalas who court Damayanti. One body, three looks: own form (main descriptor), Brahmana disguise, fire form.

## Descriptor (paste verbatim, never shorten)

Agni, the god of fire, a very tall Indian god as tall as a sala tree, long-limbed and lean with height and breadth in just proportion, skin the colour of molten gold with a deep red-copper undertone and a soft satin sheen, a long narrow face with high cheekbones, eyes shaped like lotus petals with tawny amber irises, a long bright yellow beard tinged with green at the ends, thick tawny-red matted locks piled high on the head and falling behind the shoulders in heavy rope-like coils, a thin white sacred thread across the bare chest, a single gold torque at the neck, plain gold armlets, a red-orange silk dhoti with a smoke-grey border wrapped high, a long smoke-grey silk uttariya trailing from the shoulders like a banner of smoke, a ladle of dark wood in his right hand, barefoot; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow; fire and heat haze move around him, but his skin never glows.

## Signature items

- **The yellow-green beard.** Canon and unique in the cast: "his beard was bright yellow tinged with green" (B01 23947-23948). Nobody else may have a yellow or green beard.
- **Molten-gold skin, tawny lotus eyes, matted locks, sala-tree height.** Canon (B01 23946-23951). He is the tallest figure in every frame he shares with Krishna and Arjuna.
- **Smoke banner.** "The smoke-bannered Hutasana" (B01 24202-24203, 24206): the long smoke-grey uttariya is his banner; in the fire form it becomes a real column of smoke.
- **Seven flames** in the fire form only (B01 24277-24279).
- **Palette:** molten gold-copper skin `#C98236`, yellow-green beard `#C7C04A` to `#9DA23E`, tawny-red locks `#8A3A1E`, red-orange silk `#C2461E`, smoke grey `#7E7A76`. Energy (fire form and blaze shots): flame core `#FFE6A0`, flame rim `#FF7A1E`, ember `#C8321A`.
- **Silhouette:** the tallest, narrowest vertical in the cast, with a high pile of matted locks and a trailing smoke-grey banner.

## Tell

Hunger. He leans toward the forest when he speaks of it, and his eyes go to any flame in frame (a lamp, the altar). When pleased he laughs with his head back.

## Drift check

Yellow-green beard (never black or white), molten-gold-copper skin (not Surya's honey-yellow, not Kubera's pale gold), tawny lotus eyes, one head, two arms, no ram. Skin with a glow or emissive shader means a failed shot: the light is flame and haze around him, drawn in 2D.

## Costume (by stage of story)

| Stage | Episodes / shots | Look |
|---|---|---|
| Brahmana disguise | S2E08 E08-10-04 to E08-11-04, E08-12-02, E08-12-05, E08-12-06 | See Variants. After he says "Know that I am Agni" (B01 23973-23974) Ganguli gives no change of form until the fire, so he keeps the disguise build and rags through the gifts scene, with heat haze added. |
| Fire form | S2E08 E08-11-01 (painted card), E08-11-02, E08-13-01, E08-14-03, E08-15-02 | See Variants. |
| Own form (main descriptor) | S4E12 E12-03-03 to E12-06-01 | As descriptor. In the swayamvara hall he takes Nala's exact form (E12-05-03, use `@nala`); his marks then are no sweat, unblinking eyes, unfading garland, no dust, feet off the floor (B03 6057-6060). |

## Props and weapons (canon names)

- **Sruk,** a sacrificial ladle of dark wood (design; the "eater of the oblation" reads at once). Not in Ganguli.
- **The discus he gives Krishna:** "a discus with an iron pole attached to a hole in the centre", which returns to the hand (B01 24250-24259). Ganguli does not name it here; do not call it Sudarshana in this episode. A 2D fire-ring around an iron hub.
- **Gandiva, the two quivers and the ape-bannered car** are asked from Varuna by Agni (B01 24206-24235); Varuna hands them over, not Agni.

## Voice

Hindi VO casting note: a dry, crackling tenor-baritone in its forties, quick and hungry, with a rasp at the edges like burning wood; in disguise a polite, rather formal Brahmana voice; in the fire form the same voice with a roar under it ("with a roar like that of the clouds", B01 24281-24282). Pronunciation: Agni = "UG-nee"; Pavaka = "PAA-vuh-kuh"; Hutasana = "hoo-TAA-shuh-nuh"; Khandava = "KHAAN-duh-vuh"; Swetaki = "SHVAY-tuh-kee".

## Rig spec

- Height 206 cm (design for "tall Sala tree"; taller than Bhima at 198 cm). Build: long, lean, sinewy; just proportion; head-to-body 1:8.
- Rigify human metarig with face rig; Rhubarb `mouth_A` to `mouth_H` and `mouth_X`, `blink_L/R`, `brow_up/down_L/R`, `jaw_open`; long beard cards bound to jaw and chin bones so mouth shapes read through it.
- Hair: matted locks as 8 to 10 rope-like spline chains with a slow dynamic layer (heavy, not floaty). In the fire form the locks and beard are swapped for 2D flame cards that follow the same chains.
- Cloth sim: dhoti (silk, medium), uttariya as a long banner cloth with high drag so it streams like smoke; in disguise the rags use a rough cotton preset with torn edges.
- FX hooks: `heat_haze` volume parented to the spine; `fire_form` switch hides skin texture under a darker ember-brown base and turns on the seven-flame 2D emitter at the back.

## Age variants (form and disguise variants; gods do not age)

### Brahmana disguise (S2E08 sc10 to sc12), descriptor (paste verbatim)

Agni disguised as a wandering Brahmana, a very tall Indian man as tall as a sala tree, lean and long-limbed with height and breadth in just proportion, skin the colour of molten gold with a red-copper undertone and a soft satin sheen, a long narrow face, eyes shaped like lotus petals with tawny amber irises, a long bright yellow beard tinged with green, thick tawny-red matted locks piled high and falling behind the shoulders, a thin white sacred thread across the bare chest, dressed in faded rags of ash-grey cotton knotted at the waist and over one shoulder, a plain wooden staff, dusty bare feet, a faint heat haze trembling in the air around him; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow; he looks like the morning sun in splendour but his skin never glows.

Canon: B01 23945-23953 ("looked like a tall Sala tree", "complexion was like unto molten gold", "beard was bright yellow tinged with green", "Of matted locks and dressed in rags, he resembled the morning sun in splendour", "eyes like lotus-petals and of a tawny hue"). The staff is a design choice.

### Fire form (S2E08 sc11, sc13 to sc15), descriptor (paste verbatim)

Agni in his full fire form, the same very tall lean god with molten-gold-copper skin gone dark ember-brown at the edges, his matted locks and long yellow-green beard become streaming tongues of flame, tawny eyes burning, bare to the waist with the rags burnt away to a short smoke-grey wrap, seven great tongues of fire rising behind his shoulders like a fan, a column of black-grey smoke rising from his crown like a banner, heat shimmer and flying embers all round; painted 3D animated-series character with hand-drawn 2D flame on twos, crisp silhouette, soft painted shading, orange firelight key and cool blue shadow; only the flames, embers and smoke glow, never the skin.

Canon: "the illustrious god then put forth his most energetic form ... Surrounding it on all sides with his seven flames" (B01 24277-24279); "smoke-bannered" (24202). The seven tongues on his back are our way to carry the seven flames when he is a figure; in the extreme wide (E08-13-01) they become the seven-flame ring around the forest. The painted-card flashback (E08-11-01) shows him pale and sick after Swetaki's sacrifices: same figure with flames thin and grey (B01 24001-24133).

## Canon sources

Ganguli translation, `mahabharat-research/source/`:

- B01-adi.txt 23943-23953: the Brahmana at the Yamuna, molten-gold complexion, yellow-green beard, matted locks, rags, lotus-petal tawny eyes. 23965-23988: "Know that I am Agni!"; the Khandava request. 24001-24171: Swetaki's sacrifices, Agni's sickness, seven failed attempts, Brahma's counsel. 24202-24235: "the smoke-bannered Hutasana" calls Varuna; Gandiva, quivers, car. 24250-24259: the iron-hubbed discus for Krishna. 24277-24285: the full form and the seven flames. 24555-24565: Maya's escape.
- B03-vana.txt 5867-5891, 6052-6062: Agni among the Lokapalas at Damayanti's swayamvara and the gods' marks; 6081-6089: the eight boons, Agni's "own presence whenever Naishadha wished".
- Design choices (not in Ganguli): height in cm, the red-orange silk and smoke-grey uttariya of the own form, the ladle, the staff, the seven tongues drawn on his back, the torque.

## Canon warnings (TV and folk myths kept out)

- **Agni with two heads, seven tongues in his mouth, riding a ram** (later Puranic and temple iconography). Ganguli's Agni at Khandava is a single tall Brahmana with one face (B01 23946-23951); the seven flames ring the forest (24278). No ram on screen.
- **Krishna receives the Sudarshana at Khandava.** Ganguli: an unnamed discus "with an iron pole attached to a hole in the centre" (B01 24250-24251). Already logged in `s2e08_khandava/canon_check.md`.
- **Agni is the hero who spares the animals.** Ganguli says the reverse: Krishna and Arjuna stop creatures escaping (B01 24297-24303). Logged in S2E08; we show neither outcome.

## Period rules

Vedic-era material culture: undyed and dyed cotton and silk, draped, no stitched garments; gold only as torque and armlets. Fire is hand-drawn 2D on twos over 3D smoke volumes, never a photoreal fluid sim on the face. No gore or burning bodies in close frames (bible Never rules); creatures in the fire are shown only as distant silhouettes and sound.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
