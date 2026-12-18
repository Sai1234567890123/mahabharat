# sc01 in 18 working days (from study 029: plan the days, split time evenly across subjects)

He fixed the deadline first (18 days for 5 s), tested the story in primitives on day 2, gave each subject an
equal share of days, and left the last two days for environment, light and grade. Same shape for our 72 s sc01,
where the subjects are Vyasa, Ganesha, Brahma and the hermitage set. Free work only; one day = one evening session.

| Day | Work | Output | Check |
|---|---|---|---|
| 1 | Story check: does each of the 12 shots read in 3 s with sound off? | notes in PR | `sc01/shots.md` rules |
| 2 | Previz: box mannequins in the 12 cameras (study 019 demo) | `layout_sc01.py` render | timing vs `shots.json` |
| 3-5 | Vyasa: repair, paint, rig check, three key poses (S02, S03, S10) | rig .blend | onion sheet (study 014 demo) |
| 6-8 | Ganesha: same, plus tusk snap pose (S09) and writing hand (S08) | rig .blend | onion sheet |
| 9-10 | Brahma: one held pose, glow (S03, S05; study 028 reveal light) | rig .blend | before/after still |
| 11-14 | Animation: block stepped, then spline; S/A shots polished | shot .blends | principles pass (study 009 demo) |
| 15 | 2D FX on twos: S09 flash, S11 flame | `fx/` | timing chart |
| 16 | Light: motivated fire/diya flicker (this demo), rims, card forest (study 027 demo) | renders | separation check |
| 17 | Grade: halation_grade compositor, match colour script | `selects/` | `sc01/colour_script.md` |
| 18 | Sound bed, export, teaser cut | `animatic.mp4` | -14 LUFS |

If a day overruns, cut detail from that subject, not days from the next one.
