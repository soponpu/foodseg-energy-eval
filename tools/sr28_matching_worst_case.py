"""Matching of the twelve composite and weakly matched FoodSeg103 classes to SR28 (Supplementary Section S7.1, Table S84):
worst case over the alternative entries, and both families with these classes removed from target and measure.

    FOODSEG_DATA=<data folder> python tools/sr28_matching_worst_case.py
"""
import glob
import itertools
import os

import numpy as np
import pandas as pd

DATA = os.environ.get("FOODSEG_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
ALT = {
    "egg tart": [374], "cheese butter": [717, 560], "chicken duck": [337, 190], "sauce": [53, 89, 240],
    "fish": [105, 128], "shellfish": [99, 172], "soup": [39, 65], "hanamaki baozi": [266, 321],
    "wonton dumplings": [195], "rape": [33, 26], "salad": [15, 37], "other ingredients": [36, 137],
}
N_BOOT, SEED = 1000, 0

def find(name):
    hits = glob.glob(os.path.join(DATA, "**", name), recursive=True)
    if not hits:
        raise FileNotFoundError(name)
    return hits[0]

def reps(d, k=5):
    food = np.arange(1, len(d))
    edges = np.quantile(d[food], np.linspace(0, 1, k + 1)[1:-1])
    b = np.zeros(len(d), int); b[food] = np.digitize(d[food], edges, right=False) + 1
    r = np.zeros(len(d))
    for x in np.unique(b[food]):
        r[b == x] = np.median(d[b == x])
    return r

def parts(S, T, higher):
    s = -S if higher else S
    W = np.zeros(S.shape[0]); C = np.zeros(S.shape[0])
    for a, b in itertools.combinations(range(S.shape[1]), 2):
        ds = s[:, a] - s[:, b]; dt = T[:, a] - T[:, b]
        ok = np.isfinite(ds) & (ds != 0) & (dt != 0)
        W += ok & (np.sign(ds) != np.sign(dt)); C += ok
    return W, C

def rate(p, idx=None):
    W, C = p
    return W.sum() / C.sum() if idx is None else W[idx].sum() / C[idx].sum()

tab = pd.read_csv(find("energy_density_table_sr28.csv"))
D0 = np.zeros(104); D0[tab.class_id.values] = tab.kcal_per_100g.values
CID = dict(zip(tab.class_name, tab.class_id))
R0 = reps(D0)

def family(npz):
    z = np.load(find(npz), allow_pickle=True)
    TP, PR, GA = z["TPc"].astype(float), z["PRc"].astype(float), z["GAc"].astype(float)
    G = GA[:, None, :]; union = G + PR - TP
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, TP / np.maximum(union, 1), np.nan)
        w = G / np.maximum(G.sum(2, keepdims=True), 1)
        fw = np.nansum(np.where(G + PR > 0, w * iou, 0.0), 2)
        miou = np.nanmean(np.where(G + PR > 0, iou, np.nan), 2)
    return PR - G, fw, miou

def evaluate(dA, fw, D, R):
    T = np.abs(dA @ D)
    return parts(np.abs(dA @ R), T, False), parts(fw, T, True)

rows = []
for fam, npz in [("released", "zoo11_cropfull.npz"), ("ours", "old8_crop.npz")]:
    dA, fw, miou = family(npz)
    e0, f0 = evaluate(dA, fw, D0, R0)
    rows.append(dict(family=fam, setting="SR28 as matched", EWAE_k5=rate(e0), fwIoU=rate(f0), gap=rate(f0) - rate(e0)))
    for mode in ("crossed", "consistent"):
        choice = {c: D0[CID[c]] for c in ALT}
        def score(ch):
            D = D0.copy()
            for c, v in ch.items():
                D[CID[c]] = v
            e, f = evaluate(dA, fw, D, R0 if mode == "crossed" else reps(D))
            return rate(f) - rate(e), e, f
        best = score(choice)[0]
        for _ in range(3):
            changed = False
            for c in ALT:
                for v in [D0[CID[c]]] + ALT[c]:
                    trial = dict(choice); trial[c] = v
                    g = score(trial)[0]
                    if g < best - 1e-12:
                        best, choice, changed = g, trial, True
            if not changed:
                break
        g, e, f = score(choice)
        rs = np.random.RandomState(SEED); n = dA.shape[0]
        boots = [rate(f, i) - rate(e, i) for i in (rs.randint(0, n, n) for _ in range(N_BOOT))]
        rows.append(dict(family=fam, setting=f"worst case, {mode}", EWAE_k5=rate(e), fwIoU=rate(f), gap=g,
                         lo95=np.percentile(boots, 2.5), hi95=np.percentile(boots, 97.5),
                         entries="; ".join(f"{c}={int(v)}" for c, v in choice.items() if v != D0[CID[c]])))
    keep = np.ones(104); keep[[CID[c] for c in ALT]] = 0
    D = D0 * keep
    food = np.where(keep[1:] > 0)[0] + 1
    sub = np.zeros(104); sub[food] = D0[food]
    edges = np.quantile(sub[food], np.linspace(0, 1, 6)[1:-1])
    R = np.zeros(104); b = np.zeros(104, int); b[food] = np.digitize(sub[food], edges, right=False) + 1
    for x in range(1, 6):
        R[b == x] = np.median(sub[b == x])
    e, f = evaluate(dA, fw, D, R)
    m = parts(miou, np.abs(dA @ D), True)
    rs = np.random.RandomState(SEED); n = dA.shape[0]
    boots = [rate(f, i) - rate(e, i) for i in (rs.randint(0, n, n) for _ in range(N_BOOT))]
    rows.append(dict(family=fam, setting="12 classes removed from target and measure", EWAE_k5=rate(e), fwIoU=rate(f),
                     mIoU=rate(m), gap=rate(f) - rate(e), lo95=np.percentile(boots, 2.5), hi95=np.percentile(boots, 97.5)))

R = pd.DataFrame(rows)
with pd.option_context("display.width", 250, "display.max_colwidth", 120):
    print(R.round(4).to_string(index=False))
