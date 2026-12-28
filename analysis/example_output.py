"""Write one example forecast in the exchange format described in docs/OUTPUT-FORMAT.md.

The object is a simulated galaxy from a held-out TNG volume, not an observation.

    python analysis/example_output.py
"""
import json
from pathlib import Path

import numpy as np

import evaluate as ev
import forecast as fc
import pilot

OUT = pilot.HERE.parent / "docs" / "examples" / "descendant_forecast_example.json"
SOURCE, HORIZONS = 44, (2, "z0")
LEVELS = (0.05, 0.25, 0.5, 0.75, 0.95)
MIN_EFFECTIVE_SAMPLES = 20
UNITS = {"logM": "log10 Msun", "logSFR": "log10 Msun/yr (floor -3)", "logZgas": "log10 metal mass fraction",
         "logZstar": "log10 metal mass fraction", "logR": "log10 kpc", "logSig": "log10 km/s",
         "g_r": "mag", "U_V": "mag", "logMgas": "log10 Msun", "central": "1 central, 0 satellite"}


def quantiles(forecast):
    return {f"q{int(round(100 * p)):02d}": round(float(forecast.quantile(p)[0]), 3) for p in LEVELS}


def one(part, index):
    return {k: ({n: v[index:index + 1] for n, v in part[k].items()} if k == "f" else part[k][index:index + 1])
            for k in part}


def horizon_block(samples, fold, horizon, box, index_root, results):
    seed, features = pilot.PROTOCOL["seed"], ev.FEATURES["O1"]
    train, validation, calibration = (ev.gather(samples, fold[r], SOURCE, horizon, seed=seed)
                                      for r in ("train", "validation", "calibration"))
    test = ev.gather(samples, [box], SOURCE, horizon, seed=seed, resolved=False)
    index = int(np.flatnonzero((test["root"] == index_root))[0]) if index_root is not None else None
    if index is None:
        centrals = np.flatnonzero((test["f"]["central"] == 1) & (test["fate"] != 2))
        index = int(centrals[np.argsort(test["f"]["logM"][centrals])][len(centrals) // 2])
    target = one(test, index)
    predict, leaf, _ = ev.fit_model("QRF", features, train, validation, calibration, seed, 4)
    weights = fc.forest_weights(predict.model, ev.matrix(train, features), ev.matrix(target, features))
    delta = train["y"] - train["base"]
    fates = {r: ev.gather(samples, fold[r], SOURCE, horizon, seed=seed, resolved=False)
             for r in ("train", "validation")}
    probability = pilot.fate_probabilities(fates["train"], fates["validation"], target, features, seed, 4)[0]
    conditional = {}
    for code, name in ((0, "continuing"), (1, "merged")):
        mask = train["fate"] == code
        w = np.asarray(weights)[:, mask]
        effective = float(w.sum() ** 2 / np.square(w).sum()) if w.sum() > 0 else 0.0
        conditional[name] = {"effective_training_objects": round(effective, 1)}
        if effective >= MIN_EFFECTIVE_SAMPLES:
            conditional[name].update(quantiles(fc.Forecast(delta[mask], target["base"], w)))
        else:
            conditional[name]["not_reported"] = f"fewer than {MIN_EFFECTIVE_SAMPLES} effective training objects"
    outside = [n for n in features
               if not train["f"][n].min() <= target["f"][n][0] <= train["f"][n].max()]
    cell = results["cells"][str(SOURCE)][str(horizon)]["IllustrisTNG"]
    calibrated = cell["models"]["QRF"]
    block = {
        "target_epoch": {"age_gyr": round(float(target["age_target"][0]), 3),
                         "lead_gyr": round(float(target["dt"][0]), 3)},
        "abstain": bool(outside),
        "abstention_reason": ("inputs outside the training range: " + ", ".join(outside)) if outside else None,
        "fate_probability": {n: round(float(p), 3) for n, p in zip(("continuing", "merged", "unresolved"),
                                                                   probability)},
        "log10_descendant_stellar_mass_msun": {
            "given_resolved": quantiles(fc.Forecast(delta, target["base"], weights)),
            "given_fate": conditional},
        "calibration": {"sample": "cross-fitted TNG CV, development data", "objects": cell["n"],
                        "coverage50": round(calibrated["in50"], 3), "coverage90": round(calibrated["in90"], 3),
                        "mean_crps_dex": round(calibrated["crps"], 4)},
    }
    return block, target, train, int(target["root"][0]), leaf


def main():
    samples = pilot.load("IllustrisTNG", sources=[SOURCE])
    results = json.loads((pilot.RESULTS / "main.json").read_text(encoding="utf-8"))
    fold = ev.fold_plan(pilot.PROTOCOL["seed"])[0]
    box, root, blocks = fold["test"][0], None, {}
    for horizon in HORIZONS:
        blocks[str(horizon)], target, train, root, _ = horizon_block(samples, fold, horizon, box, root, results)
    features = ev.FEATURES["O1"]
    payload = {
        "format": "undistort-descendant-forecast/0.1",
        "status": "example from a simulation; not an observed galaxy and not a validated product",
        "object": {"simulation": "CAMELS IllustrisTNG L25n256 CV", "volume": int(box),
                   "tree_root_id": str(root)},
        "cosmology": {"h": 0.6711, "omega_m": 0.3, "omega_lambda": 0.7},
        "emission_epoch": {"redshift": round(float(target["z"][0]), 4), "age_gyr": round(float(target["age"][0]), 3)},
        "measurements": {n: {"value": round(float(target["f"][n][0]), 4), "unit": UNITS[n]} for n in features},
        "measurement_model": "O1: catalogue values, no observational degradation",
        "validity_range": {n: [round(float(train["f"][n].min()), 3), round(float(train["f"][n].max()), 3)]
                           for n in features},
        "forecasts": blocks,
        "not_provided": ["images or morphology", "spatial structure", "the individual true history",
                         "any statement about a real galaxy"],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
