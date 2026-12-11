import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import json  # noqa: E402

import qa_library  # noqa: E402
from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO  # noqa: E402

LIB = "studio/refs/library"


def w(repo, name, text):
    p = repo / LIB / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def by_id(checks):
    return {c.id: c for c in checks}


def base_lib(repo):
    w(repo, "01_references.csv", "﻿reference_id,instagram_url,primary_category,access_status,analysis_status,tag,score\n"
      "REF-0001,https://www.instagram.com/p/AAA/,VFX,ACCESSIBLE,ANALYSED,LOOK,2\n"
      "REF-0002,https://www.instagram.com/p/BBB/,LIGHTING,ACCESSIBLE,PENDING,STORY,3\n")
    w(repo, "02_analysis_cards.csv", "reference_id,camera_movement\nREF-0001,Slow push toward the hero\n")
    w(repo, "03_concepts.csv", "concept_id,source_reference_ids,concept_title,episode,scene\n"
      "CON-0001,REF-0001,Title one,EP01,A01\nCON-0002,REF-0002,Title two,EP01,A02\n")
    w(repo, "04_shots.csv", "shot_id,episode,sequence,scene,duration_seconds,character_ids,environment_id,concept_ids\n"
      "EP01_TEASER_A01,EP01,TEASER,x,4,@hero,AST-0001,CON-0001\n")
    w(repo, "05_assets.csv", "asset_id,asset_name\nAST-0001,Plain\n")
    w(repo, "06_tag_dictionary.csv", "tag_group,tag,meaning\nPRIMARY_CATEGORY,VFX,x\nPRIMARY_CATEGORY,LIGHTING,x\n"
      "ACCESS_STATUS,ACCESSIBLE,x\nANALYSIS_STATUS,PENDING,x\nANALYSIS_STATUS,ANALYSED,x\n"
      "CAMERA_MOVEMENT,STATIC,x\n")
    w(repo, "07_deep_style_matrix.csv", "reference_id,shortcode\nREF-0001,AAA\n")
    w(repo, "08_concept_to_real_asset_map.csv", "concept_id,source_reference_ids,concept_title,episode\n"
      "CON-0001,REF-0001,Title one,EP01\nCON-0002,REF-0002,Title two,EP01\n")
    w(repo, "09_ue5_concept_frames_index.csv", "concept_id,source_reference_ids,concept_title,episode,scene,frame_file\n"
      "CON-0001,REF-0001,Title one,EP01,A01,CON-0001.png\nCON-0002,REF-0002,Title two,EP01,A02,CON-0002.png\n")
    w(repo, "triage_1.csv", "grid_index,shortcode,instagram_url,triage_status,tag,score,reason\n1,AAA,u,T,LOOK,2,r\n2,BBB,u,T,STORY,3,r\n")
    w(repo, "triage_new_score3.csv", "grid_index,shortcode,instagram_url,triage_status,tag,score,reason\n2,BBB,u,T,STORY,3,r\n")
    w(repo, "REF-0001_analysis.md", "# card\n")
    (repo / "studio/cast/hero").mkdir(parents=True)
    sj = repo / "studio/episodes/ep01_test/shots.json"
    sj.parent.mkdir(parents=True)
    sj.write_text(json.dumps({"shots": [{"id": "A01", "dur": 4, "chars": ["@hero"]}]}), encoding="utf-8")


def test_clean_library_passes(tmp_path):
    base_lib(tmp_path)
    res = qa_library.run(tmp_path)
    assert all(isinstance(c, Check) for c in res)
    bad = [(c.id, c.detail) for c in res if c.status in (FAIL, WARN)]
    assert not bad, bad
    assert len({c.id for c in res}) == len(res)
    assert res == sorted(res, key=lambda c: c.id)
    # camera_movement is free text in 02: skipped with a reason, not failed
    assert by_id(res)["e_library/tags/02_analysis_cards.csv/camera_movement"].status == SKIP


def test_width_dup_and_malformed_ids(tmp_path):
    base_lib(tmp_path)
    w(tmp_path, "05_assets.csv", "asset_id,asset_name\nAST-0001,Plain\nAST-0001,Again\nAST-1,Bad,extra\n")
    ids = by_id(qa_library.run(tmp_path))
    assert ids["e_library/file/05_assets.csv/widths"].status == FAIL
    c = ids["e_library/file/05_assets.csv/id"]
    assert c.status == FAIL and "duplicated" in c.detail and "malformed" in c.detail


