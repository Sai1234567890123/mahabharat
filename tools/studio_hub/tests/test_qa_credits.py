import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

import qa_credits as qc  # noqa: E402
from qa_common import FAIL, PASS, REPO, SKIP, WARN  # noqa: E402

CAT = "studio/refs/asset-catalogue"
LIC4 = "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)"
LIC3 = "[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)"

SK_UID_A = "a" * 32
SK_UID_B = "b" * 32
SK_UID_C = "c" * 32
SK_UID_D = "d" * 32


def write(repo: Path, rel: str, text: str) -> None:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    write(tmp_path, f"{CAT}/sketchfab_picks.csv",
          "source,row,id,title,author,licence,url,bytes,gcs_path,search_term\n"
          f"SK,14,{SK_UID_A},Temple Gate,alice,CC-BY,https://sketchfab.com/3d-models/none-{SK_UID_A},1,gs://x/a,t\n"
          f"SK,14,{SK_UID_B},\"Pot | Jar\",bob,CC-BY,https://sketchfab.com/3d-models/none-{SK_UID_B},1,gs://x/b,t\n"
          f"SK,14,{SK_UID_C},Free Stool,carol,CC0,https://sketchfab.com/3d-models/none-{SK_UID_C},1,gs://x/c,t\n"
          f"SK,14,{SK_UID_D},Shiny Lamp,dave,CC-BY-NC 4.0,https://sketchfab.com/3d-models/none-{SK_UID_D},1,gs://x/d,t\n")
    write(tmp_path, f"{CAT}/sketchfab_credits_ccby.csv",
          "id,title,author,licence,url\n"
          f"{SK_UID_A},Temple Gate,alice,CC-BY,https://sketchfab.com/3d-models/none-{SK_UID_A}\n")
    write(tmp_path, f"{CAT}/freesound_picks.csv",
          "source,row,id,name,author,licence,url,duration,bytes,gs,term\n"
          "FS,33,111,Drum Hit,erin,CC-BY 3.0,https://freesound.org/people/erin/sounds/111/,1,1,gs://f/111.mp3,drum\n"
          "FS,33,222,Wind Loop,frank,CC-BY 4.0,https://freesound.org/people/frank/sounds/222/,1,1,gs://f/222.mp3,wind\n"
          "FS,33,333,Bird,gina,CC0,https://freesound.org/people/gina/sounds/333/,1,1,gs://f/333.mp3,bird\n"
          "FS,33,444,Rain,hank,CC-BY 4.0,https://freesound.org/people/hank/sounds/444/,1,1,gs://f/444.mp3,rain\n")
    write(tmp_path, f"{CAT}/freesound_credits_ccby.csv",
          "id,title,author,licence,url\n"
          "111,Drum Hit,erin,CC-BY 3.0,https://freesound.org/people/erin/sounds/111/\n"
          "222,Wind Loop,frank,CC-BY 3.0,https://freesound.org/people/frank/sounds/222/\n"
          "444,Rain,hank,CC-BY 4.0,https://freesound.org/people/hank/sounds/444/\n")
    write(tmp_path, f"{CAT}/CREDITS.md",
          "# Asset credits and licences\n\n"
          "## CC-BY 3D models (Sketchfab), 2\n\n"
          "| Title | Author | Source | Licence |\n|---|---|---|---|\n"
          f"| Temple Gate | Alice | https://sketchfab.com/models/{SK_UID_A} | {LIC4} |\n\n"
          "## CC-BY sounds (Freesound), 3\n\n"
          "| Sound | Author | Source | Licence |\n|---|---|---|---|\n"
          f"| Drum   Hit | erin | https://freesound.org/people/erin/sounds/111/ | {LIC3} |\n"
          f"| Wind Loop | frank | https://freesound.org/people/frank/sounds/222/ | {LIC3} |\n"
          f"| Rain | somebody_else | https://freesound.org/people/hank/sounds/444/ | {LIC4} |\n"
          f"| Mystery Sound | nobody | https://freesound.org/people/nobody/sounds/999/ | {LIC4} |\n\n"
          "## No credit required\n\n| Source | Items | Licence |\n|---|---|---|\n"
          "| Sketchfab CC0 models | 1 | CC0 1.0 |\n| Freesound CC0 sounds | 5 | CC0 1.0 |\n")
    return tmp_path


def by_id(checks):
    return {c.id: c for c in checks}


def test_classify():
    assert qc.classify("CC0")[0] == "cc0"
    assert qc.classify("CC0 (Smithsonian Open Access 3D)")[0] == "cc0"
    assert qc.classify("CC-BY 4.0") == ("ccby", "4.0")
    assert qc.classify("CC-BY") == ("ccby", "")
    assert qc.classify("Attribution 3.0")[0] == "ccby"
    assert qc.classify("CC-BY-NC 4.0")[0] == "restricted"
    assert qc.classify("CC BY-ND 3.0")[0] == "restricted"
    assert qc.classify("CC-BY-SA 4.0")[0] == "restricted"
    assert qc.classify("Mixamo free use (Adobe terms)")[0] == "permissive"
    assert qc.classify("Fab Standard")[0] == "permissive"
    assert qc.classify("whatever")[0] == "unknown"
    assert qc.classify("")[0] == "unknown"


