import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

import qa_assets as qa  # noqa: E402
from qa_common import FAIL, PASS, REPO, SKIP, WARN  # noqa: E402

CAT = "studio/refs/asset-catalogue"
LIB = "studio/refs/library"
REGH = "id,name,kind,category,source,licence,qty,parvas,episodes,worlds,status,location,page,thumb,sheet,search\n"

MS1 = "11111111-aaaa-4aaa-8aaa-000000000001"
MS2 = "22222222-bbbb-4bbb-8bbb-000000000002"
SKA = "a" * 32
LONG = "Very_Long_Motion_Pack_Name.zip"


def write(repo: Path, rel: str, text: str) -> None:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def reg_row(id_, name, source, licence="", qty=1, status="in bucket", location="", page="", kind="3D scan"):
    return f'{id_},"{name}",{kind},,{source},{licence},{qty},,,,{status},{location},{page},,,\n'


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    rows = [
        {"scope": "shared", "group": "G", "item": "Ground surfaces", "count": 2, "type": "surface", "src": "MS", "search": "", "parvas": "1"},
        {"scope": "shared", "group": "G", "item": "Weapons we build", "count": 5, "type": "own", "src": "OWN", "search": "", "parvas": "1"},
        {"scope": "shared", "group": "G", "item": "Heritage scans", "count": 3, "type": "scan", "src": "SK", "search": "", "parvas": "1"},
        {"scope": "shared", "group": "G", "item": "Furniture", "count": 3, "type": "scan", "src": "PH", "search": "", "parvas": "1"},
        {"scope": "shared", "group": "G", "item": "Mocap", "count": 9, "type": "anim", "src": "MX", "search": "", "parvas": "1"},
    ]
    write(tmp_path, f"{CAT}/catalogue.json", json.dumps({"rows": rows, "summary": {}}))
    write(tmp_path, f"{CAT}/megascans_picks.csv",
          "parva,row,listing_id,title,type,listing_type,category,search_term,size,fab_url\n"
          f'"1",1,{MS1},"Stone Pillar",scan,3d-model,"Rock","x",,https://www.fab.com/listings/{MS1}\n'
          f'"1",1,{MS2},"Dry Soil",surface,material,"Soil","x",,https://www.fab.com/listings/{MS2}\n')
    write(tmp_path, f"{CAT}/sketchfab_picks.csv",
          "source,row,id,title,author,licence,url,bytes,gcs_path,search_term\n"
          f"SK,3,{SKA},Temple Gate,alice,CC-BY,https://sketchfab.com/3d-models/none-{SKA},1,gs://b/sk/{SKA},t\n"
          f"SK,4,{'b' * 32},Old Chair,bob,CC0,https://sketchfab.com/3d-models/none-{'b' * 32},1,gs://b/sk/{'b' * 32},t\n"
          f"SK,99,{'c' * 32},Lost,carl,CC0,https://sketchfab.com/3d-models/none-{'c' * 32},1,gs://b/sk/{'c' * 32},t\n")
    write(tmp_path, f"{CAT}/polyhaven_picks.csv",
          "source,row,parvas,id,title,type,licence,url,bytes,gcs_path,search_term\n"
          "PH,4,1,aarfontein_dusk,Aarfontein Dusk,hdri,CC0,https://polyhaven.com/a/aarfontein_dusk,1,gs://b/ph/a,sky\n")
    write(tmp_path, f"{CAT}/mixamo_clips.csv",
          "kind,file,clip,tag,bytes,gs,licence\n"
          f'pack,"{LONG}","standing walk forward variant one","walk",,gs://b/mx/p.zip,Mixamo free use (Adobe terms)\n'
          f'pack,"{LONG}","standing walk forward variant two","walk",,gs://b/mx/p.zip,Mixamo free use (Adobe terms)\n')
    mx = qa.PICKS["mixamo_clips.csv"][2]({"file": LONG, "clip": "standing walk forward variant one"})
    reg = REGH
    reg += reg_row("MS-11111111", "Stone Pillar", "Megascans (Fab)", "Fab Standard", page=f"https://www.fab.com/listings/{MS1}")
    reg += reg_row("MS-22222222", "Dry Soil", "Megascans (Fab)", "Fab Standard", page=f"https://www.fab.com/listings/{MS2}")
    reg += reg_row("SK-" + SKA[:10], "Temple Gate", "Sketchfab", "CC-BY", location=f"gs://b/sk/{SKA}", page=f"https://sketchfab.com/3d-models/none-{SKA}")
    reg += reg_row("SK-" + "b" * 10, "Old Chair", "Sketchfab", "CC-BY", location=f"gs://b/sk/{'b' * 32}", page=f"https://sketchfab.com/3d-models/none-{'b' * 32}")
    reg += reg_row("SK-" + "d" * 10, "Ghost", "Sketchfab", "CC0")
    reg += reg_row("PO-aarfontein_dusk", "Aarfontein Dusk", "Poly Haven", "CC0", location="gs://b/ph/a", page="https://polyhaven.com/a/aarfontein_dusk")
    reg += reg_row(mx, "walk 1", "Mixamo", "Mixamo free use (Adobe terms)", location="gs://b/mx/p.zip")
    reg += reg_row(mx, "walk 2", "Mixamo", "Mixamo free use (Adobe terms)", location="gs://b/mx/p.zip")
    reg += reg_row("SM_krk_chariot", "chariot", "Our build (Blender script)", "ours", status="built; in Unreal L_Kurukshetra", kind="3D model (built)")
    reg += reg_row("UE-Fab_Lotus_Swamp", "Lotus_Swamp", "Unreal project (MahabharataWorld59)", "Fab", status="in Unreal project",
                   location="MahabharataWorld59/Content/Fab/Lotus_Swamp")
    reg += reg_row("PLAN-001", "Weapons we build", "Our build (planned)", "ours", qty=5, status="planned", kind="planned asset (we build)")
    write(tmp_path, f"{CAT}/master_register/master_register.csv", reg)
    write(tmp_path, f"{CAT}/master_register/SUMMARY.md",
          "# Master asset register: summary\n\n**99 rows, 99 assets** (x).\n\n## By source\n\n| | Rows | Assets |\n|---|---:|---:|\n"
          "| Sketchfab | 3 | 3 |\n")
    write(tmp_path, f"{CAT}/INVENTORY.md",
          "# Inv\n\n## 1. Cloud bucket\n\n| Folder | Files | Size | What |\n|---|---:|---:|---|\n| `sketchfab/scan/` | 1 | 0.1 GB | x |\n\n"
          "## 2. Unreal project\n\n| Folder | .uasset/.umap | Size |\n|---|---:|---:|\n| `Fab/Lotus_Swamp` | 51 | 0.09 GB |\n"
          "| `Kurukshetra` | 73 | 0.05 GB |\n\n### Megascans already in the project (`Content/Fab/Megascans`)\n\n"
          "- **3D** (2):  Stone Pillar selvF, Jungle Floor\n")
    write(tmp_path, f"{LIB}/03_concepts.csv", "﻿concept_id,concept_title\nCON-0001,Chariot\nCON-0002,Gate\nCON-0003,Unused\n")
    write(tmp_path, f"{LIB}/08_concept_to_real_asset_map.csv",
          "﻿concept_id,concept_title,matched_ue5_world,matched_ue5_real_meshes,matched_ue5_niagara_vfx,matched_blender_local_assets\n"
          "CON-0001,Chariot,/Game/Kurukshetra/L_Kurukshetra,/Game/Kurukshetra/Hero/SM_krk_chariot ; /Game/Kurukshetra/Hero/SM_krk_chariott,"
          "/Game/Fab/Lotus_Swamp/x,elsewhere/work/selvF_tier_2.fbx\n"
          "CON-0002,Gate (renamed),/Game/Kurukshetra/L_Kurukshetra,/Game/Fab/Megascans/3D/Stone_Pillar_selvF/Medium/x ; /Game/Fab/Megascans/3D/Jungle_Floor_abc/x,"
          "/Game/Mystery_Pack/NS_x,other/studio/tools/blender/bows.py\n"
          "CON-0009,Ghost,,/Game/Fab/Megascans/3D/Golden_Throne_zzz/x,,\n")
    write(tmp_path, f"{LIB}/09_ue5_concept_frames_index.csv", "concept_id,ue5_assets_placed\nCON-0001,L_Kurukshetra + stuff\nCON-0002,x\nCON-0003,y\n")
    write(tmp_path, f"{LIB}/05_assets.csv",
          "﻿asset_id,asset_name,blender_file,unreal_asset_path,dependencies,material_status\n"
          "AST-0001,Chariot,studio/tools/blender/bows.py,/Game/Kurukshetra/Hero/SM_krk_chariot,\"CON-0001, AST-0002, CON-0777, aarfontein_dusk_2k.exr\",ok\n"
          "AST-0001,Dup,,,,\n")
    write(tmp_path, "studio/tools/blender/bows.py", "# stub\n")
    return tmp_path


