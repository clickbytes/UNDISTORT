"""Second implementation of the primary descendant-mass forecast (TNG CV, snapshot 044).

It has its own catalogue reading, descendant walk, forecasters, CRPS and bootstrap.
Only the volume split, evaluate.fold_plan, is shared with the pipeline. It writes its
own numbers first and only then, if --pipeline names the directory holding the
per-object scores, compares against them.

This is a same-model check (written by the same model family as the pipeline), not
an independent review.

    python analysis/verify_primary.py [--pipeline <dir with main_44_{1,2}.npz>]
"""
import argparse
import json
from pathlib import Path

import h5py
import numpy as np
from sklearn.ensemble import RandomForestRegressor

from evaluate import fold_plan

ROOT = Path(__file__).resolve().parents[1]
TREES = ROOT / "data" / "external" / "camels" / "SubLink_gal" / "IllustrisTNG" / "CV"
OUTPUT = ROOT / "analysis" / "results" / "verify_primary.json"
BOXES, SEED = 27, 20261228
SOURCE_SNAP, SOURCE_Z, TARGETS = 10, 2.00203, {"1": 14, "2": 17}
H, STELLAR_CUT = 0.6711, 1e9
LEAVES, NEIGHBOURS = (5, 20, 50), (25, 50, 100, 200)
TOL_CRPS, TOL_GAIN = 0.02, 0.02


def floored_log(values, floor):
    return np.log10(np.maximum(values, floor))


def read_box(box):
    """Properties at emission and labels per horizon for one CV volume."""
    with h5py.File(TREES / f"CV_{box}" / "tree_columns.hdf5", "r") as f:
        ident, snap, down, root, central_id = (
            f[k][:].astype(np.int64) for k in
            ("SubhaloID", "SnapNum", "DescendantID", "RootDescendantID", "FirstSubhaloInFOFGroupID"))
        stars = f["SubhaloMassType"][:, 4].astype(float) * 1e10 / H
        source = np.flatnonzero((snap == SOURCE_SNAP) & (stars >= STELLAR_CUT))

        def column(name, part=None):
            data = f[name][:]
            return (data if part is None else data[:, part])[source].astype(float)

        photometry = f["SubhaloStellarPhotometrics"][:][source].astype(float)  # U B V K g r i z
        log_m = np.log10(stars[source])
        features = np.column_stack([
            log_m,
            floored_log(column("SubhaloSFR"), 1e-3),
            floored_log(column("SubhaloGasMetallicity"), 1e-8),
            floored_log(column("SubhaloStarMetallicity"), 1e-8),
            floored_log(column("SubhaloHalfmassRadType", 4) / (1 + SOURCE_Z) / H, 1e-3),
            floored_log(column("SubhaloVelDisp"), 1e-3),
            photometry[:, 4] - photometry[:, 5],
            photometry[:, 0] - photometry[:, 2],
            floored_log(column("SubhaloMassInRadType", 0) * 1e10 / H, 1e5),
            (central_id[source] == ident[source]).astype(float),
        ])
    row = {int(s): i for i, s in enumerate(ident)}
    labels = {}
    for horizon, target in TARGETS.items():
        y = np.full(len(source), np.nan)
        for k, i in enumerate(source):
            j = int(i)
            while j is not None and snap[j] < target:
                j = row.get(int(down[j]))
            if j is not None and snap[j] == target and stars[j] > 0:
                y[k] = np.log10(stars[j])
        labels[horizon] = y
    return {"x": features, "root": root[source], "y": labels}


def gather(data, boxes, horizon):
    x, y, box, root = [], [], [], []
    for b in boxes:
        keep = np.isfinite(data[b]["y"][horizon])
        x.append(data[b]["x"][keep])
        y.append(data[b]["y"][horizon][keep])
        root.append(data[b]["root"][keep])
        box.append(np.full(keep.sum(), b))
    x, y = np.concatenate(x), np.concatenate(y)
    return {"x": x, "y": y, "m": x[:, 0], "delta": y - x[:, 0],
            "box": np.concatenate(box), "root": np.concatenate(root)}