def test_credited_entries_pass(repo):
    c = by_id(qc.run(repo))
    a = c[f"c_credits/entry/sketchfab/{SK_UID_A}"]
    assert a.status == PASS, a.detail          # author case differs, uid link matches, version not in CSV
    assert c["c_credits/entry/freesound/111"].status == PASS   # whitespace in title normalised


def test_missing_credit_fails_with_patch_in_credits_style(repo):
    c = by_id(qc.run(repo))
    b = c[f"c_credits/entry/sketchfab/{SK_UID_B}"]
    assert b.status == FAIL
    assert b.patch == f"| Pot \\| Jar | bob | https://sketchfab.com/models/{SK_UID_B} | {LIC4} |"
    text = qc.patch_text(repo)
    assert "## CC-BY 3D models (Sketchfab), 2" in text
    assert b.patch in text


def test_wrong_author_and_version_fail(repo):
    c = by_id(qc.run(repo))
    assert c["c_credits/entry/freesound/444"].status == FAIL and "author" in c["c_credits/entry/freesound/444"].detail
    w = c["c_credits/entry/freesound/222"]   # CSV says 4.0, CREDITS says 3.0
    assert w.status == FAIL and "4.0" in w.detail


def test_title_author_match_needs_link(repo):
    cr = repo / CAT / "CREDITS.md"
    cr.write_text(cr.read_text().replace("| Temple Gate | Alice | https://sketchfab.com/models/" + SK_UID_A,
                                         "| Temple Gate | alice | see website"))
    a = by_id(qc.run(repo))[f"c_credits/entry/sketchfab/{SK_UID_A}"]
    assert a.status == FAIL and "not a link" in a.detail
    assert f"https://sketchfab.com/models/{SK_UID_A}" in a.patch


def test_cc0_not_required_and_nc_flagged(repo):
    checks = qc.run(repo)
    ids = {c.id for c in checks}
    assert f"c_credits/entry/sketchfab/{SK_UID_C}" not in ids
    nc = [c for c in checks if c.id == f"c_credits/licence/sketchfab/{SK_UID_D}"]
    assert nc and nc[0].status == WARN


def test_summary_checks(repo):
    c = by_id(qc.run(repo))
    assert c["c_credits/ccby_csv/sketchfab/picks_covered"].status == FAIL
    assert SK_UID_B in c["c_credits/ccby_csv/sketchfab/picks_covered"].detail
    assert c["c_credits/ccby_csv/freesound/licence_versions"].status == FAIL
    assert c["c_credits/credits_md/unknown_rows"].status == WARN
    assert "Mystery Sound" in c["c_credits/credits_md/unknown_rows"].detail
    assert c["c_credits/credits_md/count/cc_by_3d_models_sketchfab"].status == WARN       # heading 2, table 1
    assert c["c_credits/credits_md/count/cc_by_sounds_freesound"].status == WARN          # heading 3, table 4
    assert c["c_credits/credits_md/nocredit/sketchfab_cc0_models"].status == PASS
    assert c["c_credits/credits_md/nocredit/freesound_cc0_sounds"].status == WARN


def test_duplicates(repo):
    p = repo / CAT / "freesound_credits_ccby.csv"
    p.write_text(p.read_text() + "111,Drum Hit,erin,CC-BY 3.0,https://freesound.org/people/erin/sounds/111/\n")
    cr = repo / CAT / "CREDITS.md"
    cr.write_text(cr.read_text().replace("| Wind Loop |", f"| Drum Hit | erin | https://freesound.org/people/erin/sounds/111/ | {LIC3} |\n| Wind Loop |"))
    c = by_id(qc.run(repo))
    assert c["c_credits/dup/freesound_credits_ccby.csv"].status == FAIL
    assert c["c_credits/credits_md/duplicates"].status == WARN


def test_missing_credits_md(repo):
    (repo / CAT / "CREDITS.md").unlink()
    c = by_id(qc.run(repo))
    assert c["c_credits/credits_md/exists"].status == FAIL
    assert all(x.status == FAIL for k, x in c.items() if "/entry/" in k)


def test_no_catalogue(tmp_path):
    checks = qc.run(tmp_path)
    assert len(checks) == 1 and checks[0].status == SKIP


def test_deterministic_and_read_only(repo):
    before = sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*"))
    a = [c.to_dict() for c in qc.run(repo)]
    b = [c.to_dict() for c in qc.run(repo)]
    assert a == b
    assert [c["id"] for c in a] == sorted(c["id"] for c in a)
    assert len({c["id"] for c in a}) == len(a)
    assert sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*")) == before


def test_real_repo_smoke():
    checks = qc.run(REPO)
    assert checks
    assert all(c.suite == qc.SUITE and c.status in (PASS, FAIL, WARN, SKIP) for c in checks)
    assert len({c.id for c in checks}) == len(checks)
    assert len(checks) < 2000
