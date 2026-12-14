"""Reproduce rows of Table 7 of the article (FoodSeg103 columns) from the released pixel-count cache.

TABLE7_SR28 holds rows of Table 7; TABLE7_ORIGINAL holds the same rows computed with the original table
(supplement, Section S1.1).

The code names the measure NWAE (energy_eval.py); the article calls it EWAE. NWAE_k5 is five-band EWAE.

Skipped unless the cache is present: extract cache_area_counts.zip (a release asset) anywhere under $FOODSEG_DATA
(default ./data from the repository root); the four tests of this file are then run, otherwise they are skipped.
"""
import glob
import os

import numpy as np
import pytest

import energy_eval as ee

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("FOODSEG_DATA", os.path.join(ROOT, "data"))
CACHE = DATA

TABLE7_ORIGINAL = {
    "mIoU":       (0.4037, 0.4233, 20.47, 20.24),
    "mDice":      (0.4038, 0.4238, 20.35, 20.17),
    "NWAE_k2":    (0.3591, 0.3647, 24.42, 24.21),
    "PixAcc":     (0.3346, 0.3501, 27.72, 25.88),
    "AbsAreaErr": (0.3317, 0.3492, 27.16, 25.23),
    "fwIoU":      (0.3318, 0.3474, 27.68, 26.33),
    "NWAEabs_k5": (0.3178, 0.3387, 27.97, 26.42),
    "NWAE_k3":    (0.2929, 0.2965, 32.17, 30.44),
    "NWAE_k5":    (0.2321, 0.2420, 32.93, 31.68),
}
ORACLE = (44.62, 42.57)
COMPARISONS = (117425, 59780)

def _family(name):
    files = sorted(glob.glob(os.path.join(CACHE, "**", name), recursive=True), key=len)
    if not files:
        pytest.skip(f"cache_area_counts.zip not extracted under {CACHE}: Table 7 tests skipped")
    z = np.load(files[0], allow_pickle=True)
    table = ee.load_density_table(ee.ORIGINAL_TABLE)
    return ee.per_image_measures(z["TPc"], z["GAc"][:, None, :], z["PRc"], table)

@pytest.mark.parametrize("col,pattern", [(0, "zoo*_cropfull.npz"), (1, "old8_crop.npz")])
def test_table7_original(col, pattern):
    meas = _family(pattern)
    target = meas["energy_error"]
    for name, ref in TABLE7_ORIGINAL.items():
        rate, n = ee.inversion_rate(meas[name], target, ee.HIGHER_IS_BETTER[name])
        assert rate == pytest.approx(ref[col], abs=6e-5), f"inversion {name}"
        cov = ee.coverage_at(meas[name], target, ee.HIGHER_IS_BETTER[name], 0.10)
        assert cov == pytest.approx(ref[2 + col], abs=6e-3), f"coverage {name}"
    _, n = ee.inversion_rate(meas["mIoU"], target, True)
    assert n == COMPARISONS[col]
    oracle = ee.coverage_at(target, target, False, 0.10)
    assert oracle == pytest.approx(ORACLE[col], abs=6e-3)

TABLE7_SR28 = {
    "mIoU":       (0.4029, 0.4273, 21.46, 21.36),
    "fwIoU":      (0.3393, 0.3552, 27.63, 26.26),
    "NWAE_k2":    (0.3453, 0.3528, 26.77, 26.39),
    "NWAE_k3":    (0.2618, 0.2677, 34.68, 32.90),
    "NWAE_k5":    (0.2470, 0.2610, 30.95, 29.95),
}
ORACLE_SR28 = (47.06, 44.78)

@pytest.mark.parametrize("col,pattern", [(0, "zoo*_cropfull.npz"), (1, "old8_crop.npz")])
def test_table7_sr28(col, pattern):
    files = sorted(glob.glob(os.path.join(CACHE, "**", pattern), recursive=True), key=len)
    if not files:
        pytest.skip(f"cache_area_counts.zip not extracted under {CACHE}: Table 7 tests skipped")
    z = np.load(files[0], allow_pickle=True)
    table = ee.load_density_table(os.path.join(ROOT, "data", "energy_density_table_sr28.csv"))
    meas = ee.per_image_measures(z["TPc"], z["GAc"][:, None, :], z["PRc"], table)
    target = meas["energy_error"]
    for name, ref in TABLE7_SR28.items():
        rate, _ = ee.inversion_rate(meas[name], target, ee.HIGHER_IS_BETTER[name])
        assert rate == pytest.approx(ref[col], abs=6e-5), f"inversion {name}"
        cov = ee.coverage_at(meas[name], target, ee.HIGHER_IS_BETTER[name], 0.10)
        assert cov == pytest.approx(ref[2 + col], abs=6e-3), f"coverage {name}"
    assert ee.coverage_at(target, target, False, 0.10) == pytest.approx(ORACLE_SR28[col], abs=6e-3)
