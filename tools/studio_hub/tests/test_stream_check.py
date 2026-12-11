"""Tests for the parallel-stream folder guard (synthetic snapshots; no network).

    python3 -m pytest tools/studio_hub/tests/test_stream_check.py -q
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import stream_check as sc  # noqa: E402


def _stream(sid, paths, allowed, pushed=True, prs=None, **extra):
    s = {"id": sid, "name": sid, "branch": f"claude/{sid.lower()}", "allowed": allowed, "pushed": pushed,
         "files": [{"path": p, "status": "modified"} for p in paths] if pushed else [], "prs": prs or []}
    s.update(extra)
    return s


def _snap(*streams, t1=None):
    d = {"repo": "o/r", "base": "main", "fetched_at": "2026-12-11T00:00:00Z", "streams": list(streams)}
    if t1:
        d["t1_base_check"] = t1
    return d


CLEAN = _snap(
    _stream("T1", ["studio/tools/blender/concept_rebuild/a.py"], ["studio/tools/blender/concept_rebuild/"]),
    _stream("T2", ["world/unbuilt_worlds/x/y.blend", "studio/fx/dwaraka_water/f.py"],
            ["studio/assets/india_pack/", "studio/fx/dwaraka_water/", "world/unbuilt_worlds/"]),
    _stream("T4", ["tools/studio_hub/a.py", "docs/QA_AUDIT_REPORT.md"],
            ["tools/studio_hub/", "docs/QA_AUDIT_REPORT.md"],
            prs=[{"number": 41, "state": "open", "merged": False, "draft": True, "title": "hub"}]),
)


def test_is_allowed_folder_and_exact_file():
    allowed = ["tools/studio_hub/", "docs/QA_AUDIT_REPORT.md"]
    assert sc.is_allowed("tools/studio_hub/x/y.py", allowed)
    assert sc.is_allowed("docs/QA_AUDIT_REPORT.md", allowed)
    assert not sc.is_allowed("docs/QA_AUDIT_REPORT.md.bak", allowed)
    assert not sc.is_allowed("tools/studio_hub_other/a.py", allowed)  # prefix must end at a folder
    assert not sc.is_allowed("docs/STATUS.md", allowed)


def test_clean_snapshot_ok():
    r = sc.analyze(CLEAN)
    assert r["ok"]
    assert r["overlap_paths"] == {} and r["pair_overlaps"] == []
    assert all(not v["violations"] for v in r["streams"].values())
    assert r["streams"]["T2"]["files_changed"] == 2


def test_violations_detected():
    snap = _snap(
        _stream("T1", ["studio/tools/blender/concept_rebuild/a.py", "docs/STATUS.md", "studio/cast/arjuna/passport.json"],
                ["studio/tools/blender/concept_rebuild/"]),
        _stream("T3", ["studio/episodes/e1/shots.json"], ["studio/episodes/", "studio/cast/"]),
    )
    r = sc.analyze(snap)
    assert not r["ok"]
    assert r["streams"]["T1"]["violations"] == ["docs/STATUS.md", "studio/cast/arjuna/passport.json"]
    assert r["streams"]["T3"]["violations"] == []


def test_rename_old_path_counts():
    s = _stream("T3", [], ["studio/episodes/"])
    s["files"] = [{"path": "studio/episodes/new.json", "status": "renamed", "previous_path": "docs/old.json"}]
    r = sc.analyze(_snap(s))
    assert r["streams"]["T3"]["violations"] == ["docs/old.json"]


def test_overlaps_detected_pairwise():
    shared = "docs/STATUS.md"
    snap = _snap(
        _stream("T1", ["studio/tools/blender/concept_rebuild/a.py", shared], ["studio/tools/blender/concept_rebuild/"]),
        _stream("T2", [shared, "world/unbuilt_worlds/a.txt"], ["world/unbuilt_worlds/"]),
        _stream("T4", [shared, "tools/studio_hub/a.py", "world/unbuilt_worlds/a.txt"], ["tools/studio_hub/"]),
    )
    r = sc.analyze(snap)
    assert r["overlap_paths"] == {shared: ["T1", "T2", "T4"], "world/unbuilt_worlds/a.txt": ["T2", "T4"]}
    pairs = {tuple(p["streams"]): p["paths"] for p in r["pair_overlaps"]}
    assert pairs == {("T1", "T2"): [shared], ("T1", "T4"): [shared],
                     ("T2", "T4"): [shared, "world/unbuilt_worlds/a.txt"]}
    assert r["streams"]["T2"]["overlaps"] == [shared, "world/unbuilt_worlds/a.txt"]
    assert not r["ok"]


def test_not_pushed_stream_has_no_files_or_overlaps():
    snap = _snap(_stream("T1", [], ["studio/tools/blender/concept_rebuild/"], pushed=False),
                 _stream("T3", ["studio/cast/a/p.json"], ["studio/cast/"]))
    r = sc.analyze(snap)
    assert r["streams"]["T1"] == {"branch": "claude/t1", "pushed": False, "files_changed": 0, "violations": [],
                                  "prs": [], "overlaps": []}
    assert "not pushed yet" in sc.render_table(snap, r)
    assert "Not pushed yet" in sc.render_md(snap, r)


def test_render_deterministic_and_reports():
    snap = _snap(_stream("T1", ["docs/x.md"], ["studio/tools/blender/concept_rebuild/"]),
                 _stream("T2", ["docs/x.md"], ["docs/"],
                         prs=[{"number": 9, "state": "closed", "merged": True, "title": "b"},
                              {"number": 3, "state": "open", "merged": False, "draft": False, "title": "a"}]),
                 t1={"pr": 37, "available": True, "pr_head_ref": "h", "pr_head_sha": "a" * 40, "pr_state": "merged",
                     "branch_merge_base": "a" * 40, "pr_head_is_merge_base": True, "pr_head_vs_branch_status": "ahead",
                     "pr_head_vs_branch_ahead_by": 4, "pr_head_vs_branch_behind_by": 0,
                     "pr_head_ancestor_of_branch": True})
    r = sc.analyze(snap)
    t1, t2 = sc.render_table(snap, r), sc.render_table(snap, sc.analyze(json.loads(json.dumps(snap))))
    assert t1 == t2
    assert "VIOLATION T1: docs/x.md" in t1 and "OVERLAP T1+T2: docs/x.md" in t1
    assert "#3 open, #9 merged" in t1
    assert "the merge base of T1 with main is exactly the PR head" in t1
    md = sc.render_md(snap, r)
    assert md == sc.render_md(snap, r)
    assert "- T1: `docs/x.md`" in md and "- T1 + T2: `docs/x.md`" in md and "NOT OK" in md


def test_folder_summary_collapses_many_subfolders():
    s = _stream("T3", [f"studio/cast/c{i:02d}/passport.json" for i in range(20)] + ["studio/episodes/index.json"],
                ["studio/episodes/", "studio/cast/"])
    assert sc.folder_summary(s) == [("studio/cast/* (20 subfolders)", 20), ("studio/episodes/", 1)]


def test_offline_main_reads_snapshot_without_network(tmp_path, monkeypatch):
    snap_path = tmp_path / "snap.json"
    sc.write_snapshot(CLEAN, snap_path)
    md_path = tmp_path / "STREAMS.md"

    def boom(*a, **k):
        raise AssertionError("network/subprocess used in offline mode")

    monkeypatch.setattr(sc.subprocess, "run", boom)
    monkeypatch.setattr(sc, "gh_get", boom)
    assert sc.main(["--snapshot", str(snap_path), "--md", str(md_path), "--strict"]) == 0
    assert "OK, every stream stays in its folders" in md_path.read_text()


def test_strict_exit_code_on_problem(tmp_path, capsys):
    snap_path = tmp_path / "snap.json"
    sc.write_snapshot(_snap(_stream("T1", ["docs/x.md"], ["studio/"])), snap_path)
    assert sc.main(["--snapshot", str(snap_path), "--strict"]) == 1
    assert sc.main(["--snapshot", str(snap_path)]) == 0
    assert "VIOLATION T1" in capsys.readouterr().out


def test_write_snapshot_sorted_and_stable(tmp_path):
    p1, p2 = tmp_path / "a.json", tmp_path / "b.json"
    sc.write_snapshot(CLEAN, p1)
    sc.write_snapshot(json.loads(p1.read_text()), p2)
    assert p1.read_text() == p2.read_text()


def test_committed_snapshot_is_consistent():
    """The checked-in snapshot loads offline, covers the four streams and matches the configured folders."""
    if not sc.SNAPSHOT.exists():
        pytest.skip("no snapshot yet")
    snap = sc.load_snapshot()
    assert [s["id"] for s in snap["streams"]] == ["T1", "T2", "T3", "T4"]
    for s, cfg in zip(snap["streams"], sc.STREAMS):
        assert s["branch"] == cfg["branch"] and s["allowed"] == cfg["allowed"]
        paths = [f["path"] for f in s.get("files", [])]
        assert paths == sorted(paths)
    sc.analyze(snap)  # must not raise


def test_cli_offline_subprocess():
    if not sc.SNAPSHOT.exists():
        pytest.skip("no snapshot yet")
    out = subprocess.run([sys.executable, str(HUB / "stream_check.py")], capture_output=True, text=True,
                         env={"PATH": "/nonexistent"}, check=True).stdout
    assert out.startswith("Streams vs main")
