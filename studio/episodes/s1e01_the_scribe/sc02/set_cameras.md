# S1E01 `sc02` camera and set manifest (layout v1, prasanna agent, 2026-12-11)

Built by [`layout_sc02.py`](layout_sc02.py) from [`shots.json`](shots.json) `blockout`. Same form as
[`../sc01/set_cameras.md`](../sc01/set_cameras.md).

- **Scenes 08-09 (H05-H13):** `world/hermitage/hermitage_set.blend` (read-only), dressed as **Kanwa's asylum** on the
  Malini. The set already has the Malini river, deer, banyan, homa altar and one kusa hut. The layout adds, in its own
  collection only, **Kanwa's hut**: a copy of the set hut at `(4.6, -2.4)`, turned 215 degrees, door facing south-west,
  so it stands on frame RIGHT. The set's own hut (`(-4.9, -2.0)`) becomes a neighbour's hut on the left.
- **Scene 07 (H01-H04):** no built set. Proxy city gate and forest road from `blockout_sc02.py`, placed at X +2000 m
  and +2300 m in the same file. Cameras follow `blockout_sc02.add_shot_camera` (anchor, lens, move).
- **Staging (scene 09):** Dushmanta `(1.5, -3.75)` facing +X (LEFT), Shakuntala `(3.0, -3.75)` facing -X (RIGHT),
  1.5 m apart, Kanwa's door behind her right shoulder. She walks out from the door `(3.3, -3.3)` in H10.
- **Render size:** 1280x536, the 2.39:1 picture area.

## Shot camera index (set metres; -X is frame left on the north-looking cameras)

| Shot | Panel | Camera object | Lens | Move | Route | On | Location `(x, y, z)` | Target `(x, y, z)` |
|---|---|---|---|---|---|---|---|---|
| `H01` | `city_sends_off_king` | `LAY_H01_city_sends_off_king` | 24mm | slow crane down | ai | proxy set | from anchor `city_gate/column` | (blockout_sc02 rules) |
| `H02` | `king_takes_chariot` | `LAY_H02_king_takes_chariot` | 50mm | tracking alongside | 3d | proxy set | from anchor `forest_road/chariot` | (blockout_sc02 rules) |
| `H03` | `waterless_forest` | `LAY_H03_waterless_forest` | 24mm | slow push-in | ai | proxy set | from anchor `forest_road/far_road` | (blockout_sc02 rules) |
| `H04` | `the_hunt` | `LAY_H04_the_hunt` | 35mm | whip pan | 3d | proxy set | from anchor `forest_road/hunt` | (blockout_sc02 rules) |
| `H05` | `flower_forest` | `LAY_H05_flower_forest` | 24mm | slow push-in | ai | hermitage set | `(-9.00, -12.00, 1.70)` | `(-2.00, 2.00, 2.00)` |
| `H06` | `malini_river` | `LAY_H06_malini_river` | 35mm | slow lateral track | ai | hermitage set | `(-2.00, 3.60, 0.45)` | `(3.00, 5.50, 0.50)` |
| `H07` | `stay_ye_here` | `LAY_H07_stay_ye_here` | 50mm | locked | 3d | hermitage set | `(-9.00, -3.60, 1.55)` | `(-9.00, -7.00, 1.55)` |
| `H08` | `region_of_brahman` | `LAY_H08_region_of_brahman` | 35mm | steadicam follow | 3d | hermitage set | `(-6.60, -8.80, 1.75)` | `(-0.50, -2.60, 1.20)` |
| `H09` | `what_ho` | `LAY_H09_what_ho` | 28mm | locked | 3d | hermitage set | `(-1.60, -8.20, 1.60)` | `(3.60, -2.60, 1.30)` |
| `H10` | `maiden_comes_out` | `LAY_H10_maiden_comes_out` | 50mm | slow push-in | 3d | hermitage set | `(0.20, -6.40, 1.55)` | `(3.10, -3.40, 1.45)` |
| `H11` | `father_gone_for_fruit` | `LAY_H11_father_gone_for_fruit` | 40mm | locked | 3d | hermitage set | `(2.25, -8.00, 1.50)` | `(2.25, -3.75, 1.45)` |
| `H12` | `who_art_thou` | `LAY_H12_who_art_thou` | 85mm | locked | 3d | hermitage set | `(2.85, -4.55, 1.72)` | `(1.50, -3.75, 1.70)` |
| `H13` | `kanwas_daughter` | `LAY_H13_kanwas_daughter` | 50mm | slow push-in | 3d | hermitage set | `(1.60, -7.60, 1.55)` | `(2.40, -3.75, 1.45)` |
