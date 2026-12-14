"""Paired image-bootstrap intervals for a network added to the eight MyFoodRepo baselines (notebooks 35 and 44):
inversion gain of five-band EWAE over fwIoU, coverage gain at a 10% budget, and the same on accurate pairs.

    FOODSEG_DATA=<data folder> python tools/mfr_new_network_intervals.py mask2former_swin_b_mfr_counts.npz segformer_b5_mfr_counts.npz
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

if len(sys.argv) < 2:
    sys.exit(__doc__)

DATA = os.environ.get("FOODSEG_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
def find(name):
    hits = sorted(glob.glob(os.path.join(DATA, "**", name), recursive=True), key=len)
    if not hits:
        raise FileNotFoundError(f"{name} not found under {DATA}")
    return hits[0]
z = np.load(find("mfr8_crop.npz"), allow_pickle=True)
tab = pd.read_csv(find("mfr_energy_density_table.csv"))

def run(newf, nboot=10000):
    new = np.load(find(newf), allow_pickle=True)
    GAn = new["GAc"].astype(float); assert np.array_equal(z["GAc"].astype(np.int64), GAn.astype(np.int64))
    TP = np.concatenate([np.nan_to_num(z["TPc"].astype(float)), new["TPc"].astype(float)], 1)
    PR = np.concatenate([np.nan_to_num(z["PRc"].astype(float)), new["PRc"].astype(float)], 1); GA = GAn
    NC = GA.shape[1]; d = np.zeros(NC); bl = np.zeros(NC, int)
    for a, b, c in zip(tab.label, tab.kcal_per_100g, tab.band_k5):
        if a < NC: d[a] = b; bl[a] = c
    r5 = np.zeros(NC)
    for x in np.unique(bl[bl > 0]): r5[bl == x] = np.median(d[bl == x])
    I, M, _ = TP.shape; jn = M - 1
    G = GA[:, None, :]; dA = PR - G; T = np.abs(dA @ d); un = G + PR - TP; pres = (G + PR) > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(un > 0, TP / np.maximum(un, 1), np.nan); w = G / np.maximum(G.sum(2, keepdims=True), 1)
        fw = np.nansum(np.where(pres, w * iou, 0.0), 2); mi = np.nanmean(np.where(pres, iou, np.nan), 2)
        mig = np.nanmean(np.where(G > 0, iou, np.nan), 2)
    k5 = np.abs(dA @ r5); area = np.abs(dA[:, :, 1:].sum(2))
    pairs = [(a, jn) for a in range(M - 1)]
    def parts(S, hi, mask=None):
        s = -S if hi else S; W = np.zeros(I); C = np.zeros(I)
        for a, b in pairs:
            ds = s[:, a] - s[:, b]; dt = T[:, a] - T[:, b]; ok = np.isfinite(ds) & np.isfinite(dt) & (ds != 0) & (dt != 0)
            if mask is not None: ok = ok & mask(a, b)
            W += ok & (np.sign(ds) != np.sign(dt)); C += ok
        return W, C
    out = {}
    Wk, Ck = parts(k5, False); Wf, Cf = parts(fw, True)
    rs = np.random.RandomState(42); di = []
    for _ in range(nboot):
        b = rs.randint(0, I, I); di.append(Wf[b].sum() / Cf[b].sum() - Wk[b].sum() / Ck[b].sum())
    di = np.array(di); g = Wf.sum() / Cf.sum() - Wk.sum() / Ck.sum()
    out["inv"] = (100 * g, *np.percentile(100 * di, [2.5, 97.5]), 2 * min((di <= 0).mean(), (di >= 0).mean()))
    def cov1(sc_, t, hi):
        sc = -sc_ if hi else sc_; k = max(1, int(round(0.1 * len(t)))); return 100 * t[np.argsort(-sc, kind="stable")[:k]].sum() / t.sum()
    t = T[:, jn]; rs = np.random.RandomState(42); dc = []
    for _ in range(nboot):
        b = rs.randint(0, I, I); dc.append(cov1(k5[b, jn], t[b], False) - cov1(fw[b, jn], t[b], True))
    dc = np.array(dc); gc = cov1(k5[:, jn], t, False) - cov1(fw[:, jn], t, True)
    out["cov"] = (gc, *np.percentile(dc, [2.5, 97.5]), 2 * min((dc <= 0).mean(), (dc >= 0).mean()))
    rows = []
    for name, S, hi in [("mIoU", mi, True), ("mIoU GT", mig, True), ("fwIoU", fw, True), ("food-area error", area, False), ("EWAE k=5", k5, False)]:
        r = [name]
        for th in (None, 0.8, 0.9):
            m = None if th is None else (lambda a, b, th=th: (fw[:, a] > th) & (fw[:, b] > th))
            W, C = parts(S, hi, m); r += [W.sum() / C.sum(), int(C.sum())]
        r.append(cov1(S[:, jn], t, hi)); rows.append(r)
    out["acc"] = pd.DataFrame(rows, columns=["measure", "all", "n_all", "fw08", "n08", "fw09", "n09", "cov"])
    out["oracle"] = cov1(t, t, False)
    return out

for f in sys.argv[1:]:
    o = run(f, 10000 if "segformer" in f else 1000)
    print(f); print("inversion gain over fwIoU [lo, hi] p_boot", np.round(o["inv"], 3))
    print("coverage gain over fwIoU [lo, hi] p_boot", np.round(o["cov"], 2)); print(o["acc"].round(4).to_string()); print("oracle", round(o["oracle"], 1))
