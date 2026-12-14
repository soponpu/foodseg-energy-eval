"""Reference implementation of EWAE for "Food Image Segmentation Metrics Track Dietary Energy Error Weakly When Estimator Error Dominates".

Every function here uses the same definitions as the notebooks that produced the article's numbers, and
``tests/test_against_notebooks.py`` checks that they agree. Arrays follow one convention: the last axis is the
class axis (104 classes for FoodSeg103, 0 = background); leading axes are free, e.g. ``[image, model, class]``.

Typical use on one image::

    import energy_eval as ee
    table = ee.load_density_table()                      # data/energy_density_table_sr28.csv (USDA SR28)
    tp, gt_area, pred_area = ee.area_counts(gt_mask, pred_mask)
    score = ee.ewae(gt_area, pred_area, table.representatives(5))   # lower is better
    target = ee.energy_error(gt_area, pred_area, table.density)

Ranking checks over a set of models (arrays ``[image, model]``)::

    rate, n = ee.inversion_rate(score, target, higher_is_better=False)
    cov = ee.coverage_at(score, target, higher_is_better=False, budget=0.10)
"""
from __future__ import annotations

import csv
import itertools
import os
import warnings
from dataclasses import dataclass, field

import numpy as np

NUM_CLASSES = 104
_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DEFAULT_TABLE = os.path.join(_DATA, "energy_density_table_sr28.csv")
ORIGINAL_TABLE = os.path.join(_DATA, "energy_density_table.csv")

__all__ = [
    "NUM_CLASSES", "DensityTable", "load_density_table", "ORIGINAL_TABLE", "ewae", "ewae_unsigned", "band_representatives", "quantile_bands",
    "area_counts", "per_image_miou", "per_image_mdice", "per_image_fwiou", "pixel_accuracy",
    "abs_area_error", "rel_area_error", "nwae", "nwae_unsigned", "energy_error", "per_image_measures",
    "HIGHER_IS_BETTER", "inversion_rate", "coverage_at", "triage",
]


@dataclass
class DensityTable:
    """Reference energy density (kcal per 100 g) and quantile band of every class; index 0 is background."""
    density: np.ndarray
    bands: dict = field(default_factory=dict)
    names: list = field(default_factory=list)

    def representatives(self, k: int) -> np.ndarray:
        """Band representatives at k bands: the median density of each band's members (background 0)."""
        if k not in self.bands:
            raise KeyError(f"no band assignment for k = {k}; available: {sorted(self.bands)}")
        return band_representatives(self.density, self.bands[k], k)


def load_density_table(path: str | None = None, num_classes: int | None = None) -> DensityTable:
    """Read a density table: the FoodSeg103 table (class_id, class_name, kcal_per_100g, band_k*) or the MyFoodRepo
    table (label, name_readable, kcal_per_100g, band_k*, ...). ``num_classes`` defaults to the largest id + 1."""
    path = path or DEFAULT_TABLE
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    key = "class_id" if "class_id" in rows[0] else "label"
    name_col = "class_name" if "class_name" in rows[0] else "name_readable"
    if num_classes is None:
        num_classes = max(int(r[key]) for r in rows) + 1
    density = np.zeros(num_classes)
    names = ["background"] + [""] * (num_classes - 1)
    ks = sorted(int(c[len("band_k"):]) for c in rows[0] if c.startswith("band_k"))
    bands = {k: np.zeros(num_classes, dtype=int) for k in ks}
    for r in rows:
        c = int(r[key])
        density[c] = float(r["kcal_per_100g"])
        names[c] = r[name_col]
        for k in ks:
            bands[k][c] = int(r[f"band_k{k}"])
    return DensityTable(density=density, bands=bands, names=names)


def band_representatives(density: np.ndarray, band: np.ndarray, k: int) -> np.ndarray:
    """Replace each class's density by the median density of its band; classes with band 0 get 0."""
    out = np.zeros_like(density, dtype=float)
    for b in range(1, k + 1):
        members = np.flatnonzero(band == b)
        if members.size:
            out[members] = float(np.median(density[members]))
    return out


