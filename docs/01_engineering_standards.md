# 01: kiemma engineering standards

## 1. Domain-neutral

- kiemma knows nothing about the repositories that use it. It imports no repository's code, and no setting names a repository, a product or a domain. A repository's needs are expressed through the neutral settings (`env`, `paths`, `timeout`), never by kiemma recognising the repository.
- The rule runs both ways. kiemma's own test `test_kiemma_never_imports_insetu_or_akasa` fails if kiemma imports a repository that uses it, and each repository's fitness suite has `KIEMMA_IMPORT_ISOLATION`, which fails if its production code imports kiemma. kiemma is a test dependency only.

## 2. Inert unless asked

- With no `[tool.kiemma]` section, kiemma changes nothing: no environment variable, no import path, no timeout. Several projects can share one virtual environment with kiemma installed in it.
- A `pyproject.toml` that cannot be parsed stops the run with a usage error naming the file. It is never treated as if the section were absent, because that would quietly turn off a repository's settings.

## 3. Small and dependable

- Runtime dependencies stay minimal: pytest, pytest-timeout, and `tomli` on Python 3.10 only. A new dependency needs a reason in an ADR.
- A hook that sets another plugin's options runs first (`@pytest.hookimpl(tryfirst=True)`), because pytest-timeout reads its options in its own `pytest_configure`.
- Each release follows semantic versioning. Repositories pin an exact version or a compatible range in their test dependencies.

## 4. Tests

- Tests are pytest functions, with fixtures and `parametrize`.
- Each case reports its own result: one case per kind, never several cases chained in one test.
- A test that exercises the plugin runs pytest through `pytester`. When kiemma changes process state (environment variables, `sys.path`), the test runs in a subprocess (`runpytest_subprocess`), so nothing leaks into the next test.
- Every new behaviour gets a test that fails without it, and the reason it fails is the one the test claims.
