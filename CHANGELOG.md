# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Changed

- Require `conda-rattler-solver>=26.12.0` and update the rattler-specific expectations (B007c, B019c, B022c, B024c, B190, I004b) for its new behavior; the upstream `test_pinned_1[rattler]` is deselected in CI until the pinned conda commit is bumped

### Added

- Support Python 3.15 and test the solver suite with classic, libmamba, and rattler on Python 3.15
- `get_constrained_packages` test kind, with `pre_packages`, `post_packages`, and `index_records` inputs, for checks on `Solver.get_constrained_packages()`
- S008 to S010, porting the three `test_packages_in_solution_change_*` tests from conda
- `names` check on `final_state`, pinning the set of package names in a solution without fixing versions or builds
- B187 to B189b, porting the record sets that conda's `tests/models/test_prefix_graph.py` builds on channel-4 and channel-5, and a `channel-5` entry in `TestChannel`
- B190: channel-qualified dependency (`channel::pkg`); libmamba and rattler xfail (conda/conda-rattler-solver#242)
- Add base test for an offline solve against a fresh package cache. (#144)

### Changed

- Prefix records built from dist strings carry all fields of the served record (`constrains`, `track_features`, `timestamp`, ...) in the index view of the solver under test, not just `depends` and `build_number`
- B023 pins the stage-1 state of `test_channel_priority_churn_minimized` that B024a to B024c start from
- C003 checks the `::__cuda==8.0=0` line of the classic error message
- The rattler xfail on the offline fresh-cache test from #144 is no longer strict, because conda-rattler-solver's main branch already has the conda/conda-rattler-solver#266 fix

## 0.1.0 (2026-09-02)

First public release of `pytest-conda-solvers`.

### Added

- Pytest plugin that collects shared solver YAML tests and runs them against conda solver backends via `--conda-solver`
- Session-scoped mock HTTP channel server and bundled fixture channel data
- Shared solver YAML suite shipped in the wheel under `pytest_conda_solvers/conda-solver-tests/`
- `solver_tests_path()` API for locating the bundled suite, which the plugin automatically adds to pytest collection
- `--no-bundled-solver-tests` option for collecting custom tests without the bundled suite
- Packaging for PyPI with hatchling and hatch-vcs
- Support for Python 3.10 and newer

### Notes

- `conda` is not declared as a PyPI dependency; install conda (and the solver under test) via conda, mamba, or pixi before using the plugin
