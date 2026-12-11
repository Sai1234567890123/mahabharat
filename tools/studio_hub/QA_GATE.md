# QA gate (ratchet)

`tools/studio_hub/qa_gate.py` runs the same seven QA suites as `run_qa.py` and compares every
check with `tools/studio_hub/qa_baseline.json`, which maps each check id to its status
(`pass`, `fail`, `warn` or `skip`). The failures already known on `main` are in the baseline,
so they don't block a PR. Only a **new** failure does.

The gate exits 1 when:

- a check is `fail` now but was `pass`, `warn` or `skip` in the baseline, or isn't in it yet
- a suite raises an exception. The gate names the suite and prints the exception and its last
  traceback frames. The other suites still run.

These are reported but never block: newly fixed checks, new checks that don't fail, removed
checks, and other moves such as `pass -> warn`.

The gate writes nothing except the baseline, and only with `--update-baseline`. It needs only
the Python 3 standard library.

## Before you open a PR

Each stream (concept rebuild, India asset pack and worlds, episodes and cast) runs this one
command from the repo root:

```bash
python3 tools/studio_hub/qa_gate.py
```

`PASS: no new failures.` means you can open the PR. On `FAIL`, the `NEWLY FAILING` section lists
each check id, its file (with the item after `#` or the line after `:`) and the reason. Fix the
file and run the command again.

Options:

| Flag | What it does |
|---|---|
| `--changed-only` | Compares only the checks whose target file this branch touched. It uses `git diff --name-only <base>...HEAD`, plus uncommitted and untracked files. If a suite's own `qa_*.py` changed, it compares all of that suite's checks. If `run_qa.py`, `qa_common.py` or `qa_gate.py` changed, it runs the full gate. |
| `--base REF` | The ref to diff against for `--changed-only`. The default is `origin/main`, or `main` if there is no `origin/main`. |
| `--json` | Prints the result as JSON: `ok`, `counts`, `newly_failing`, `newly_fixed`, `new_checks`, `status_changes`, `removed_checks`, `suite_errors` and `notes`. |
| `--update-baseline` | Rewrites `qa_baseline.json` from the current results. |

The full gate (no flag) is the one to trust. Some checks read more than one file: the asset id
checks in `d_assets`, for example, compare the pick lists, the master register and the
inventory with each other. A change in one file can then fail a check whose target is another
file, and `--changed-only` would miss that. Use `--changed-only` when you want to look only at
your own files.

In a shallow clone with no merge base, `--changed-only` falls back to a two-dot diff and says
so in a note. A two-dot diff can list extra files, which is safe. If the base ref is missing
altogether, it runs the full gate.

## Accepting a change (updating the baseline)

The baseline only ratchets when someone updates it on purpose:

```bash
python3 tools/studio_hub/qa_gate.py --update-baseline
git add tools/studio_hub/qa_baseline.json
```

- **You fixed failures.** The gate passes anyway and suggests the update. Update and commit the
  baseline in the same PR, so the fixed checks can't fail again without blocking.
- **A new failure is expected and accepted**, for example a shot that waits on an asset another
  stream is adding today. Update the baseline and say in the PR which check ids you accepted and
  why. Reviewers see them as `"pass"` → `"fail"` lines in the `qa_baseline.json` diff.
- **A check id was renamed or a suite changed.** Update the baseline in the PR that changes the
  suite.

`--update-baseline` refuses to run while a suite errors, because that suite's checks would drop
out of the baseline. The file is sorted and has no timestamps, so the same results always give
the same bytes. When two PRs both touch it, take either side of the conflict and run
`--update-baseline` again after the merge.

## Suggested GitHub Actions workflow

This is a suggestion only: no `.github/` file has been added. Save it as
`.github/workflows/qa-gate.yml` to run the gate on every PR into `main`.

```yaml
name: QA gate
on:
  pull_request:
    branches: [main]
    paths:
      - "studio/**"
      - "archive/**"
      - "tools/studio_hub/**"
jobs:
  qa-gate:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0          # full history, so --changed-only has a merge base
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Unit tests for the QA suites and the gate
        run: |
          python -m pip install --quiet pytest
          python -m pytest tools/studio_hub/tests -q
      - name: QA gate (blocks on new failures)
        run: python tools/studio_hub/qa_gate.py
      - name: QA gate JSON (for the job summary)
        if: always()
        run: |
          python tools/studio_hub/qa_gate.py --json > qa_gate.json || true
          python - <<'EOF' >> "$GITHUB_STEP_SUMMARY"
          import json
          r = json.load(open("qa_gate.json"))
          print(f"**QA gate: {'pass' if r['ok'] else 'FAIL'}**, {r['counts']['fail']} known failures\n")
          for key in ("newly_failing", "newly_fixed", "new_checks", "removed_checks"):
              print(f"- {key}: {len(r[key])}")
          for e in r["suite_errors"]:
              print(f"- suite error `{e['suite']}`: {e['error']}")
          EOF
```
