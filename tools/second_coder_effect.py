"""Effect of the second coder's SR28 matching on the key results (Tables 4 and 7 of the article).

Reads data/energy_density_table_coder2.csv (written by tools/second_coder_agreement.py; another file via CODER2_TABLE) and the cached pixel counts, and
reports, with the released SR28 table and with the second coder's table:

  * Table 7 (tabulated target, released models and our eight): inversion of five-band EWAE and of fwIoU, with the
    target and the measure both from the table ("consistent") and with the target from the second coder's table and
    the measure from the released bands ("crossed");
  * Table 4 (weighed Nutrition5k dishes, run 2 and the new folds of notebook 66): lead of five-band EWAE from the
    table over fwIoU (on the weighed target the table enters only the measure), with a 95% dish-bootstrap interval.

    FOODSEG_DATA=<folder with the cached counts> python tools/second_coder_effect.py
"""
import glob
import itertools
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("FOODSEG_DATA", os.path.join(HERE, "..", "data"))
N_BOOT, SEED = 2000, 0
MAP55 = {"alium_vegetable": ["onion", "garlic", "spring onion"], "bacon": ["pork", "fried meat"], "berry": ["strawberry", "blueberry", "raspberry"],
         "bread": ["bread"], "cheese": ["cheese butter"], "condiment_dressing": ["sauce"], "corn": ["corn"],
         "cruciferous": ["broccoli", "cauliflower", "cabbage"], "cucumber": ["cucumber"], "dessert": ["cake", "pudding", "ice cream"],
         "egg": ["egg"], "egg_whites": ["egg"], "fish": ["fish"], "fruit_fatty": ["avocado", "olives"], "fruit_other": ["grape", "kiwi", "fig"],
         "fruit_tree": ["apple", "pear", "peach", "apricot", "cherry"], "fruit_tropical": ["mango", "pineapple", "banana"],
         "grain_other": ["rice", "noodles"], "herb": ["cilantro mint"], "leafy_greens": ["lettuce", "rape"],
         "legumes_green": ["green beans", "snow peas", "French beans"], "legumes_other": ["red beans", "soy"],
         "meat_red": ["steak", "lamb", "pork"], "melon": ["melon", "watermelon"],
         "mushroom": ["shiitake", "white button mushroom", "king oyster mushroom", "oyster mushroom", "enoki mushroom"],
         "nuts_seeds": ["almond", "walnut", "cashew", "peanut"], "pasta": ["pasta"], "peppers": ["pepper"], "pizza": ["pizza"],
         "poultry": ["chicken duck"], "rice": ["rice"], "root_vegetable": ["carrot", "white radish"], "salad_prepared": ["salad"],
         "sausage": ["sausage"], "squash_eggplant": ["pumpkin", "eggplant"], "tofu": ["tofu"], "tomato": ["tomato"], "tuber": ["potato"],
         "vegetable_other": ["asparagus", "okra", "celery stick", "bamboo shoots"], "yogurt": ["milk"]}

def find(name):
    hits = sorted(glob.glob(os.path.join(DATA, "**", name), recursive=True), key=len)
    if not hits:
        hits = sorted(glob.glob(os.path.join(HERE, "..", "data", "**", name), recursive=True), key=len)
    if not hits:
        raise FileNotFoundError(f"{name} not found under {DATA}")
    return hits[0]

def table(name):
    t = pd.read_csv(find(name)); d = np.zeros(104); d[t.class_id.values] = t.kcal_per_100g.values
    return d, dict(zip(t.class_name, t.class_id))

def reps(d, k=5):
    food = np.arange(1, len(d)); edges = np.quantile(d[food], np.linspace(0, 1, k + 1)[1:-1])
    b = np.zeros(len(d), int); b[food] = np.digitize(d[food], edges, right=False) + 1; r = np.zeros(len(d))
    for x in np.unique(b[food]):
        r[b == x] = np.median(d[b == x])
    return r

def parts(S, T, higher):
    s = -S if higher else S; W = np.zeros(S.shape[0]); C = np.zeros(S.shape[0])
    for a, b in itertools.combinations(range(S.shape[1]), 2):
        ds = s[:, a] - s[:, b]; dt = T[:, a] - T[:, b]; ok = np.isfinite(ds) & np.isfinite(dt) & (ds != 0) & (dt != 0)
        W += ok & (np.sign(ds) != np.sign(dt)); C += ok
    return W, C

def rate(p, idx=None):
    W, C = p
    return 100 * (W.sum() / C.sum() if idx is None else W[idx].sum() / C[idx].sum())

