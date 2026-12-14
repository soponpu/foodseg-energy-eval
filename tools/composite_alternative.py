"""Inversion on the FoodSeg103 test split when one class of the SR28 table takes another energy value.

Uses the setup cells of notebook 46 and the same evaluation as its composite-class table in the Supplementary Material:
consistent (target and five-band measure from the altered table), crossed (target altered, SR28 bands kept),
and fwIoU and mIoU against the altered target.

    FOODSEG_DATA=<data folder> python tools/composite_alternative.py <class_id> <kcal_per_100g> [<kcal> ...]

Example (hanamaki baozi as a plain steamed bun): python tools/composite_alternative.py 62 230
"""
import itertools
import json
import os
import sys

import numpy as np

if len(sys.argv) < 3:
    sys.exit(__doc__)
HERE = os.path.dirname(os.path.abspath(__file__))
nb = json.load(open(os.path.join(HERE, "..", "notebooks", "46_statistics_and_intervals_CPU.ipynb")))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
g = {}
for c in cells[:3]:
    exec(c, g)
D, measures, bands, parts = g["D"], g["measures"], g["bands"], g["parts"]
cls, values = int(sys.argv[1]), [float(v) for v in sys.argv[2:]]
for fam, F in g["FAM"].items():
    M0, T0, dA = measures(F, D)
    pairs = list(itertools.combinations(range(T0.shape[1]), 2))

    def ev(d):
        Ta = np.abs(dA @ d)
        r = lambda S, hi: (lambda W, C: W.sum() / C.sum())(*parts(S, Ta, hi, pairs))
        return (r(np.abs(dA @ bands(d, 5)[1]), False), r(M0["EWAE k=5"][0], False),
                r(M0["fwIoU"][0], True), r(M0["mIoU"][0], True))

    print(f"{fam}: consistent, crossed, fwIoU, mIoU")
    print(f"  table ({D[cls]:.0f} kcal): " + ", ".join(f"{x:.4f}" for x in ev(D.copy())))
    for v in values:
        d = D.copy(); d[cls] = v
        print(f"  class {cls} = {v:.0f} kcal: " + ", ".join(f"{x:.4f}" for x in ev(d)))
