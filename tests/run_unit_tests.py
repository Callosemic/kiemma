"""Thin pytest wrapper for kiemma's test suite."""
import os
import sys
from pathlib import Path

import pytest

KIEMMA_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(KIEMMA_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(KIEMMA_REPO_ROOT))


_OPTIONS_WITH_VALUE = frozenset({
    "-k", "-m", "-o", "-p", "-c", "-W", "-r", "-n",
    "--override-ini", "--basetemp", "--junitxml", "--deselect",
    "--ignore", "--rootdir", "--maxfail", "--timeout",
    "--tb", "--durations", "--log-level", "--junit-prefix",
})
_PATH_VALUE_OPTIONS = frozenset({"-c", "--basetemp", "--junitxml", "--ignore", "--rootdir"})


def _resolve_caller_paths(raw_args, caller_cwd: Path):
    out = []
    idx = 0
    while idx < len(raw_args):
        arg = raw_args[idx]
        if arg in _OPTIONS_WITH_VALUE and idx + 1 < len(raw_args):
            val = raw_args[idx + 1]
            if arg in _PATH_VALUE_OPTIONS and not Path(val).is_absolute():
                val = str((caller_cwd / val).resolve())
            out.extend([arg, val])
            idx += 2
            continue
        if arg.startswith("-") and "=" in arg:
            opt, _, val = arg.partition("=")
            if opt in _PATH_VALUE_OPTIONS and val and not Path(val).is_absolute():
                out.append(f"{opt}={str((caller_cwd / val).resolve())}")
            else:
                out.append(arg)
            idx += 1
            continue
        if not arg.startswith("-"):
            head, sep, tail = arg.partition("::")
            cand = (caller_cwd / head) if not Path(head).is_absolute() else Path(head)
            if cand.exists():
                out.append(str(cand.resolve()) + (sep + tail if sep else ""))
                idx += 1
                continue
        out.append(arg)
        idx += 1
    return out


if __name__ == "__main__":
    caller_cwd = Path.cwd()
    args = _resolve_caller_paths(sys.argv[1:], caller_cwd)
    os.chdir(str(KIEMMA_REPO_ROOT))
    sys.exit(pytest.main(args))
