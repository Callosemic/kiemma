# Kiemma Testing Plugin Code Index

This index serves as the architectural map. It outlines the core directories and their operational purpose to maintain a clear mental model of the ecosystem, preventing cognitive overload and logic drift.

```text
kiemma/
├── .gitignore                      # Ignore Python build and test artifacts (egg-info, dist, build, caches, virtual environments).
├── CODE_INDEX.md                   # Kiemma Testing Plugin Code Index
├── LICENSE                         # Apache License 2.0, as in akasa and insetu (the user's decision, 12-04).
├── NOTICE                          # NOTICE in the form akasa and insetu use.
├── README.md                       # kiemma's README (Claude, from the user's direction): what it does, the three [tool.kiemma] settings, inert without the section, JUnit XML fo...
├── docs/                           # Engineering standards, plugin contract, and ADRs for kiemma.
│   ├── 00_index.md                 # Index of kiemma's documentation: the standards, the plugin contract and the ADRs.
│   ├── 01_engineering_standards.md # kiemma's engineering standards: domain-neutral, inert unless asked, small dependencies, pytest-style tests.
│   ├── 02_plugin_contract.md       # kiemma's plugin contract: loading, the [tool.kiemma] settings and their exact behaviour, JUnit XML for reports.
│   └── adrs/                       # Architectural decision records for kiemma.
│       └── 0001_settings_from_pyproject_and_junit_xml_boundary.md # ADR 0001: settings from pyproject.toml, inert without the section, JUnit XML as the report boundary.
├── kiemma/                         # kiemma: shared pytest plugin for Callosemic repositories.
│   ├── __init__.py                 # Package root for kiemma 0.1.0.
│   └── plugin.py                   # kiemma pytest11 plugin reading [tool.kiemma] env, paths, and timeout settings.
│       └── def pytest_configure(config) # Applies [tool.kiemma] env, paths, and validated default timeout before collection.
├── pyproject.toml                  # Package configuration for kiemma 0.1.0, the shared Callosemic pytest plugin.
└── tests/                          # Behavioral tests and cwd-safe pytest wrapper for kiemma.
    ├── run_unit_tests.py           # Carry-over Item 8: thin pytest wrapper for kiemma matching akasa's wrapper.
    ├── test_plugin.py              # Behavioral pytester tests for kiemma 0.1 plugin (env, paths, timeout validation, precedence, and isolation guard).
    │   ├── def test_kiemma_env_applied_before_collection(pytester) # [tool.kiemma].env sets environment variables before test collection.
    │   ├── def test_kiemma_paths_added_before_collection(pytester) # [tool.kiemma].paths prepends repo-relative directories to sys.path before collection.
    │   ├── def test_kiemma_default_timeout_signal_writes_xml(pytester) # [tool.kiemma].timeout fails a sleeping test via signal, continues the run, and writes JUnit XML.
    │   ├── def test_kiemma_does_nothing_without_tool_kiemma_section(pytester) # With no [tool.kiemma] section, kiemma sets no env, adds no paths, and sets no timeout.
    │   ├── def test_kiemma_malformed_pyproject_raises_usage_error(pytester) # A syntax-broken pyproject.toml fails pytest with a diagnostic instead of silently disabling kiemma.
    │   ├── def test_kiemma_non_numeric_timeout_raises_usage_error(pytester) # Carry-over Item 9: non-numeric timeout raises pytest.UsageError naming the key and file.
    │   ├── def test_kiemma_boolean_timeout_raises_usage_error(pytester) # Carry-over Item 10: boolean timeout (True) is refused with pytest.UsageError.
    │   ├── def test_kiemma_shell_env_wins_over_pyproject_env(pytester, monkeypatch) # Guard (Item 10): an env var already set in the shell keeps its value over [tool.kiemma.env].
    │   ├── def test_kiemma_cli_timeout_wins_over_pyproject_timeout(pytester) # Guard (Item 10): --timeout on the command line beats [tool.kiemma].timeout.
    │   ├── def test_kiemma_empty_section_applies_default_15s_timeout(pytester) # Guard (Item 10): an empty [tool.kiemma] table applies the 15-second default timeout.
    │   ├── def test_kiemma_non_positive_or_non_finite_timeout_raises_usage_error(pytester, raw_val) # Issue #25: 0, negative, NaN, and Inf timeouts raise pytest.UsageError even when --timeout is passed.
    │   ├── def test_kiemma_paths_uses_os_native_string() # Carry-over Item 11: plugin.py uses str(resolved) rather than .as_posix() for sys.path entries.
    │   └── def test_kiemma_never_imports_insetu_or_akasa() # Guard: kiemma production code never imports insetu or akasa.
    └── test_wrapper_cwd.py         # Behavioral tests proving kiemma/tests/run_unit_tests.py collects identical test IDs regardless of caller cwd.
        ├── def test_kiemma_wrapper_from_tests_dir_matches_root() # Verifies test collection from tests/ matches collection from repo root.
        ├── def test_kiemma_wrapper_from_unrelated_temp_dir_matches_root() # Verifies test collection from an unrelated temp directory matches repo root.
        └── def test_kiemma_wrapper_handles_equals_path_and_k_existing_file() # Verifies --junitxml=<path> resolution and -k expression handling when a matching filename exists in cwd.
```
