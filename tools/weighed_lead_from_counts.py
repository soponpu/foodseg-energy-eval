"""Inversion rates and lead of five-band EWAE (dish per-gram table) over fwIoU on the weighed Nutrition5k dishes,
recomputed from hand_counts.npz (run 2) and confirm_counts.npz (new folds) with the set-up cells of notebook 78
(the first W row of Table 4 of the article and the new-fold lead quoted under Table 1).

    FOODSEG_DATA=<data folder> python tools/weighed_lead_from_counts.py
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(HERE, "..", "notebooks", "78_comparator_dish_size_and_nv_values_CPU.ipynb")


def leads():
    cells = [c for c in json.load(open(NB, encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
    g = {"__name__": "nb78_setup"}
    for c in cells[:5]:
        exec("".join(c["source"]), g)
    out = {}
    for lab in ("N5k run 2", "N5k new folds"):
        S, P, MP = g["SETS"][lab]; R = g["rankings"](S, P, MP); T = P["T"]; pr = g["pairs_of"](T.shape[1])
        f = g["parts"](R["fwIoU"][0], T, R["fwIoU"][1], pr); e = g["parts"](R["EWAE k=5, dish per-gram"][0], T, False, pr)
        out[lab] = dict(fwIoU=g["rate"](f), ewae=g["rate"](e), comparisons=int(f[1].sum()))
        out[lab]["lead"] = out[lab]["fwIoU"] - out[lab]["ewae"]
    return out


if __name__ == "__main__":
    for lab, v in leads().items():
        print(f"{lab}: fwIoU {v['fwIoU']:.2f}%  EWAE k=5, dish per-gram {v['ewae']:.2f}%  lead {v['lead']:+.2f}  ({v['comparisons']} comparisons)")