def by_id(checks):
    return {c.id: c for c in checks}


def test_duplicates(repo):
    c = by_id(qa.run(repo))
    # round 2: the register's duplicate ids all come from the MX- truncation, which d_assets/idscheme reports;
    # counted once there, referenced here
    reg = c["d_assets/dup/master_register.csv/id"]
    assert reg.status == PASS and "d_assets/idscheme/mixamo_clips.csv" in reg.detail
    assert c["d_assets/dup/05_assets.csv/asset_id"].status == FAIL
    assert c["d_assets/dup/megascans_picks.csv/listing_id"].status == PASS


def test_mixamo_truncation_collision(repo):
    c = by_id(qa.run(repo))
    assert c["d_assets/idscheme/mixamo_clips.csv"].status == FAIL
    assert c["d_assets/idscheme/megascans_picks.csv"].status == PASS
    assert "build_register.py" in qa.patch_csv(repo)


def test_register_vs_picks(repo):
    c = by_id(qa.run(repo))
    assert c["d_assets/register/Sketchfab/picks_registered"].status == FAIL        # 'c'*32 pick has no row
    orphan = c["d_assets/register/orphan/SK-dddddddddd"]
    assert orphan.status == FAIL
    assert c["d_assets/register/Sketchfab/licence"].status == FAIL                # Old Chair CC0 vs CC-BY
    assert c["d_assets/register/Megascans_Fab/no_orphans"].status == PASS
    assert c["d_assets/register/Sketchfab/bucket_status"].status == WARN           # 3 'in bucket' vs 1 file
    assert c["d_assets/register/our_build/count"].status == PASS
    assert "1 rows" in c["d_assets/register/our_build/count"].detail or "2 rows" in c["d_assets/register/our_build/count"].detail
    assert c["d_assets/register/megascans_in_project"].status == WARN             # Jungle Floor not picked
    assert c["d_assets/register/ue_packs"].status == PASS


