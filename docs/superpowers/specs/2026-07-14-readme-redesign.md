# README Redesign

## Goal

Rewrite the single `README.md` so researchers and Python developers can quickly
understand, install, evaluate, and contribute to `qmc_tpe`. Keep the detailed
technical reference in the same file.

## Audience and writing rules

The README serves researchers and Python developers equally. It assumes basic
Python knowledge but does not assume prior knowledge of quasi-Monte Carlo
methods or Optuna sampler internals.

The supplied README Writer skill sets these writing requirements:

- use active voice where possible
- keep sentences, noun phrases, and clause nesting short
- state logical links instead of asking readers to infer them
- prefer common words and explain necessary technical terms
- avoid idioms and culture-specific references
- target a Flesch–Kincaid grade level of 9 or lower for narrative prose
- use GitHub callouts only when they improve understanding

The skill's `scripts/flesch_kincaid.rb` and `scripts/top1000.txt` assets are not
installed. Use an equivalent local Flesch–Kincaid calculation for prose. Apply
the vocabulary and ESL guidance through manual review without reporting a
numeric top-1000 score.

## Structure

Use this order:

1. Project title and existing badges.
2. Two-sentence value proposition.
3. Four short reasons to choose the package.
4. Installation from the GitHub release repository.
5. A compact, copy-ready quick-start example.
6. A short explanation of the startup-design-to-TPE handoff.
7. Guidance on when to use the package and when not to use it.
8. Sampler parameters and available startup designs.
9. Parameter mapping behavior.
10. Startup-phase sizing with `suggest_n_init()`.
11. Operational caveats and compatibility limits.
12. Source layout and contribution/testing instructions.
13. Citation and license information.

Keep all material in `README.md`. Do not create separate user documentation.

## Content requirements

- Preserve accurate API names, defaults, examples, and quantitative tables from
  the current README.
- Add a Git installation command because the package is not published on PyPI.
- Keep the first example small enough to scan while showing mixed float,
  integer, and categorical parameters.
- Explain the core flow as `space-filling startup -> observations -> TPE`.
- Make the fixed-search-space requirement explicit near first use.
- Explain that Sobol balance is strongest when `n_init` is a power of two.
- Add a short source tree for the four runtime modules and two test modules.
- Give contributors exact editable-install and test commands.
- Retain the citation link, author name, ORCID, MIT license, and CI badge.
- Do not claim that the package outperforms TPE without reproducible optimization
  benchmarks. Describe discrepancy measurements as space-coverage evidence.

## Callouts

Use at most two GitHub callouts:

- an `IMPORTANT` callout for the fixed startup search space
- a `TIP` callout for choosing a Sobol power-of-two startup size

Do not use callouts for ordinary section content.

## Verification

- Confirm every documented import and public symbol exists.
- Confirm defaults and design names match the implementation.
- Confirm installation and test commands match `pyproject.toml` and CI.
- Check internal and external Markdown links.
- Calculate Flesch–Kincaid grade for narrative prose after excluding code blocks,
  tables, badges, URLs, and API-heavy lines; revise until the result is 9 or
  lower.
- Run the full existing test suite to ensure the documentation-only change did
  not accompany unintended source changes.
- Confirm only `README.md` changes during implementation.

## Out of scope

- runtime code or dependency changes
- new optimization benchmarks or charts
- publishing to PyPI
- separate documentation pages
- contributor automation beyond the existing GitHub Actions workflow
