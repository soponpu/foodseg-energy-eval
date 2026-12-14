"""Unit tests of the reference implementation on small cases that can be checked by hand."""
import numpy as np
import pytest

import energy_eval as ee

@pytest.fixture(scope="module")
def table():
    return ee.load_density_table(ee.ORIGINAL_TABLE)

def test_table_shape_and_bands(table):
    assert table.density.shape == (ee.NUM_CLASSES,)
    assert table.density[0] == 0 and (table.density[1:] > 0).all()
    sizes = {k: [int((table.bands[k][1:] == b).sum()) for b in range(1, k + 1)] for k in (2, 3, 5)}
    assert sizes == {2: [51, 52], 3: [34, 33, 36], 5: [21, 20, 21, 19, 22]}

@pytest.mark.parametrize("k", [2, 3, 5])
def test_bands_are_ordered_by_density(table, k):
    for b in range(1, k):
        lower = table.density[table.bands[k] == b]
        upper = table.density[table.bands[k] == b + 1]
        assert lower.max() <= upper.min()

def test_representatives_are_band_medians(table):
    rep = table.representatives(5)
    assert rep[0] == 0
    for b in range(1, 6):
        members = table.bands[5] == b
        assert np.allclose(rep[members], np.median(table.density[members]))
    assert len(set(rep[1:])) == 5

def test_area_counts_ignores_out_of_range_labels():
    gt = np.array([[0, 1, 1], [2, 2, 255]])
    pred = np.array([[0, 1, 2], [2, 255, 1]])
    tp, ga, pa = ee.area_counts(gt, pred, num_classes=4)
    assert tp.tolist() == [1, 1, 1, 0]
    assert ga.tolist() == [1, 2, 2, 0]
    assert pa.tolist() == [1, 1, 2, 0]

def test_area_counts_drops_ignored_ground_truth_pixels():
    gt = np.array([[0, 1, 255], [2, 2, 255]])
    pred = np.array([[0, 1, 1], [2, 2, 3]])
    tp, ga, pa = ee.area_counts(gt, pred, num_classes=4)
    assert tp.tolist() == ga.tolist() == pa.tolist() == [1, 1, 2, 0]

def test_perfect_prediction():
    rng = np.random.default_rng(0)
    gt = rng.integers(0, 6, size=(16, 16))
    tp, ga, pa = ee.area_counts(gt, gt, num_classes=6)
    rep = np.arange(6, dtype=float)
    assert ee.per_image_miou(tp, ga, pa) == 1.0
    assert ee.per_image_fwiou(tp, ga, pa) == pytest.approx(1.0)
    assert ee.nwae(ga, pa, rep) == 0.0
    assert ee.abs_area_error(ga, pa) == 0.0

def test_signed_sum_cancels_within_a_band_but_not_across():
    rep = np.array([0.0, 100.0, 100.0, 500.0])
    ga = np.array([0, 50, 50, 50])
    same_band = np.array([0, 60, 40, 50])
    across = np.array([0, 60, 50, 40])
    assert ee.nwae(ga, same_band, rep) == 0.0
    assert ee.nwae(ga, across, rep) == pytest.approx(10 * 500 - 10 * 100)
    assert ee.nwae_unsigned(ga, same_band, rep) == pytest.approx(2000.0)
    assert ee.abs_area_error(ga, same_band) == ee.abs_area_error(ga, across) == 20

def test_miou_class_sets():
    tp = np.array([10, 5, 0]); ga = np.array([10, 10, 0]); pa = np.array([10, 5, 5])
    assert ee.per_image_miou(tp, ga, pa) == pytest.approx((1.0 + 0.5 + 0.0) / 3)
    assert ee.per_image_miou(tp, ga, pa, classes="gt") == pytest.approx((1.0 + 0.5) / 2)

def test_inversion_rate_by_hand():
    target = np.array([[1.0, 2.0, 3.0], [3.0, 2.0, 1.0]])
    good = -target
    assert ee.inversion_rate(good, target, higher_is_better=True) == (0.0, 6)
    assert ee.inversion_rate(target, target, higher_is_better=True) == (1.0, 6)
    tied = np.array([[0.5, 0.5, 0.1], [0.1, 0.2, 0.3]])
    rate, n = ee.inversion_rate(tied, target, higher_is_better=True)
    assert n == 5 and rate == 0.0

def test_missing_prediction_is_nan_and_excluded():
    tp = np.array([[[5.0, 5.0], [np.nan, np.nan]]])
    ga = np.array([[10.0, 10.0]]); pa = np.array([[[5.0, 5.0], [np.nan, np.nan]]])
    m = ee.per_image_miou(tp, ga[:, None, :], pa)
    assert np.isfinite(m[0, 0]) and np.isnan(m[0, 1])

def test_coverage_and_triage_by_hand():
    target = np.array([[10.0], [1.0], [1.0], [1.0], [1.0], [1.0], [1.0], [1.0], [1.0], [2.0]])
    perfect = target.copy()
    assert ee.coverage_at(perfect, target, higher_is_better=False, budget=0.10) == pytest.approx(50.0)
    r = ee.triage(perfect[:, 0], target[:, 0], higher_is_better=False, budgets=(0.10, 0.20))
    assert r["coverage@10"] == r["oracle@10"] == pytest.approx(50.0)
    assert r["precision@10"] == 100.0
    assert r["coverage@20"] == pytest.approx(60.0)
    worst_first_wrong = -target
    assert ee.coverage_at(worst_first_wrong, target, higher_is_better=False, budget=0.10) == pytest.approx(5.0)

def test_quantile_rule_reproduces_table_bands():
    for path in (ee.ORIGINAL_TABLE, ee.DEFAULT_TABLE):
        table = ee.load_density_table(path)
        food = list(range(1, 104))
        for k in (2, 3, 5):
            assert (ee.quantile_bands(table.density, food, k)[1:] == table.bands[k][1:]).all()

def test_default_is_sr28_and_ewae_alias():
    t = ee.load_density_table()
    assert [int((t.bands[5][1:] == b).sum()) for b in range(1, 6)] == [21, 20, 21, 20, 21]
    assert ee.ewae is ee.nwae and ee.ewae_unsigned is ee.nwae_unsigned

def test_myfoodrepo_table_loads():
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "myfoodrepo",
                        "mfr_energy_density_table.csv")
    t = ee.load_density_table(path)
    assert t.density.shape == (499,) and t.density[0] == 0
    assert sorted(set(t.bands[5][1:])) == [1, 2, 3, 4, 5]
    assert [int((t.bands[5] == b).sum()) for b in range(1, 6)] == [101, 102, 97, 99, 99]