def test_catalogue_links(repo):
    c = by_id(qa.run(repo))
    assert c["d_assets/catalogue/link/megascans_picks.csv/row1"].status == PASS
    assert c["d_assets/catalogue/link/sketchfab_picks.csv/row3"].status == PASS
    assert c["d_assets/catalogue/link/sketchfab_picks.csv/row4"].status == WARN    # SK pick in PH slot
    assert c["d_assets/catalogue/link/sketchfab_picks.csv/row99"].status == FAIL   # out of range
    assert c["d_assets/catalogue/link/mixamo_clips.csv"].status == SKIP
    assert c["d_assets/catalogue/plan/ids_point_to_own_slots"].status == PASS     # PLAN-001 -> rows[1] (0-based)
    assert c["d_assets/catalogue/unlinkable_slots"].status == SKIP


def test_concepts(repo):
    c = by_id(qa.run(repo))
    assert c["d_assets/concepts/08_concept_to_real_asset_map.csv/CON-0009"].status == FAIL
    assert c["d_assets/concepts/09_ue5_concept_frames_index.csv/all_known"].status == PASS
    assert c["d_assets/concepts/08_concept_to_real_asset_map.csv/coverage"].status == WARN
    assert c["d_assets/concepts/08_titles_match_03"].status == WARN


def test_references(repo):
    checks = qa.run(repo)
    st = {c.detail.split(":")[0]: c for c in checks if c.id.startswith("d_assets/refs/")}
    assert st["/Game/Kurukshetra/Hero/SM_krk_chariot"].status == PASS
    bad = st["/Game/Kurukshetra/Hero/SM_krk_chariott"]
    assert bad.status == FAIL and "SM_krk_chariot" in bad.patch
    assert st["/Game/Kurukshetra/L_Kurukshetra"].status == PASS
    assert st["/Game/Fab/Lotus_Swamp/x"].status == PASS
    assert st["/Game/Fab/Megascans/3D/Stone_Pillar_selvF/Medium/x"].status == PASS
    assert st["/Game/Fab/Megascans/3D/Jungle_Floor_abc/x"].status == WARN      # in project, not picked
    assert st["/Game/Fab/Megascans/3D/Golden_Throne_zzz/x"].status == FAIL
    assert st["/Game/Mystery_Pack/NS_x"].status == FAIL
    assert st["elsewhere/work/selvF_tier_2.fbx"].status == PASS                 # Quixel code -> Megascans title
    assert st["other/studio/tools/blender/bows.py"].status == PASS              # exists after first folder
    dep = by_id(checks)["d_assets/refs/05_deps/AST-0001"]
    assert dep.status == FAIL and "CON-0777" in dep.detail and "AST-0002" in dep.detail


