# License, Citation, and CI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an MIT license, GitHub citation metadata, and automated tests for Python 3.10–3.12.

**Architecture:** Three repository-level files provide independent concerns: `LICENSE` defines reuse terms, `CITATION.cff` defines citation metadata, and `.github/workflows/tests.yml` runs the existing test suite. Runtime package code and dependencies remain unchanged.

**Tech Stack:** MIT License, Citation File Format 1.2.0, GitHub Actions, pytest, Python 3.10–3.12

## Global Constraints

- Copyright holder is Chayan Roychoudhury and copyright year is 2026.
- Citation ORCID is `https://orcid.org/0000-0001-5008-5522`.
- Citation version is `0.1.0` with release date `2026-07-14`.
- CI runs for pushes and pull requests targeting `main`.
- No runtime source files, package behavior, or dependencies may change.

---

### Task 1: Add licensing and citation metadata

**Files:**
- Create: `LICENSE`
- Create: `CITATION.cff`

**Interfaces:**
- Consumes: Project identity and version from the approved design and `pyproject.toml`.
- Produces: Standard MIT reuse terms and GitHub-readable citation metadata.

- [ ] **Step 1: Create the MIT license**

Create `LICENSE` with exactly:

```text
MIT License

Copyright (c) 2026 Chayan Roychoudhury

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 2: Create citation metadata**

Create `CITATION.cff` with exactly:

```yaml
cff-version: 1.2.0
message: "If you use qmc_tpe in your work, please cite it using this metadata."
type: software
title: "qmc_tpe: Space-filling startup designs for Optuna TPE"
authors:
  - family-names: Roychoudhury
    given-names: Chayan
    orcid: https://orcid.org/0000-0001-5008-5522
repository-code: https://github.com/chayanroyc/qmc_tpe
version: 0.1.0
date-released: 2026-07-14
license: MIT
```

- [ ] **Step 3: Validate citation values**

Run:

```bash
python - <<'PY'
from pathlib import Path
import yaml

data = yaml.load(Path("CITATION.cff").read_text(), Loader=yaml.BaseLoader)
assert data["cff-version"] == "1.2.0"
assert data["authors"][0]["family-names"] == "Roychoudhury"
assert data["authors"][0]["orcid"] == "https://orcid.org/0000-0001-5008-5522"
assert data["version"] == "0.1.0"
assert data["license"] == "MIT"
print("citation metadata: ok")
PY
```

Expected: `citation metadata: ok` and exit status 0.

- [ ] **Step 4: Commit licensing and citation**

```bash
git add LICENSE CITATION.cff
git commit -m "docs: add license and citation metadata"
```

### Task 2: Add GitHub Actions test workflow

**Files:**
- Create: `.github/workflows/tests.yml`

**Interfaces:**
- Consumes: The `test` optional dependency declared in `pyproject.toml` and the existing pytest suite.
- Produces: A GitHub Actions status check for Python 3.10, 3.11, and 3.12.

- [ ] **Step 1: Create the test workflow**

Create `.github/workflows/tests.yml` with exactly:

```yaml
name: Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.10", "3.11", "3.12"]
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip
          cache-dependency-path: pyproject.toml
      - name: Install package and test dependencies
        run: python -m pip install -e '.[test]'
      - name: Run tests
        run: python -m pytest -q
```

- [ ] **Step 2: Validate workflow structure**

Run:

```bash
python - <<'PY'
from pathlib import Path
import yaml

data = yaml.load(
    Path(".github/workflows/tests.yml").read_text(), Loader=yaml.BaseLoader
)
assert data["on"]["push"]["branches"] == ["main"]
assert data["on"]["pull_request"]["branches"] == ["main"]
matrix = data["jobs"]["test"]["strategy"]["matrix"]["python-version"]
assert matrix == ["3.10", "3.11", "3.12"]
runs = [step.get("run") for step in data["jobs"]["test"]["steps"]]
assert "python -m pip install -e '.[test]'" in runs
assert "python -m pytest -q" in runs
print("workflow structure: ok")
PY
```

Expected: `workflow structure: ok` and exit status 0.

- [ ] **Step 3: Run the existing test suite**

Run on the current host:

```bash
PYTHONPATH="$HOME/.local/lib/python3.10/site-packages:$PWD/.." python -m pytest -q
```

Expected: `57 passed` with the existing Sobol balance warning and exit status 0.

- [ ] **Step 4: Confirm the diff is scoped**

Run:

```bash
git status --short
git diff --check
git diff --stat HEAD~1
```

Expected: only `.github/workflows/tests.yml` is uncommitted; no whitespace errors; previously committed design and metadata files are the only other changes since the initial package commit.

- [ ] **Step 5: Commit CI**

```bash
git add .github/workflows/tests.yml
git commit -m "ci: test supported Python versions"
```

- [ ] **Step 6: Verify final repository state**

Run:

```bash
git status --short
git log -3 --oneline
```

Expected: clean status and separate commits for the design, license/citation metadata, and CI workflow.
