import json
import subprocess
import sys
import types
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import pytest  # noqa: E402

import qa_gate  # noqa: E402
import run_qa  # noqa: E402
from qa_common import Check, FAIL, PASS, SKIP, WARN  # noqa: E402


def C(cid, status, target="studio/x.json", detail=""):
    return Check(suite=cid.split("/", 1)[0], id=cid, target=target, name="rule", status=status, detail=detail)


@pytest.fixture
def fake_run(monkeypatch):
    """Set the checks that run_qa.run_all returns."""
    box = {"checks": []}
    monkeypatch.setattr(run_qa, "run_all", lambda repo: sorted(box["checks"], key=lambda c: (c.suite, c.id)))
    return box


def write_baseline(path, checks):
    path.write_text(qa_gate.render_baseline(checks), encoding="utf-8")
    return path


def test_new_fail_detected(tmp_path, fake_run):
    base = write_baseline(tmp_path / "b.json", [C("s/a", PASS), C("s/b", FAIL), C("s/c", WARN)])
    fake_run["checks"] = [C("s/a", FAIL, detail="broke"), C("s/b", FAIL), C("s/c", WARN), C("s/new", FAIL)]
    r = qa_gate.gate(tmp_path, base)
    assert not r["ok"]
    assert [x["id"] for x in r["newly_failing"]] == ["s/a", "s/new"]
    assert r["newly_failing"][0]["before"] == PASS and r["newly_failing"][1]["before"] is None
    assert [x["id"] for x in r["new_checks"]] == ["s/new"]
    assert "NEWLY FAILING" in qa_gate.render_text(r)
    assert qa_gate.main(["--repo", str(tmp_path), "--baseline", str(base)]) == 1


def test_known_failures_and_warn_moves_do_not_block(tmp_path, fake_run):
    base = write_baseline(tmp_path / "b.json", [C("s/a", PASS), C("s/b", FAIL), C("s/skip", SKIP)])
    fake_run["checks"] = [C("s/a", WARN), C("s/b", FAIL), C("s/skip", FAIL)]
    r = qa_gate.gate(tmp_path, base)
    assert [x["id"] for x in r["newly_failing"]] == ["s/skip"]          # skip -> fail blocks
    fake_run["checks"] = [C("s/a", WARN), C("s/b", FAIL), C("s/skip", SKIP)]
    r = qa_gate.gate(tmp_path, base)
    assert r["ok"] and [x["id"] for x in r["status_changes"]] == ["s/a"]


def test_fixed_new_and_removed_reported(tmp_path, fake_run):
    base = write_baseline(tmp_path / "b.json", [C("s/a", FAIL), C("s/b", PASS), C("s/gone", FAIL)])
    fake_run["checks"] = [C("s/a", PASS), C("s/b", PASS), C("s/fresh", WARN)]
    r = qa_gate.gate(tmp_path, base)
    assert r["ok"]
    assert [x["id"] for x in r["newly_fixed"]] == ["s/a"]
    assert [x["id"] for x in r["new_checks"]] == ["s/fresh"]
    assert r["removed_checks"] == [{"id": "s/gone", "before": FAIL}]
    assert "--update-baseline" in qa_gate.render_text(r)


def test_missing_baseline_counts_every_failure(tmp_path, fake_run):
    fake_run["checks"] = [C("s/a", FAIL), C("s/b", PASS)]
    r = qa_gate.gate(tmp_path, tmp_path / "missing.json")
    assert not r["ok"] and [x["id"] for x in r["newly_failing"]] == ["s/a"]


def test_update_baseline_deterministic(tmp_path, fake_run, capsys):
    checks = [C("z/2", PASS), C("a/1", FAIL), C("m/x", WARN), C("a/0", SKIP)]
    fake_run["checks"] = checks
    out = tmp_path / "b.json"
    assert qa_gate.main(["--repo", str(tmp_path), "--baseline", str(out), "--update-baseline"]) == 0
    first = out.read_bytes()
    fake_run["checks"] = list(reversed(checks))
    assert qa_gate.main(["--repo", str(tmp_path), "--baseline", str(out), "--update-baseline"]) == 0
    assert out.read_bytes() == first
    data = json.loads(first)
    assert list(data["checks"]) == sorted(data["checks"])
    assert data["checks"]["a/1"] == FAIL and data["counts"]["total"] == 4
    assert first.endswith(b"\n")
    # And the gate passes right after an update.
    assert qa_gate.main(["--repo", str(tmp_path), "--baseline", str(out)]) == 0


def test_duplicate_ids_take_worst_status(tmp_path, fake_run):
    base = write_baseline(tmp_path / "b.json", [C("s/a", PASS)])
    fake_run["checks"] = [C("s/a", PASS), C("s/a", FAIL)]
    r = qa_gate.gate(tmp_path, base)
    assert not r["ok"] and any("duplicate" in n for n in r["notes"])


def _mod(suite, fn):
    m = types.ModuleType(f"fake_{suite}")
    m.SUITE, m.TITLE, m.run = suite, suite, fn
    return m


