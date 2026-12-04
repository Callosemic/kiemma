# ADR 0001: Settings from `pyproject.toml`, and JUnit XML as the report boundary

* **Status:** Accepted
* **Date:** 2026-12-04
* **Scope:** kiemma 0.1

## Context

Several repositories needed the same test set-up: environment variables set before collection, sibling source folders on the import path, and a default per-test timeout, so a hung test fails instead of stalling the run. Each kept its own runner script for this. A background test runner, insetu's, needed to read per-test results from any repository, including repositories that will never use kiemma.

## Decision

1. **Settings live in `[tool.kiemma]` in `pyproject.toml`,** with three neutral keys: `env`, `paths` and `timeout`. Each repository describes its own needs; kiemma never recognises a repository.
2. **No section, no effect.** kiemma is safe to install in a virtual environment shared by projects that don't use it. A malformed file is an error, not an absent section.
3. **JUnit XML is the report boundary.** kiemma 0.1 writes no report and compares no runs. Comparing runs is a need of every user of a test runner, not only of repositories on kiemma, so it belongs to the runner that reads the XML.
4. **The timeout goes through pytest-timeout,** with kiemma's configure hook running first so the option is set before pytest-timeout reads it.

## Consequences

- A repository adopts kiemma by adding a section; nothing in kiemma changes for it.
- Tools downstream depend on JUnit XML, not on kiemma. A repository can meet a runner's contract with or without kiemma.
- Later reporting (tiers, coverage, mutation survivors) is added beside the XML, not in its place (the shared test kit plan).
