"""Run the analysis cell of notebook 66, unchanged, on the counts that its A100 run saved.

The A100 run of notebook 66 (29 October 2026) trained and scored all networks and wrote confirm_counts.npz, then
stopped in its analysis cell because energy_density_table_sr28.csv was missing from the data folder. This script
rebuilds the variables that the earlier cells define (dish ids, folds, pixel counts, weighed units) from
confirm_counts.npz and the annotations of Hand et al., executes the analysis cell taken verbatim from the notebook,
and writes report_66_n5k_confirmatory_A100_analysis.txt.

Usage: FOODSEG_DATA=/path/to/data python tools/confirmatory_analysis_from_counts.py
(FOODSEG_OUT=<folder> writes the report there instead of under the data folder)
(the data folder must hold confirm_counts.npz, ingredient_nutrition.csv or hand2026_annotations/, and
energy_density_table_sr28.csv)
"""
import os, glob, json, itertools, traceback, datetime, textwrap
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("FOODSEG_DATA", os.path.join(HERE, "..", "data"))

def find(name):
    hits = sorted(glob.glob(os.path.join(D, "**", name), recursive=True), key=len)
    if not hits:
        raise FileNotFoundError(f"{name} not found under {D}")
    return hits[0]

nb = json.load(open(os.path.join(HERE, "..", "notebooks", "66_n5k_confirmatory_A100.ipynb")))
cell = next("".join(c["source"]) for c in nb["cells"] if "".join(c["source"]).startswith('STATUS["analysis"] = "not run"'))
CFG = {"data_dir": os.path.dirname(find("energy_density_table_sr28.csv")), "random_seed": 42}
STATUS, TABLES, NOTES = {}, {}, []

def note(t, m):
    s = f"[{t}] {m}"; print(s); NOTES.append(s)

z = np.load(find("confirm_counts.npz"), allow_pickle=True)
IDS = [str(x) for x in z["ids"]]; FOLD = z["fold"]
assert int(z["fold_seed"]) == 2027 and int(z["train_seed"]) == 44
TPc, PRc, GAc = z["TPc"].astype(float), z["PRc"].astype(float), z["GAc"].astype(float)
CATS = [str(c) for c in z["cats"]][1:]; CID = {c: i + 1 for i, c in enumerate(CATS)}
ING = pd.read_csv(find("ingredient_nutrition.csv"))
FOLDS = [([d for d, f in zip(IDS, FOLD) if f != k], [d for d, f in zip(IDS, FOLD) if f == k]) for k in range(int(FOLD.max()) + 1)]
g = ING.copy(); g["bad"] = (g.has_nutrition == 0) | (g.mass.fillna(0) <= 0); bad_dish = set(g[g.bad].dish_id)
u = g[~g.bad].drop_duplicates(["dish_id", "annotation_name", "mass", "calories"])
UNITS = u.groupby(["dish_id", "annotation_name"]).agg(kcal=("calories", "sum"), mass=("mass", "sum")).join(
    g.groupby(["dish_id", "annotation_name"]).mask_pixels.sum()).reset_index()
EVAL = np.array([d not in bad_dish for d in IDS]); E_W = np.array([UNITS[UNITS.dish_id == d].kcal.sum() for d in IDS])
exec(cell)
L = []

def say(s=""):
    print(s); L.append(str(s))

say("=" * 110); say("REPORT — 66_n5k_confirmatory_A100 (analysis cell)"); say("=" * 110)
say(f"generated : {datetime.datetime.now().isoformat(timespec='seconds')}")
say("source    : confirm_counts.npz written by the A100 run of 2026-10-29 (fold_seed 2027, train_seed 44); the analysis cell of")
say("            notebook 66, unchanged, run on a CPU because the A100 run stopped in it (energy_density_table_sr28.csv missing)")
say(""); say("STATUS")
for k, v in STATUS.items(): say(f"  {k}: {v}")
for n in NOTES: say("  " + n)
say(""); say("PRE-SPECIFIED VERDICTS"); say(f"  {VERDICT}")
for name, df in TABLES.items():
    say(""); say(name); say("-" * 110)
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        say(textwrap.indent(df.round(4).to_string(index=False), "  "))
out = os.environ.get("FOODSEG_OUT") or os.path.join(D, "results", "66_n5k_confirmatory_A100"); os.makedirs(out, exist_ok=True)
open(os.path.join(out, "report_66_n5k_confirmatory_A100_analysis.txt"), "w").write("\n".join(L) + "\n")
print("wrote", os.path.join(out, "report_66_n5k_confirmatory_A100_analysis.txt"))
