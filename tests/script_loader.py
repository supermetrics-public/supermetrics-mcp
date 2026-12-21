"""Load a skill's helper script by path and run its CLI in-process."""

import contextlib
import csv
import importlib.util
import io
import os
import pathlib
import sys
import tempfile
from unittest import mock

# SKILLS_ROOT points the tests at another copy of skills/ (for example an older revision).
SKILLS_ROOT = pathlib.Path(os.environ.get("SKILLS_ROOT", pathlib.Path(__file__).resolve().parent.parent / "skills"))


def load_script(relative_path):
    sys.dont_write_bytecode = True  # keep __pycache__ out of the packaged skill folders
    path = SKILLS_ROOT / relative_path
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_csv(rows):
    """Write rows (list of dicts) to a temp CSV and return its path."""
    handle = tempfile.NamedTemporaryFile("w", suffix=".csv", newline="", delete=False)
    with handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return handle.name


def run_main(module, argv):
    """Run module.main() with argv; return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "argv", [module.__name__, *argv]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = module.main()
    return code, out.getvalue(), err.getvalue()
