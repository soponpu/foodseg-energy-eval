"""Recompute the register-wide Holm family (27 criteria) from the raw p-values printed in report 75 and check the
adjusted values printed beside them, including C2 of notebook 66 (0.175 in the article)."""
import os
import re

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "reports", "report_75_calibration_and_hidden_energy_CPU.txt")


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p, kind="stable"); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def family():
    lines = open(REPORT, encoding="utf-8").read().split("G_holm_families", 1)[1].splitlines()[3:]
    rows = []
    for ln in lines:
        if not ln.strip():
            break
        f = ln.split()
        rows.append((" ".join(f[:-3]), float(f[-3]), float(f[-2])))
    return rows


def test_holm_27_recomputes():
    rows = family()
    assert len(rows) == 27
    adj = holm([r[1] for r in rows])
    assert np.allclose(adj, [r[2] for r in rows], atol=0.005)
    c2 = [r for r in rows if re.search(r"66 C2", r[0])][0]
    assert abs(c2[2] - 0.175) < 0.001
