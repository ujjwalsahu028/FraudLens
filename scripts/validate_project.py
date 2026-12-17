import subprocess
import sys

from src.config import ROOT

for args in [
    "pip check",
    "compileall -q src scripts tests app.py",
    "ruff check .",
    "pytest -q",
    "scripts.smoke_test",
]:
    subprocess.run([sys.executable, "-m", *args.split()], check=True, cwd=ROOT)
