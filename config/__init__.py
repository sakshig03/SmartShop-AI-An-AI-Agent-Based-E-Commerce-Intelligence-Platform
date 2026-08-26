"""
config package initializer
Re-exports configuration parameters from root config.py and config/settings.py.
"""

import importlib.util
from pathlib import Path

# Load everything from root config.py
_root_dir = Path(__file__).resolve().parent.parent
_root_config_file = _root_dir / "config.py"

if _root_config_file.exists():
    _spec = importlib.util.spec_from_file_location("_root_config", _root_config_file)
    if _spec and _spec.loader:
        _module = importlib.util.module_from_spec(_spec)
        _spec.loader.exec_module(_module)
        for _k, _v in _module.__dict__.items():
            if not _k.startswith("_"):
                globals()[_k] = _v

# Also load from config/settings.py if available
try:
    from config.settings import *  # noqa: F401, F403
except Exception:
    pass
