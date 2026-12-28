"""Exploratory: is there forecast information inside SIMBA and ASTRID themselves?

Added after zero-fit transfer from TNG was seen to fail in part. Each suite is
cross-fitted on its own volumes with the common features, which separates "the
information does not transfer" from "the information is not there".

    python analysis/within_primary.py [--jobs 4] [--raw DIR]
"""
import argparse
import time

import evaluate as ev
import pilot

SOURCE, HORIZONS = 44, (0.5, 1, 2, 5)
MODELS = ("B0", "B1_persist", "B1_knn", "B1_forest", "B3_mainseq", "QRF")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--raw")
    args = parser.parse_args()
    started = time.time()
    features = ev.FEATURES["C"]
    models = {k: v for k, v in ev.roster(features).items() if k in MODELS}
    models.update({"B1_forest_central": ["logM", "central"],
                   "QRF_C_nocentral": [n for n in features if n != "central"]})
    plan, multipliers, out = ev.fold_plan(pilot.PROTOCOL["seed"]), pilot.draws(), {}
    for suite in pilot.PROTOCOL["transfer_suites"]:
        samples = pilot.load(suite, sources=[SOURCE])
        for horizon in HORIZONS:
            scores, meta, _ = ev.run_cell(samples, {suite: samples}, plan, SOURCE, horizon, models,
                                          seed=pilot.PROTOCOL["seed"], jobs=args.jobs)
            s, m = scores[suite], meta[suite]
            cell = pilot.cell_table(s, m, multipliers, subgroups=False)
            box = m["box"].astype(int)
            for label, (a, b) in {"information_vs_mass_central": ("QRF", "B1_forest_central"),
                                  "common_without_central": ("QRF_C_nocentral", "BEST_mass_epoch")}.items():
                cell["contrasts"][label] = ev.gain(s[a]["crps"], s[b]["crps"], box, multipliers)
            out.setdefault(suite, {})[str(horizon)] = cell
            pilot.keep_raw(args.raw, f"within_{suite}_{horizon}", scores, meta)
            print(f"within {suite} {horizon}", flush=True)
    pilot.save("within_primary", {"source": SOURCE, "cells": out}, started)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
