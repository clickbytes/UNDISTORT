"""Cross-fitted evaluation of one cell: a source epoch, a horizon, a target and a regime.

Folds are whole simulation volumes. Test volumes of another suite use the model of
the fold that holds out the same box index, so initial phases never cross from
training, validation or calibration into testing.
"""
import numpy as np

import degrade
import forecast as fc

FOLDS = 9
BOXES = 27
FEATURES = {
    "M": ["logM"],
    "O1": ["logM", "logSFR", "logZgas", "logZstar", "logR", "logSig", "g_r", "U_V", "logMgas", "central"],
    "O0": ["logM", "logSFR", "logZgas", "logZstar", "logR", "logSig", "g_r", "U_V", "logMgas", "central",
           "logM200", "logMdm", "logVmax", "logMbh", "logBHMdot", "logMgas_tot", "logMwind", "neighbors"],
    # Fields present with one meaning in every suite (no band photometry).
    "C": ["logM", "logSFR", "logZgas", "logZstar", "logR", "logSig", "logMgas", "central"],
    "INV": ["logM", "f_gas", "log_tdep_tdyn", "log_ssfr_t", "log_z_rel"],
}
MASS_EPOCH = ("B0", "B1_persist", "B1_knn", "B1_forest", "B3_mainseq")
SAME_INPUT = ("B2_knn", "B2_ridge", "B3_sfr")


def fold_plan(seed, boxes=BOXES, folds=FOLDS):
    """List of dicts of disjoint box index lists: train, validation, calibration, test."""
    plan = []
    for f in range(folds):
        test = [b for b in range(boxes) if b % folds == f]
        rest = [b for b in range(boxes) if b % folds != f]
        rest = [int(b) for b in np.random.default_rng([seed, f]).permutation(rest)]
        held = max(1, round(len(rest) / 6))
        plan.append({"test": test, "validation": rest[:held], "calibration": rest[held:2 * held],
                     "train": rest[2 * held:]})
    return plan


def dimensionless(f, age):
    """Emission-time ratios. t_dyn = R/sigma with R in kpc and sigma in km/s."""
    log_tdyn = f["logR"] - f["logSig"] - np.log10(1.0227e-9)  # years
    gas, stars = 10 ** f["logMgas"], 10 ** f["logM"]
    out = dict(f)
    out["f_gas"] = gas / (gas + stars)
    out["log_tdep_tdyn"] = f["logMgas"] - f["logSFR"] - log_tdyn
    out["log_ssfr_t"] = f["logSFR"] - f["logM"] + np.log10(age * 1e9)
    out["log_z_rel"] = f["logZgas"] - np.log10(degrade.SOLAR_METALLICITY)
    return out


def permuted(f, rng, bins=3):
    """Copies of the extra measurements shuffled within mass bins of one volume (negative control)."""
    out = dict(f)
    edges = np.quantile(f["logM"], np.linspace(0, 1, bins + 1)[1:-1])
    group = np.searchsorted(edges, f["logM"])
    order = np.arange(len(group))
    for g in range(bins):
        inside = np.flatnonzero(group == g)
        order[inside] = rng.permutation(inside)
    for name in FEATURES["O1"][1:]:
        out["perm_" + name] = f[name][order]
    return out


