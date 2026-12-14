"""Recompute criteria C1 to C3 of notebook 66 (the new-fold run, test 5) from confirm_counts.npz with
tools/confirmatory_analysis_from_counts.py and compare them with the released report. Skipped when the weighed
archive is not extracted under $FOODSEG_DATA."""
import glob
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("FOODSEG_DATA", os.path.join(ROOT, "data"))
REPORT = os.path.join(ROOT, "reports", "report_66_n5k_confirmatory_A100_analysis.txt")


def criteria_rows(text):
    return [ln.strip() for ln in text.splitlines() if ln.strip().startswith(("C1 (primary): estimator", "C2: five-band", "C3: five-band"))]


def test_c1_to_c3_recompute(tmp_path):
    needed = ["confirm_counts.npz", "energy_density_table_sr28.csv"]
    if any(not glob.glob(os.path.join(DATA, "**", n), recursive=True) for n in needed):
        pytest.skip(f"weighed counts not extracted under {DATA}")
    env = dict(os.environ, FOODSEG_DATA=DATA, FOODSEG_OUT=str(tmp_path))
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "confirmatory_analysis_from_counts.py")], env=env, check=True,
                   capture_output=True)
    new = open(tmp_path / "report_66_n5k_confirmatory_A100_analysis.txt", encoding="utf-8").read()
    old = open(REPORT, encoding="utf-8").read()
    rows = criteria_rows(new)
    assert len(rows) >= 3 and rows == criteria_rows(old)
    assert "C1 (primary) MET · C2 MET · C3 MET" in new
