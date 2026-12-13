# Born of Gods: The Charioteer's Son (Scene 05): shot cards (65 s, 11 shots)

Source: Ganguli, Adi Parva (mahabharat-research/source/B01-adi.txt) lines 13368-13372; Vana Parva (mahabharat-research/source/B03-vana.txt) lines 32380-32405, cited as 'B03 n-n'. Aspect 16:9 with 2.39:1 letterbox; subject inside the 9:16 centre band for Shorts.

Location: The Ganga at Champa in the morning: a bathing ghat of plain stone steps, reeds, a village above World GNG (Ganga riverbank (Yamuna landing is a re-dress)), UE level `/Game/Unbuilt/L_Ganga`.

Screen direction: Radha is LEFT on the steps facing right toward the river and Adhiratha RIGHT; the basket comes in drifting left to right, as it left the Aswa in sc04.

Rules: one action per shot; hook readable with the sound off in the first 3 s; no text in frame; no gore; no crowds in close shots; newborns only as cloth, light and water; the last shot holds its pose to the last frame.

Grade (S/A/B/C) sets how much hand work a shot gets; Route is 3d (built and animated) or ai (painted key frame driven by our own layout render, decision A); Canon gives the Ganguli lines and the verdict (see canon_check.md). Staging is the layout blockout: set, zone, pose (read by `_series_layout/blockout.py`).

- **I. The ghat:** S01 to S03
- **II. The box:** S04 to S07
- **III. Vasusena:** S08 to S11

| Shot | In | Dur | Grade | Beat | Characters | Camera | The one action | Sound | Route | Canon |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | 0:00 | 6 s | B | hook | @radha_suta, @adhiratha | Extreme wide, 24mm, slow pan right | Morning on the Ganga at Champa; a charioteer and his wife come down the steps to the river. | River (FS-251655), morning birds (FS-614404), distant cattle. | ai | B03 32380-32383 canon |
| S02 | 0:06 | 5 s | B | setup | @radha_suta | Medium, 50mm, locked | @radha_suta stands on the lowest step at the water, palms full of river water for her morning offering, and looks out over the river. | Water falling from her hands; bangles; the river. | 3d | B03 32382-32385 dramatised |
| S03 | 0:11 | 6 s | B | accident | none | Wide, 35mm, locked from the steps | A waxed box comes drifting along the current toward the steps. | The current; a far bird; the box tapping on a wave. | ai | B03 32385-32389 canon |
| S04 | 0:17 | 5 s | B | reaction | @radha_suta, @adhiratha | Two-shot, 50mm, locked, Radha left, Adhiratha right | @radha_suta points to the box and calls to her husband; @adhiratha turns to look. | Her call under the river; bangles. | 3d | B03 32389-32391 canon |
| S05 | 0:22 | 6 s | B | setup | @adhiratha, @karna | Wide, 35mm, slow pan right | @adhiratha hitches his dhoti, wades in to his knees and draws the box to the steps. | Wading (FS-623581), the box knocking on stone. | 3d | B03 32389-32392 dramatised |
| S06 | 0:28 | 6 s | B | setup | @radha_suta, @adhiratha, @karna | Two-shot, 50mm, locked | On the steps @adhiratha prises the waxed cover loose with the iron point of his goad while @radha_suta leans in. | Wax cracking, wicker creak, a held breath. | 3d | B03 32391-32392 canon |
| S07 | 0:34 | 6 s | S | payoff | @radha_suta, @adhiratha, @karna | Two-shot, 50mm, slow push-in | Gold light spills up from the open box over both their faces: inside is a boy like the morning sun, in golden mail and earrings. | A soft bell (FS-671260); the lullaby drone begins under. | 3d | B03 32392-32397 canon |
| S08 | 0:40 | 7 s | A | twist | @adhiratha, @karna | Medium, 50mm, locked | @adhiratha takes the infant on his lap and says the gods have sent him. | His voice warm and rough; the drone; the river. | 3d | B03 32397-32401 canon |
| S09 | 0:47 | 6 s | A | payoff | @radha_suta, @adhiratha, @karna | Two-shot, 50mm, locked, Radha left, Adhiratha right | @adhiratha gives the infant to @radha_suta. | Bangles, cloth, the drone. | 3d | B03 32401-32402 canon |
| S10 | 0:53 | 7 s | A | payoff | @radha_suta, @karna | Close-up, 85mm, locked | @radha_suta holds the child to her cheek and whispers the name they give him: Vasusena. | A lullaby hum under the drone, then quiet. | 3d | 13368-13372; B03 32402-32405 dramatised |
| S11 | 1:00 | 5 s | B | transition | @radha_suta, @adhiratha, @karna | Wide, 35mm, slow crane up | The three go up the ghat steps toward the village, the child's small gold light between them. | River, birds, the drone fades out. | 3d | B03 32402-32405; 13368-13370 canon |

