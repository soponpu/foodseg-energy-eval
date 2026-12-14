"""Inversion on comparisons in which both predictions are accurate (per-image fwIoU or pixel accuracy above a
threshold), SR28 table, both FoodSeg103 families (Supplementary Section S7). Food-only fwIoU leaves out the
background class, which dominates per-image fwIoU.

    FOODSEG_DATA=<data folder> python tools/accurate_pairs_sr28.py
"""
import glob
import itertools
import os

import numpy as np
import pandas as pd

DATA = os.environ.get("FOODSEG_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))

def find(name):
    hits = glob.glob(os.path.join(DATA, "**", name), recursive=True)
    if not hits:
        raise FileNotFoundError(name)
    return hits[0]

tab = pd.read_csv(find("energy_density_table_sr28.csv"))
D = np.zeros(104); D[tab.class_id.values] = tab.kcal_per_100g.values
B = np.zeros(104, int); B[tab.class_id.values] = tab.band_k5.values
R = np.zeros(104)
for b in range(1, 6):
    R[B == b] = np.median(D[B == b])

rows = []
for fam, npz in [("released", "zoo11_cropfull.npz"), ("ours", "old8_crop.npz")]:
    z = np.load(find(npz), allow_pickle=True)
    TP, PR, GA = z["TPc"].astype(float), z["PRc"].astype(float), z["GAc"].astype(float)
    G = GA[:, None, :]; union = G + PR - TP
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, TP / np.maximum(union, 1), np.nan)
        w = G / np.maximum(G.sum(2, keepdims=True), 1)
        fw = np.nansum(np.where(G + PR > 0, w * iou, 0.0), 2)
        miou = np.nanmean(np.where(G + PR > 0, iou, np.nan), 2)
        pa = TP.sum(2) / np.maximum(G.sum(2), 1)
        Gf = G[:, :, 1:]; Pf = PR[:, :, 1:]; uf = union[:, :, 1:]
        wf = Gf / np.maximum(Gf.sum(2, keepdims=True), 1)
        ff = np.nansum(np.where(Gf + Pf > 0, wf * np.where(uf > 0, TP[:, :, 1:] / np.maximum(uf, 1), np.nan), 0.0), 2)
    dA = PR - G; T = np.abs(dA @ D); E5 = np.abs(dA @ R)
    meas = {"mIoU": (miou, True), "fwIoU": (fw, True), "PixAcc": (pa, True), "EWAE k=5": (E5, False)}
    for gate_name, gate, th in [("all", None, None), ("fwIoU > 0.9", fw, 0.9), ("PixAcc > 0.9", pa, 0.9), ("PixAcc > 0.95", pa, 0.95),
                              ("food-only fwIoU > 0.8", ff, 0.8), ("food-only fwIoU > 0.9", ff, 0.9)]:
        row = dict(family=fam, pairs=gate_name)
        for m, (S, hi) in meas.items():
            s = -S if hi else S; W = C = 0
            for a, b in itertools.combinations(range(S.shape[1]), 2):
                ds = s[:, a] - s[:, b]; dt = T[:, a] - T[:, b]
                ok = np.isfinite(ds) & (ds != 0) & (dt != 0)
                if gate is not None:
                    ok &= (gate[:, a] > th) & (gate[:, b] > th)
                W += (ok & (np.sign(ds) != np.sign(dt))).sum(); C += ok.sum()
            row[m] = W / max(C, 1); row["n"] = int(C)
        rows.append(row)
print(pd.DataFrame(rows).round(4).to_string(index=False))
