# World builds

Each folder builds one set or group of sets. The model and assembly rules shared by every world are in [ASSEMBLY_METHOD.md](ASSEMBLY_METHOD.md): concept image, then a TRELLIS.2 or procedural Blender model, then FBX with fixed material slots, then an Unreal import script that places everything by label.

| Folder | Set | Built with | Unreal level | Used by |
|---|---|---|---|---|
| [`kurukshetra/`](kurukshetra/README.md) | The Kurukshetra battlefield: terrain, 49,551 instances, Blender hero models (chariots, horse teams, war elephants, cavalry) | `build_kit.py`, `layout.py`, `hero/build_hero.py` in Blender; `ue_assemble_kurukshetra.py` in Unreal; `ue_ep01_set.py` for the EP01 duel set | `/Game/Kurukshetra` | Teaser / episode 21 |
| [`hermitage/`](hermitage/README.md) | Vyasa's Vedic riverbank ashram, 12 named cameras | `build_hermitage.py` (Blender, CC0 Poly Haven assets) | Blender only | S1E01 sc01 |
| [`cities/`](cities/README.md) | Dwaraka, Indraprastha, Vrindavan | `worldlib.py` + `build_city.py` in Blender; `ue_assemble_cities.py`, `ue_place_heroes.py`, `ue_carved_materials.py`, `ue_capture.py` in Unreal | `/Game/Cities/<World>/L_<World>` | Later seasons |
| [`forest/`](forest/) | Forest ruins: banyan roots over a ruined gateway, mossy walls, torch fire | `ue_build_forest_ruins.py`, `ue_make_render_setup.py` in Unreal 5.9 (Megascans + Mobile Trees Pack 44); `cloud/vm_startup.ps1` renders it on a cloud GPU | `/Game/Forest` (5.9 project) | Exile years, look tests |
| [`showcase/`](showcase/) | A turntable showcase of installed assets | `ue_build_showcase.py`; `vm_startup_showcase.ps1` for the cloud render | `/Game/Showcase` (5.9 project) | Asset review |

Licences for the Fab assets used in the forest are in [forest/fab_asset_licences.md](forest/fab_asset_licences.md). The canopy trees (Mobile Trees Pack 44) are CC-BY and must be credited.

Not built yet: Hastinapur as a full city (only the palace and hero pieces exist in `/Game/Hastinapur`), Mathura prison, Panchala, the hill kingdoms, the forest exile camps, and the Vishvarupa cosmic space.

## Where the outputs go

Build outputs are kept out of git on sai's PC, in `C:\Users\dharm\MahabharatBuild\<world>\` (`.blend`, kit FBX, `manifest.json`, `layout.json`). Kurukshetra and the hermitage keep their check images in their `checks/` folders here. The city check images are still only in the OneDrive folder (`world/cities/checks`). Cloud render frames go to `gs://mahabharat-ue-render-07zg/renders/`.
