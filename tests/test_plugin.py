"""Behavioral tests for the kiemma 0.1 pytest11 plugin."""
import ast
from pathlib import Path

import pytest

pytest_plugins = ["pytester"]


def test_kiemma_env_applied_before_collection(pytester):
    """[tool.kiemma].env sets environment variables before test collection."""
    pytester.makefile(
        ".toml",
        pyproject='[tool.kiemma.env]\nKIEMMA_TEST_SENTINEL = "from_kiemma"\n',
    )
    pytester.makepyfile(
        test_env="""
import os
COLLECTED_VAL = os.environ.get("KIEMMA_TEST_SENTINEL")

def test_sees_env():
    assert COLLECTED_VAL == "from_kiemma"
"""
    )
    result = pytester.runpytest_subprocess("-q")
    result.assert_outcomes(passed=1)


def test_kiemma_paths_added_before_collection(pytester):
    """[tool.kiemma].paths prepends repo-relative directories to sys.path before collection."""
    sibling = pytester.path / "kiemma_sibling_pkg"
    sibling.mkdir()
    (sibling / "kiemma_sibling_mod.py").write_text("VALUE = 42\n", encoding="utf-8")
    project = pytester.path / "project"
    project.mkdir()
    (project / "pyproject.toml").write_text(
        '[tool.kiemma]\npaths = ["../kiemma_sibling_pkg"]\n',
        encoding="utf-8",
    )
    (project / "test_paths.py").write_text(
        "import kiemma_sibling_mod\n\ndef test_imports_sibling():\n    assert kiemma_sibling_mod.VALUE == 42\n",
        encoding="utf-8",
    )
    pytester.chdir()
    result = pytester.runpytest_subprocess("-q", str(project / "test_paths.py"), f"--rootdir={project}")
    result.assert_outcomes(passed=1)


def test_kiemma_default_timeout_signal_writes_xml(pytester):
    """[tool.kiemma].timeout fails a sleeping test via signal, continues the run, and writes JUnit XML."""
    pytester.makefile(
        ".toml",
        pyproject="[tool.kiemma]\ntimeout = 1\n",
    )
    pytester.makepyfile(
        test_timeout="""
import time

def test_sleeps_too_long():
    time.sleep(5)

def test_still_runs_after_timeout():
    assert True
"""
    )
    xml_path = pytester.path / "out.xml"
    result = pytester.runpytest_subprocess("-q", f"--junitxml={xml_path}")
    result.assert_outcomes(failed=1, passed=1)
    assert xml_path.is_file()
    xml_text = xml_path.read_text(encoding="utf-8")
    assert "test_sleeps_too_long" in xml_text
    assert "test_still_runs_after_timeout" in xml_text
    assert "timeout" in xml_text.lower()


def test_kiemma_does_nothing_without_tool_kiemma_section(pytester):
    """With no [tool.kiemma] section, kiemma sets no env, adds no paths, and sets no timeout."""
    pytester.makefile(
        ".toml",
        pyproject='[project]\nname = "plain_pkg"\nversion = "0.1.0"\n',
    )
    pytester.makepyfile(
        test_plain="""
import os, time

def test_sleeps_2s_and_no_env():
    assert os.environ.get("KIEMMA_TEST_SENTINEL") is None
    time.sleep(2)
"""
    )
    result = pytester.runpytest_subprocess("-q")
    result.assert_outcomes(passed=1)


def test_kiemma_malformed_pyproject_raises_usage_error(pytester):
    """A syntax-broken pyproject.toml fails pytest with a diagnostic instead of silently disabling kiemma."""
    pytester.makefile(".toml", pyproject="[tool.kiemma\nbroken = \n")
    pytester.makepyfile(test_dummy="def test_ok():\n    assert True\n")
    result = pytester.runpytest_subprocess("-q")
    assert result.ret != 0
    combined = result.stdout.str() + result.stderr.str()
    assert "pyproject.toml" in combined


