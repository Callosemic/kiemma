# kiemma documentation

kiemma is a small pytest plugin that lets a repository set up its own test runs from `pyproject.toml`. These documents are for people working on kiemma itself; how to use it is in the [README](../README.md).

## Core documents

- **[01 Engineering standards](./01_engineering_standards.md)**: the rules kiemma's code and tests follow.
- **[02 Plugin contract](./02_plugin_contract.md)**: what the `[tool.kiemma]` settings mean, exactly, and what kiemma promises a repository that uses it.

## Architectural decision records

- **[ADR 0001: Settings from `pyproject.toml`, and JUnit XML as the report boundary](./adrs/0001_settings_from_pyproject_and_junit_xml_boundary.md)** (accepted, 2026-12-04)
