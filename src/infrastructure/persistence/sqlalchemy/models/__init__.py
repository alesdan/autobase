import importlib
from pathlib import Path

_pkg_dir = Path(__file__).parent

for _file in sorted(_pkg_dir.glob("*.py")):
    if _file.name.startswith("_"):
        continue
    _module_name = _file.stem
    importlib.import_module(f"{__package__}.{_module_name}")
