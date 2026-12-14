"""Controls of Supplementary Section S8 from the pixel-count cache, with the FoodSeg103 table chosen by FOODSEG_TABLE
(default: SR28, as in the supplement) and the frozen
MyFoodRepo table: per-image inversion and coverage at a 10% budget of mIoU, signed five-band EWAE, the signed net
change in food area (one density for every food class), and five-band EWAE with the band representatives permuted
across food classes (50 permutations).

    FOODSEG_DATA=<data folder> python tools/signed_area_control.py
"""
import itertools, os
import numpy as np, pandas as pd

DATA = os.environ.get("FOODSEG_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
CACHE = os.path.join(DATA, "results", "cache_area_counts")
FAMILIES = [("FoodSeg103, eight baselines", "old8_crop.npz", os.environ.get("FOODSEG_TABLE", "energy_density_table_sr28.csv"), "class_id"),
            ("FoodSeg103, released models", "zoo11_cropfull.npz", os.environ.get("FOODSEG_TABLE", "energy_density_table_sr28.csv"), "class_id"),
            ("MyFoodRepo, eight baselines", "mfr8_crop.npz", os.path.join("myfoodrepo", "mfr_energy_density_table.csv"), "label")]

def tables(csv, key, nc):
    t = pd.read_csv(os.path.join(DATA, csv))
    d = np.zeros(nc); d[t[key].values] = t["kcal_per_100g"].values
    b = np.zeros(nc, int); b[t[key].values] = t["band_k5"].values
    c5 = np.zeros(nc)
    for k in range(1, 6):
        c5[b == k] = np.median(d[b == k])
    return d, c5

def analyse(name, npz, csv, key, n_perm=50, seed=0):
    path = os.path.join(CACHE, npz)
    if not os.path.exists(path):
        print(f"{name}: {npz} not found"); return
    z = np.load(path, allow_pickle=True)
    tp, pr, ga = z["TPc"].astype(float), z["PRc"].astype(float), z["GAc"].astype(float)
    nc = ga.shape[1]; d, c5 = tables(csv, key, nc)
    da = pr - ga[:, None, :]; target = np.abs(da @ d)
    pairs = list(itertools.combinations(range(tp.shape[1]), 2))

    def inversion(s):
        wrong = count = 0
        for a, b in pairs:
            ds, dt = s[:, a] - s[:, b], target[:, a] - target[:, b]
            ok = np.isfinite(ds) & (ds != 0) & (dt != 0)
            wrong += (ok & (np.sign(ds) != np.sign(dt))).sum(); count += ok.sum()
        return wrong / count

    def coverage(s, budget=0.10):
        k = max(1, int(round(budget * len(s))))
        return float(np.mean([100 * target[np.argsort(-s[:, j])[:k], j].sum() / target[:, j].sum()
                              for j in range(s.shape[1])]))

    g = ga[:, None, :]; union = g + pr - tp
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(union > 0, tp / np.maximum(union, 1), np.nan)
    neg_miou = -np.nanmean(np.where(g + pr > 0, iou, np.nan), 2)
    k5 = np.abs(da @ c5)
    food = np.zeros(nc); food[1:] = 1
    const = np.abs(da @ food)
    rs = np.random.RandomState(seed); perm = []
    for _ in range(n_perm):
        c = c5.copy(); c[1:] = rs.permutation(c5[1:]); perm.append(inversion(np.abs(da @ c)))
    print(f"{name} ({tp.shape[0]} images x {tp.shape[1]} models)")
    print(f"  mIoU                       inversion {inversion(neg_miou):.4f}  coverage@10 {coverage(neg_miou):6.2f}")
    print(f"  signed five-band EWAE      inversion {inversion(k5):.4f}  coverage@10 {coverage(k5):6.2f}")
    print(f"  signed food area (no d)    inversion {inversion(const):.4f}  coverage@10 {coverage(const):6.2f}")
    print(f"  permuted representatives   inversion {np.mean(perm):.4f}  (range {min(perm):.4f}-{max(perm):.4f}, {n_perm} permutations)")

if __name__ == "__main__":
    for fam in FAMILIES:
        analyse(*fam)
