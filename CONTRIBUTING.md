# Contributing to Artisan Touch

Artisan Touch is a fork of [Artisan](https://github.com/artisan-roaster-scope/artisan). This file covers the fork. For Artisan itself (its devices, machines, translations and documentation), see [upstream's contributing guide](https://github.com/artisan-roaster-scope/artisan/blob/HEAD/CONTRIBUTING.md) and its [discussions](https://github.com/artisan-roaster-scope/artisan/discussions).

Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first.

## Issues

Report problems with Artisan Touch, and how it went on your machine, in [this repository's issues](https://github.com/AllenBW/artisan-touch/issues). Search first in case the issue exists already. A roast profile (`.alog`), your settings (`.aset`) and a screenshot help most. Remove anything private before attaching them.

## Pull requests

1. Fork this repository and branch from `main`.
2. Set up the development environment with `.\dev\setup-dev.ps1` (Windows). [dev/README.md](dev/README.md) explains every script.
3. Make the change. Keep the code style of the file you edit.
4. Run the checks:
   - `ruff check .` from `src/`, and `python dev/mypy_baseline.py` from the repository root. Upstream Artisan isn't mypy-clean, so this fails only on errors that aren't in `dev/mypy-baseline.txt`. After merging upstream, `--update` writes the baseline anew; check that the new entries are upstream's, not ours;
   - `pytest` from `src/`;
   - for anything that touches the roast screen or the machine communication: `.\dev\e2e-test.ps1` and `.\dev\e2e-test.ps1 -Faults`. Both must pass. The test runs against the simulator, never a real roaster, and needs the screen unlocked.
5. Open the pull request with what changed and why, and with the E2E results if you ran them. The [Checks workflow](.github/workflows/checks.yml) runs ruff, pylint, mypy, codespell and pytest on it; the E2E test needs Windows and a screen, so it isn't part of CI.

Never test changes against a real roaster unattended. The simulator (`dev/fz94_sim.py`) exists so you don't have to.

## Coding conventions

The same as upstream: the code analyzers [ruff](https://github.com/astral-sh/ruff) and [pylint](https://github.com/pylint-dev/pylint) and the type checkers [mypy](https://github.com/python/mypy) and [pyright](https://github.com/microsoft/pyright), configured in [`src/pyproject.toml`](src/pyproject.toml).
