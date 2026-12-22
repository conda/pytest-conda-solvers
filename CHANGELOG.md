# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Release versions use calendar versioning in the `YY.MM.MICRO` format and are
listed as headings such as `## 26.12.0 (YYYY-MM-DD)`.

[//]: # (current developments)

## 26.12.0 (2026-12-22)

### Enhancements

* Add B187 to B189b, porting the record sets conda's `tests/models/test_prefix_graph.py` builds on channel-4 and channel-5, and add a `channel-5` entry to `TestChannel`. (#125)
* Add the `get_constrained_packages` test kind with `pre_packages`, `post_packages`, and `index_records` inputs to check `Solver.get_constrained_packages()`. (#125)
* Add the `names` check on `final_state`, pinning the set of package names in a solution without fixing versions or builds. (#125)
* Add S008 to S010, porting the three `test_packages_in_solution_change_*` tests from conda. (#125)
* Add a `/track-features` channel-server route that serves feature metadata as `track_features` for non-classic solvers, and drop the `/with-pip` workaround route. (#127)
* Prefix records built from dist strings now carry every field of the served record (`constrains`, `track_features`, `timestamp`, ...) in the index view of the solver under test; previously they carried only `depends` and `build_number`. (#128)
* Support Python 3.15 and test the solver suite with classic, libmamba, and rattler on that version. (#139 via #157)
* Add B190 for channel-qualified dependencies (`channel::pkg`), with libmamba and rattler xfail (conda/conda-rattler-solver#242). (#143)
* Add a base test for an offline solve against a fresh package cache. (#144)
* Add support for running the solver suite with `conda-rattler-solver`, including CI coverage and rattler-specific test expectations. (#29 via #34)
* Add core solve and dependency tests, including prune, timestamps, constrained dependency removal, and indirect dependency optimization scenarios. (#51)
* Add fast-update and update/auto-update/update-prune tests. (#52)
* Add downgrade, pinning, and channel-priority tests. (#53)
* Add force-reinstall, unfreeze-when-required, and force-remove tests with the `channel-freeze` fixture. (#54)
* Add classic-only feature and `track_features` tests, including MKL, surplus features, and glob match-spec compatibility. (#55)
* Add synthetic solver-scenario tests for unsatisfiable cases, reduced-index broadening, shortest-chain, arch/noarch preference, and timestamp tie-breaks. (#56)
* Add Python 2 update integration tests. (#57)
* Port the `current_repodata` tests, add `repodata_fn` and structured `final_state` checks to the test schema, and return 404 for missing repodata variants so conda falls back to uncompressed files. (#74 via #84)
* Add multichannel support and port the remaining coverage tests from conda. (#74 via #85)

### Bug fixes

* Stop automatically collecting the bundled solver suite in unrelated pytest sessions, and remove the `--no-bundled-solver-tests` option. Run the suite explicitly with `pytest --pyargs pytest_conda_solvers`. (#113 via #138)
* Restore the upstream solver-specific fast-update assertions for libmamba and rattler. (#118)
* Fix the S003 `notmypkg` record filename and align B044 with upstream expectations. (#127)
* B023 pins the stage-1 state of `test_channel_priority_churn_minimized` that B024a to B024c start from. (#128)
* C003 checks the `::__cuda==8.0=0` line of the classic error message. (#128)
* Bind the session-scoped mock channel server to an OS-assigned free port so parallel pytest sessions and xdist workers can run side by side. (#137)
* Replace `assert` statements outside tests with `ValueError` and `RuntimeError` checks. (#30 via #131)

### Docs

* Clarify test descriptions to refer to all three solver backends and cite the upstream rattler changes. (#126)
* Add a page explaining how the YAML test harness works. (#80 via #108)
* Add quickstart, motivation, error-assertion semantics, and adding-a-test pages, and reorganize the documentation site. (#82 via #107)

### Other

* Update the test suite for `conda-rattler-solver` 0.2.0, including its flexible channel-priority behavior. (#112 via #115)
* Update the test suite to conda 26.9.3 and raise the minimum supported conda version to match. (#116)
* Update the test suite to conda 26.9.4, `conda-libmamba-solver` 26.10.0, and `conda-rattler-solver` 26.10.1. (#120 via #121)
* Update repository and documentation URLs for the move to the conda organization, assign code ownership to `@conda/conda-maintainers`, and bump the PyPI publishing action. (#124)
* Make the rattler xfail on the offline fresh-cache test from #144 non-strict, because conda-rattler-solver's main branch already has the conda/conda-rattler-solver#266 fix. (#151)
* Require `conda-rattler-solver>=26.12.0` and update the rattler-specific expectations (B007c, B019c, B022c, B024c, B190, I004b) for its new behavior; CI deselects the upstream `test_pinned_1[rattler]` until the pinned conda commit is bumped. (#147, #148, #154, #159 via #160)
* Align the release process with conda infrastructure, including news fragment validation and the on-demand release workflow. (#161)
* Update the test suite to conda 26.7.2 and `conda-libmamba-solver` 26.7.0, merge solver-specific variants, and run the upstream comparison job with rattler. (#74 via #109)
* Require `conda-libmamba-solver>=26.12.0` and use `build_number=0` across all solvers in `test_update_all_1` after dropping the libmamba-specific workaround. (#77 via #153)

### Contributors

* @agriyakhetarpal
* @conda-bot made their first contribution in <https://github.com/conda/pytest-conda-solvers/pull/135>
* @danyeaw made their first contribution in <https://github.com/conda/pytest-conda-solvers/pull/132>
* @dependabot[bot] made their first contribution in <https://github.com/conda/pytest-conda-solvers/pull/136>
* @ForgottenProgramme made their first contribution in <https://github.com/conda/pytest-conda-solvers/pull/143>
* @jezdez
* @kenodegard made their first contribution in <https://github.com/conda/pytest-conda-solvers/pull/149>
* @pre-commit-ci[bot] made their first contribution in <https://github.com/conda/pytest-conda-solvers/pull/142>
* @travishathaway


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
