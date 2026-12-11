"""Tests for tools/studio_hub/build_progress_sheet.py (stdlib + pytest; read-only on the real repo).

    python3 -m pytest tools/studio_hub/tests/test_progress_sheet.py -q
"""
from __future__ import annotations

import csv
import importlib.util
import json
import re
import shutil
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[1]
REPO = HUB.parents[1]
spec = importlib.util.spec_from_file_location("build_progress_sheet", HUB / "build_progress_sheet.py")
bps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bps)

SECTIONS = ["## Executive summary", "## Episodes", "## Cast", "## Worlds", "## Concept rebuild",
            "## Asset archive (per source)", "## CC-BY credit status", "## Hardware and people queue",
            "## Gates waiting on sai", "## Today's parallel streams (11 Dec 2026)", "## Open PRs", "## QA",
            "## Contradictions between repo files"]


@pytest.fixture(scope="module")
def sheet() -> str:
    return bps.build(REPO, existing="")


def tmp_repo(tmp_path: Path) -> Path:
    """A throwaway repo view: real top-level folders symlinked, docs/ and tools/studio_hub/ as real copies,
    so writing the sheet or qa_results.json never touches the checkout."""
    root = tmp_path / "repo"
    root.mkdir()
    for p in REPO.iterdir():
        if p.name in (".git", "docs", "tools"):
            continue
        (root / p.name).symlink_to(p)
    (root / "docs").mkdir()
    for p in (REPO / "docs").iterdir():
        if p.name != "MASTER_PROGRESS_SHEET.md":
            (root / "docs" / p.name).symlink_to(p)
    (root / "tools/studio_hub/data").mkdir(parents=True)
    snap = REPO / bps.PR_SNAPSHOT
    if snap.exists():
        shutil.copy(snap, root / bps.PR_SNAPSHOT)
    return root


def test_deterministic(sheet):
    assert bps.build(REPO, existing="") == sheet
    assert sheet.endswith("\n") and not sheet.endswith("\n\n")


def test_sections_present_in_order(sheet):
    pos = [sheet.find(s) for s in SECTIONS]
    assert all(p >= 0 for p in pos), [s for s, p in zip(SECTIONS, pos) if p < 0]
    assert pos == sorted(pos)


def test_no_emoji(sheet):
    assert not re.search("[\U0001F300-\U0001FAFF☀-➿]", sheet)


def test_episode_rows(sheet):
    eps = re.findall(r"^\| (S\dE\d\d) \|", sheet, re.M)
    assert len(eps) == 24 and eps[0] == "S1E01" and eps[-1] == "S7E24"
    assert re.search(r"^\| Pilot \|", sheet, re.M) and re.search(r"^\| Teaser \|", sheet, re.M)


def test_counts_match_independent_reads(sheet):
    cat = REPO / "studio/refs/asset-catalogue"
    with open(cat / "megascans_picks.csv", encoding="utf-8-sig", newline="") as f:
        ms = sum(1 for _ in csv.DictReader(f))
    assert f"of {ms:,} megascans_picks.csv rows (batch" in sheet

    teaser = json.loads((REPO / "studio/episodes/ep01_arjuna_vs_karna/shots.json").read_text())
    n = len(teaser["shots"])
    ai = sum(1 for s in teaser["shots"] if s.get("route") == "ai")
    assert f"| Teaser | The Anjalika (returns in ep 21) | " in sheet
    assert re.search(rf"^\| Teaser \|[^|]*\|[^|]*\| {n} \| 3d {n - ai}, ai {ai} \|", sheet, re.M)

    specs = [p for p in (REPO / "studio/tools/blender/concept_rebuild/specs").glob("*.py")
             if not p.name.startswith("_")]
    with open(REPO / "studio/refs/library/03_concepts.csv", encoding="utf-8-sig", newline="") as f:
        nc = sum(1 for _ in csv.DictReader(f))
    with open(REPO / "studio/refs/library/07_deep_style_matrix.csv", encoding="utf-8-sig", newline="") as f:
        nr = sum(1 for _ in csv.DictReader(f))
    assert f"{len(specs)} of {nc + nr:,} specs" in sheet

    gates = re.findall(r"^- \[( |x)\]", (REPO / "docs/NEXT_TASKS.md").read_text(), re.M)
    assert f"{gates.count(' ')} open of {len(gates)}." in sheet

    with open(cat / "freesound_credits_ccby.csv", encoding="utf-8-sig", newline="") as f:
        fs = sum(1 for _ in csv.DictReader(f))
    assert re.search(rf"^\| Freesound \| {fs:,} \| {fs:,} \|", sheet, re.M)


def test_reported_numbers_are_labelled(sheet):
    assert "per sai's 11:10 IST status on 11 Dec 2026" in sheet
    assert "1,206" in sheet


def test_qa_absent_then_present(tmp_path):
    root = tmp_repo(tmp_path)
    out = bps.build(root, existing="")
    assert "run `python3 tools/studio_hub/run_qa.py`" in out
    assert "qa_results.json` is absent" in out

    checks = ([dict(suite="a_shots", id=f"a{i}", target="x", name="n", status="pass") for i in range(3)]
              + [dict(suite="a_shots", id="a9", target="x", name="n", status="fail"),
                 dict(suite="c_credits", id="c1", target="x", name="n", status="warn")])
    (root / bps.QA_RESULTS).write_text(json.dumps(checks))
    out = bps.build(root, existing="")
    assert "| a_shots | 3 | 1 | 0 | 0 | 4 |" in out
    assert "| c_credits | 0 | 0 | 1 | 0 | 1 |" in out
    assert "| all | 3 | 1 | 1 | 0 | 5 |" in out
    assert "3 pass, 1 fail, 1 warn, 0 skip in 2 suites" in out


def test_cli_check_and_header_kept(tmp_path):
    root = tmp_repo(tmp_path)
    assert bps.main(["--repo", str(root), "--check"]) == 1          # no sheet yet
    assert bps.main(["--repo", str(root)]) == 0
    assert bps.main(["--repo", str(root), "--check"]) == 0          # idempotent
    sheet = root / bps.SHEET
    text = sheet.read_text()
    custom = text.replace("Numbers that sai gave in chat", "HAND NOTE: numbers that sai gave in chat")
    sheet.write_text(custom)
    assert bps.main(["--repo", str(root), "--check"]) == 0          # header edits are kept, not "out of date"
    assert bps.main(["--repo", str(root)]) == 0
    assert "HAND NOTE: numbers that sai gave in chat" in sheet.read_text()
    sheet.write_text(custom.replace("## Cast", "## Cast (edited by hand)"))
    assert bps.main(["--repo", str(root), "--check"]) == 1          # generated part edited -> stale


def test_real_sheet_up_to_date():
    """The committed sheet matches the generator (run the generator if this fails)."""
    p = REPO / bps.SHEET
    if not p.exists():
        pytest.skip("sheet not generated yet")
    assert bps.build(REPO) == p.read_text(encoding="utf-8")
