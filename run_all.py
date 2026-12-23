"""Rebuild everything: pipeline 01–03, then the analysis notebook on a fresh kernel, then the tests.

Usage:  python run_all.py            full run (steps 01–02 skip if the annual reports are not present)
        python run_all.py --from 03  start at the dataset step
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "MPLBACKEND": "Agg"}
STEPS = ["01_extract_text.py", "02_build_index.py", "03_build_dataset.py"]


def run(*cmd):
    print("==", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, env=ENV, check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="start", default="01", help="first pipeline step (01, 02 or 03)")
    args = p.parse_args()
    for step in STEPS:
        if step[:2] >= args.start:
            run(sys.executable, ROOT / "pipeline" / step)
    if not (ROOT / "data/processed/analysis_dataset.csv").exists():
        print("analysis skipped: data/processed/analysis_dataset.csv needs the licensed Bloomberg data (see data/README.md)")
    else:
        run(sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace", "analysis.ipynb")
    run(sys.executable, "-m", "pytest", "-q", "tests")


if __name__ == "__main__":
    main()
