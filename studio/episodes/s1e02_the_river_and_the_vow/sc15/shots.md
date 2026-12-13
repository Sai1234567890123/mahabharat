# The River and the Vow: Death at His Command (Scene 15): shot cards (75 s, 10 shots)

Source: Ganguli, Adi Parva (mahabharat-research/source/B01-adi.txt) lines 12407-12440. Aspect 16:9 with 2.39:1 letterbox; subject inside the 9:16 centre band for Shorts.

Location: The fisher landing on the Yamuna (S01-S02), the road across the plain, then the Hastinapura throne hall at sunset where Santanu receives them, darkening to night for the coda. World HST (Hastinapura palace in white marble), UE level `/Game/Hastinapur/L_Hastinapur`.

Screen direction: Devavrata (now named Bhishma) LEFT facing right; Santanu RIGHT on the throne facing left; Satyavati beside Devavrata, then beside Santanu at the throne from S09. The chariot travels RIGHT to LEFT toward Hastinapura (river to city is right to left, as in sc12 S13; city to river is left to right in sc04 S10 and sc14 S01).

Rules: one action per shot; hook readable with the sound off in the first 3 s; no text in frame; no gore; no crowds in close shots; newborns only as cloth, light and water; the last shot holds its pose to the last frame.

Grade (S/A/B/C) sets how much hand work a shot gets; Route is 3d (built and animated) or ai (painted key frame driven by our own layout render, decision A); Canon gives the Ganguli lines and the verdict (see canon_check.md). Staging is the layout blockout: set, zone, pose (read by `_series_layout/blockout.py`).

- **I. Mother, ascend:** S01 to S03
- **II. The boon:** S04 to S08
- **III. Coda:** S09 to S10

| Shot | In | Dur | Grade | Beat | Characters | Camera | The one action | Sound | Route | Canon |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | 0:00 | 10 s | A | setup | @devavrata, @satyavati | Two-shot, 50mm, locked | @devavrata calls the ferry maiden 'mother' and asks her to ascend his chariot. | Horses shifting, river, a last petal or two falling. | 3d | 12407-12408 canon |
| S02 | 0:10 | 5 s | B | transition | @devavrata, @satyavati | Insert, 85mm, locked | @satyavati puts her hand in his and steps up onto the chariot. | Wood creak of the step; a horse snorts. | 3d | 12412-12413 canon |
| S03 | 0:15 | 8 s | B | transition | @devavrata, @satyavati | Extreme wide, 24mm, slow track left to right | The chariot crosses the plain toward Hastinapura at sunset. | Wheels, hooves, the drone warming. | ai | 12413 canon |
| S04 | 0:23 | 7 s | B | setup | @devavrata, @satyavati, @shantanu | Wide, 35mm, slow push-in | In the sunset court, @devavrata kneels before @shantanu and tells him everything that happened. | Hall murmur dies away; his low voice under it. | 3d | 12413-12414 canon |
| S05 | 0:30 | 6 s | B | reaction | @devavrata, @satyavati, @shantanu | Wide, 35mm, locked, across the seated kings | The assembled kings applaud the deed: he is really Bhishma. | Hand-clap applause (not modern cheering), conches. | ai | 12414-12416 canon |
| S06 | 0:36 | 5 s | A | reaction | @shantanu | Close-up, 85mm, locked | @shantanu rises from the throne, gratified, and looks at his son. | The hall falls silent again. | 3d | 12416-12417 canon |
| S07 | 0:41 | 12 s | S | payoff | @shantanu, @devavrata | Locked symmetrical medium, 35mm | @shantanu gives the boon: death shall come to his son only at his son's command. | One deep bell; held drone. | 3d | 12417-12420 canon |
| S08 | 0:53 | 6 s | S | reaction | @devavrata | Close-up, 85mm, locked | @devavrata lifts his head, steady, a prince with no throne and no sons who will choose his own death. | The drone softens. | 3d | 12417-12420 dramatised |
| S09 | 0:59 | 9 s | B | transition | @shantanu, @satyavati | Medium, 50mm, slow push-in | After the wedding, @satyavati stands beside @shantanu at the throne as his queen; two lamps are lit in the niche behind them. | Soft tanpura drone; the VO. | 3d | 12432-12437 dramatised |
| S10 | 1:08 | 7 s | A | transition | @devavrata | Wide, 35mm, slow pull-out to black | Years later, @devavrata stands alone by Santanu's empty seat as the hall darkens. | Drone resolves to the tonic; faint river under black; the VO ends. | 3d | 12438-12440 dramatised |

