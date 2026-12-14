"""Run the analysis cell of notebook 68, unchanged, on the counts that its A100 run saved.

The A100 run of notebook 68 (2 November 2026) ran the Mask2Former Swin-L on all 1,056 images and wrote
swinl_on_n5k_counts.npz, then stopped in its analysis cell because foodseg_on_n5k_counts.npz (notebook 49) was not in
its data folder. This script executes the notebook's cells in order, with the image download skipped (the images are
not needed once the counts exist) and the inference cell reading the saved counts, and writes the report as report_68_swin_l_on_weighed_dishes_A100_analysis.txt.

Usage: FOODSEG_DATA=/path/to/data python tools/swin_l_analysis_from_counts.py
torch, transformers and cv2 are not needed; if they are missing, empty stand-ins are used.
(the data folder must hold swinl_on_n5k_counts.npz anywhere below it, foodseg_on_n5k_counts.npz,
energy_density_table_sr28.csv and the annotations of Hand et al. in hand2026_annotations/)
"""
import glob
import importlib.util
import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))


def stub(name, **attrs):
    m = types.ModuleType(name)
    m.__version__ = "not installed"
    for k, v in attrs.items():
        setattr(m, k, v)
    sys.modules[name] = m
    return m


if importlib.util.find_spec("torch") is None:
    nn = stub("torch.nn")
    nn.functional = stub("torch.nn.functional")
    stub("torch", cuda=types.SimpleNamespace(is_available=lambda: False), no_grad=lambda: (lambda f: f), nn=nn)
if importlib.util.find_spec("transformers") is None:
    stub("transformers", Mask2FormerForUniversalSegmentation=None, Mask2FormerConfig=None)
if importlib.util.find_spec("cv2") is None:
    stub("cv2")

_D = os.environ.get("FOODSEG_DATA", os.path.join(HERE, "..", "data"))
for _need in ("swinl_on_n5k_counts.npz", "foodseg_on_n5k_counts.npz"):
    if not glob.glob(os.path.join(_D, "**", _need), recursive=True):
        raise FileNotFoundError(f"{_need} not found under {_D}")
nb = json.load(open(os.path.join(HERE, "..", "notebooks", "68_swin_l_on_weighed_dishes_A100.ipynb")))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
line = 'COUNTS = os.path.join(OUT_DIR, "swinl_on_n5k_counts.npz")'
assert line in cells[0]
cells[0] = cells[0].replace(line, line + '\nimport glob as _g\n_h = sorted(_g.glob(os.path.join(CFG["data_dir"], "**", "swinl_on_n5k_counts.npz"), recursive=True), key=len)\nCOUNTS = COUNTS if os.path.exists(COUNTS) or not _h else _h[0]')
cells[1] = cells[1].replace("ok = list(ex.map(fetch, DISHES))", "ok = [True] * len(DISHES)")
cells[-1] = cells[-1].replace("REPORT — {NB}", "REPORT — {NB} (analysis cell)")
cells[0] = cells[0].replace('f"report_{NB}.txt"', 'f"report_{NB}_analysis.txt"')
g = {}
for c in cells:
    exec(c, g)
