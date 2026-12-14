"""Check the extracted release archives (cache_area_counts.zip, weighed_counts.zip) against data/MANIFEST.sha256.

Each file is searched for anywhere under $FOODSEG_DATA (default ./data); files that are not present are skipped.
"""
import glob
import hashlib
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("FOODSEG_DATA", os.path.join(ROOT, "data"))
MANIFEST = [line.split() for line in open(os.path.join(ROOT, "data", "MANIFEST.sha256")) if line.strip()]


@pytest.mark.parametrize("digest,path", MANIFEST, ids=[p for _, p in MANIFEST])
def test_archive_file(digest, path):
    hits = sorted(glob.glob(os.path.join(DATA, "**", os.path.basename(path)), recursive=True), key=len)
    if not hits:
        pytest.skip(f"{path} not extracted under {DATA}")
    h = hashlib.sha256(open(hits[0], "rb").read()).hexdigest()
    assert h == digest, f"{hits[0]} differs from the released {path}"