def score(values, weights, truth):
    """CRPS and 90% coverage of weighted samples.

    values: ascending support (n,); weights: (objects, n), rows summing to 1;
    truth: the observed value of each object, in the frame of `values`.
    """
    cumulative = np.cumsum(weights, axis=1)
    absolute = np.sum(weights * np.abs(values[None, :] - truth[:, None]), axis=1)
    # 0.5 E|X - X'| for a sorted weighted sample
    spread = np.sum(weights * values[None, :] * (2 * cumulative - weights - 1), axis=1)
    last = len(values) - 1
    low = values[np.minimum((cumulative < 0.05 - 1e-12).sum(axis=1), last)]
    high = values[np.minimum((cumulative < 0.95 - 1e-12).sum(axis=1), last)]
    return absolute - spread, (truth >= low) & (truth <= high)


def uniform(objects, n):
    return np.full((objects, n), 1.0 / n)


def forest_weights(train_x, train_delta, leaf):
    """Fit a forest on the deltas; return a function giving Meinshausen weights."""
    forest = RandomForestRegressor(n_estimators=200, max_features=0.5, min_samples_leaf=leaf,
                                   random_state=SEED, n_jobs=1).fit(train_x, train_delta)
    train_leaves = forest.apply(train_x)

    def weights(x):
        leaves = forest.apply(x)
        w = np.zeros((len(x), len(train_x)))
        for t in range(leaves.shape[1]):
            same = leaves[:, t][:, None] == train_leaves[:, t][None, :]
            w += same / same.sum(axis=1, keepdims=True)
        return w / leaves.shape[1]

    return weights


def candidates(train, calibration):
    """{family: {setting: function(part) -> (crps, inside90)}} for one fold."""
    order = np.argsort(train["delta"], kind="stable")
    delta = train["delta"][order]
    mass = train["m"][order]
    population = np.sort(train["y"])
    residual = np.sort(calibration["delta"])

    def forest(columns, leaf):
        weights = forest_weights(train["x"][order][:, columns], delta, leaf)
        return lambda part: score(delta, weights(part["x"][:, columns]), part["delta"])

    def knn(k):
        def apply(part):
            nearest = np.argsort(np.abs(part["m"][:, None] - mass[None, :]), axis=1, kind="stable")[:, :k]
            w = np.zeros((len(part["m"]), len(mass)))
            np.put_along_axis(w, nearest, 1.0 / k, axis=1)
            return score(delta, w, part["delta"])
        return apply

    everything = list(range(train["x"].shape[1]))
    return {
        "QRF": {leaf: forest(everything, leaf) for leaf in LEAVES},
        "population": {0: lambda part: score(population, uniform(len(part["y"]), len(population)), part["y"])},
        "persistence": {0: lambda part: score(residual, uniform(len(part["y"]), len(residual)), part["delta"])},
        "knn_mass": {k: knn(k) for k in NEIGHBOURS},
        "forest_mass": {leaf: forest([0], leaf) for leaf in LEAVES},
    }


def run_horizon(data, horizon):
    scored = {k: [] for k in ("box", "root", "qrf", "base", "qrf_in90", "base_in90", "persistence")}
    folds = []
    for fold in fold_plan(SEED):
        parts = {name: gather(data, boxes, horizon) for name, boxes in fold.items()}
        models = candidates(parts["train"], parts["calibration"])
        chosen = {}
        for family, settings in models.items():
            validation = {s: float(apply(parts["validation"])[0].mean()) for s, apply in settings.items()}
            best = min(validation, key=validation.get)
            chosen[family] = (best, validation[best])
        baseline = min((f for f in chosen if f != "QRF"), key=lambda f: chosen[f][1])
        test = parts["test"]
        for prefix, family in (("qrf", "QRF"), ("base", baseline), ("persistence", "persistence")):
            loss, inside = models[family][chosen[family][0]](test)
            scored[prefix].append(loss)
            if prefix != "persistence":
                scored[prefix + "_in90"].append(inside)
        scored["box"].append(test["box"])
        scored["root"].append(test["root"])
        folds.append({"test": [int(b) for b in fold["test"]], "qrf_leaf": chosen["QRF"][0],
                      "baseline": baseline, "baseline_setting": chosen[baseline][0]})
    return {k: np.concatenate(v) for k, v in scored.items()}, folds