def gather(samples, boxes, source, horizon, regime="O1", seed=0, target="mass", select=False, resolved=True):
    """Concatenate objects of the given boxes, observed under a regime.

    `persist` is the no-change value. `base` is what learned models are shifted by:
    the measured mass for the mass target, zero for SFR, so that a mass-only model
    of SFR is not secretly shifted by the measured SFR.

    With `resolved=False` every source object is kept (for fate forecasts) and the
    target of an unresolved object stays undefined.
    """
    columns, meta = {}, {k: [] for k in ("y", "base", "persist", "box", "root", "fate", "true_logM", "dt", "age", "age_target", "z")}
    # A suite may lack published volumes; those contribute no objects.
    for box in (b for b in boxes if b in samples):
        sample = samples[box][source]
        label = sample["horizons"][horizon]
        seen = degrade.observe(sample["features"], regime, seed, box, sample["z"])
        seen = permuted(dimensionless(seen, sample["age"]), degrade.stream(seed, box, "permute"))
        keep = label["fate"] != 2 if resolved else np.ones(len(label["fate"]), bool)
        if select:
            keep = keep & degrade.selected(seen)
        for name, values in seen.items():
            columns.setdefault(name, []).append(values[keep])
        n = int(keep.sum())
        if target == "mass":
            meta["y"].append(label["y_mass"][keep])
            meta["base"].append(seen["logM"][keep])
            meta["persist"].append(seen["logM"][keep])
        else:
            meta["y"].append(label["y_sfr"][keep])
            meta["base"].append(np.zeros(int(keep.sum())))
            meta["persist"].append(np.log10(1 + 10 ** seen["logSFR"][keep]))
        meta["box"].append(np.full(n, box))
        meta["root"].append(label["root"][keep])
        meta["fate"].append(label["fate"][keep])
        meta["true_logM"].append(sample["features"]["logM"][keep])
        for name, value in (("dt", label["dt"]), ("age", sample["age"]),
                            ("age_target", label["age_target"]), ("z", sample["z"])):
            meta[name].append(np.full(n, value))
    out = {k: np.concatenate(v) for k, v in meta.items()}
    out["f"] = {k: np.concatenate(v) for k, v in columns.items()}
    return out


def matrix(part, names):
    return np.column_stack([part["f"][n] for n in names])


def _point_model(name, calibration):
    """A deterministic predictor turned into a distribution by calibration residuals."""
    def point(part):
        if name == "B1_persist":
            return part["persist"]
        start, sfr = part["f"]["logM"], part["f"]["logSFR"]
        if name == "B3_mainseq":
            return fc.main_sequence_log_mass(start, part["age"][0], part["age_target"][0])
        return fc.constant_sfr_log_mass(start, sfr, part["dt"][0])

    residual = calibration["y"] - point(calibration)
    return lambda part: fc.Forecast(residual, point(part))


def fit_model(name, features, train, validation, calibration, seed, jobs):
    """Return (predict(part) -> Forecast, chosen hyperparameter, validation CRPS)."""
    delta = train["y"] - train["base"]
    if name == "B0":
        make = {None: lambda part: fc.Forecast(train["y"], np.zeros(len(part["y"])))}
    elif name in ("B1_persist", "B3_mainseq", "B3_sfr"):
        make = {None: _point_model(name, calibration)}
    elif name.endswith("knn") or name.startswith("KNN"):
        def knn(k):
            def predict(part):
                weights = fc.knn_weights(matrix(train, features), matrix(part, features), k)
                return fc.Forecast(delta, part["base"], weights)
            return predict
        make = {k: knn(k) for k in fc.GRID["knn"]}
    elif name.endswith("ridge"):
        def ridge(alpha):
            x = matrix(train, features)

            def predict(part):
                cal, point = fc.ridge_point(x, delta, alpha, matrix(calibration, features), matrix(part, features))
                return fc.Forecast(calibration["y"] - calibration["base"] - cal, part["base"] + point)
            return predict
        make = {a: ridge(a) for a in fc.GRID["ridge"]}
    else:
        def forest(leaf):
            x = matrix(train, features)
            model = fc.fit_forest(x, delta, leaf, seed, jobs)

            def predict(part):
                return fc.Forecast(delta, part["base"], fc.forest_weights(model, x, matrix(part, features)))
            predict.model = model
            return predict
        make = {leaf: forest(leaf) for leaf in fc.GRID["forest"]}
    scored = {key: float(np.mean(predict(validation).crps(validation["y"]))) for key, predict in make.items()}
    best = min(scored, key=scored.get)
    return make[best], best, scored[best]


def roster(regime_features, extra=()):
    """Model name -> feature list for the comparators and the proposed forest."""
    models = {"B0": [], "B1_persist": [], "B1_knn": FEATURES["M"], "B1_forest": FEATURES["M"],
              "B3_mainseq": [], "B2_knn": regime_features, "B2_ridge": regime_features, "B3_sfr": [],
              "QRF": regime_features}
    models.update(extra)
    return models


def correct_mass(parts, tests):
    """Replace measured emission mass by E[true | measured], learned on training galaxies."""
    truth, seen = parts["train"]["true_logM"], parts["train"]["f"]["logM"].copy()
    for part in [*parts.values(), *tests.values()]:
        better = degrade.shrinkage(truth, seen, part["f"]["logM"])
        part["rmse_before"] = (part["f"]["logM"] - part["true_logM"]) ** 2
        part["rmse_after"] = (better - part["true_logM"]) ** 2
        part["f"]["logM"], part["base"], part["persist"] = better, better, better


