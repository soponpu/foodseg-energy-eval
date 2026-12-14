"""Recompute the first W row of Table 4 of the article (run 2) and the new-fold lead quoted under Table 1 (five-band
EWAE with the dish per-gram table against fwIoU on the weighed Nutrition5k dishes) with tools/weighed_lead_from_counts.py. Skipped when the weighed
archive is not extracted under $FOODSEG_DATA."""
import glob
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("FOODSEG_DATA", os.path.join(ROOT, "data"))
EXPECTED = {"N5k run 2": (44.27, 41.29, 2.97), "N5k new folds": (44.32, 41.97, 2.35)}


def test_table4_first_rows():
    needed = ["hand_counts.npz", "confirm_counts.npz", "nvreal_counts.npz", "energy_density_table_sr28.csv"]
    if any(not glob.glob(os.path.join(DATA, "**", n), recursive=True) for n in needed):
        pytest.skip(f"weighed counts not extracted under {DATA}")
    os.environ["FOODSEG_DATA"] = DATA
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import weighed_lead_from_counts as w
    got = w.leads()
    for lab, (fw, ew, lead) in EXPECTED.items():
        v = got[lab]
        assert round(v["fwIoU"], 2) == fw and round(v["ewae"], 2) == ew and round(v["lead"], 2) == lead
