"""Exploratory: how inputs and mass growth differ between suites at the same mass.

Descriptive medians at source file 044 for stellar mass 1e9 to 10^9.5 Msun.

    python analysis/shift.py
"""
import time

import numpy as np

import pilot

SOURCE, HORIZON, LOW, HIGH = 44, 2, 9.0, 9.5
NAMES = ["logSFR", "logZgas", "logZstar", "logR", "logSig", "logMgas"]


def main():
    started, out = time.time(), {}
    for suite in ("IllustrisTNG", *pilot.PROTOCOL["transfer_suites"]):
        data = pilot.load(suite, sources=[SOURCE])
        f = {k: np.concatenate([data[b][SOURCE]["features"][k] for b in data]) for k in ["logM", "central", *NAMES]}
        growth = np.concatenate([data[b][SOURCE]["horizons"][HORIZON]["y_mass"] - data[b][SOURCE]["features"]["logM"]
                                 for b in data])
        inside = (f["logM"] >= LOW) & (f["logM"] < HIGH)
        resolved = growth[inside & np.isfinite(growth)]
        out[suite] = {"objects": int(inside.sum()), "central_fraction": round(float(f["central"][inside].mean()), 3),
                      "median": {k: round(float(np.median(f[k][inside])), 3) for k in NAMES},
                      "log_mass_change_quantiles_05_50_95": [round(float(q), 3) for q in
                                                             np.quantile(resolved, (0.05, 0.5, 0.95))]}
        print(suite, out[suite], flush=True)
    pilot.save("shift", {"source": SOURCE, "horizon_gyr": HORIZON, "log_mass_range": [LOW, HIGH], "suites": out},
               started)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
