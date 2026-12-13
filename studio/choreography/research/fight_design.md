# Fight design research: screen fight choreography and heavy-weapon animation

For: "The Mace Duel", S6E22 sc10 (Bhima vs Duryodhana), 90 s at 24 fps. Principles only; no film frames are described or copied. Beat times are from `studio/choreography` BRIEF (B1-B6). Frame = seconds x 24.

## 1. Screen fight choreography

**Phrasing and rhythm.** A screen fight is built from short phrases (an exchange of 2-5 moves: attack, defend, counter) separated by rests where the fighters reset, breathe and re-read each other. Editors treat the cut pattern like music and build pace gradually rather than jumping straight to fast cutting ([PremiumBeat, editing fight scenes](https://www.premiumbeat.com/blog/how-to-edit-fight-scene)). Our sound plan already encodes this: drums play only *between* exchanges and every clash plays dry (`episodes/s6e22_the_mace/sound_cues.md`, sc10). So: phrase = dry; rest = drums.

**Story inside the fight.** A good fight starts from one status quo and ends in another, and keeps the upper hand shifting so the audience is unsure who will win; repetition makes it predictable, so vary the moves ([No Film School, 3 things every great fight scene has](https://nofilmschool.com/things-every-great-fight-scene-has); [No Film School, story and character in action](https://nofilmschool.com/story-character-action-sequences)). Our beats already see-saw: even (B1-B2), Duryodhana up (B3-B4), Bhima up then Duryodhana (B5-B6), Bhima rises (end).

**Reactions sell impact.** The *receiver* sells the hit by moving in the direction of the blow; the camera angle hides the gap ([StudentFilmmakers, understanding fight choreography](https://www.studentfilmmakers.com/understanding-fight-choreography-15-things-every-filmmaker-shooting-action-should-know-by-jon-firestone-and-mark-steven-grove/)). In animation too, the hit reads in the receiver, the attacker's recoil and the watchers, not the weapon.

**Geography and the 180-degree line.** Establish the space with a wide early and keep it consistent so viewers always know where each fighter is ([Frame.io](https://blog.frame.io/2019/01/31/editing-action-scenes/)). Keep the camera on one side of the line joining the two fighters so screen direction holds; cross it only deliberately, e.g. on a visible camera move or a neutral (on-axis or overhead) shot ([Frame.io, when to break the 180 rule](https://blog.frame.io/2016/08/01/break-180-degree-rule/); [Adobe, the 180-degree rule](https://www.adobe.com/creativecloud/video/discover/what-is-the-180-degree-rule)). Circling (our mandalas) rotates the line, so the camera orbits with it.

**Coverage: long takes vs cutting on impact.** Cutting on motion (the strike landing) chains energy; but letting one shot hold a complete action reads as skill and weight, while chopping one move into many cuts reads as hiding something ([Frame.io](https://blog.frame.io/2019/01/31/editing-action-scenes/)).

**Speed ramps.** Uniform speed changes look artificial; ramp only a specific move and ease in and out ([PremiumBeat](https://www.premiumbeat.com/blog/how-to-edit-fight-scene)).

## 2. Animation craft for heavy weapons and heavy bodies

- **Anticipation - action - follow-through.** Three phases: a wind-up whose silhouette shows what is coming and how heavy it is, a short active phase, and a recovery that is usually longest ([Game Developer, anatomy of an enemy attack](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3)). It gives minimums of ~340 ms (~8 f) for wind-up + strike and ~170 ms (~4 f) for the end pose. Heavy = long anticipation, fast swing, long recovery.
- **Weight shifts.** The body moves first, the mace last: hips and back foot load, then torso, shoulders, arms, mace head (overlapping action, a chain from heavy to light).
- **Contact frames.** One frame of maximum extension at the exact beat time, then the impact pose. Never cross-fade into a hit reaction; hit animations start fast and ease out ([Game Developer, role of animations in hit effects](https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects)).
- **Hit-stop.** A freeze of a few frames on contact makes a hit register and feel consequential; heavy games keep it for the heaviest blows only ([PC Gamer, Monster Hunter hitstop](https://www.pcgamer.com/games/rpg/capcom-if-youre-listening-monster-hunter-wilds-needs-its-hitstop-back)). We hold 2-4 f.
- **Camera shake.** Define by amplitude and frequency, fade in and out so it layers on the existing move; heavy blows get more, footsteps of heavy bodies get low frequency, higher amplitude ([Game Developer](https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects)).

### Timing chart, ~150 cm / ~15 kg mace, 24 fps (frames)

Values are for Duryodhana (the quicker, more skilful). **Bhima: multiply wind-up and recovery by 1.3**, swing by 1.15 (canon: his mace is "heavier than his by one and a half times", B09 line 4458-4462 via sound_cues.md).

| Phase | Overhead blow | Horizontal sweep | Throw |
|---|---|---|---|
| Wind-up (load, lift, back foot) | 12 | 10 | 16 (incl. one hip-led half turn) |
| Hang at top (weightless beat) | 2 | 1 | 2 |
| Swing (accelerating, ease-in only) | 6 | 8 | 5 to release |
| Contact / release | 1 + hold 3 | 1 + hold 2 | 1 release; flight 8-12; ground hit 1 + hold 2 |
| Recoil (rebound off target, arms absorb) | 6 | 4, then 8 carry-through | 10 thrower follow-through (stumbles 1 step) |
| Recovery to guard | 18 | 18 | 20 (unarmed guard) |
| **Total** | ~48 (2.0 s) | ~50 (2.1 s) | ~65 (2.7 s) |

Contact frame = the beat time; work backwards. Example: Duryodhana's head blow at 38.0 s = f912, so wind-up starts f892. Bhima's throw at 50.0 s = f1200 is the *release*; his wind-up starts about f1173.

## 3. Indian heavy-club traditions and wrestling as movement sources

- **Gada and mudgar.** The gada (spherical head on a shaft) is a traditional training tool common in north Indian akharas; maces are chosen by weight and height for the practitioner, and one or two wooden mudgar are swung behind the back in several ways, building grip and shoulder endurance ([Wikipedia, Gada](https://en.wikipedia.org/wiki/Gada_(mace)); [Wikipedia, Mudgar](https://en.wikipedia.org/wiki/Mudgar)). Medieval texts treat club swinging as regulated wrestlers' training ([Wikipedia, Indian club](https://en.wikipedia.org/wiki/Indian_club)). Modern steel-mace "360" and "10-to-2" swings are the same behind-the-back pendulum, useful mocap vocabulary ([SetForSet, mace 360 and 10-to-2](https://www.setforset.com/blogs/news/2-steel-mace-360-and-10-to-2-practice-moves)).
- **Why it reads period-plausible.** The mudgar is end-heavy, a lever, unlike a balanced dumbbell ([Open magazine, club class](https://openthemagazine.com/feature/club-class-for-fitness)). So the mace should *circulate* behind the head and shoulders between strikes (the canon's "whirling his mace") rather than being lifted and chopped like an axe. Jori (paired clubs, alternating arcs) suits Duryodhana's one-handed flourishes in B2.
- **Malla-yuddha and kushti.** Malla-yuddha, an ancestor of kushti, has four classical styles, one, *Bhimaseni*, named for raw strength ([Wikipedia, Malla-yuddha](https://en.wikipedia.org/wiki/Malla-yuddha)). Kushti gives us *paintra* (stance and footing for attack and retreat) and *daw-pech* (moves and counter-moves, feints, reading the opponent) ([Wikipedia, Pehlwan](https://en.wikipedia.org/wiki/Pehlwan)). Paintra -> guard and mandala footwork; daw-pech -> B2 feints.
- **Canon supports this.** Ganguli (B09 7598-7612) lists circling, advancing, receding, ruses, standing immovable, "moving away in bent postures or jumping aloft", and back-thrusts while moving away; Kausika is "repeatedly jumping up ... properly marking the descent of Bhima's mace" (7668-7670).

Note for canon_check: B09 line ~7657 has Duryodhana "adopting the left mandala" just before the head blow, while the earlier line ~7623 gives him the right mandala. The brief keeps him right/clockwise; flag only.

## Rules for our mace duel

1. **Weight hierarchy.** Bhima's wind-ups and recoveries are 1.3x Duryodhana's; Bhima never hangs at the top for less than 3 f. Duryodhana feints, Bhima does not.
2. **Contact = beat time.** The contact frame sits exactly on f216 (9.0 s), f912 (38.0), f1284 (53.5), f1512 (63.0), f1632 (68.0), f1716 (71.5), f1872 (78.0); the throw releases on f1200 (50.0). Wind-ups are counted backwards from these.
3. **Phrases dry, rests drummed.** Each exchange is 2-5 moves with no music under it; every phrase ends in a readable guard or circling rest of at least 24 f where the drums play.
4. **B1 clash.** The 9.0 s mace-on-mace clash is the only full-strength spark burst; 3 f hit-stop, then both fighters recoil 2 steps outward, maces bouncing up.
5. **B2 mandalas.** Bhima circles counter-clockwise, Duryodhana clockwise (from above); maces circulate behind the shoulders (mudgar style), never rest still. At least three feints, all by Duryodhana, each answered by Bhima standing immovable.
6. **Screen direction.** Bhima is screen-left, Duryodhana screen-right in every close and medium shot; the camera orbits with the circling to stay on its side of the line. Cross only on an overhead or a continuous camera move.
7. **B3 head blow (38.0 s).** Bhima does not move: zero head displacement. Impact is sold instead by Duryodhana's mace rebounding (6 f recoil, larger than normal), dust shaken off Bhima's shoulders, and a half-beat-later crowd gasp. Sound: drums drop out, the hit plays dry and isolated; not total silence (reserved for sc02-04 and sc11-05).
8. **B3 end.** Both reach GUARD by f1080 and hold still for the last 6+ frames, positions per the brief, for the handoff.
9. **B4 throw and Kausika.** Duryodhana reads the wind-up: takeoff about 6 f after release, the mace passes his old spot around f1210, hits the ground behind him (ground rumble in sound only), he lands at f1224 (51.0) with one or two small hops after. The chest strike at 53.5 is a horizontal sweep; Bhima, unarmed, staggers one step and then freezes, stupefied, for at least 36 f.
10. **B5 see-saw.** Flank strike (63.0) folds Duryodhana to his knees with a slow 12 f collapse, not a snap. His forehead strike back (68.0) is quick and upward. The 71.5 s fall is a stiff-bodied topple from the ankles ("like an uprooted sala tree"), 14-18 f to ground; the rise at 74 s is slow, heavy, hands and mace pushing off the ground ("like an elephant from a lake").
11. **B6.** Bhima knocked down at 78.0 lands on his back and side, mace still in hand; the mail breaking is plates and cord falling away, never skin or wound. Roar after a 12 f rest; flowers from 81 s fall on near-stillness.
12. **No gore.** No blood, cuts, bruises, bone or flesh sounds anywhere, even where canon says "bled profusely". The face-wipe is sweat and dust.
13. **Hit-stop budget.** Hit-stop 2-4 f on the seven listed contacts only; rotational camera shake 4-8 f, decaying, on closes and mediums only; never on watcher wides.
14. **Speed ramps.** At most two in the scene (suggested: the B4 throw flight and the B5 sala-tree fall), each eased in and out over 6+ f; never on the head blow.
15. **Coverage.** Hold whole phrases in one shot where possible; cut only on a big contact or at a rest. Watchers (Balarama, Krishna, Pandavas) appear in wides only, used as reaction beats after B3 and B4.

## Summary

- Fight = phrases (dry) and rests (drums); the upper hand see-saws across B1-B6.
- Impact is sold by the receiver, the attacker's recoil, the crowd, hit-stop and restrained shake, never by gore.
- Heavy timing: long anticipation, fast swing, long recovery; Bhima 1.3x slower in load and recovery; chart above gives frames for overhead, sweep and throw.
- Akhara mudgar/gada circulation and kushti paintra/daw-pech give period-plausible movement, backed by Ganguli's own description.
- 15 rules pin contacts to exact frames, hold screen direction, and reserve total silence for other scenes.
