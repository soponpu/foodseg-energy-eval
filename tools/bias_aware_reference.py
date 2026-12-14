"""The estimator's own ranking on the weighed Nutrition5k dishes and the same ranking with the median bias of the
training dishes added (Supplementary Section S6.1).

    FOODSEG_DATA=<data folder> python tools/bias_aware_reference.py
Needs hand_counts.npz (weighed_counts.zip) and ingredient_nutrition.csv of Hand et al. under the data folder.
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

z = np.load(find("hand_counts.npz"), allow_pickle=True)
ING = pd.read_csv(find("ingredient_nutrition.csv"))
ids = [str(x) for x in z["ids"]]; FOLD = z["fold"]; cats = list(z["cats"]); C = len(cats); CID = {c: i for i, c in enumerate(cats)}
g = ING.copy(); g["bad"] = (g.has_nutrition == 0) | (g.mass.fillna(0) <= 0); bad = set(g[g.bad].dish_id)
u = g[~g.bad].drop_duplicates(["dish_id", "annotation_name", "mass", "calories"])
UN = u.groupby(["dish_id", "annotation_name"]).agg(kcal=("calories", "sum")).join(
    g.groupby(["dish_id", "annotation_name"]).mask_pixels.sum()).reset_index()
EV = np.array([d not in bad for d in ids]); EW = np.array([UN[UN.dish_id == d].kcal.sum() for d in ids])
Q = np.zeros((len(ids), C))
for fi in np.unique(FOLD):
    Ut = UN[UN.dish_id.isin(set(np.array(ids)[FOLD != fi]) - bad)]
    q = Ut.groupby("annotation_name").apply(lambda x: np.median(x.kcal / x.mask_pixels)); med = float(np.median(q.values))
    qv = np.zeros(C)
    for c, i in CID.items():
        if i:
            qv[i] = q.get(c, med)
    Q[FOLD == fi] = qv
PR, GA = z["PRc"].astype(float), z["GAc"].astype(float)
Eh = np.einsum("imc,ic->im", PR, Q); EG = np.einsum("ic,ic->i", GA, Q); bias = EG - EW
bhat = np.zeros(len(ids))
for fi in np.unique(FOLD):
    bhat[FOLD == fi] = np.median(bias[(FOLD != fi) & EV])
T = np.abs(Eh - EW[:, None])[EV]; s = (Eh - EG[:, None])[EV]

def inversion(S):
    W = C_ = 0
    for a, b in itertools.combinations(range(S.shape[1]), 2):
        ds = S[:, a] - S[:, b]; dt = T[:, a] - T[:, b]; ok = (ds != 0) & (dt != 0)
        W += (ok & (np.sign(ds) != np.sign(dt))).sum(); C_ += ok.sum()
    return W / C_

print(f"dishes {int(EV.sum())}; median bias of the estimator with perfect masks {np.median(bias[EV]):.2f} kcal")
print(f"estimator's own ranking |E(P)-E(G)|          inversion {100 * inversion(np.abs(s)):.1f}%")
print(f"with the training-fold median bias added      inversion {100 * inversion(np.abs(s + bhat[EV, None])):.1f}%")
print(f"with each dish's own bias (not available)     inversion {100 * inversion(np.abs(s + bias[EV, None])):.1f}%")
