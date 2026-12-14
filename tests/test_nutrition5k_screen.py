"""Recompute data/nutrition5k_sr28_screen.csv with tools/nutrition5k_sr28_screen.py and compare it with the released file."""
import os
import shutil
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import nutrition5k_sr28_screen as screen


def test_screen_matches_release(tmp_path):
    for f in ("nutrition5k_ingredient_densities.csv", "sr28_energy.csv"):
        shutil.copy(os.path.join(ROOT, "data", f), tmp_path / f)
    screen.main(str(tmp_path), str(tmp_path))
    new = pd.read_csv(tmp_path / "nutrition5k_sr28_screen.csv")
    old = pd.read_csv(os.path.join(ROOT, "data", "nutrition5k_sr28_screen.csv"))
    pd.testing.assert_frame_equal(new, old)
    assert len(new) == 207 and new.sr28_ndb.notna().sum() == 195 and new.differs_as_served.sum() == 11
