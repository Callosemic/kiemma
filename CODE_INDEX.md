# Kiemma Testing Plugin Code Index

This index serves as the architectural map. It outlines the core directories and their operational purpose to maintain a clear mental model of the ecosystem, preventing cognitive overload and logic drift.

```text
kiemma/
├── CODE_INDEX.md                   # Kiemma Testing Plugin Code Index
├── README.md                       # kiemma's README (Claude, from the user's direction): what it does, the three [tool.kiemma] settings, inert without the section, JUnit XML fo...
├── docs/                           # [comment required]
│   ├── 00_index.md                 # Index of kiemma's documentation: the standards, the plugin contract and the ADRs.
│   ├── 01_engineering_standards.md # kiemma's engineering standards: domain-neutral, inert unless asked, small dependencies, pytest-style tests.
│   ├── 02_plugin_contract.md       # kiemma's plugin contract: loading, the [tool.kiemma] settings and their exact behaviour, JUnit XML for reports.
│   └── adrs/                       # [comment required]
│       └── 0001_settings_from_pyproject_and_junit_xml_boundary.md # ADR 0001: settings from pyproject.toml, inert without the section, JUnit XML as the report boundary.
├── kiemma/                         # kiemma: shared pytest plugin for Callosemic repositories.
│   ├── __init__.py                 # Package root for kiemma 0.1.0.
│   └── plugin.py                   # 1b stub for the kiemma pytest11 plugin (hooks present, no behaviour yet).
│       └── def pytest_configure(config) # [stale?] 1b stub: does not yet apply [tool.kiemma] settings.
└── tests/                          # [comment required]
    └── test_plugin.py              # 1b failing pytester tests for kiemma 0.1 plugin (env, paths in temp folder, subprocess signal timeout with JUnit XML, and isolation guard).
        ├── def test_kiemma_env_applied_before_collection(pytester) # [stale?] [tool.kiemma].env sets environment variables before test collection.
        ├── def test_kiemma_paths_added_before_collection(pytester) # [tool.kiemma].paths prepends repo-relative directories to sys.path before collection.
        ├── def test_kiemma_default_timeout_signal_writes_xml(pytester) # [tool.kiemma].timeout fails a sleeping test via signal, continues the run, and writes JUnit XML.
        ├── def test_kiemma_does_nothing_without_tool_kiemma_section(pytester) # With no [tool.kiemma] section, kiemma sets no env, adds no paths, and sets no timeout.
        ├── def test_kiemma_malformed_pyproject_raises_usage_error(pytester) # A syntax-broken pyproject.toml fails pytest with a diagnostic instead of silently disabling kiemma.
        └── def test_kiemma_never_imports_insetu_or_akasa() # Guard: kiemma production code never imports insetu or akasa.
```