def quantile_bands(density: np.ndarray, classes, k: int, rule: str = "quantile") -> np.ndarray:
    """Assign ``classes`` to k bands by ascending density; returns the band of each class (0 elsewhere).

    ``rule="quantile"`` (default) places the cuts at the k-quantiles of the densities of ``classes`` and assigns with
    ``np.digitize(..., right=False)``; this reproduces the FoodSeg103 bands of both tables (data/*.csv) at k = 2, 3, 5 and
    is the rule used for FoodSeg103 at every k. ``rule="equal_count"`` splits the sorted classes into k groups of
    nearly equal size. The MyFoodRepo bands were built with nominal equal-count cuts moved so that equal densities
    never fall in different bands; read them from the table.
    """
    band = np.zeros(density.shape[0], dtype=int)
    cl = np.array(sorted(classes))
    if rule == "quantile":
        edges = np.quantile(density[cl], np.linspace(0, 1, k + 1)[1:-1])
        band[cl] = np.digitize(density[cl], edges, right=False) + 1
    elif rule == "equal_count":
        order = cl[np.argsort(density[cl], kind="stable")]
        for b, chunk in enumerate(np.array_split(order, k), 1):
            band[chunk] = b
    else:
        raise ValueError(f"unknown rule {rule!r}")
    return band


def area_counts(gt: np.ndarray, pred: np.ndarray, num_classes: int = NUM_CLASSES):
    """True positives, ground-truth area and predicted area of every class in one image.

    Pixels whose ground-truth label is >= num_classes (e.g. an ignore value of 255) are left out of all three counts, as in
    the notebooks; a predicted label >= num_classes counts in no class.
    """
    if gt.shape != pred.shape:
        raise ValueError(f"shape mismatch: gt {gt.shape} vs pred {pred.shape}")
    g = gt.ravel().astype(np.int64)
    p = pred.ravel().astype(np.int64)
    keep = g < num_classes
    g, p = g[keep], p[keep]
    gt_area = np.bincount(g[g < num_classes], minlength=num_classes)[:num_classes]
    pred_area = np.bincount(p[p < num_classes], minlength=num_classes)[:num_classes]
    hit = (g < num_classes) & (p < num_classes) & (g == p)
    tp = np.bincount(g[hit], minlength=num_classes)[:num_classes]
    return tp, gt_area, pred_area


def _prep(tp, gt_area, pred_area):
    tp = np.asarray(tp, dtype=float)
    pa = np.asarray(pred_area, dtype=float)
    ga = np.broadcast_to(np.asarray(gt_area, dtype=float), np.broadcast_shapes(np.shape(gt_area), tp.shape))
    bad = ~np.isfinite(tp).all(-1) | ~np.isfinite(pa).all(-1)
    return tp, ga, pa, bad


def _nanmean(x, axis):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        return np.nanmean(x, axis=axis)


def _mask_bad(x, bad):
    x = np.array(x, dtype=float, copy=True)
    x[bad] = np.nan
    return x


