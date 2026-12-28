"""Verify that tree SnapNum indexes the catalogue files as snapshots.json assumes.

For CV_0 of each suite, the particle-type masses of every tree row at a snapshot
must equal those of the subhalo it points to in that snapshot's group catalogue.
Catalogues are read by range requests; the tree is the registered column file.

    python analysis/check_mapping.py
"""
import json
from pathlib import Path

import h5py
import numpy as np

import camels
import fetch
from snapshots import RangeFile

CATALOGUE = fetch.SERVER + "FOF_Subfind/{}/L25n256/CV/CV_0/groups_{:03d}.hdf5"
CHECK_FILES = (44, 60)
OUT = Path(__file__).with_name("results") / "mapping.json"


def check(suite):
    tree_file = fetch.columns_path(fetch.tree_path("SubLink_gal", suite, 0))
    with h5py.File(tree_file, "r") as f:
        snap, subfind, mass = (f[k][()] for k in ("SnapNum", "SubfindID", "SubhaloMassType"))
    times = camels.timeline(suite)
    rows = []
    for number in CHECK_FILES:
        index = times["file"].index(number)
        with h5py.File(RangeFile(CATALOGUE.format(suite, number), block=1 << 20), "r") as g:
            catalogue = g["Subhalo/SubhaloMassType"][()]
        here = snap == index
        inside = subfind[here] < len(catalogue)
        matches = np.all(np.isclose(catalogue[subfind[here][inside]], mass[here][inside]), axis=1)
        rows.append({"file": number, "tree_snapnum": index, "tree_rows": int(here.sum()),
                     "catalogue_subhalos": int(len(catalogue)), "mass_matches": int(matches.sum()),
                     "passed": bool(here.sum() > 0 and matches.sum() == here.sum())})
        print(suite, rows[-1], flush=True)
    return rows


def main():
    out = {suite: check(suite) for suite in fetch.SUITES}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0 if all(row["passed"] for rows in out.values() for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