def test_kiemma_non_numeric_timeout_raises_usage_error(pytester):
    """Carry-over Item 9: non-numeric timeout raises pytest.UsageError naming the key and file."""
    pytester.makefile(".toml", pyproject='[tool.kiemma]\ntimeout = "fast"\n')
    pytester.makepyfile(test_dummy="def test_ok():\n    assert True\n")
    result = pytester.runpytest_subprocess("-q")
    assert result.ret == 4
    combined = result.stdout.str() + result.stderr.str()
    assert "timeout" in combined and "pyproject.toml" in combined


def test_kiemma_boolean_timeout_raises_usage_error(pytester):
    """Carry-over Item 10: boolean timeout (True) is refused with pytest.UsageError."""
    pytester.makefile(".toml", pyproject="[tool.kiemma]\ntimeout = true\n")
    pytester.makepyfile(test_dummy="def test_ok():\n    assert True\n")
    result = pytester.runpytest_subprocess("-q")
    assert result.ret == 4
    combined = result.stdout.str() + result.stderr.str()
    assert "timeout" in combined


def test_kiemma_shell_env_wins_over_pyproject_env(pytester, monkeypatch):
    """Guard (Item 10): an env var already set in the shell keeps its value over [tool.kiemma.env]."""
    monkeypatch.setenv("KIEMMA_TEST_SENTINEL", "from_shell")
    pytester.makefile(".toml", pyproject='[tool.kiemma.env]\nKIEMMA_TEST_SENTINEL = "from_kiemma"\n')
    pytester.makepyfile(test_env='import os\ndef test_shell_wins():\n    assert os.environ.get("KIEMMA_TEST_SENTINEL") == "from_shell"\n')
    result = pytester.runpytest_subprocess("-q")
    result.assert_outcomes(passed=1)


def test_kiemma_cli_timeout_wins_over_pyproject_timeout(pytester):
    """Guard (Item 10): --timeout on the command line beats [tool.kiemma].timeout."""
    pytester.makefile(".toml", pyproject="[tool.kiemma]\ntimeout = 1\n")
    pytester.makepyfile(test_t="import time\ndef test_ok():\n    time.sleep(1.5)\n")
    result = pytester.runpytest_subprocess("-q", "--timeout=5")
    result.assert_outcomes(passed=1)


def test_kiemma_empty_section_applies_default_15s_timeout(pytester):
    """Guard (Item 10): an empty [tool.kiemma] table applies the 15-second default timeout."""
    pytester.makefile(".toml", pyproject="[tool.kiemma]\n")
    pytester.makepyfile(test_t="def test_default_timeout(pytestconfig):\n    assert pytestconfig.option.timeout == 15.0\n")
    result = pytester.runpytest_subprocess("-q")
    result.assert_outcomes(passed=1)


@pytest.mark.parametrize("raw_val", ["0", "-5", "nan", "inf"])
def test_kiemma_non_positive_or_non_finite_timeout_raises_usage_error(pytester, raw_val):
    """Issue #25: 0, negative, NaN, and Inf timeouts raise pytest.UsageError even when --timeout is passed."""
    pytester.makefile(".toml", pyproject=f"[tool.kiemma]\ntimeout = {raw_val}\n")
    pytester.makepyfile(test_dummy="def test_ok():\n    assert True\n")
    result = pytester.runpytest_subprocess("-q", "--timeout=5")
    assert result.ret == 4, f"Expected UsageError (4) for timeout={raw_val}, got {result.ret}"


def test_kiemma_paths_uses_os_native_string():
    """Carry-over Item 11: plugin.py uses str(resolved) rather than .as_posix() for sys.path entries."""
    plugin_src = (Path(__file__).resolve().parent.parent / "kiemma" / "plugin.py").read_text(encoding="utf-8")
    assert ".as_posix()" not in plugin_src, "sys.path entries must use OS-native str(), not .as_posix()"


def test_kiemma_never_imports_insetu_or_akasa():
    """Guard: kiemma production code never imports insetu or akasa."""
    pkg_dir = Path(__file__).resolve().parent.parent / "kiemma"
    for py_file in sorted(pkg_dir.rglob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(("insetu", "akasa")), f"Forbidden import {alias.name} in {py_file}"
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(("insetu", "akasa")), f"Forbidden import {node.module} in {py_file}"