def test_suite_exception_is_gate_failure(tmp_path, monkeypatch):
    def boom(repo):
        raise KeyError("shots")
    good = _mod("good", lambda repo: [C("good/a", PASS)])
    bad = _mod("bad", boom)
    monkeypatch.setattr(run_qa, "SUITES", [good, bad])   # real run_all raises on `bad`
    base = write_baseline(tmp_path / "b.json", [C("good/a", PASS), C("bad/x", FAIL), C("bad/y", PASS)])
    r = qa_gate.gate(tmp_path, base)
    assert not r["ok"]
    assert r["newly_failing"] == []
    [e] = r["suite_errors"]
    assert e["suite"] == "bad" and "KeyError" in e["error"] and "boom" in e["where"]
    assert r["removed_checks"] == []           # the errored suite's checks are not "removed"
    assert "SUITE ERROR bad" in qa_gate.render_text(r)
    # --update-baseline refuses while a suite errors, and leaves the file alone.
    before = base.read_bytes()
    assert qa_gate.main(["--repo", str(tmp_path), "--baseline", str(base), "--update-baseline"]) == 1
    assert base.read_bytes() == before


def test_target_paths_parsing():
    tp = qa_gate.target_paths
    assert tp("studio/episodes/ep01/shots.json#A01") == ["studio/episodes/ep01/shots.json"]
    assert tp("studio/refs/asset-catalogue/CREDITS.md:134") == ["studio/refs/asset-catalogue/CREDITS.md"]
    assert tp("a/x.csv, a/y.csv") == ["a/x.csv", "a/y.csv"]
    assert tp("a/m.csv vs a/INVENTORY.md") == ["a/m.csv", "a/INVENTORY.md"]
    assert tp("studio/refs/library (10 rows)") == ["studio/refs/library"]
    assert qa_gate.touches("studio/refs/library/REF-*_analysis.md", {"studio/refs/library/REF-0001_analysis.md"})
    assert qa_gate.touches("studio/episodes/s1e01/sc01", {"studio/episodes/s1e01/sc01/shots.json"})
    assert not qa_gate.touches("studio/episodes/s1e01/sc01", {"studio/episodes/s1e01/sc010/x"})


def test_changed_only_filters_by_target(tmp_path, fake_run, monkeypatch):
    base = write_baseline(tmp_path / "b.json", [C("s/a", PASS), C("s/b", PASS), C("s/gone", PASS)])
    fake_run["checks"] = [C("s/a", FAIL, target="studio/episodes/ep01/shots.json#A01"),
                          C("s/b", FAIL, target="studio/cast/arjuna/passport.md")]
    monkeypatch.setattr(qa_gate, "changed_files", lambda repo, base: ({"studio/episodes/ep01/shots.json"}, []))
    r = qa_gate.gate(tmp_path, base, changed_only=True, base="main")
    assert r["scope"] == "changed-only vs main" and r["compared"] == 1
    assert [x["id"] for x in r["newly_failing"]] == ["s/a"]
    assert r["removed_checks"] == []
    # Untouched target: its new failure is out of scope.
    monkeypatch.setattr(qa_gate, "changed_files", lambda repo, base: ({"docs/README.md"}, []))
    assert qa_gate.gate(tmp_path, base, changed_only=True, base="main")["ok"]
    # Shared QA code changed: falls back to the full gate.
    monkeypatch.setattr(qa_gate, "changed_files", lambda repo, base: ({"tools/studio_hub/qa_common.py"}, []))
    r = qa_gate.gate(tmp_path, base, changed_only=True, base="main")
    assert r["scope"] == "full" and len(r["newly_failing"]) == 2
    # Cannot tell what changed: full gate.
    monkeypatch.setattr(qa_gate, "changed_files", lambda repo, base: (None, ["no base"]))
    assert qa_gate.gate(tmp_path, base, changed_only=True, base="main")["scope"] == "full"


def _git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(repo)})


def test_changed_files_from_git(tmp_path):
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    (repo / "a.txt").write_text("1")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "base")
    _git(repo, "checkout", "-qb", "feature")
    (repo / "b.txt").write_text("2")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "feat")
    (repo / "c.txt").write_text("untracked")
    assert qa_gate.default_base(repo) == "main"
    files, notes = qa_gate.changed_files(repo, "main")
    assert files == {"b.txt", "c.txt"} and notes == []
    files, notes = qa_gate.changed_files(repo, "no-such-ref")
    assert files is None and notes
    assert qa_gate.changed_files(repo, None)[0] is None


def test_json_output(tmp_path, fake_run, capsys):
    base = write_baseline(tmp_path / "b.json", [C("s/a", PASS)])
    fake_run["checks"] = [C("s/a", FAIL)]
    assert qa_gate.main(["--repo", str(tmp_path), "--baseline", str(base), "--json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["ok"] is False and data["newly_failing"][0]["id"] == "s/a"