def run_fold(train_samples, test_samples, fold, source, horizon, models, *, regime="O1", seed=0,
             target="mass", jobs=8, select=False, correct=False):
    """Fit on one fold of the training suite, score its test boxes in every test suite."""
    parts = {role: gather(train_samples, fold[role], source, horizon, regime, seed, target, select)
             for role in ("train", "validation", "calibration")}
    tests = {suite: gather(samples, fold["test"], source, horizon, regime, seed, target, select)
             for suite, samples in test_samples.items()}
    if correct:
        correct_mass(parts, tests)
    results = {suite: {} for suite in tests}
    chosen, validation_score = {}, {}
    for name, features in models.items():
        predict, chosen[name], validation_score[name] = fit_model(
            name, features, parts["train"], parts["validation"], parts["calibration"], seed, jobs)
        for suite, part in tests.items():
            results[suite][name] = fc.summarize(predict(part), part["y"])
    best = {}
    for label, group in (("BEST_mass_epoch", MASS_EPOCH), ("BEST_same_input", SAME_INPUT),
                         ("BEST_all", MASS_EPOCH + SAME_INPUT)):
        eligible = [m for m in group if m in models]
        if eligible:
            best[label] = min(eligible, key=validation_score.get)
            for suite in tests:
                results[suite][label] = results[suite][best[label]]
    info = {"chosen": chosen, "validation": validation_score, "best": best,
            "n_train": len(parts["train"]["y"]), "n_validation": len(parts["validation"]["y"]),
            "n_calibration": len(parts["calibration"]["y"])}
    return results, tests, info


def run_cell(train_samples, test_samples, plan, source, horizon, models, **options):
    """All folds of one cell. Every object is scored once, out of its own volume."""
    scores, meta, info = {}, {}, []
    for fold in plan:
        results, tests, fold_info = run_fold(train_samples, test_samples, fold, source, horizon, models, **options)
        info.append(fold_info)
        for suite, by_model in results.items():
            store = meta.setdefault(suite, {})
            for key in ("y", "base", "persist", "box", "root", "fate", "true_logM", "dt", "rmse_before", "rmse_after"):
                if key in tests[suite]:
                    store.setdefault(key, []).append(tests[suite][key])
            for name in ("logM", "logSFR", "central"):
                store.setdefault("seen_" + name, []).append(tests[suite]["f"][name])
            for model, metrics in by_model.items():
                for metric, values in metrics.items():
                    scores.setdefault(suite, {}).setdefault(model, {}).setdefault(metric, []).append(values)
    meta = {s: {k: np.concatenate(v) for k, v in store.items()} for s, store in meta.items()}
    scores = {s: {m: {k: np.concatenate(v) for k, v in metrics.items()} for m, metrics in models_.items()}
              for s, models_ in scores.items()}
    return scores, meta, info


def bootstrap_multipliers(seed, replicates, boxes=BOXES):
    """Volume-level resampling counts, shared by every cell, regime and suite."""
    draws = np.random.default_rng(seed).integers(0, boxes, size=(replicates, boxes))
    out = np.zeros((replicates, boxes))
    for row, picks in enumerate(draws):
        out[row] = np.bincount(picks, minlength=boxes)
    return out


def gain(model_loss, base_loss, box, multipliers):
    """G = 1 - sum(model)/sum(baseline) on the same objects, with a volume bootstrap."""
    boxes = multipliers.shape[1]
    m = np.bincount(box, weights=model_loss, minlength=boxes)
    b = np.bincount(box, weights=base_loss, minlength=boxes)
    if b.sum() <= 0:
        return {"gain": None, "low": None, "high": None, "se": None, "box_wins": None, "boxes": 0}
    denominator = multipliers @ b
    draws = 1 - (multipliers @ m)[denominator > 0] / denominator[denominator > 0]
    present = b > 0
    return {"gain": float(1 - m.sum() / b.sum()), "low": float(np.quantile(draws, 0.025)),
            "high": float(np.quantile(draws, 0.975)), "se": float(draws.std(ddof=1)),
            "box_wins": int(np.sum(m[present] < b[present])), "boxes": int(present.sum())}
