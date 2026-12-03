# SPDX-License-Identifier: BSD-3-Clause
from __future__ import annotations

from enum import Enum
from typing import Literal, TypeAlias

from conda.core.solve import DepsModifier, UpdateModifier
from conda.models.enums import PackageType
from conda.models.match_spec import MatchSpec
from msgspec import Struct, field


class TestChannel(Enum):
    """Enumeration of test channel identifiers available in the test fixture data.

    These names correspond to the channel directories bundled with the test suite.
    """

    CHANNEL_1 = "channel-1"
    CHANNEL_2 = "channel-2"
    CHANNEL_4 = "channel-4"
    CHANNEL_5 = "channel-5"
    CHANNEL_6 = "channel-6"
    CHANNEL_7 = "channel-7"
    CHANNEL_8 = "channel-8"
    CHANNEL_9 = "channel-9"
    CHANNEL_10 = "channel-10"
    CHANNEL_11 = "channel-11"
    CHANNEL_12 = "channel-12"
    CHANNEL_13 = "channel-13"
    CHANNEL_14 = "channel-14"
    CHANNEL_FREEZE = "channel-freeze"
    CHANNEL_EMPTY = "channel-empty"
    CHANNEL_QUALIFIED_HIGH = "channel-qualified-high"
    CHANNEL_QUALIFIED_LOW = "channel-qualified-low"
    CONDA_FORMAT_REPO = "conda_format_repo"
    # Note that this is not a served channel of its own, but a multichannel name that is resolved through the custom_multichannels input.
    CUSTOM = "custom"
    TEST = "test"

    def __str__(self):
        return self.value


class TestSubdir(Enum):
    """Enumeration of platform subdirectories available in the test fixture data."""

    NOARCH = "noarch"
    LINUX_64 = "linux-64"
    WIN_64 = "win-64"
    CONDA_TEST = "conda-test"

    def __str__(self):
        return self.value


class ChannelPriority(Enum):
    """Enumeration of channel priority modes, mirroring conda's ``ChannelPriority`` setting.

    Controls whether packages from higher-priority channels are preferred over
    those from lower-priority channels when both satisfy a requirement.
    """

    STRICT = "strict"
    FLEXIBLE = "flexible"
    DISABLED = "disabled"

    def __str__(self):
        return self.value


class PrefixRecord(
    Struct,
    tag_field="record_type",
    tag="prefix",
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
):
    """Represents a package record in the solution inspected by
    ``determine_constricting_specs()``. The ``record_type`` discriminator field
    is always ``"prefix"`` and is set automatically.
    """

    package_type: PackageType | None = None
    """The conda package type. Optional; defaults to ``None``.
    Valid values mirror ``conda.models.enums.PackageType``, e.g.
    ``"noarch_generic"``, ``"noarch_python"``, ``"virtual_system"``, etc."""

    name: str
    """The package name (e.g. ``"numpy"``)."""

    version: str
    """The package version string (e.g. ``"1.24.3"``)."""

    channel: str
    """The channel the package was installed from (e.g. ``"conda-forge"``)."""

    subdir: str
    """The platform subdirectory the package belongs to (e.g. ``"linux-64"``)."""

    fn: str
    """The filename of the package archive
    (e.g. ``"numpy-1.24.3-py311h0000000_0.conda"``)."""

    build: str = "0"
    """The build string (e.g. ``"py311h0000000_0"``). Defaults to ``"0"``."""

    build_number: int = 0
    """The build number. Defaults to ``0``."""

    paths_data: list[str] | None = None
    """List of relative paths recorded in the package's path data. Optional."""

    files: list[str] | None = None
    """List of files installed by the package. Optional."""

    depends: list[str] = []
    """List of run-dependency match specs (e.g. ``["python >=3.11", "numpy"]``).
    Defaults to an empty list."""

    constrains: list[str] = []
    """List of match specs describing optional runtime constraints (`run_constrained`)."""


