"""kiemma pytest11 plugin: reads [tool.kiemma] env, paths, and timeout settings."""
import math
import os
import signal
import sys
from pathlib import Path

import pytest

try:
    import tomllib as _toml
except ModuleNotFoundError:  # Python 3.10
    import tomli as _toml  # type: ignore[no-redef]


def _load_kiemma_config(rootpath: Path):
    pyproject = Path(rootpath) / "pyproject.toml"
    if not pyproject.is_file():
        return None
    try:
        data = _toml.loads(pyproject.read_text(encoding="utf-8"))
    except _toml.TOMLDecodeError as exc:
        raise pytest.UsageError(f"kiemma: malformed pyproject.toml at {pyproject}: {exc}") from exc
    tool = data.get("tool")
    if not isinstance(tool, dict) or "kiemma" not in tool:
        return None
    cfg = tool.get("kiemma")
    return cfg if isinstance(cfg, dict) else {}


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Applies [tool.kiemma] env, paths, and default timeout before test collection. No-op if [tool.kiemma] is absent."""
    rootpath = Path(getattr(config, "rootpath", Path.cwd()))
    cfg = _load_kiemma_config(rootpath)
    if cfg is None:
        return

    env_map = cfg.get("env")
    if isinstance(env_map, dict):
        for key, val in env_map.items():
            os.environ.setdefault(str(key), str(val))

    paths = cfg.get("paths")
    if isinstance(paths, list):
        for raw_p in reversed(paths):
            resolved = str((rootpath / str(raw_p)).resolve())
            if resolved not in sys.path:
                sys.path.insert(0, resolved)

    timeout_val = cfg.get("timeout", 15)
    if timeout_val is not None:
        if isinstance(timeout_val, bool) or not isinstance(timeout_val, (int, float)) or not math.isfinite(timeout_val) or timeout_val <= 0:
            raise pytest.UsageError(
                f"kiemma: [tool.kiemma].timeout in {rootpath / 'pyproject.toml'} must be a positive finite number, got {timeout_val!r}."
            )
        if getattr(config.option, "timeout", None) is None:
            config.option.timeout = float(timeout_val)
    if getattr(config.option, "timeout_method", None) is None:
        config.option.timeout_method = "signal" if hasattr(signal, "SIGALRM") else "thread"
