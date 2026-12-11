import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import check_pr_scope as s  # noqa: E402
import fold_changes as f  # noqa: E402

ISSUE = """### What to do
Build sc02 animatic

### Folders this task will change
- `studio/episodes/s1e01_the_scribe/sc02/`
- studio/cast/vyasa.md

### Done when
_No response_
"""


def test_parse_folders():
    assert s.parse_folders(ISSUE) == ["studio/episodes/s1e01_the_scribe/sc02/", "studio/cast/vyasa.md"]
    assert s.parse_folders("no heading here\n- a/") == []


def test_is_allowed():
    fl = ["studio/cast/", "docs/NEXT_TASKS.md"]
    assert s.is_allowed("studio/cast/x/y.md", fl)
    assert s.is_allowed("docs/NEXT_TASKS.md", fl)
    assert s.is_allowed("docs/changes/2026-12-12-x.md", fl)
    assert not s.is_allowed("studio/castle/a.md", fl)
    assert not s.is_allowed("docs/NEXT_TASKS.md.bak", fl)


def test_overlaps():
    assert s.overlaps(["studio/cast/"], ["studio/cast/vyasa.md"])
    assert not s.overlaps(["studio/cast/"], ["studio/castle/"])


def test_linked_issue():
    assert s.linked_issue("Fixes the thing.\n\nCloses #50") == 50
    assert s.linked_issue("see #50") is None


def test_evaluate():
    note = "docs/changes/2026-12-12-x.md"
    ok, _ = s.evaluate(["studio/cast/a.md", note], [note], ["studio/cast/"], False)
    assert ok == []
    errs, _ = s.evaluate(["docs/MASTER_PROGRESS_SHEET.md", "world/x.py"], [], ["studio/cast/"], False)
    text = "\n".join(errs)
    assert "Generated" in text and "outside" in text and "change note" in text
    errs, _ = s.evaluate([note], [note], None, False)
    assert any("No task issue" in e for e in errs)
    errs, _ = s.evaluate([note], [note], None, True)
    assert errs == []


def _mk(tmp_path, notes):
    (tmp_path / "docs/changes").mkdir(parents=True)
    (tmp_path / "docs/STATUS.md").write_text("# Status\n\nintro\n")
    (tmp_path / "docs/history.md").write_text("# History\n")
    for name, body in notes.items():
        (tmp_path / "docs/changes" / name).write_text(body)


def test_fold_is_deterministic_and_idempotent(tmp_path):
    _mk(tmp_path, {
        "2026-12-12-b.md": "# Second\n\nPR: #52\nAccount: B\n",
        "2026-12-11-a.md": "# First\n\nPR: #?\nAccount: -\n",
        "README.md": "# readme",
    })
    assert f.main(["--repo", str(tmp_path)]) == 0
    st = (tmp_path / "docs/STATUS.md").read_text()
    assert st.index("Second") < st.index("First")
    assert "PR #52, acct B" in st and "PR #?" not in st and "readme" not in st
    assert f.main(["--repo", str(tmp_path), "--check"]) == 0
    # editing the generated block by hand is undone
    (tmp_path / "docs/STATUS.md").write_text(st.replace("Second", "Hand edit"))
    assert f.main(["--repo", str(tmp_path), "--check"]) == 1


def test_fold_rejects_bad_names(tmp_path):
    _mk(tmp_path, {"Notes.md": "# x"})
    assert f.main(["--repo", str(tmp_path), "--check"]) == 1


def test_real_repo_notes_folded():
    assert f.main(["--check"]) == 0
