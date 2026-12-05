# kiemma

A small pytest plugin that lets a repository set up its own test runs from `pyproject.toml`: environment variables, import paths and a default per-test timeout. The name comes from Vietnamese *kiểm mã*, roughly "check the code".

kiemma is built for the Callosemic repositories (akasa, insetu and others), but nothing in it is specific to them.

## Install

```bash
pip install kiemma
```

pip installs pytest and pytest-timeout with it. The plugin registers itself with pytest, so there is nothing to import.

## Configure

Add a `[tool.kiemma]` section to the `pyproject.toml` at your pytest root:

```toml
[tool.kiemma]
paths = [".", "../sibling-package"]   # put on sys.path before collection, first entry first
timeout = 60                          # default per-test timeout in seconds

[tool.kiemma.env]
MY_APP_TEST_MODE = "1"                # set before collection
```

- **`env`**: environment variables set before tests are collected. A variable that is already set keeps its value, so the shell can override it for a single run.
- **`paths`**: folders, relative to the pytest root, put at the front of `sys.path` before collection, in the order listed. Use it when a test suite imports a sibling package from source rather than from an installed copy.
- **`timeout`**: the default time limit per test, in seconds, through pytest-timeout. With a `[tool.kiemma]` section and no `timeout` key, the default is 15 seconds. A `--timeout` on the command line wins. kiemma uses pytest-timeout's `signal` method where the platform has `SIGALRM`, and its `thread` method elsewhere.

**No `[tool.kiemma]` section, no effect.** In a project without the section, kiemma changes nothing. Installing it into a virtual environment shared by several projects is safe.

## Reports

kiemma writes no reports of its own. For a machine-readable result per test, use pytest's JUnit XML output:

```bash
pytest --junitxml=results.xml
```

insetu's background test runner reads that format. Any repository whose test command writes JUnit XML works with it, with or without kiemma.

## Development

To run kiemma's own tests, install it in editable mode and run pytest from the repository root:

```bash
pip install -e .
python tests/run_unit_tests.py
```

## Documentation

The engineering standards, the plugin contract and the decision records are in [`docs/`](docs/00_index.md).

## Requirements

Python 3.10 or later, pytest 7 or later, and pytest-timeout 2 or later.

## License

Apache License 2.0.
