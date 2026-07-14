# License, Citation, and CI Design

## Goal

Add standard licensing, citation metadata, and automated tests to `qmc_tpe`
without changing package behavior or runtime dependencies.

## License

Create `LICENSE` using the standard MIT License text with copyright year 2026
and copyright holder Chayan Roychoudhury.

## Citation metadata

Create `CITATION.cff` using Citation File Format 1.2.0 with:

- title: `qmc_tpe: Space-filling startup designs for Optuna TPE`
- author: Chayan Roychoudhury
- ORCID: `https://orcid.org/0000-0001-5008-5522`
- version: `0.1.0`
- release date: `2026-07-14`
- repository URL: `https://github.com/chayanroyc/qmc_tpe`
- type: software
- a short message asking users to cite the software

GitHub will use this file to expose repository citation information.

## Continuous integration

Create `.github/workflows/tests.yml`. The workflow will:

- run for pushes and pull requests targeting `main`
- use Ubuntu runners
- test Python 3.10, 3.11, and 3.12 in a matrix
- check out the repository
- set up the selected Python version with pip caching
- install the package and test dependencies with `python -m pip install -e '.[test]'`
- run the full suite with `python -m pytest -q`

The workflow will use current stable major releases of GitHub's official
checkout and setup-python actions.

## Verification

- Parse `CITATION.cff` as YAML and verify its required values.
- Parse the GitHub Actions workflow as YAML and inspect its triggers, matrix,
  installation command, and test command.
- Run the existing 57-test suite locally using the environment-specific
  `PYTHONPATH` required on the current host.
- Review the final diff to confirm no runtime source files changed.

## Out of scope

- linting, formatting, and coverage enforcement
- publishing to PyPI
- Zenodo archiving and DOI creation
- changes to package behavior, dependencies, or documentation beyond the three
  requested repository files
