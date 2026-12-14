"""The reference module must agree with the code inside the notebooks that produced the article's numbers.

The functions are taken from the notebooks' source (not copied), so a later edit to either side that changes a
definition makes this test fail.
"""
import ast
import itertools
import json
import os

import numpy as np
import pytest
from scipy import stats

import energy_eval as ee

NB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "notebooks")

def notebook_source(prefix):
    path = [os.path.join(NB_DIR, f) for f in sorted(os.listdir(NB_DIR)) if f.startswith(prefix)][0]
    nb = json.load(open(path, encoding="utf-8"))
    return "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")

def notebook_functions(prefix, names, env):
    tree = ast.parse(notebook_source(prefix))
    found = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            found[node.name] = node
    missing = set(names) - set(found)
    assert not missing, f"not found in notebook {prefix}: {missing}"
    mod = ast.Module(body=[found[n] for n in names], type_ignores=[])
    exec(compile(mod, f"<notebook {prefix}>", "exec"), env)
    return env

@pytest.fixture(scope="module")
def table():
    return ee.load_density_table()

@pytest.fixture(scope="module")
def counts():
    """Synthetic label maps: 40 images, 5 models, small vocabulary drawn from the 103 classes."""
    rng = np.random.default_rng(1)
    I, M, C = 40, 5, ee.NUM_CLASSES
    TP = np.zeros((I, M, C)); PR = np.zeros((I, M, C)); GA = np.zeros((I, C))
    for i in range(I):
        vocab = np.concatenate([[0], rng.choice(np.arange(1, C), size=6, replace=False)])
        gt = vocab[rng.integers(0, len(vocab), size=(24, 24))]
        for j in range(M):
            pred = gt.copy()
            flip = rng.random(gt.shape) < rng.uniform(0.05, 0.5)
            pred[flip] = vocab[rng.integers(0, len(vocab), size=flip.sum())]
            tp, ga, pa = ee.area_counts(gt, pred)
            TP[i, j], PR[i, j], GA[i] = tp, pa, ga
    TP[3, 2] = np.nan; PR[3, 2] = np.nan
    return TP, GA, PR

def test_per_image_measures_match_notebook_18(table, counts):
    TP, GA, PR = counts
    env = {"np": np, "NC": ee.NUM_CLASSES, "DENS": table.density,
           "COARSE": {k: table.representatives(k) for k in (2, 3, 5)}}
    nb = notebook_functions("18_", ["metrics_from"], env)["metrics_from"](TP, GA, PR)
    mod = ee.per_image_measures(TP, GA[:, None, :], PR, table)
    pairs = {"mIoU": "mIoU", "mDice": "mDice", "fwIoU": "fwIoU", "PixAcc": "PixAcc",
             "AbsAreaErr": "AbsAreaErr", "RelAreaErr": "RelAreaErr", "NWAE_k2": "NWAEsgn_k2",
             "NWAE_k3": "NWAEsgn_k3", "NWAE_k5": "NWAEsgn_k5", "NWAEabs_k5": "NWAEabs_k5", "energy_error": "truth"}
    for m_mod, m_nb in pairs.items():
        np.testing.assert_allclose(mod[m_mod], nb[m_nb], rtol=1e-12, equal_nan=True, err_msg=m_mod)

def test_gt_only_miou_matches_notebook_22(table, counts):
    TP, GA, PR = counts
    env = notebook_functions("22_", ["base_metrics"], {"np": np})
    met, _ = env["base_metrics"](TP, GA, PR, gt_only=True)
    np.testing.assert_allclose(ee.per_image_miou(TP, GA[:, None, :], PR, classes="gt"), met["mIoU"],
                               rtol=1e-12, equal_nan=True)

def test_inversion_matches_notebooks(table, counts):
    TP, GA, PR = counts
    meas = ee.per_image_measures(TP, GA[:, None, :], PR, table)
    pairs = list(itertools.combinations(range(TP.shape[1]), 2))
    for prefix in ("18_", "20_"):
        env = notebook_functions(prefix, ["inv_parts", "inversion"], {"np": np})
        for name in ("mIoU", "fwIoU", "NWAE_k5", "AbsAreaErr"):
            higher = ee.HIGHER_IS_BETTER[name]
            got = env["inversion"](meas[name], meas["energy_error"], not higher, pairs)
            got = got[0] if isinstance(got, tuple) else got
            assert ee.inversion_rate(meas[name], meas["energy_error"], higher)[0] == pytest.approx(got, abs=1e-15)

def test_triage_matches_notebook_19(table, counts):
    TP, GA, PR = counts
    meas = ee.per_image_measures(TP, GA[:, None, :], PR, table)
    env = notebook_functions("19_", ["triage_model", "cap_fast"], {"np": np, "stats": stats})
    for name in ("mIoU", "NWAE_k5", "fwIoU"):
        higher = ee.HIGHER_IS_BETTER[name]
        for j in range(TP.shape[1]):
            nb = env["triage_model"](meas[name][:, j], meas["energy_error"][:, j], higher, [0.05, 0.10, 0.20])
            mod = ee.triage(meas[name][:, j], meas["energy_error"][:, j], higher, budgets=(0.05, 0.10, 0.20))
            for b in (5, 10, 20):
                assert mod[f"coverage@{b}"] == pytest.approx(nb[f"cap@{b}"], abs=1e-12)
                assert mod[f"precision@{b}"] == pytest.approx(nb[f"prec@{b}"], abs=1e-12)
            assert mod["spearman"] == pytest.approx(nb["spearman"], abs=1e-12)
        env20 = notebook_functions("20_", ["cap"], {"np": np})
        assert ee.coverage_at(meas[name], meas["energy_error"], higher, 0.10) == pytest.approx(
            env20["cap"](meas[name], meas["energy_error"], higher, 0.10), abs=1e-12)