class TestInput(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Describes the solver inputs for a single test case.

    Most fields are optional. Each field's description explains how ``None``
    is handled.
    """

    channels: TestChannel | list[TestChannel] | None = None
    """The channel(s) to make available to the solver. May be a single
    :class:`TestChannel` value or a list of them. ``None`` means no test
    channels are supplied."""

    subdirs: TestSubdir | list[TestSubdir] = field(
        default_factory=lambda: ["linux-64", "noarch"]
    )
    """The platform subdirectory (or list of subdirectories) to consider
    when resolving packages. Defaults to ``["linux-64", "noarch"]``."""

    specs_to_add: str | list[str] | None = None
    """The package spec(s) to add/install in this solve. May be a single
    match-spec string or a list. ``None`` means no new specs are added."""

    specs_to_remove: str | list[str] | None = None
    """The package spec(s) to remove in this solve. May be a single
    match-spec string or a list. ``None`` means nothing is removed."""

    prefix: str | list[str] | None = None
    """Installed package distribution string(s) used to populate the temporary
    prefix before solving. May be a single string or a list. ``None`` means the
    prefix starts empty."""

    history_specs: str | list[str] | None = None
    """Match spec(s) representing the history of explicitly requested packages
    in the prefix. May be a single string or a list. ``None`` means no
    history is set."""

    solution_records: PrefixRecord | list[PrefixRecord] | None = None
    """Package record(s) in the candidate solution inspected by
    ``determine_constricting_specs()``. May be a single :class:`PrefixRecord` or
    a list. ``None`` means no solution records are supplied."""

    pre_packages: dict[str, list[str]] | None = None
    """The versions of each requested package found in the solution before
    the SAT run, keyed by package name, as ``get_constrained_packages()``
    receives them from ``get_request_package_in_solution()``. Each version is
    expanded to a ``(name, version)`` pair, since upstream always pairs a
    version with the name it is keyed under. ``None`` means the mapping is
    not supplied."""

    post_packages: dict[str, list[str]] | None = None
    """The versions of each requested package found in the solution after
    the SAT run, keyed by package name, in the same form as
    ``pre_packages``. ``None`` means the mapping is not supplied."""

    index_records: PrefixRecord | list[PrefixRecord] | None = None
    """Package record(s) standing in for the index keys inspected by
    ``get_constrained_packages()``. Only ``name`` and ``version`` are read.
    May be a single :class:`PrefixRecord` or a list. ``None`` means no index
    records are supplied."""

    add_pip: bool = False
    """Whether to add ``pip`` as an implicit dependency. Defaults to ``False``."""

    ignore_pinned: bool | None = None
    """Whether to ignore pinned package constraints during the solve.
    ``None`` means use the solver default."""

    force_reinstall: bool | None = None
    """Whether to force reinstallation of already-satisfied packages.
    ``None`` means use the solver default."""

    prune: bool | None = None
    """Whether to remove packages that are no longer needed by any
    history spec. ``None`` means use the solver default."""

    force_remove: bool | None = None
    """Whether to remove the requested packages without removing their
    dependents. ``None`` means use the solver default."""

    pinned_packages: str | list[str] | None = None
    """Package spec(s) to pin (hold at their current version). May be a
    single string or a list. ``None`` means no packages are pinned."""

    aggressive_update_packages: str | list[str] | None = None
    """Package spec(s) that should be aggressively updated when possible.
    May be a single string or a list. ``None`` means use the solver default."""

    auto_update_conda: bool | None = None
    """Whether conda itself should be auto-updated during the solve.
    ``None`` means use the solver default."""

    update_modifier: UpdateModifier | None = None
    """Controls how already-installed packages are treated during an update.
    ``None`` means use the solver default. Valid string values mirror
    ``conda.core.solve.UpdateModifier``: ``"freeze_installed"``,
    ``"specs_satisfied_skip_solve"``, ``"update_all"``, ``"update_deps"``,
    ``"update_specs"``."""

    deps_modifier: DepsModifier | None = None
    """Controls whether dependencies are installed, skipped, or exclusively
    targeted. ``None`` means use the solver default. Valid string values
    mirror ``conda.core.solve.DepsModifier``: ``"no_deps"``,
    ``"not_set"``, ``"only_deps"``."""

    channel_priority: ChannelPriority | None = None
    """The channel priority mode to use for this solve. ``None`` means use
    the solver default. See :class:`ChannelPriority` for valid values."""

    set_sys_prefix: bool | None = None
    """Whether to set ``sys.prefix`` as the target prefix. ``False`` or
    ``None`` leaves ``sys.prefix`` unchanged."""

    override_cuda: str | None = None
    """Override the detected CUDA version string (e.g. ``"11.8"``).
    ``None`` means no override; the solver uses its auto-detected value."""

    override_glibc: str | None = None
    """Override the detected glibc version string (e.g. ``"2.17"``).
    ``None`` means no override; the solver uses its auto-detected value."""

    repodata_fn: str | None = None
    """The repodata filename to fetch (such as ``current_repodata.json``).
    ``None`` means the conda default, ``repodata.json``."""

    custom_multichannels: dict[str, list[TestChannel]] | None = None
    """A mapping of multichannel names to lists of served channel names,
    applied as a context override defining the multichannel for the duration
    of the solve. For example, the ``custom`` multichannel name can be defined
    to resolve to the served channels ``channel-1`` and ``channel-4``. Names
    listed in ``channels`` that match a key here are passed to the solver by
    name, for conda to resolve through the multichannel, instead of being
    turned into served URLs. ``None`` means no multichannels are defined."""


class RecordCheck(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
):
    """A per-record assertion on a single package in the solved state."""

    fn: str
    """The exact filename of the record (such as
    ``zlib-1.2.11-h62dcd97_3.conda``). The filename pins the package name,
    version, build, and package format in one field."""


class FinalStateChecks(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Structured assertions on the solved final state.

    Modelled on the file-contents checks of the conda recipe schema: ``exact``
    pins the whole state, while ``includes`` and ``excludes`` assert the
    presence and absence of individual records. Each list entry is either a
    package distribution string or a :class:`RecordCheck`.
    """

    exact: list[str | RecordCheck] | None = None
    """The complete solved state, in solver order. A plain string or list
    given directly for ``final_state`` is a shorthand for this field.
    ``None`` means the full state is not pinned."""

    includes: list[str | RecordCheck] | None = None
    """Records the solved state must contain. Used where upstream checks
    individual records instead of the full state, such as fn extensions that
    dist strings cannot express (.conda vs .tar.bz2 in the current_repodata
    tests). ``None`` means no inclusion checks."""

    excludes: list[str | RecordCheck] | None = None
    """Records the solved state must not contain. ``None`` means no
    exclusion checks."""

    names: list[str] | None = None
    """The complete set of package names in the solved state, compared
    without regard to order, version, or build. Used where upstream pins
    which packages are in the solution but not which records, such as the
    prefix-graph tests that only inspect record names. ``None`` means the
    name set is not pinned."""


class TestOutput(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected output for a ``kind: solve`` test case.

    Describes the expected final state returned by a successful solve.
    """

    final_state: str | list[str] | FinalStateChecks | None = None
    """The expected result of the solve. A plain string or list of package
    distribution strings pins the complete state, as a shorthand for the
    ``exact`` field of :class:`FinalStateChecks`. A mapping with ``exact``,
    ``includes``, or ``excludes`` keys gives structured checks. ``None`` only
    asserts that the solve succeeds without checking its result."""


class DiffTestOutput(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected output for a ``kind: solve_for_diff`` test case.

    Describes the expected package-level diff (unlinks and links) produced by
    the solver rather than the full final environment state.
    """

    unlink_precs: str | list[str] | None = None
    """The package distribution string(s) expected to be unlinked from the
    prefix. ``None`` means no unlinks are expected."""

    link_precs: str | list[str] | None = None
    """The package distribution string(s) expected to be linked into the
    prefix. ``None`` means no links are expected."""

    ordered: bool = True
    """Whether the unlink and link lists must also match in exact order. Set
    to ``False`` when conda's link order differs across platforms. On Windows,
    conda gives python-noarch packages an implicit dependency on conda
    whenever conda is part of the same operation, moving them later in the
    topologically sorted output, see
    https://github.com/conda/conda/issues/6057 and
    https://github.com/conda/conda/blob/89b1f307476a8309dd8999a19daf8a4cef260f94/conda/models/prefix_graph.py#L336-L352.
    The lists are always compared as multisets first. Defaults to ``True``."""


class UnsatisfiableTestError(
    Struct,
    tag_field="exception",
    tag="UnsatisfiableError",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected error for a test where the solver should raise ``UnsatisfiableError``.

    The ``exception`` discriminator field is always ``"UnsatisfiableError"``
    and is set automatically.
    """

    entries: str | list[str | list[str]]
    """The conflicting dependency chain(s) that make the environment
    unsatisfiable. Each entry may be a single string or a list of strings
    representing one conflict path. May also be given as a single string
    instead of a list when there is only one entry."""

    # message fragments may be either a single string, a list that applies to
    # every solver, or a mapping keyed by solver name. A mapping needs a key for
    # each solver the entry runs on. Use an empty value for a solver with
    # nothing to check. A missing key is an error.
    message_excludes: str | list[str] | dict[str, str | list[str]] = []
    """Substring(s) that must NOT appear in the raised exception's message.
    May be a single string, a list, or a mapping keyed by solver name.
    Defaults to an empty list (no exclusion checks)."""

    message_includes: str | list[str] | dict[str, str | list[str]] = []
    """Substring(s) that must appear in the raised exception's message.
    May be a single string, a list, or a mapping keyed by solver name.
    Defaults to an empty list (no inclusion checks)."""


class PackagesNotFoundTestError(
    Struct,
    tag_field="exception",
    tag="PackagesNotFoundError",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected error for a test where the solver should raise ``PackagesNotFoundError``.

    The ``exception`` discriminator field is always ``"PackagesNotFoundError"``
    and is set automatically.
    """

    entries: str | list[str | list[str]]
    """The package spec(s) that could not be found in any configured channel.
    Each entry is a string or list of strings. May also be given as a
    single string instead of a list when there is only one entry."""


class ResolvePackageNotFoundTestError(
    Struct,
    tag_field="exception",
    tag="ResolvePackageNotFound",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected error for a test where the solver should raise ``ResolvePackageNotFound``.

    The ``exception`` discriminator field is always ``"ResolvePackageNotFound"``
    and is set automatically.
    """

    entries: str | list[str | list[str]]
    """The package spec(s) that could not be resolved. Each entry is a string
    (or list of strings) describing the missing package. May also be given
    as a single string instead of a list when there is only one entry."""


class NoChannelsConfiguredTestError(
    Struct,
    tag_field="exception",
    tag="NoChannelsConfiguredError",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected error for a test where the solver should raise ``NoChannelsConfiguredError``.

    This error occurs when a solve is requested with no channels configured.
    The ``exception`` discriminator field is always
    ``"NoChannelsConfiguredError"`` and is set automatically.
    """

    message_includes: str | list[str] = []
    """Substring(s) that must appear in the raised exception's message.
    May be a single string or a list of strings. Defaults to an empty list
    (no inclusion checks)."""


class SpecsConfigurationConflictTestError(
    Struct,
    tag_field="exception",
    tag="SpecsConfigurationConflictError",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected error for a test where the solver should raise ``SpecsConfigurationConflictError``.

    This error occurs when explicitly requested specs conflict with pinned
    package constraints. The ``exception`` discriminator field is always
    ``"SpecsConfigurationConflictError"`` and is set automatically.
    """

    requested_specs: str | list[str]
    """The explicitly requested spec(s) that conflict with pinned constraints.
    May be a single string or a list of strings."""

    pinned_specs: str | list[str]
    """The pinned spec(s) that conflict with the requested specs. May be a
    single string or a list of strings."""


TestError: TypeAlias = (
    UnsatisfiableTestError
    | ResolvePackageNotFoundTestError
    | PackagesNotFoundTestError
    | SpecsConfigurationConflictTestError
    | NoChannelsConfiguredTestError
)


class Provenance(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Records the origin of a test case — where it came from in the conda source tree.

    This information is used to trace each test back to its upstream source
    commit and to generate links to the original test in the conda repository.
    """

    node_id: str
    """The pytest node ID of the original test in the upstream conda test suite
    (e.g. ``"tests/test_solve.py::TestSolveUserStories::test_install_numpy"``)."""

    commit: str
    """The full Git commit SHA of the upstream conda commit the test was
    ported from (e.g. ``"89b1f307476a8309dd8999a19daf8a4cef260f94"``)."""

    url: str
    """The URL to the specific source file in the upstream conda repository at
    the recorded commit, linking directly to the test's location on GitHub."""


class SolveTestSpec(
    Struct,
    tag_field="kind",
    tag="solve",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Test spec for a standard solve operation (``kind: solve``).

    Asserts that the solver produces a specific final environment state
    given the inputs. The ``kind`` discriminator field is always ``"solve"``
    and is set automatically.
    """

    name: str
    """A human-readable name for the test (e.g. ``"test_install_numpy"``)."""

    id: str
    """A stable unique identifier for this test case. Used to look up the
    test by ID independently of its name or position in the file."""

    provenance: Provenance
    """Provenance information linking this test back to its upstream source."""

    input: TestInput
    """The solver inputs for this test case."""

    output: TestOutput
    """The expected output (final environment state) after the solve."""

    description: str | None = None
    """An optional human-readable description of what this test exercises.
    Defaults to ``None``."""

    test_function: str = "test_solve"
    """The name of the base-test method to invoke for this spec.
    Defaults to ``"test_solve"``."""

    solvers: str | list[str] | None = None
    """Restrict this test to a specific solver backend or list of backends
    (e.g. ``"classic"`` or ``["classic", "libmamba"]``). ``None`` means
    the test runs against all registered solver backends."""

    xfail_solvers: str | list[str] | None = None
    """Solver backend(s) for which this test is expected to fail (xfail) rather
    than error. May be a single string or a list. ``None`` means no solver is
    expected to fail."""

    xfail_reason: str | None = None
    """A human-readable explanation of why the solver(s) in ``xfail_solvers``
    are expected to fail. ``None`` if not applicable."""


class SolveForDiffTestSpec(
    Struct,
    tag_field="kind",
    tag="solve_for_diff",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Test spec for a solve-for-diff operation (``kind: solve_for_diff``).

    Asserts that the solver produces specific unlink/link package sets rather
    than a full final environment state. The ``kind`` discriminator field is
    always ``"solve_for_diff"`` and is set automatically.
    """

    name: str
    """A human-readable name for the test."""

    id: str
    """A stable unique identifier for this test case."""

    provenance: Provenance
    """Provenance information linking this test back to its upstream source."""

    input: TestInput
    """The solver inputs for this test case."""

    output: DiffTestOutput
    """The expected diff output (packages to unlink and link)."""

    description: str | None = None
    """An optional human-readable description of what this test exercises.
    Defaults to ``None``."""

    test_function: str = "test_solve_for_diff"
    """The name of the base-test method to invoke for this spec.
    Defaults to ``"test_solve_for_diff"``."""

    solvers: str | list[str] | None = None
    """Restrict this test to a specific solver backend or list of backends.
    ``None`` means the test runs against all registered solver backends."""

    xfail_solvers: str | list[str] | None = None
    """Solver backend(s) for which this test is expected to fail (xfail) rather
    than error. May be a single string or a list. ``None`` means no solver is
    expected to fail."""

    xfail_reason: str | None = None
    """A human-readable explanation of why the solver(s) in ``xfail_solvers``
    are expected to fail. ``None`` if not applicable."""


class Constriction(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """A single constricting package relationship identified by the solver.

    Represents one entry in the output of a ``determine_constricting_specs``
    solve, describing which installed package is blocking a requested upgrade
    or installation.
    """

    package: str
    """The name of the installed package that is imposing the constriction
    (e.g. ``"scipy"``)."""

    constricting_match_spec: str
    """The match spec from ``package``'s dependencies that is blocking the
    requested operation (e.g. ``"numpy >=1.22,<1.24"``)."""


class DeterminingConstrictingSpecsTestOutput(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected output for a ``kind: determine_constricting_specs`` test case.

    Describes the set of constricting package relationships the solver is
    expected to identify.
    """

    constrictions: list[Constriction] | None = None
    """The list of constrictions the solver is expected to report. Each entry
    is a :class:`Constriction` describing one blocking dependency. ``None``
    means the solver is expected to report no constrictions."""

    def constrictions_as_list(self):
        return (
            None
            if self.constrictions is None
            else [
                (c.package, MatchSpec(c.constricting_match_spec))
                for c in self.constrictions
            ]
        )


class DetermineConstrictingSpecsTestSpec(
    Struct,
    tag_field="kind",
    tag="determine_constricting_specs",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Test spec for a constricting-specs determination (``kind: determine_constricting_specs``).

    Asserts that the solver correctly identifies which installed packages are
    blocking a requested operation. The ``kind`` discriminator field is always
    ``"determine_constricting_specs"`` and is set automatically.
    """

    name: str
    """A human-readable name for the test."""

    id: str
    """A stable unique identifier for this test case."""

    provenance: Provenance
    """Provenance information linking this test back to its upstream source."""

    input: TestInput
    """The solver inputs for this test case."""

    output: DeterminingConstrictingSpecsTestOutput
    """The expected output listing the constricting package relationships."""

    description: str | None = None
    """An optional human-readable description of what this test exercises.
    Defaults to ``None``."""

    test_function: str = "test_determine_constricting_specs"
    """The name of the base-test method to invoke for this spec.
    Defaults to ``"test_determine_constricting_specs"``."""

    solvers: str | list[str] | None = None
    """Restrict this test to a specific solver backend or list of backends.
    ``None`` means the test runs against all registered solver backends."""

    xfail_solvers: str | list[str] | None = None
    """Solver backend(s) for which this test is expected to fail (xfail) rather
    than error. May be a single string or a list. ``None`` means no solver is
    expected to fail."""

    xfail_reason: str | None = None
    """A human-readable explanation of why the solver(s) in ``xfail_solvers``
    are expected to fail. ``None`` if not applicable."""


class ConstrainedPackagesTestOutput(
    Struct,
    frozen=True,
    forbid_unknown_fields=True,
):
    """Expected output for a ``kind: get_constrained_packages`` test case.

    Describes which requested packages the solver reports as held back by
    something else in the solution.
    """

    constrained: list[str] = []
    """The names of the requested specs reported as constrained, in any
    order. An empty list means no package is expected to be reported."""


class GetConstrainedPackagesTestSpec(
    Struct,
    tag_field="kind",
    tag="get_constrained_packages",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Test spec for a constrained-packages check (``kind: get_constrained_packages``).

    Asserts which requested packages ``Solver.get_constrained_packages()``
    reports as constrained, given the requested packages before and after
    the SAT run and the records available in the index. This is the check
    the classic solver runs under ``UpdateModifier.UPDATE_SPECS`` to decide
    which specs to pass to ``determine_constricting_specs()``. The ``kind``
    discriminator field is always ``"get_constrained_packages"`` and is set
    automatically.
    """

    name: str
    """A human-readable name for the test."""

    id: str
    """A stable unique identifier for this test case."""

    provenance: Provenance
    """Provenance information linking this test back to its upstream source."""

    input: TestInput
    """The solver inputs for this test case. ``specs_to_add``,
    ``pre_packages``, ``post_packages``, and ``index_records`` are read."""

    output: ConstrainedPackagesTestOutput
    """The expected output listing the constrained package names."""

    description: str | None = None
    """An optional human-readable description of what this test exercises.
    Defaults to ``None``."""

    test_function: str = "test_get_constrained_packages"
    """The name of the base-test method to invoke for this spec.
    Defaults to ``"test_get_constrained_packages"``."""

    solvers: str | list[str] | None = None
    """Restrict this test to a specific solver backend or list of backends.
    ``None`` means the test runs against all registered solver backends."""

    xfail_solvers: str | list[str] | None = None
    """Solver backend(s) for which this test is expected to fail (xfail) rather
    than error. May be a single string or a list. ``None`` means no solver is
    expected to fail."""

    xfail_reason: str | None = None
    """A human-readable explanation of why the solver(s) in ``xfail_solvers``
    are expected to fail. ``None`` if not applicable."""


class UnsatisfiableTestSpec(
    Struct,
    tag_field="kind",
    tag="unsatisfiable",
    frozen=True,
    forbid_unknown_fields=True,
):
    """Test spec for a solve that is expected to fail (``kind: unsatisfiable``).

    Asserts that the solver raises a specific exception given the inputs.
    The ``kind`` discriminator field is always ``"unsatisfiable"`` and is
    set automatically.
    """

    name: str
    """A human-readable name for the test."""

    id: str
    """A stable unique identifier for this test case."""

    provenance: Provenance
    """Provenance information linking this test back to its upstream source."""

    input: TestInput
    """The solver inputs for this test case."""

    error: TestError
    """The expected error the solver should raise. Must be one of
    :class:`UnsatisfiableTestError`,
    :class:`ResolvePackageNotFoundTestError`,
    :class:`PackagesNotFoundTestError`,
    :class:`SpecsConfigurationConflictTestError`, or
    :class:`NoChannelsConfiguredTestError`, discriminated by the
    ``exception`` field."""

    description: str | None = None
    """An optional human-readable description of what this test exercises.
    Defaults to ``None``."""

    operation: Literal["solve_final_state", "solve_for_diff"] = "solve_final_state"
    """Which solve operation is expected to raise the error: computing the
    final environment state or computing the unlink/link diff. Defaults to
    ``"solve_final_state"``."""

    test_function: str = "test_unsatisfiable"
    """The name of the base-test method to invoke for this spec.
    Defaults to ``"test_unsatisfiable"``."""

    solvers: str | list[str] | None = None
    """Restrict this test to a specific solver backend or list of backends.
    ``None`` means the test runs against all registered solver backends."""

    xfail_solvers: str | list[str] | None = None
    """Solver backend(s) for which this test is expected to fail (xfail) rather
    than error. May be a single string or a list. ``None`` means no solver is
    expected to fail."""

    xfail_reason: str | None = None
    """A human-readable explanation of why the solver(s) in ``xfail_solvers``
    are expected to fail. ``None`` if not applicable."""


TestSpec: TypeAlias = (
    SolveTestSpec
    | SolveForDiffTestSpec
    | DetermineConstrictingSpecsTestSpec
    | GetConstrainedPackagesTestSpec
    | UnsatisfiableTestSpec
)


class TestModule(Struct):
    """The top-level container for a conda solver test file.

    A test file (typically a ``.yaml`` file) deserializes into a
    ``TestModule``, which holds an ordered list of test specs. Each spec
    is one of the five supported test kinds, discriminated by the ``kind``
    field.
    """

    tests: list[TestSpec]
    """The list of test specs contained in this module. Each element is one
    of :class:`SolveTestSpec`, :class:`SolveForDiffTestSpec`,
    :class:`DetermineConstrictingSpecsTestSpec`,
    :class:`GetConstrainedPackagesTestSpec`, or
    :class:`UnsatisfiableTestSpec`, selected by the ``kind`` field."""