def fwiou(TP, PR, GA):
    G = GA[:, None, :]; un = G + PR - TP; pres = (G + PR) > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(un > 0, TP / np.maximum(un, 1), np.nan); w = G / np.maximum(G.sum(2, keepdims=True), 1)
        return np.nansum(np.where(pres, w * iou, 0.0), 2)

def main():
    D0, ID = table("energy_density_table_sr28.csv"); D2, _ = table(os.environ.get("CODER2_TABLE", "energy_density_table_coder2.csv"))
    rows = []
    for fam, f in (("released models (11)", "zoo11_cropfull.npz"), ("our eight", "old8_crop.npz")):
        z = np.load(find(f), allow_pickle=True); TP, PR, GA = (z[k].astype(float) for k in ("TPc", "PRc", "GAc"))
        dA = PR - GA[:, None, :]; fw = fwiou(TP, PR, GA)
        for lab, Dt, Dm in (("released SR28 (target and measure)", D0, D0), ("second coder (target and measure)", D2, D2),
                            ("second coder target, released bands (crossed)", D2, D0)):
            T = np.abs(dA @ Dt); pe = parts(np.abs(dA @ reps(Dm)), T, False); pf = parts(fw, T, True)
            rows.append(dict(table="Table 7", set=fam, scenario=lab, ewae_k5=rate(pe), fwIoU=rate(pf), lead=rate(pf) - rate(pe)))
    ING = pd.read_csv(find("ingredient_nutrition.csv"))
    g = ING.copy(); g["bad"] = (g.has_nutrition == 0) | (g.mass.fillna(0) <= 0); bad = set(g[g.bad].dish_id)
    u = g[~g.bad].drop_duplicates(["dish_id", "annotation_name", "mass", "calories"])
    UN = u.groupby(["dish_id", "annotation_name"]).agg(kcal=("calories", "sum")).join(g.groupby(["dish_id", "annotation_name"]).mask_pixels.sum()).reset_index()
    for lab, f in (("Nutrition5k run 2", "hand_counts.npz"), ("Nutrition5k new folds (notebook 66)", "confirm_counts.npz")):
        try:
            z = np.load(find(f), allow_pickle=True)
        except FileNotFoundError:
            continue
        ids = [str(x) for x in z["ids"]]; cats = [str(c) for c in z["cats"]]; fold = z["fold"]; ev = np.array([d not in bad for d in ids])
        TP, PR, GA = (z[k].astype(float)[ev] for k in ("TPc", "PRc", "GAc")); idv = np.array(ids)[ev]; fv = fold[ev]
        E = np.array([UN[UN.dish_id == d].kcal.sum() for d in idv]); Q = np.zeros(GA.shape)
        for fi in np.unique(fv):
            Ut = UN[UN.dish_id.isin(set(np.array(ids)[fold != fi]) - bad)]
            q = Ut.groupby("annotation_name").apply(lambda x: np.median(x.kcal / x.mask_pixels)); med = float(np.median(q.values))
            Q[fv == fi] = [0.0] + [q.get(c, med) for c in cats[1:]]
        T = np.abs(np.einsum("imc,ic->im", PR, Q) - E[:, None]); dA = PR - GA[:, None, :]; pf = parts(fwiou(TP, PR, GA), T, True)
        rs = np.random.RandomState(SEED); B = [rs.randint(0, len(E), len(E)) for _ in range(N_BOOT)]
        for tl, Dm in (("released SR28", D0), ("second coder", D2)):
            dx = np.zeros(len(cats))
            for i, c in enumerate(cats):
                if i and c in MAP55:
                    dx[i] = np.median([Dm[ID[n]] for n in MAP55[c]])
            dx[1:][dx[1:] == 0] = np.median(dx[1:][dx[1:] > 0])
            pe = parts(np.abs(dA @ reps(dx)), T, False); bt = [rate(pf, b) - rate(pe, b) for b in B]
            rows.append(dict(table="Table 4", set=lab, scenario=tl, ewae_k5=rate(pe), fwIoU=rate(pf), lead=rate(pf) - rate(pe),
                             lo95=np.percentile(bt, 2.5), hi95=np.percentile(bt, 97.5)))
    out = pd.DataFrame(rows)
    with pd.option_context("display.width", 200):
        print(out.round(2).to_string(index=False))
    dst = os.environ.get("EFFECT_OUT", "second_coder_effect.csv"); out.to_csv(dst, index=False); print("wrote", dst)

if __name__ == "__main__":
    main()
