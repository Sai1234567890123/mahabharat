"""Puts studio/tools/moves_automation and this tests folder on sys.path (the modules import each other by name)."""
import pathlib
import sys
import warnings

HERE = pathlib.Path(__file__).resolve().parent
for p in (HERE.parent, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
warnings.filterwarnings("ignore", message="All-NaN slice encountered")
warnings.filterwarnings("ignore", message="Mean of empty slice")
warnings.filterwarnings("ignore", category=DeprecationWarning, module=r"io_scene_fbx.*")


def pytest_configure(config):
    config.addinivalue_line("filterwarnings", "ignore::DeprecationWarning:io_scene_fbx")
    config.addinivalue_line("filterwarnings", "ignore:All-NaN slice encountered:RuntimeWarning")