def gain_interval(model, base, box):
    """95% percentile interval of the gain from resampling whole volumes."""
    sums = np.array([[model[box == b].sum(), base[box == b].sum()] for b in range(BOXES)])
    draws = np.random.default_rng(SEED).integers(0, BOXES, size=(2000, BOXES))
    total = sums[draws].sum(axis=1)
    return [float(q) for q in np.quantile(1 - total[:, 0] / total[:, 1], [0.025, 0.975])]


def summarise(s, folds, sample):
    return {
        "sample": sample,
        "n": int(len(s["qrf"])),
        "lineage_groups": len(set(zip(s["box"].tolist(), s["root"].tolist()))),
        "qrf_crps": float(s["qrf"].mean()),
        "baseline_crps": float(s["base"].mean()),
        "persistence_crps": float(s["persistence"].mean()),
        "G": float(1 - s["qrf"].sum() / s["base"].sum()),
        "G_ci95": gain_interval(s["qrf"], s["base"], s["box"]),
        "qrf_coverage90": float(s["qrf_in90"].mean()),
        "baseline_coverage90": float(s["base_in90"].mean()),
        "folds": folds,
    }


def compare(own, data, directory):
    """Against the pipeline's per-object scores, with the tolerance fixed in advance."""
    result = {}
    for horizon in TARGETS:
        with np.load(directory / f"main_44_{horizon}.npz", allow_pickle=False) as z:
            key = "IllustrisTNG|"
            qrf, base = z[key + "QRF|crps"], z[key + "BEST_mass_epoch|crps"]
            box, root = z[key + "meta|box"], z[key + "meta|root"]
            mass, y = z[key + "meta|base"], z[key + "meta|y"]
            theirs = {"n": int(len(qrf)), "lineage_groups": len(set(zip(box.tolist(), root.tolist()))),
                      "qrf_crps": float(qrf.mean()), "baseline_crps": float(base.mean()),
                      "persistence_crps": float(z[key + "B1_persist|crps"].mean()),
                      "G": float(1 - qrf.sum() / base.sum()),
                      "qrf_coverage90": float(z[key + "QRF|in90"].mean()),
                      "baseline_coverage90": float(z[key + "BEST_mass_epoch|in90"].mean())}
        ours = gather(data, range(BOXES), horizon)
        i = np.lexsort((ours["y"], ours["m"], ours["root"], ours["box"]))
        j = np.lexsort((y, mass, root, box))
        same = len(i) == len(j) and bool(np.all(ours["box"][i] == box[j]) and np.all(ours["root"][i] == root[j]))
        difference = (float(max(np.abs(ours["m"][i] - mass[j]).max(), np.abs(ours["y"][i] - y[j]).max()))
                      if same else None)
        mine = own[horizon]
        checks = {
            "n_exact": mine["n"] == theirs["n"],
            "lineage_groups_exact": mine["lineage_groups"] == theirs["lineage_groups"],
            "objects_identical": same and difference < 1e-5,
            "qrf_crps_within_2pct": abs(mine["qrf_crps"] / theirs["qrf_crps"] - 1) <= TOL_CRPS,
            "baseline_crps_within_2pct": abs(mine["baseline_crps"] / theirs["baseline_crps"] - 1) <= TOL_CRPS,
            "G_within_2_points": abs(mine["G"] - theirs["G"]) <= TOL_GAIN,
        }
        result[horizon] = {"pipeline": theirs, "max_label_difference_dex": difference,
                           "checks": {k: bool(v) for k, v in checks.items()}}
    return result


def write(payload):
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pipeline", type=Path, help="directory with main_44_{1,2}.npz")
    args = parser.parse_args()

    data = [read_box(box) for box in range(BOXES)]
    sample = int(sum(len(d["x"]) for d in data))
    own = {}
    for horizon in TARGETS:
        own[horizon] = summarise(*run_horizon(data, horizon), sample)
        print(horizon, json.dumps({k: v for k, v in own[horizon].items() if k != "folds"}))
    payload = {"note": "same-model second implementation, not an independent review", "own": own}
    write(payload)

    if args.pipeline:
        payload["comparison"] = compare(own, data, args.pipeline)
        write(payload)
        for horizon, row in payload["comparison"].items():
            print(horizon, json.dumps(row))


if __name__ == "__main__":
    main()
