# README Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rewrite the single README so researchers and Python developers can understand, install, use, evaluate, and contribute to `qmc_tpe` without losing its detailed technical reference.

**Architecture:** `README.md` remains the only user guide. Its first half becomes a fast path from value to installation to first use; its second half keeps the design, mapping, sizing, caveat, contribution, citation, and license reference material.

**Tech Stack:** GitHub-flavored Markdown, Python/Optuna examples, Citation File Format links, Flesch–Kincaid readability analysis

## Global Constraints

- Serve researchers and Python developers equally.
- Keep all user documentation in `README.md`.
- Use active voice, short sentences, short noun phrases, and explicit logical links.
- Target Flesch–Kincaid grade 9 or lower for narrative prose.
- Preserve accurate API names, defaults, design names, and quantitative tables.
- Do not claim optimization superiority without reproducible optimization benchmarks.
- Use at most one `IMPORTANT` and one `TIP` GitHub callout.
- Do not change runtime code, tests, dependencies, or package behavior.

---

### Task 1: Rewrite the README information flow

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: Public API from `__init__.py`, defaults from `sampler.py`, registry names from `init_designs.py`, sizing API from `heuristics.py`, installation metadata from `pyproject.toml`, citation data from `CITATION.cff`, and CI commands from `.github/workflows/tests.yml`.
- Produces: One complete GitHub landing page and technical reference for package users and contributors.

- [ ] **Step 1: Verify public facts before writing**

Run:

```bash
PYTHONPATH="$HOME/.local/lib/python3.10/site-packages:$PWD/.." python - <<'PY'
from pathlib import Path
try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

import qmc_tpe

assert qmc_tpe.available_designs() == [
    "grid", "halton", "halton_unscrambled", "hammersley", "korobov",
    "lhs", "lhs_cd", "lhs_centered", "lhs_lloyd", "poisson_disk",
    "r2", "random", "sobol", "sobol_unscrambled",
]
assert {
    "InitDesignTPESampler", "CustomDesign", "available_designs",
    "get_design", "suggest_n_init", "coupon_collector_partial",
} <= set(qmc_tpe.__all__)
with Path("pyproject.toml").open("rb") as f:
    project = tomllib.load(f)["project"]
assert project["version"] == "0.1.0"
assert project["requires-python"] == ">=3.9"
print("public facts: ok")
PY
```

Expected: `public facts: ok` and exit status 0. If the active interpreter lacks `tomllib`, import `tomli as tomllib` instead.

- [ ] **Step 2: Replace the opening with a user-first overview**

Keep the existing title and three badges. Follow them with this copy:

```markdown
`qmc_tpe` adds a space-filling startup phase to Optuna's TPE sampler. It uses
Sobol, Latin hypercube, Halton, or another design for the first trials, then
hands the study to standard TPE.

Use it when each trial is expensive and you want the startup trials to cover
the search space more evenly than independent random draws.

## Why use qmc_tpe?

- **Better startup coverage.** Low-discrepancy designs spread early trials
  across the parameter space.
- **One sampler for both phases.** The sampler switches from the startup design
  to Optuna's TPE after `n_init` usable trials.
- **Mixed parameter types.** It maps float, integer, logarithmic, stepped, and
  categorical distributions from the same unit-cube design.
- **Parallel study support.** Trial numbers select design rows, so workers do
  not reuse the same row.
```

Do not describe lower discrepancy as proof of lower optimization regret or a
better final objective value.

- [ ] **Step 3: Add installation and quick start**

Add this installation section:

````markdown
## Installation

Install the latest release from GitHub:

```bash
python -m pip install "qmc-tpe @ git+https://github.com/chayanroyc/qmc_tpe.git@v0.1.0"
```

`qmc_tpe` requires Python 3.9 or later, Optuna, NumPy, and SciPy.
````

Add a `## Quick start` example that imports `optuna`, the three Optuna
distribution classes, and `InitDesignTPESampler`. Define this exact fixed space:

```python
space = {
    "learning_rate": FloatDistribution(1e-4, 1e-1, log=True),
    "depth": IntDistribution(2, 10),
    "booster": CategoricalDistribution(["gbtree", "dart"]),
}
```

Create the sampler with `n_init=32`, `design="sobol"`, `design_seed=42`, and
`seed=42`. Create a minimizing study and show an objective that suggests all
three parameters from ranges identical to `space`. Keep the objective body
short and mark the model evaluation with the comment
`# Train and evaluate your model here.` followed by `return score`.

Place this callout directly after the example:

```markdown
> [!IMPORTANT]
> Pass the full, fixed startup search space to the sampler. During the startup
> phase, request the same parameter names and distributions in the objective.
```

- [ ] **Step 4: Explain the handoff and usage boundary**

Add `## How it works` with this three-step flow:

```text
space-filling design -> n_init startup observations -> Optuna TPE
```

Explain in no more than three short paragraphs that designs generate points in
`[0, 1)^d`, parameter mapping converts each coordinate to an Optuna value, and
TPE takes over after enough complete or pruned trials exist.

Add `## When to use it` with two short lists:

- Use it for expensive objectives, fixed mixed-type spaces, and studies where
  early coverage matters.
- Prefer standard `TPESampler` for dynamic spaces or very cheap trials; prefer
  Optuna `QMCSampler` when the whole study should remain QMC rather than switch
  to TPE.

End with this callout:

```markdown
> [!TIP]
> For Sobol designs, choose `n_init` as a power of two, such as 32, 64, or 128.
> This preserves the sequence's balance properties.
```

- [ ] **Step 5: Reorganize the technical reference without changing facts**

Use this heading order for the reference portion:

```markdown
## Sampler configuration
### InitDesignTPESampler parameters
## Available designs
## Parameter mapping
## Choosing the startup size
### Input parameters
### Interpreting the output
### Coverage comparison
### Limits of the heuristic
## Operational caveats
```

Move the current parameter tables, design discrepancy table, mapping rules,
`suggest_n_init()` example and result, output interpretation, coverage table,
and caveat lists under these headings. Preserve all values. Edit sentences for
active voice and clarity, but do not alter technical meaning.

In `Available designs`, introduce the discrepancy table as evidence of space
coverage only. State that lower centered discrepancy means more even coverage;
it does not guarantee a better optimization result.

- [ ] **Step 6: Add source layout and contribution guidance**

Add this source layout:

````markdown
## Source layout

```text
qmc_tpe/
├── sampler.py          # Optuna sampler and startup-to-TPE handoff
├── init_designs.py     # Space-filling design implementations and registry
├── param_mapping.py    # Unit-cube to Optuna distribution mapping
├── heuristics.py       # Startup-size coverage heuristic
├── tests_qmc_tpe.py    # Sampler, mapping, design, and parallel tests
└── tests_heuristics.py # Startup-size heuristic tests
```
````

Add this contribution section:

````markdown
## Contributing

Issues and focused pull requests are welcome. To set up a development checkout:

```bash
git clone https://github.com/chayanroyc/qmc_tpe.git
cd qmc_tpe
python -m pip install -e '.[test]'
python -m pytest -q
```

Please add or update tests when you change sampler behavior, parameter mapping,
startup designs, or sizing logic. The GitHub Actions workflow runs the suite on
Python 3.10, 3.11, and 3.12.
````

- [ ] **Step 7: Finish with citation and license**

Retain the current author, ORCID, and `CITATION.cff` link. End the README with:

```markdown
## License

`qmc_tpe` is available under the [MIT License](LICENSE).
```

- [ ] **Step 8: Review the complete README for the supplied skill's ESL rules**

Read every prose paragraph and revise it when any of these are true:

- a sentence uses passive voice without a clear reason
- a noun has more than two modifiers before it
- a sentence contains more than one embedded clause
- a conditional can be written as a direct `if` statement
- two ideas rely on an implied logical connection
- a technical term appears before its plain-language explanation

Expected: no idioms, cultural references, or unexplained technical terms remain.

### Task 2: Validate readability and repository accuracy

**Files:**
- Modify: `README.md` only if validation requires prose corrections

**Interfaces:**
- Consumes: The complete README from Task 1.
- Produces: Verified documentation with grade-9-or-lower narrative prose and working repository instructions.

- [ ] **Step 1: Check required sections and links**

Run:

```bash
python - <<'PY'
from pathlib import Path

text = Path("README.md").read_text()
for heading in (
    "## Installation", "## Quick start", "## How it works",
    "## When to use it", "## Sampler configuration",
    "## Available designs", "## Parameter mapping",
    "## Choosing the startup size", "## Operational caveats",
    "## Source layout", "## Contributing", "## Citation", "## License",
):
    assert heading in text, heading
for target in ("CITATION.cff", "LICENSE", ".github/workflows/tests.yml"):
    assert Path(target).exists(), target
assert text.count("> [!IMPORTANT]") <= 1
assert text.count("> [!TIP]") <= 1
print("README structure: ok")
PY
```

Expected: `README structure: ok` and exit status 0.

- [ ] **Step 2: Calculate narrative Flesch–Kincaid grade**

Run:

```bash
python - <<'PY'
from pathlib import Path
import re

text = Path("README.md").read_text()
text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
lines = []
for line in text.splitlines():
    stripped = line.strip()
    if not stripped:
        continue
    if stripped.startswith(("#", "|", "[![", ">")):
        continue
    if "http://" in stripped or "https://" in stripped:
        stripped = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", stripped)
        stripped = re.sub(r"https?://\S+", "", stripped)
    stripped = re.sub(r"`[^`]+`", "", stripped)
    stripped = re.sub(r"[*_]+", "", stripped)
    lines.append(stripped)

prose = " ".join(lines)
words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", prose)
sentences = max(1, len(re.findall(r"[.!?]+(?:\s|$)", prose)))

def syllables(word):
    word = word.lower()
    groups = len(re.findall(r"[aeiouy]+", word))
    if word.endswith("e") and not word.endswith(("le", "ye")) and groups > 1:
        groups -= 1
    return max(1, groups)

syllable_count = sum(syllables(word) for word in words)
grade = 0.39 * (len(words) / sentences) + 11.8 * (
    syllable_count / len(words)
) - 15.59
print(
    f"sentences={sentences} words={len(words)} "
    f"syllables={syllable_count} grade={grade:.2f}"
)
if grade > 9.0:
    raise SystemExit("README narrative exceeds grade 9")
PY
```

Expected: a reported `grade` no greater than `9.00` and exit status 0. Revise
only narrative prose until the command succeeds.

- [ ] **Step 3: Run the full suite**

Run on the current host:

```bash
PYTHONDONTWRITEBYTECODE=1 \
PYTHONPATH="$HOME/.local/lib/python3.10/site-packages:$PWD/.." \
python -m pytest -q
```

Expected: `57 passed`, the existing Sobol balance warning, and exit status 0.

- [ ] **Step 4: Confirm scope and formatting**

Run:

```bash
git diff --check
git status --short
git diff --stat
```

Expected: no whitespace errors and only `README.md` modified from the
implementation start point.

- [ ] **Step 5: Commit the README redesign**

```bash
git add README.md
git commit -m "docs: redesign README for users and contributors"
```
