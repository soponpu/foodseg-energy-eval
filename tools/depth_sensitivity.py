"""Notebook 57 recomputed from depth_counts.npz, and the same without dishes of implausible depth (post hoc; Supplementary Section S5.1)."""
import numpy as np, pandas as pd, itertools, os, glob
D = os.environ.get("FOODSEG_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
_hits = glob.glob(os.path.join(D, "**", "depth_counts.npz"), recursive=True)
if not _hits:
    raise FileNotFoundError(f"depth_counts.npz not found under {D}")
z = np.load(_hits[0], allow_pickle=True)
IDS = [str(x) for x in z["ids"]]; FOLD = z["fold"]; TP, PR, GA, HP, HG = (z[k].astype(float) for k in ("TPc", "PRc", "GAc", "HPc", "HGc"))
cats = [str(c) for c in z["cats"]]; CID = {c: i for i, c in enumerate(cats)}; C = len(cats)
ING = pd.read_csv(glob.glob(os.path.join(D, "**", "ingredient_nutrition.csv"), recursive=True)[0])
g = ING.copy(); g["bad"] = (g.has_nutrition == 0) | (g.mass.fillna(0) <= 0); bad = set(g[g.bad].dish_id)
u = g[~g.bad].drop_duplicates(["dish_id", "annotation_name", "mass", "calories"])
UN = u.groupby(["dish_id", "annotation_name"]).agg(kcal=("calories", "sum"), mass=("mass", "sum")).join(g.groupby(["dish_id", "annotation_name"]).mask_pixels.sum()).reset_index()
EV = np.array([d not in bad for d in IDS]); Ew = np.array([UN[UN.dish_id == d].kcal.sum() for d in IDS])
pos = {d: i for i, d in enumerate(IDS)}
UN["vol"] = [HG[pos[r.dish_id], CID[r.annotation_name]] if r.dish_id in pos else np.nan for r in UN.itertuples()]
UN["fold"] = [FOLD[pos[d]] if d in pos else -1 for d in UN.dish_id]
def tables(keep_dish):
    Q = np.zeros((len(IDS), C)); RH = np.zeros((len(IDS), C)); UQ = np.zeros((len(IDS), C))
    for f in np.unique(FOLD):
        Ut = UN[(UN.fold != f) & (UN.fold >= 0) & UN.dish_id.isin(keep_dish)]
        q = Ut.groupby("annotation_name").apply(lambda x: np.median(x.kcal / x.mask_pixels))
        r = Ut.groupby("annotation_name").apply(lambda x: x.kcal.sum() / x.mass.sum())
        Uv = Ut[Ut.vol > 0]; uu = Uv.groupby("annotation_name").apply(lambda x: np.median(x.kcal / x.vol))
        for c, i in CID.items():
            if i: Q[FOLD == f, i] = q.get(c, np.median(q.values)); RH[FOLD == f, i] = r.get(c, np.median(r.values)); UQ[FOLD == f, i] = uu.get(c, np.median(uu.values))
    return Q, RH, UQ
def qb(v, k=5):
    food = np.arange(1, len(v)); e = np.quantile(v[food], np.linspace(0, 1, k + 1)[1:-1]); b = np.zeros(len(v), int); b[food] = np.digitize(v[food], e) + 1; r = np.zeros(len(v))
    for x in np.unique(b[food]): r[b == x] = np.median(v[b == x])
    return r
def parts(S, T, hi):
    s = -S if hi else S; W = np.zeros(S.shape[0]); Cn = np.zeros(S.shape[0])
    for a, b in itertools.combinations(range(S.shape[1]), 2):
        ds = s[:, a] - s[:, b]; dt = T[:, a] - T[:, b]; ok = np.isfinite(ds) & (ds != 0) & (dt != 0); W += ok & (np.sign(ds) != np.sign(dt)); Cn += ok
    return W, Cn
mh = HG[:, 1:].sum(1) / np.maximum(GA[:, 1:].sum(1), 1)
for name, sel in (("all evaluable dishes (as notebook 57)", EV), ("dishes with plausible mean food height 3-80 mm", EV & (mh >= 3) & (mh <= 80))):
    keep = set(np.array(IDS)[sel]); Q, RH, UQ = tables(keep)
    s = sel; P, G, Tp, H, Hg, E = PR[s], GA[s], TP[s], HP[s], HG[s], Ew[s]
    EhV = np.einsum("imc,ic->im", H, UQ[s]); EhVG = np.einsum("ic,ic->i", Hg, UQ[s]); EhA = np.einsum("imc,ic->im", P, Q[s]); EhAG = np.einsum("ic,ic->i", G, Q[s])
    Gx = G[:, None, :]; un = Gx + P - Tp; pres = (Gx + P) > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        iou = np.where(un > 0, Tp / np.maximum(un, 1), np.nan); w = Gx / np.maximum(Gx.sum(2, keepdims=True), 1); fw = np.nansum(np.where(pres, w * iou, 0.0), 2)
    ew = np.abs(np.einsum("imc,ic->im", P - Gx, np.stack([qb(r) for r in RH[s]])))
    rs = np.random.RandomState(42); B = [rs.randint(0, s.sum(), s.sum()) for _ in range(2000)]
    print(f"\n{name}: {s.sum()} dishes; perfect-mask median error, volume {100*np.median(np.abs(EhVG-E)/E):.1f}%, area {100*np.median(np.abs(EhAG-E)/E):.1f}%")
    for tn, T in (("volume weighed", np.abs(EhV - E[:, None])), ("area weighed", np.abs(EhA - E[:, None]))):
        Pe, Pf = parts(ew, T, False), parts(fw, T, True); d0 = 100 * (Pf[0].sum() / Pf[1].sum() - Pe[0].sum() / Pe[1].sum())
        bt = [100 * (Pf[0][b].sum() / Pf[1][b].sum() - Pe[0][b].sum() / Pe[1][b].sum()) for b in B]
        print(f"  {tn}: EWAE {100*Pe[0].sum()/Pe[1].sum():.1f} fwIoU {100*Pf[0].sum()/Pf[1].sum():.1f} lead {d0:+.1f} [{np.percentile(bt,2.5):.1f}, {np.percentile(bt,97.5):.1f}]")
print("\nmean food height (mm): percentiles 1/50/99", np.percentile(mh[EV], [1, 50, 99]).round(1), "; outside 3-80 mm:", int(((mh < 3) | (mh > 80))[EV].sum()))
