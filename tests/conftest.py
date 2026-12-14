import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pytest

STRICT = os.environ.get("FOODSEG_STRICT") == "1"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """With FOODSEG_STRICT=1, a test skipped for a missing data file counts as a failure."""
    outcome = yield
    rep = outcome.get_result()
    if STRICT and rep.skipped and call.when in ("setup", "call"):
        rep.outcome = "failed"
        rep.longrepr = f"skipped under FOODSEG_STRICT=1: {rep.longrepr}"