def test_unreferenced_and_tokens(repo):
    c = by_id(qa.run(repo))
    assert c["d_assets/unreferenced/polyhaven_picks.csv"].status == PASS        # aarfontein_dusk_2k.exr token
    sk = c["d_assets/unreferenced/sketchfab_picks.csv"]
    assert sk.status == PASS and sk.detail.startswith("info:") and "not used" in sk.detail   # informational only


def test_summary(repo):
    c = by_id(qa.run(repo))
    assert c["d_assets/summary/totals"].status == FAIL
    assert c["d_assets/summary/by_source"].status == FAIL


def test_patch_csv(repo):
    text = qa.patch_csv(repo)
    assert text.splitlines()[0] == "file,key,field,current,suggested,reason"
    assert "SM_krk_chariott" in text
    assert text == qa.patch_csv(repo)


def test_deterministic_unique_read_only(repo):
    before = sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*"))
    a = [c.to_dict() for c in qa.run(repo)]
    b = [c.to_dict() for c in qa.run(repo)]
    assert a == b
    assert len({c["id"] for c in a}) == len(a)
    assert sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*")) == before


def test_empty_repo(tmp_path):
    checks = qa.run(tmp_path)
    assert len(checks) == 1 and checks[0].status == SKIP


def test_real_repo_smoke():
    checks = qa.run(REPO)
    assert checks and len(checks) < 2000
    assert all(c.suite == qa.SUITE and c.status in (PASS, FAIL, WARN, SKIP) for c in checks)
    assert len({c.id for c in checks}) == len(checks)


# ---- round 2 regressions (accuracy audit, 11 Dec 2026) ----------------------------------------

def test_register_duplicate_not_from_truncation_still_fails(repo):
    reg = repo / qa.REG
    lines = reg.read_text(encoding="utf-8").splitlines()
    hdr, first = lines[0], next(l for l in lines[1:] if l.startswith("MS-"))
    reg.write_text("\n".join(lines + [first]) + "\n", encoding="utf-8")
    c = by_id(qa.run(repo))["d_assets/dup/master_register.csv/id"]
    assert c.status == FAIL and first.split(",")[0] in c.detail


def test_mixamo_patch_is_a_real_diff(repo):
    c = by_id(qa.run(repo))["d_assets/idscheme/mixamo_clips.csv"]
    assert "-    add(id=\"MX-\"" in c.patch and "[:40]" in c.patch and "all unique" in c.patch


def test_trellis_mesh_detail_cites_evidence_and_generator(repo):
    p = repo / LIB / "05_assets.csv"
    p.write_text(p.read_text(encoding="utf-8").rstrip("\n") +
                 "\nAST-0090,Chariot,,/Game/Hastinapur/Trellis/hst_arjuna_chariot/SM_hst_arjuna_chariot,,\n"
                 "AST-0091,Column,,/Game/Hastinapur/Trellis/hst_column_x/SM_hst_column_x,,\n", encoding="utf-8")
    (repo / "world/kurukshetra").mkdir(parents=True, exist_ok=True)
    (repo / "world/kurukshetra/PLAN.md").write_text("| hst_arjuna_chariot | Hero car |\n", encoding="utf-8")
    (repo / LIB / "build_prod_db.py").write_text(
        '"unreal_asset_path": "/Game/Hastinapur/Trellis/hst_column_x/SM_hst_column_x",\n', encoding="utf-8")
    c = by_id(qa.run(repo))
    built = c["d_assets/refs/game/Game_Hastinapur_Trellis_hst_arjuna_chariot_SM_hst_arjuna_chariot"]
    assert built.status == FAIL and "world/kurukshetra/PLAN.md line 1" in built.detail and "'arjuna_chariot'" in built.patch
    unknown = c["d_assets/refs/game/Game_Hastinapur_Trellis_hst_column_x_SM_hst_column_x"]
    assert unknown.status == FAIL and "may never have been built" in unknown.detail
    assert "studio/refs/library/build_prod_db.py line 1" in unknown.detail
