"""Agreement between the released SR28 matching and an independent second coder.

The second coder fills data/sr28_second_coder_sheet.csv blind to the released matching: for each FoodSeg103
class, one SR28 record (NDB number) chosen by the rules of Section III-B of the article (as ordinarily served;
cooked where eaten cooked; the most generic entry where several fit; one representative entry for a composite
class). This script reads that sheet and SR28 ABBREV.txt (USDA, Sept 2015; field Energ_Kcal) and reports:

  * exact agreement of the record, and agreement within 10% of energy density;
  * Spearman rank correlation of the two density vectors;
  * quadratic-weighted and unweighted Cohen's kappa of the five-band indices (bands at the quantiles of each table);
  * writes energy_density_table_coder2.csv in the format of energy_density_table_sr28.csv, so that every
    FoodSeg103 notebook can be rerun with FOODSEG_TABLE=energy_density_table_coder2.csv.

Usage: python tools/second_coder_agreement.py sheet.csv [path/to/ABBREV.txt or -] [out.csv]
(out.csv defaults to energy_density_table_coder2.csv in the working directory)
(without ABBREV.txt, the energy density is read from the sheet's coder2_kcal column (the SR28 value of the chosen record);
sheet.csv: a filled copy of data/sr28_second_coder_sheet.csv, e.g. data/sr28_second_coder_round4.csv; classes left blank are left
out of the agreement and take the median of the coded values in the table)
"""
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

def read_abbrev(path):
    rows = []
    with open(path, encoding="latin-1") as fh:
        for line in fh:
            f = [x.strip("~") for x in line.rstrip("\n").split("^")]
            rows.append((int(f[0]), f[1], float(f[3])))
    return pd.DataFrame(rows, columns=["ndb", "description", "kcal"]).set_index("ndb")

def bands(v, k):
    edges = np.quantile(v, np.linspace(0, 1, k + 1)[1:-1])
    return np.digitize(v, edges, right=False) + 1

def weighted_kappa(a, b, k):
    O = np.zeros((k, k))
    for x, y in zip(a, b):
        O[x - 1, y - 1] += 1
    Wt = np.array([[(i - j) ** 2 for j in range(k)] for i in range(k)]) / (k - 1) ** 2
    E = np.outer(O.sum(1), O.sum(0)) / O.sum()
    return 1 - (Wt * O).sum() / (Wt * E).sum()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def main(sheet, abbrev=None, out="energy_density_table_coder2.csv", ref=os.path.join(ROOT, "data", "energy_density_table_sr28.csv"),
         mapping=os.path.join(ROOT, "data", "foodseg103_sr28_mapping.csv")):
    S = pd.read_csv(sheet); R = pd.read_csv(ref); Mp = pd.read_csv(mapping)
    S["coder2_sr28_ndb_number"] = pd.to_numeric(S.coder2_sr28_ndb_number, errors="coerce")
    if abbrev and abbrev != "-":
        S["coder2_kcal"] = S.coder2_sr28_ndb_number.map(read_abbrev(abbrev).kcal)
    else:
        S["coder2_kcal"] = pd.to_numeric(S.coder2_kcal, errors="coerce")
    bad = S[S.coder2_sr28_ndb_number.notna() & S.coder2_kcal.isna()]
    if len(bad):
        raise ValueError(f"NDB numbers without an energy density: {bad.coder2_sr28_ndb_number.tolist()}")
    df = R.merge(Mp[["class_id", "sr28_ndb_number"]], on="class_id").merge(
        S[["class_id", "coder2_sr28_ndb_number", "coder2_kcal"]], on="class_id", how="left")
    df["coded"] = df.coder2_sr28_ndb_number.notna()
    other = df.class_name == "other ingredients"
    d = df[~other & df.coded]
    exact = (d.sr28_ndb_number == d.coder2_sr28_ndb_number).mean()
    within = (np.abs(d.coder2_kcal / d.kcal_per_100g - 1) <= 0.10).mean()
    rho = spearmanr(d.kcal_per_100g, d.coder2_kcal)[0]
    b1, b2 = bands(d.kcal_per_100g.values, 5), bands(d.coder2_kcal.values, 5)
    kap = weighted_kappa(b1, b2, 5)
    po = (b1 == b2).mean(); pe = sum((b1 == k).mean() * (b2 == k).mean() for k in range(1, 6)); kap_u = (po - pe) / (1 - pe)
    print(f"classes coded: {len(d)} (excluding 'other ingredients'); blank classes are left out and take the median")
    print(d[["class_name", "sr28_ndb_number", "kcal_per_100g", "coder2_sr28_ndb_number", "coder2_kcal"]].to_string(index=False))
    print(f"exact record agreement: {100 * exact:.1f}%   within 10% of energy: {100 * within:.1f}%")
    print(f"Spearman rank correlation: {rho:.3f}   quadratic-weighted kappa of five-band indices: {kap:.3f}   unweighted: {kap_u:.3f}")
    out_path = out
    out = df[["class_id", "class_name"]].copy(); out["kcal_per_100g"] = df.coder2_kcal.values
    out.loc[(other | ~df.coded).values, "kcal_per_100g"] = float(np.median(df[~other & df.coded].coder2_kcal))
    v = out.kcal_per_100g.values
    for k in (2, 3, 5):
        out[f"band_k{k}"] = bands(v, k)
    out["nutrition5k_match"] = R.set_index("class_id").nutrition5k_match.reindex(out.class_id).values
    out["source"] = ["USDA SR28 NDB %d (second coder)" % n if c else "median of the coded values"
                     for n, c in zip(df.coder2_sr28_ndb_number, df.coded)]
    out.to_csv(out_path, index=False)
    print("wrote", out_path)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