def test_unknown_tags_fail_with_patch(tmp_path):
    base_lib(tmp_path)
    w(tmp_path, "01_references.csv", "reference_id,instagram_url,primary_category,access_status,analysis_status,tag,score\n"
      "REF-0001,https://www.instagram.com/p/AAA/,STORY,ACCESSIBLE,ANALYSED,LOOK,2\n"
      "REF-0002,https://www.instagram.com/p/BBB/,LIGHTING,ACCESSIBLE,SKIP,STORY,3\n")
    ids = by_id(qa_library.run(tmp_path))
    c = ids["e_library/tags/01_references.csv/primary_category"]
    assert c.status == FAIL and "STORY" in c.detail and "PRIMARY_CATEGORY,STORY" in c.patch
    assert ids["e_library/tags/01_references.csv/analysis_status"].status == FAIL


def test_broken_cross_refs(tmp_path):
    base_lib(tmp_path)
    w(tmp_path, "02_analysis_cards.csv", "reference_id,camera_movement\nREF-0001,x\nREF-0009,y\n")
    w(tmp_path, "04_shots.csv", "shot_id,episode,sequence,scene,duration_seconds,character_ids,environment_id,concept_ids\n"
      "EP01_TEASER_A01,EP01,TEASER,x,5,@ghost,AST-0099,CON-0404\nEP01_TEASER_A07,EP01,TEASER,x,4,,AST-0001,CON-0001\n")
    w(tmp_path, "09_ue5_concept_frames_index.csv", "concept_id,source_reference_ids,concept_title,episode,scene,frame_file\n"
      "CON-0001,REF-0001,Other title,EP01,A01,CON-0001.png\n")
    w(tmp_path, "REF-0007_analysis.md", "# orphan\n")
    ids = by_id(qa_library.run(tmp_path))
    assert ids["e_library/xref/02_to_01/REF-0009"].status == FAIL
    assert ids["e_library/xref/04_concepts/EP01_TEASER_A01"].status == FAIL
    assert ids["e_library/xref/04_environment/EP01_TEASER_A01"].status == FAIL
    assert ids["e_library/xref/04_cast/EP01_TEASER_A01"].status == FAIL
    assert ids["e_library/xref/04_duration/EP01_TEASER_A01"].status == FAIL
    assert ids["e_library/xref/04_shots_json/EP01_TEASER_A07"].status == FAIL
    assert ids["e_library/xref/03_vs_09/CON-0002"].status == FAIL
    assert ids["e_library/xref/03_vs_09/fields/CON-0001"].status == FAIL
    assert ids["e_library/xref/analysis_md/REF-0007"].status == FAIL


def test_many_issues_fold_into_one_check(tmp_path):
    base_lib(tmp_path)
    rows = "".join(f"REF-{i:04d},x\n" for i in range(100, 180))
    w(tmp_path, "02_analysis_cards.csv", "reference_id,camera_movement\nREF-0001,x\n" + rows)
    res = qa_library.run(tmp_path)
    folded = [c for c in res if c.id == "e_library/xref/02_to_01"]
    assert len(folded) == 1 and folded[0].status == FAIL and "80 issues" in folded[0].detail
    assert not [c for c in res if c.id.startswith("e_library/xref/02_to_01/")]


def test_triage_inconsistency(tmp_path):
    base_lib(tmp_path)
    w(tmp_path, "triage_new_score3.csv", "grid_index,shortcode,instagram_url,triage_status,tag,score,reason\n2,BBB,u,T,FX,3,r\n")
    ids = by_id(qa_library.run(tmp_path))
    assert ids["e_library/xref/triage_repeats/BBB"].status == FAIL


def test_missing_library_skips(tmp_path):
    res = qa_library.run(tmp_path)
    assert [c.status for c in res] == [SKIP]


def test_real_repo_smoke():
    res = qa_library.run(REPO)
    assert res and all(c.suite == "e_library" for c in res)
    assert len({c.id for c in res}) == len(res)
    assert [c.to_dict() for c in res] == [c.to_dict() for c in qa_library.run(REPO)]