Total: 65 s.

## Frames and staging

- **S01 `champa_ghat`** (establishing_wide, 24 mm, pan; GNG background; @radha_suta background, @adhiratha background): Painted morning river, wide and bright; a bathing ghat of plain stone steps at frame left of centre, reeds and palms, thatched roofs of a village above; two tiny figures descending the steps.
  - Route note: Establishing river, ghat and village plate from our UE layout render of L_Ganga (Wan 2.2, depth + first frame). Radha and Adhiratha are tiny 3D figures composited on top; no faces on the AI plate.
- **S02 `radha_at_the_water`** (medium, 50 mm, locked; GNG left; @radha_suta left): Medium of @radha_suta at frame left of centre on the lowest stone step facing right toward the river: undyed cotton with a faded indigo border drawn over her head, red lac and white shell bangles, water cupped in her palms; the bright river beyond.
- **S03 `the_box_on_the_current`** (water, 35 mm, locked; GNG water): Wide from the steps over the water: the waxed wicker box in its rich cover at the centre of frame, drifting left to right on the bright current toward the ghat, sun flashing on the wax.
  - Route note: Water plate only: Wan 2.2 water driven from our UE layout render of L_Ganga; the waxed box is a 3D element composited on top. The box is still sealed, so the child is not on screen and no character is on the AI plate.
- **S04 `radha_points`** (two_shot, 50 mm, locked; GNG two_shot; @radha_suta left, @adhiratha right): Two-shot on the steps: @radha_suta at frame left pointing out to the water, her bangles bright; @adhiratha at frame right in a faded indigo turban and work dhoti, turning toward where she points.
- **S05 `he_wades_in`** (wide, 35 mm, pan; GNG right; @adhiratha right, @karna water): Wide: @adhiratha at frame right of centre wading knee-deep, shawl off, reaching the box on the water and drawing it toward the steps at frame left; the river bright behind.
- **S06 `opened_with_tools`** (two_shot, 50 mm, locked; GNG two_shot; @radha_suta left, @adhiratha right (kneeling), @karna centre): Two-shot on the steps: @adhiratha kneeling at frame right working the waxed cover with the iron point of his goad, @radha_suta at frame left leaning in, the box between them at the centre, cover still on.
- **S07 `boy_like_morning_sun`** (two_shot, 50 mm, slow_push; GNG two_shot; @radha_suta left, @adhiratha right, @karna centre (infant down)): Two-shot low over the open box at the bottom centre: @radha_suta at frame left and @adhiratha at frame right lit from below by the soft 2D sun-gold aura of @karna (infant variant), unseen in the box; their eyes wide with wonder.
- **S08 `the_gods_have_sent_him`** (medium, 50 mm, locked; GNG right; @adhiratha right (seated), @karna right (infant down)): Medium of @adhiratha at frame right of centre seated on the step, facing left toward his wife, @karna (infant variant) in white cotton on his lap with the gold mail and earrings catching the light; his calloused hands very careful.
  - @adhiratha: “Surely, sonless as I am, it is the gods that have sent him unto me!”
- **S09 `given_to_radha`** (two_shot, 50 mm, locked; GNG two_shot; @radha_suta left (infant), @adhiratha right, @karna centre (infant)): Two-shot on the steps: @adhiratha at frame right holding out @karna (infant variant) in white cotton; @radha_suta at frame left taking him in both arms; the child at the centre between them.
- **S10 `vasusena`** (close_up, 85 mm, locked; GNG centre; @radha_suta centre, @karna centre (infant)): Close-up of @radha_suta at frame centre facing right, @karna (infant variant) held to her cheek, the armour's gold light on her skin and on her red lac and white shell bangles; the river bright behind.
  - @radha_suta: “Vasusena. Born with wealth.”
- **S11 `up_the_steps_to_champa`** (wide, 35 mm, crane_up; GNG centre; @radha_suta left, @adhiratha right, @karna left): Wide from the water: @radha_suta at frame left of centre carrying the child, @adhiratha at her right with the empty box under his arm, climbing the stone steps toward the thatched village; the river bright in the foreground.
