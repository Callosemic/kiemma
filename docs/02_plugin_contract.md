# 02: kiemma plugin contract

What kiemma promises a repository that configures it. This is the contract for 0.1; later versions extend it, as the shared test kit plan sets out.

## Loading

- kiemma registers itself through the `pytest11` entry point (`kiemma = "kiemma.plugin"`). Installing the package is enough.
- At `pytest_configure` (run first among plugins), kiemma reads `pyproject.toml` from pytest's root directory (`config.rootpath`). Nothing else is read.
  - No file, or a file without a `[tool.kiemma]` section: kiemma does nothing.
  - A file that is not valid TOML: the run stops with `pytest.UsageError`, naming the file.

## Settings

All keys are optional. An `env` that is not a table, or `paths` that is not a list, is ignored. A `timeout` that is not a positive finite number (including booleans, `0`, negative values, `NaN`, or `Inf`) raises `pytest.UsageError` even when `--timeout` is passed on the command line.

| Key | Type | Meaning |
|---|---|---|
| `env` | table of strings | Set in the environment before collection. A variable that is already set keeps its value. |
| `paths` | list of strings | Folders relative to the root directory, resolved and put at the front of `sys.path` before collection, the first entry first. A folder already on `sys.path` is not added again. |
| `timeout` | positive finite number | The default per-test timeout, in seconds, through pytest-timeout. **15** when the section exists and the key does not. A `--timeout` on the command line wins. |

The timeout uses pytest-timeout's `signal` method where the platform has `SIGALRM`, and its `thread` method elsewhere, unless the command line chooses a method.

## Reports

kiemma writes no report of its own. The per-test record is pytest's JUnit XML (`--junitxml`). A tool that reads test results, insetu's background test runner among them, reads that format from any repository, with or without kiemma.
