"""Carry-over Item 8: kiemma/tests/run_unit_tests.py collects the same test IDs regardless of caller cwd."""
import subprocess
import sys
import tempfile
from pathlib import Path

KIEMMA_ROOT = Path(__file__).resolve().parent.parent
RUNNER = (KIEMMA_ROOT / "tests" / "run_unit_tests.py").as_posix()


def _collect_ids(cwd: str):
    res = subprocess.run(
        [sys.executable, RUNNER, "--collect-only", "-q"],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return res.returncode, [ln.strip() for ln in res.stdout.splitlines() if "::" in ln], res.stdout + res.stderr


def test_kiemma_wrapper_from_tests_dir_matches_root():
    rc_root, ids_root, out_root = _collect_ids(KIEMMA_ROOT.as_posix())
    assert rc_root == 0, out_root
    rc_sub, ids_sub, out_sub = _collect_ids((KIEMMA_ROOT / "tests").as_posix())
    assert rc_sub == 0, out_sub
    assert ids_sub == ids_root


def test_kiemma_wrapper_from_unrelated_temp_dir_matches_root():
    rc_root, ids_root, out_root = _collect_ids(KIEMMA_ROOT.as_posix())
    assert rc_root == 0, out_root
    with tempfile.TemporaryDirectory() as tmp:
        rc_tmp, ids_tmp, out_tmp = _collect_ids(tmp)
    assert rc_tmp == 0, out_tmp
    assert ids_tmp == ids_root


def test_kiemma_wrapper_handles_equals_path_and_k_existing_file():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        (tmp_p / "test_kiemma_paths_uses_os_native_string").write_text("x", encoding="utf-8")
        res = subprocess.run(
            [sys.executable, RUNNER, "-q", "--junitxml=eq.xml", "-k", "test_kiemma_paths_uses_os_native_string"],
            cwd=tmp,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert res.returncode == 0, res.stdout + res.stderr
        assert (tmp_p / "eq.xml").is_file()