Total: 75 s.

## Frames and staging

- **S01 `mother_ascend`** (two_shot, 50 mm, locked; GNG two_shot; @devavrata left, @satyavati right): At the fisher landing: @devavrata at frame LEFT beside his royal chariot, bowing slightly, one hand offered, flowers still caught in his knot; @satyavati at frame RIGHT, surprised at being called mother by this tall prince. Both faces in the centre band.
  - @devavrata: “O mother, ascend this chariot, and let us go unto our house.”
- **S02 `her_hand_in_his`** (insert, 85 mm, locked; GNG centre; @devavrata left, @satyavati right): Insert: her hand with shell and red-bead bangles laid in @devavrata's hand above the wooden step of the chariot; her bare foot rises onto the step.
- **S03 `road_to_hastinapura`** (establishing_wide, 24 mm, track; HST centre; @devavrata centre, @satyavati centre): A single royal chariot small on a long road across golden plains, travelling right to left; Hastinapura's white terraces on a hill at frame left in soft haze, the sun low behind; a glowing dust trail.
  - Route note: Landscape and city plate (establishing wide): image-to-video from our L_Hastinapur render. The chariot, horses, Devavrata and Satyavati are 3D, composited.
- **S04 `he_tells_his_father`** (wide, 35 mm, slow_push; HST two_shot; @devavrata left (kneeling), @satyavati left (kneeling), @shantanu throne (seated)): Throne hall at sunset, white marble gold with low light: @devavrata at frame LEFT kneeling, facing right, @satyavati standing just behind him; @shantanu at frame RIGHT on the throne, facing left, leaning forward. Kings seated at the edges, soft.
- **S05 `he_is_really_bhishma`** (crowd, 35 mm, locked; HST background; @devavrata background (seated), @satyavati background (kneeling), @shantanu background (seated)): Wide across the rows of seated kings in the hall, crowns and white cotton, rising and raising their hands; far and soft at frame right, @shantanu on the throne, @devavrata kneeling before him and @satyavati behind him.
  - @vyasa: “And the assembled kings applauded his act and said: He is really Bhishma, the terrible!”
  - Route note: Crowd plate of the kings: image-to-video from our L_Hastinapur throne-hall render with instanced seated kings. No hero in the plate; the throne group is a 3D pass.
- **S06 `the_father_rises`** (close_up, 85 mm, locked; HST throne; @shantanu throne): Close-up of @shantanu right of centre, inside the centre band, facing left, rising; pride and sorrow together in his eyes; sunset gold on the plum silk at his shoulder.
- **S07 `the_boon`** (medium, 35 mm, locked; HST throne; @shantanu centre, @devavrata centre): Symmetrical frame: @shantanu standing at centre before the throne steps, both hands on @devavrata's bowed head; a faint white-gold ring of light around them; the sun setting through the doorway behind.
  - @shantanu: “Death shall never come to thee as long as thou desirest to live.”
  - @shantanu: “Truly death shall approach thee, O sinless one, having first obtained thy command.”
- **S08 `he_lifts_his_head`** (close_up, 85 mm, locked; HST left; @devavrata left): Close-up of @devavrata left of centre, inside the centre band, facing right, sunset gold on his face, a white flower still caught in his knot; eyes steady.
- **S09 `the_new_queen`** (medium, 50 mm, slow_push; HST throne; @shantanu throne (seated), @satyavati throne): Medium at the throne at dusk: @shantanu seated at frame RIGHT; @satyavati beside him in the new queen look (turmeric-yellow silk, dark-maroon border, fresh gold, the river pearl at her throat); two clay deepams burning side by side in a wall niche between them.
  - @vyasa: “Soon after was born of Satyavati an intelligent and heroic son of Santanu named Chitrangada. The lord Santanu also begat upon Satyavati another son named Vichitravirya.”
- **S10 `the_empty_seat`** (wide, 35 mm, pull_out; HST left; @devavrata left): Wide of the dark throne hall: Santanu's seat empty at frame right with one lamp burning beside it; @devavrata standing alone at frame LEFT, facing it, the last blue light through the doorway.
  - @vyasa: “Before Vichitravirya attained to majority, the wise king Santanu realised the inevitable influence of Time.”