def per_image_miou(tp, gt_area, pred_area, classes: str = "union"):
    """Mean IoU of one image over the classes present in either map ("union", the article's definition,
    background included) or in the ground truth only ("gt"). Returns a fraction in [0, 1]."""
    tp, ga, pa, bad = _prep(tp, gt_area, pred_area)
    union = ga + pa - tp
    present = (ga > 0) if classes == "gt" else ((ga + pa) > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
        out = _nanmean(np.where(present, iou, np.nan), axis=-1)
    return _mask_bad(out, bad)


def per_image_mdice(tp, gt_area, pred_area):
    """Mean Dice over the classes present in either map."""
    tp, ga, pa, bad = _prep(tp, gt_area, pred_area)
    den = ga + pa
    with np.errstate(invalid="ignore", divide="ignore"):
        dice = np.where(den > 0, 2 * tp / np.maximum(den, 1), np.nan)
        out = _nanmean(np.where(den > 0, dice, np.nan), axis=-1)
    return _mask_bad(out, bad)


def per_image_fwiou(tp, gt_area, pred_area):
    """Frequency-weighted IoU: IoU weighted by each class's share of ground-truth pixels."""
    tp, ga, pa, bad = _prep(tp, gt_area, pred_area)
    union = ga + pa - tp
    present = (ga + pa) > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
        w = ga / np.maximum(ga.sum(-1, keepdims=True), 1)
        out = np.nansum(np.where(present, w * iou, 0.0), axis=-1)
    return _mask_bad(out, bad)


def pixel_accuracy(tp, gt_area, pred_area):
    tp, ga, pa, bad = _prep(tp, gt_area, pred_area)
    return _mask_bad(tp.sum(-1) / np.maximum(ga.sum(-1), 1), bad)


def abs_area_error(gt_area, pred_area):
    """Sum over food classes (background excluded) of |predicted area - ground-truth area|, in pixels."""
    ga = np.asarray(gt_area, dtype=float); pa = np.asarray(pred_area, dtype=float)
    return np.abs(pa - ga)[..., 1:].sum(-1)


def rel_area_error(gt_area, pred_area):
    """Absolute area error divided by the ground-truth food area."""
    ga = np.asarray(gt_area, dtype=float)
    ga_b = np.broadcast_to(ga, np.broadcast_shapes(ga.shape, np.shape(pred_area)))
    return abs_area_error(gt_area, pred_area) / np.maximum(ga_b[..., 1:].sum(-1), 1)


def nwae(gt_area, pred_area, representatives):
    """Signed energy-weighted area error |sum_c (P_c - G_c) d_c| with a banded knowledge map d (lower is better).

    Errors in classes of the same band cancel, as they cancel in the energy estimate itself."""
    d_area = np.asarray(pred_area, dtype=float) - np.asarray(gt_area, dtype=float)
    return np.abs(d_area @ np.asarray(representatives, dtype=float))


ewae = nwae


def nwae_unsigned(gt_area, pred_area, representatives):
    """Unsigned variant sum_c |P_c - G_c| d_c, which does not allow cancellation (reported for comparison)."""
    d_area = np.asarray(pred_area, dtype=float) - np.asarray(gt_area, dtype=float)
    return np.abs(d_area) @ np.asarray(representatives, dtype=float)


ewae_unsigned = nwae_unsigned


def energy_error(gt_area, pred_area, density):
    """The target quantity: |sum_c (P_c - G_c) d_c| with the full-precision density table, in pixel x kcal/100 g."""
    return nwae(gt_area, pred_area, density)


HIGHER_IS_BETTER = {"mIoU": True, "mIoU_gt": True, "mDice": True, "fwIoU": True, "PixAcc": True,
                    "AbsAreaErr": False, "RelAreaErr": False, "NWAE_k2": False, "NWAE_k3": False,
                    "NWAE_k5": False, "NWAEabs_k5": False, "energy_error": False}


def per_image_measures(tp, gt_area, pred_area, table: DensityTable) -> dict:
    """Every per-image measure used in the article, plus the target ``energy_error``."""
    tp_, ga, pa, bad = _prep(tp, gt_area, pred_area)
    out = {
        "mIoU": per_image_miou(tp, gt_area, pred_area),
        "mIoU_gt": per_image_miou(tp, gt_area, pred_area, classes="gt"),
        "mDice": per_image_mdice(tp, gt_area, pred_area),
        "fwIoU": per_image_fwiou(tp, gt_area, pred_area),
        "PixAcc": pixel_accuracy(tp, gt_area, pred_area),
        "AbsAreaErr": _mask_bad(abs_area_error(ga, pa), bad),
        "RelAreaErr": _mask_bad(rel_area_error(ga, pa), bad),
    }
    for k in sorted(table.bands):
        out[f"NWAE_k{k}"] = _mask_bad(nwae(ga, pa, table.representatives(k)), bad)
    if 5 in table.bands:
        out["NWAEabs_k5"] = _mask_bad(nwae_unsigned(ga, pa, table.representatives(5)), bad)
    out["energy_error"] = _mask_bad(energy_error(ga, pa, table.density), bad)
    return out


def _inversion_parts(score, target, higher_is_better, pairs):
    s = -np.asarray(score, dtype=float) if higher_is_better else np.asarray(score, dtype=float)
    t = np.asarray(target, dtype=float)
    wrong = np.zeros(s.shape[0]); counted = np.zeros(s.shape[0])
    for a, b in pairs:
        ds = s[:, a] - s[:, b]; dt = t[:, a] - t[:, b]
        ok = np.isfinite(ds) & np.isfinite(dt) & (ds != 0) & (dt != 0)
        wrong += ok & (np.sign(ds) != np.sign(dt)); counted += ok
    return wrong, counted


def inversion_rate(score, target, higher_is_better: bool, pairs=None):
    """Per-image inversion rate over model pairs. ``score`` and ``target`` are ``[image, model]``; the target is
    an error (lower is better). A comparison counts only when both the score and the target separate the two
    models. Returns (rate, number of comparisons)."""
    score = np.asarray(score); m = score.shape[1]
    pairs = list(itertools.combinations(range(m), 2)) if pairs is None else pairs
    wrong, counted = _inversion_parts(score, target, higher_is_better, pairs)
    return float(wrong.sum() / max(counted.sum(), 1)), int(counted.sum())


def _rank_scores(score_1d, higher_is_better):
    v = np.asarray(score_1d, dtype=float)
    if not np.isfinite(v).all():
        v = np.nan_to_num(v, nan=np.nanmean(v) if np.isfinite(v).any() else 0.0)
    return -v if higher_is_better else v


def triage(score_1d, target_1d, higher_is_better: bool, budgets=(0.01, 0.05, 0.10, 0.20)) -> dict:
    """Failure triage for one model: rank images from worst to best by the score and review the first
    k = max(1, round(budget * n)). Returns coverage (share of total target error captured, %), precision
    (overlap with the true worst k, %), the oracle coverage, and the Spearman correlation with the target."""
    from scipy import stats
    t_all = np.asarray(target_1d, dtype=float); ok = np.isfinite(t_all)
    t = t_all[ok]
    s = _rank_scores(np.asarray(score_1d)[ok], higher_is_better)
    order_true = np.argsort(-t, kind="stable"); order_s = np.argsort(-s, kind="stable"); total = t.sum()
    out = {"spearman": float(stats.spearmanr(s, t)[0])}
    for b in budgets:
        k = max(1, int(round(b * len(t)))); pct = int(round(100 * b))
        picked = order_s[:k]
        out[f"coverage@{pct}"] = 100 * t[picked].sum() / total
        out[f"precision@{pct}"] = 100 * len(set(order_true[:k].tolist()) & set(picked.tolist())) / k
        out[f"oracle@{pct}"] = 100 * t[order_true[:k]].sum() / total
    return out


def coverage_at(score, target, higher_is_better: bool, budget: float = 0.10) -> float:
    """Coverage at a review budget, averaged over models (``score`` and ``target`` are ``[image, model]``)."""
    score = np.asarray(score); target = np.asarray(target)
    vals = []
    for j in range(target.shape[1]):
        t = target[:, j]; ok = np.isfinite(t); t = t[ok]
        s = _rank_scores(score[ok, j], higher_is_better)
        k = max(1, int(round(budget * len(t))))
        vals.append(100 * t[np.argsort(-s, kind="stable")[:k]].sum() / t.sum())
    return float(np.mean(vals))
