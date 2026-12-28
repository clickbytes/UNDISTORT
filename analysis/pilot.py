"""Run the UNDISTORT development pilot (I-0001) or its synthetic controls.

    python analysis/pilot.py synthetic
    python analysis/pilot.py support
    python analysis/pilot.py main|within|regimes|fate|sfr|minimal [--jobs 8] [--raw DIR]

Tables go to analysis/results/; per-object scores go to --raw (not committed).
"""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

import camels
import degrade
import evaluate as ev
import fetch
import forecast as fc
import synthetic

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
PROTOCOL = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
SOURCES = [PROTOCOL["primary_source_file"], *PROTOCOL["secondary_source_files"]]
GROUPS = {"sfr": ["logSFR"], "metals": ["logZgas", "logZstar"], "size_kinematics": ["logR", "logSig"],
          "colors": ["g_r", "U_V"], "gas_mass": ["logMgas"], "environment": ["central"]}
REDUCED = ("B1_persist", "B1_knn", "B1_forest", "B3_mainseq", "QRF")
# Use colours or wind mass, which SIMBA and ASTRID trees carry only as placeholders.
NOT_TRANSFERABLE = ("QRF", "QRF_O0", "QRF_shuffled", "B2_knn", "B2_ridge", "BEST_same_input", "BEST_all")


def transferable(scores):
    """Drop, for every transfer suite, the models whose inputs are meaningless there."""
    return {suite: {m: v for m, v in models.items()
                    if suite == PROTOCOL["train_suite"] or m not in NOT_TRANSFERABLE}
            for suite, models in scores.items()}


def load(suite, boxes=range(ev.BOXES), sources=SOURCES):
    """box -> source file -> sample, from checksum-verified tree files.

    Only the volumes listed in the protocol as unpublished may be absent.
    """
    times, grid = camels.timeline(suite), camels.timeline(PROTOCOL["train_suite"])
    register = fetch.read_register()
    out = {}
    for box in boxes:
        if box in PROTOCOL["unpublished_volumes"].get(suite, []):
            continue
        path = fetch.columns_path(fetch.tree_path(PROTOCOL["tree"], suite, box))
        name = path.relative_to(fetch.ROOT).as_posix()
        if name not in register or not path.exists() or fetch.digest(path) != register[name][3]:
            raise RuntimeError(f"missing or changed input: {name}")
        tree = camels.load_tree(path)
        out[box] = {s: camels.build_box(tree, times, s, PROTOCOL["horizons_gyr"], PROTOCOL["mass_cut_msun"], grid)
                    for s in sources}
    return out


def draws():
    return ev.bootstrap_multipliers(PROTOCOL["seed"], PROTOCOL["bootstrap_replicates"])


def support(samples, source, horizon):
    """Denominators before any fit: objects, fates and independent lineage groups."""
    fate = np.concatenate([samples[b][source]["horizons"][horizon]["fate"] for b in samples])
    groups = sum(len(np.unique(s[source]["horizons"][horizon]["root"][s[source]["horizons"][horizon]["fate"] != 2]))
                 for s in samples.values())
    return {"sources": int(len(fate)), "lineage_groups": int(groups), "volumes": len(samples),
            **{name: int((fate == i).sum()) for i, name in enumerate(camels.FATES)},
            "dt_gyr": round(float(samples[next(iter(samples))][source]["horizons"][horizon]["dt"]), 3)}


def cell_table(scores, meta, multipliers, subgroups=True, transfer=False):
    """Aggregate one suite of one cell. Transfer uses only the common-feature model."""
    proposed = "QRF_C" if transfer and "QRF_C" in scores else "QRF"
    contrasts = PROTOCOL["transfer_contrasts"] if transfer else PROTOCOL["contrasts"]
    box = meta["box"].astype(int)
    out = {"n": int(len(box)), "lineage_groups": len(set(zip(box.tolist(), meta["root"].tolist()))),
           "merged_fraction": float(np.mean(meta["fate"] == 1)), "models": {}, "contrasts": {}}
    for name, metrics in scores.items():
        entry = {k: float(np.mean(metrics[k])) for k in ("crps", "abserr", "in50", "in90", "width50", "width90")}
        entry["pit_histogram"] = np.histogram(metrics["pit"], bins=10, range=(0, 1))[0].tolist()
        if "BEST_mass_epoch" in scores:
            entry["gain_vs_best_mass_epoch"] = ev.gain(metrics["crps"], scores["BEST_mass_epoch"]["crps"],
                                                       box, multipliers)
        out["models"][name] = entry
    out["proposed_model"] = proposed
    for label, (model, baseline) in contrasts.items():
        if model in scores and baseline in scores:
            out["contrasts"][label] = ev.gain(scores[model]["crps"], scores[baseline]["crps"], box, multipliers)
    if subgroups and proposed in scores and "BEST_mass_epoch" in scores:
        out["subgroups"] = subgroup_table(scores, meta, multipliers, proposed)
    return out


def subgroup_table(scores, meta, multipliers, proposed):
    """Calibration and gain of the proposed forest in subgroups.

    Mass, star formation and central flag are emission-time groups; the two outcome
    groups are defined by the later history and are diagnostic only.
    """
    mass, ssfr = meta["seen_logM"], meta["seen_logSFR"] - meta["seen_logM"]
    groups = {"logM_9.0_9.5": mass < 9.5, "logM_9.5_10": (mass >= 9.5) & (mass < 10), "logM_above_10": mass >= 10,
              "central": meta["seen_central"] == 1, "satellite": meta["seen_central"] == 0,
              "star_forming": ssfr > -11, "quiescent": ssfr <= -11,
              "merged_outcome": meta["fate"] == 1, "continuing_outcome": meta["fate"] == 0}
    out = {}
    for name, inside in groups.items():
        if inside.sum() < 20:
            out[name] = {"n": int(inside.sum()), "status": "unsupported"}
            continue
        out[name] = {"n": int(inside.sum()), "coverage90": float(scores[proposed]["in90"][inside].mean()),
                     "crps": float(scores[proposed]["crps"][inside].mean()),
                     "gain": ev.gain(scores[proposed]["crps"][inside], scores["BEST_mass_epoch"]["crps"][inside],
                                     meta["box"][inside].astype(int), multipliers)}
    return out


def passes(cell, contrast="i0001_literal"):
    """The frozen success rule for one eligible cell."""
    g = cell["contrasts"].get(contrast)
    model = cell["proposed_model"]
    if not g or g["gain"] is None or cell["lineage_groups"] < PROTOCOL["minimum_lineage_groups"]:
        return None
    low, high = PROTOCOL["coverage90_band"]
    return bool(g["gain"] >= PROTOCOL["gain_threshold"] and g["low"] > 0
                and low <= cell["models"][model]["in90"] <= high)


def operational_horizon(cells, horizons, contrast):
    """Longest contiguous passing prefix over supported horizons; no monotonicity is forced."""
    flags = [(h, passes(cells[str(h)], contrast)) for h in horizons if str(h) in cells]
    flags = [(h, f) for h, f in flags if f is not None]
    prefix = []
    for h, f in flags:
        if not f:
            break
        prefix.append(h)
    return {"pass_by_horizon": {str(h): f for h, f in flags}, "last_passing": prefix[-1] if prefix else None,
            "first_failing": next((h for h, f in flags[len(prefix):] if not f), None),
            "censored_beyond_grid": bool(flags) and len(prefix) == len(flags),
            "skill_returns_later": any(f for _, f in flags[len(prefix):])}


def save(name, payload, started, raw=None):
    RESULTS.mkdir(exist_ok=True)
    revision = subprocess.run(["git", "-c", f"safe.directory={fetch.ROOT.as_posix()}", "rev-parse", "HEAD"],
                              cwd=fetch.ROOT, capture_output=True, text=True).stdout.strip()
    code = hashlib.sha256(b"".join((HERE / f).read_bytes().replace(b"\r\n", b"\n") for f in
                                   ("camels.py", "degrade.py", "evaluate.py", "forecast.py", "pilot.py",
                                    "protocol.json", "snapshots.json"))).hexdigest()
    import sklearn
    payload = {"stage": name, "protocol": PROTOCOL["id"], "git_head": revision, "code_sha256": code,
               "versions": {"python": platform.python_version(), "numpy": np.__version__,
                            "sklearn": sklearn.__version__},
               "runtime_s": round(time.time() - started, 1), **payload}
    path = RESULTS / f"{name}.json"
    path.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("wrote", path)


def keep_raw(raw, name, scores, meta):
    if raw:
        Path(raw).mkdir(parents=True, exist_ok=True)
        flat = {f"{suite}|{model}|{k}": v.astype(np.float32) for suite, models in scores.items()
                for model, metrics in models.items() for k, v in metrics.items()}
        flat.update({f"{suite}|meta|{k}": v for suite, m in meta.items() for k, v in m.items()})
        np.savez_compressed(Path(raw) / f"{name}.npz", **flat)


def stage_main(args, samples):
    """Every source epoch and horizon: TNG cross-fit, zero-fit transfer to SIMBA and ASTRID."""
    plan, multipliers = ev.fold_plan(PROTOCOL["seed"]), draws()
    extra = {"QRF_O0": ev.FEATURES["O0"], "QRF_C": ev.FEATURES["C"], "QRF_INV": ev.FEATURES["INV"],
             "QRF_shuffled": ["logM"] + ["perm_" + n for n in ev.FEATURES["O1"][1:]],
             # Added after the audit: what does the simulator's central flag contribute?
             "B1_forest_central": ["logM", "central"],
             "QRF_C_nocentral": [n for n in ev.FEATURES["C"] if n != "central"],
             "QRF_C_shuffled": ["logM"] + ["perm_" + n for n in ev.FEATURES["C"][1:]]}
    models = ev.roster(ev.FEATURES["O1"], extra)
    cells = {}
    for source in args.sources:
        for horizon in args.horizons or PROTOCOL["horizons_gyr"]:
            if horizon not in samples["IllustrisTNG"][0][source]["horizons"]:
                cells.setdefault(str(source), {})[str(horizon)] = {"status": "unsupported epoch"}
                continue
            start = time.time()
            scores, meta, info = ev.run_cell(samples["IllustrisTNG"], samples, plan, source, horizon, models,
                                             seed=PROTOCOL["seed"], jobs=args.jobs)
            scores = transferable(scores)
            entry = {suite: cell_table(scores[suite], meta[suite], multipliers,
                                       transfer=suite != PROTOCOL["train_suite"]) for suite in scores}
            for suite in entry:
                part = entry[suite]["models"]
                extra_contrasts = {"common_features": ("QRF_C", "B1_forest"), "invariants": ("QRF_INV", "B1_forest"),
                                   "invariants_vs_common": ("QRF_INV", "QRF_C"), "privileged": ("QRF_O0", "QRF"),
                                   "shuffled_control": ("QRF_shuffled", "B1_forest"),
                                   "shuffled_control_common": ("QRF_C_shuffled", "B1_forest"),
                                   "information_vs_mass_central": (entry[suite]["proposed_model"],
                                                                   "B1_forest_central"),
                                   "common_without_central": ("QRF_C_nocentral", "BEST_mass_epoch")}
                for label, (a, b) in extra_contrasts.items():
                    if a in part and b in part:
                        entry[suite]["contrasts"][label] = ev.gain(scores[suite][a]["crps"], scores[suite][b]["crps"],
                                                                   meta[suite]["box"].astype(int), multipliers)
                entry[suite]["support"] = support(samples[suite], source, horizon)
            entry["selection"] = [{k: f[k] for k in ("chosen", "best", "n_train", "n_validation", "n_calibration")}
                                  for f in info]
            cells.setdefault(str(source), {})[str(horizon)] = entry
            keep_raw(args.raw, f"main_{source}_{horizon}", scores, meta)
            print(f"source {source} horizon {horizon}: {time.time() - start:.0f}s", flush=True)
    horizons = {}
    for source, by_h in cells.items():
        for suite in samples:
            table = {h: c[suite] for h, c in by_h.items() if suite in c}
            names = PROTOCOL["contrasts" if suite == PROTOCOL["train_suite"] else "transfer_contrasts"]
            horizons[f"{source}/{suite}"] = {name: operational_horizon(table, args.horizons or PROTOCOL["horizons_gyr"],
                                                                       name)
                                             for name in names}
    return {"cells": cells, "operational_horizons": horizons}


def stage_within(args, samples):
    """Exploratory: skill available inside SIMBA and ASTRID when each is trained on itself."""
    plan, multipliers, out = ev.fold_plan(PROTOCOL["seed"]), draws(), {}
    # Common features only: SIMBA band photometry is not meaningful.
    models = ev.roster(ev.FEATURES["C"], {"QRF_INV": ev.FEATURES["INV"]})
    for suite in PROTOCOL["transfer_suites"]:
        for source in SOURCES[:2]:
            for horizon in PROTOCOL["horizons_gyr"]:
                if horizon not in samples[suite][0][source]["horizons"]:
                    continue
                scores, meta, info = ev.run_cell(samples[suite], {suite: samples[suite]}, plan, source, horizon,
                                                 models, seed=PROTOCOL["seed"], jobs=args.jobs)
                cell = cell_table(scores[suite], meta[suite], multipliers)
                cell["support"] = support(samples[suite], source, horizon)
                out.setdefault(suite, {}).setdefault(str(source), {})[str(horizon)] = cell
                keep_raw(args.raw, f"within_{suite}_{source}_{horizon}", scores, meta)
                print(f"within {suite} {source} {horizon}", flush=True)
    return {"cells": out}


def stage_regimes(args, samples):
    """Exploratory: synthetic observation operators on the same galaxies, matched training."""
    plan, multipliers = ev.fold_plan(PROTOCOL["seed"]), draws()
    source, tng, out = PROTOCOL["primary_source_file"], samples["IllustrisTNG"], {}
    models = {k: v for k, v in ev.roster(ev.FEATURES["O1"]).items() if k in REDUCED}
    models["B1_forest_central"] = ["logM", "central"]
    for horizon in args.horizons or (2, 1, 5, "z0"):
        reference, cells = None, {}
        variants = [(r, {}) for r in degrade.REGIMES]
        variants += [(r, {"correct": True}) for r in ("noise_mass", "O2")] + [("O2", {"select": True})]
        for regime, options in variants:
            label = regime + ("|corrected" if options.get("correct") else "") + ("|selected" if options.get("select") else "")
            scores, meta, _ = ev.run_cell(tng, {"IllustrisTNG": tng}, plan, source, horizon, models,
                                          regime=regime, seed=PROTOCOL["seed"], jobs=args.jobs, **options)
            s, m = scores["IllustrisTNG"], meta["IllustrisTNG"]
            box = m["box"].astype(int)
            cell = cell_table(s, m, multipliers, subgroups=False)
            cell["contrasts"]["information_vs_mass_central"] = ev.gain(
                s["QRF"]["crps"], s["B1_forest_central"]["crps"], box, multipliers)
            if regime == "O1":
                reference = (s, m)
            if not options.get("select"):
                if not np.array_equal(m["root"], reference[1]["root"]):
                    raise RuntimeError("regimes must share the same objects")
                cell["loss_vs_O1"] = {name: ev.gain(s[name]["crps"], reference[0][name]["crps"], box, multipliers)
                                      for name in ("QRF", "B1_persist", "BEST_mass_epoch")}
            if options.get("correct"):
                cell["emission_mass_rmse"] = {"measured": float(np.sqrt(m["rmse_before"].mean())),
                                              "corrected": float(np.sqrt(m["rmse_after"].mean()))}
                cell["forecast_change_from_correction"] = {
                    name: ev.gain(s[name]["crps"], cells[regime]["_crps"][name], box, multipliers)
                    for name in ("QRF", "B1_persist", "B3_mainseq")}
            elif not options.get("select"):
                cell["_crps"] = {name: s[name]["crps"] for name in ("QRF", "B1_persist", "B3_mainseq")}
            cells[label] = cell
            print(f"regimes h={horizon} {label}", flush=True)
        for cell in cells.values():
            cell.pop("_crps", None)
        out[str(horizon)] = cells
    return {"source": source, "cells": out}


def stage_minimal(args, samples):
    """Exploratory: add one group to mass, and drop one group from the full set."""
    plan, multipliers = ev.fold_plan(PROTOCOL["seed"]), draws()
    source, tng, out = PROTOCOL["primary_source_file"], samples["IllustrisTNG"], {}
    full = ev.FEATURES["O1"]
    models = {"QRF": full, "B1_forest": ["logM"]}
    for group, names in GROUPS.items():
        models["add_" + group] = ["logM", *names]
        models["drop_" + group] = [n for n in full if n not in names]
    for horizon in (1, 2, 5, "z0"):
        scores, meta, _ = ev.run_cell(tng, {"IllustrisTNG": tng}, plan, source, horizon, models,
                                      seed=PROTOCOL["seed"], jobs=args.jobs)
        s, box = scores["IllustrisTNG"], meta["IllustrisTNG"]["box"].astype(int)
        cell = {}
        for name in models:
            versus_full = ev.gain(s[name]["crps"], s["QRF"]["crps"], box, multipliers)
            boxes = multipliers.shape[1]
            a = multipliers @ np.bincount(box, weights=s[name]["crps"], minlength=boxes)
            b = multipliers @ np.bincount(box, weights=s["QRF"]["crps"], minlength=boxes)
            upper = float(np.quantile(a / b, 0.95))
            cell[name] = {"crps": float(s[name]["crps"].mean()), "coverage90": float(s[name]["in90"].mean()),
                          "gain_over_mass_only": ev.gain(s[name]["crps"], s["B1_forest"]["crps"], box, multipliers),
                          "crps_ratio_to_full_upper95": upper, "noninferior_2pct": bool(upper <= 1.02),
                          "change_vs_full": versus_full["gain"]}
        out[str(horizon)] = cell
        print(f"minimal h={horizon}", flush=True)
    return {"source": source, "cells": out}


def stage_sfr(args, samples):
    plan, multipliers = ev.fold_plan(PROTOCOL["seed"]), draws()
    models = {k: v for k, v in ev.roster(ev.FEATURES["O1"], {"QRF_C": ev.FEATURES["C"]}).items()
              if k not in ("B3_mainseq", "B3_sfr")}
    out = {}
    for source in SOURCES[:2]:
        for horizon in PROTOCOL["horizons_gyr"]:
            if horizon not in samples["IllustrisTNG"][0][source]["horizons"]:
                continue
            scores, meta, _ = ev.run_cell(samples["IllustrisTNG"], samples, plan, source, horizon, models,
                                          seed=PROTOCOL["seed"], jobs=args.jobs, target="sfr")
            scores = transferable(scores)
            out.setdefault(str(source), {})[str(horizon)] = {
                suite: cell_table(scores[suite], meta[suite], multipliers, subgroups=False,
                                  transfer=suite != PROTOCOL["train_suite"]) for suite in scores}
            keep_raw(args.raw, f"sfr_{source}_{horizon}", scores, meta)
            print(f"sfr {source} {horizon}", flush=True)
    return {"target": "log10(1 + SFR / Msun/yr)", "cells": out}


def fate_probabilities(train, validation, test, features, seed, jobs):
    """Forest class probabilities with leaf size chosen by validation log loss."""
    x = ev.matrix(train, features)
    best = None
    for leaf in (5, 20, 50):
        model = fc.fit_classifier(x, train["fate"], leaf, seed, jobs)

        def predict(part, model=model):
            p = np.zeros((len(part["fate"]), 3))
            p[:, model.classes_.astype(int)] = model.predict_proba(ev.matrix(part, features))
            return p
        loss = fc.brier_log(predict(validation), validation["fate"])[1].mean()
        if best is None or loss < best[0]:
            best = (loss, predict)
    return best[1](test)


def stage_fate(args, samples):
    """Probability of continuing, merging or becoming unresolved."""
    plan, multipliers = ev.fold_plan(PROTOCOL["seed"]), draws()
    features = {"mass_only": ["logM"], "mass_central": ["logM", "central"], "O1": ev.FEATURES["O1"],
                "C": ev.FEATURES["C"]}
    out = {}
    for source in SOURCES[:2]:
        for horizon in PROTOCOL["horizons_gyr"]:
            if horizon not in samples["IllustrisTNG"][0][source]["horizons"]:
                continue
            store = {}
            for fold in plan:
                parts = {r: ev.gather(samples["IllustrisTNG"], fold[r], source, horizon, seed=PROTOCOL["seed"],
                                      resolved=False) for r in ("train", "validation")}
                base = np.bincount(parts["train"]["fate"], minlength=3) / len(parts["train"]["fate"])
                for suite in samples:
                    test = ev.gather(samples[suite], fold["test"], source, horizon, seed=PROTOCOL["seed"],
                                     resolved=False)
                    probabilities = {"base_rate": np.tile(base, (len(test["fate"]), 1))}
                    for name, names in features.items():
                        probabilities[name] = fate_probabilities(parts["train"], parts["validation"], test, names,
                                                                 PROTOCOL["seed"], args.jobs)
                    bucket = store.setdefault(suite, {"fate": [], "box": []})
                    bucket["fate"].append(test["fate"])
                    bucket["box"].append(test["box"])
                    for name, p in probabilities.items():
                        bucket.setdefault(name, []).append(p)
            cell = {}
            for suite, bucket in store.items():
                fate, box = np.concatenate(bucket["fate"]), np.concatenate(bucket["box"]).astype(int)
                p = {k: np.concatenate(bucket[k]) for k in ("base_rate", *features)}
                losses = {k: fc.brier_log(v, fate) for k, v in p.items()}
                entry = {"n": int(len(fate)), "frequency": (np.bincount(fate, minlength=3) / len(fate)).tolist()}
                for name in p:
                    entry[name] = {"brier": float(losses[name][0].mean()), "log_loss": float(losses[name][1].mean())}
                chosen = "O1" if suite == PROTOCOL["train_suite"] else "C"
                entry["forecast_model"] = chosen
                entry["vs_mass_only_brier"] = ev.gain(losses[chosen][0], losses["mass_only"][0], box, multipliers)
                entry["vs_mass_central_brier"] = ev.gain(losses[chosen][0], losses["mass_central"][0], box,
                                                         multipliers)
                merged, edges = p[chosen][:, 1], np.linspace(0, 1, 6)
                entry["merge_reliability"] = [
                    {"bin": [round(float(a), 2), round(float(b), 2)], "n": int(inside.sum()),
                     "forecast": float(merged[inside].mean()), "observed": float(np.mean(fate[inside] == 1))}
                    for a, b in zip(edges[:-1], edges[1:])
                    if (inside := (merged >= a) & (merged < b + (b == 1))).sum()]
                cell[suite] = entry
            out.setdefault(str(source), {})[str(horizon)] = cell
            print(f"fate {source} {horizon}", flush=True)
    return {"classes": list(camels.FATES), "cells": out}


def synthetic_run(args):
    """End-to-end software controls on toy trees; no galaxy evidence."""
    out = {}
    for label, signal in (("positive_control", 0.25), ("no_signal_control", 0.0)):
        samples = synthetic.toy_samples(11, (1,), signal=signal, merged=0.0, lost=0.05)
        scores, meta, _ = ev.run_cell(samples, {"toy": samples}, ev.fold_plan(PROTOCOL["seed"]), 44, 1,
                                      {"B1_knn": ["logM"], "QRF": ["logM", "logSFR"]}, jobs=args.jobs)
        out[label] = ev.gain(scores["toy"]["QRF"]["crps"], scores["toy"]["B1_knn"]["crps"],
                             meta["toy"]["box"].astype(int), draws())
    out["expected"] = {"positive_control": "gain > 0.4", "no_signal_control": "|gain| < 0.05"}
    out["passed"] = out["positive_control"]["gain"] > 0.4 and abs(out["no_signal_control"]["gain"]) < 0.05
    print(json.dumps(out, indent=1))
    save("synthetic", dict(out), time.time())
    return 0 if out["passed"] else 1


def main(argv=None):
    stages = {"main": stage_main, "within": stage_within, "regimes": stage_regimes, "fate": stage_fate,
              "sfr": stage_sfr, "minimal": stage_minimal}
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=["synthetic", "support", *stages])
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--raw", default=str(fetch.ROOT / "data" / "external" / "derived"))
    parser.add_argument("--suites", help="comma-separated subset including the training suite; for partial data")
    parser.add_argument("--sources", default=",".join(map(str, SOURCES)), help="source catalogue files (main stage)")
    parser.add_argument("--horizons", help="comma-separated horizons for main and regimes, e.g. 2,1")
    parser.add_argument("--tag", default="", help="suffix of the result file, so partial runs do not overwrite")
    parser.add_argument("--wide-grid", action="store_true", help="sensitivity: wider neighbour and leaf-size grids")
    args = parser.parse_args(argv)
    if args.stage == "synthetic":
        return synthetic_run(args)
    started = time.time()
    args.sources = [int(s) for s in args.sources.split(",")]
    args.horizons = [h if h == "z0" else float(h) if "." in h else int(h)
                     for h in args.horizons.split(",")] if args.horizons else None
    if args.wide_grid:
        fc.GRID.update({"forest": (5, 20, 50, 100, 200, 400), "knn": (25, 50, 100, 200, 400, 800)})
    suites = ["IllustrisTNG"] if args.stage in ("regimes", "minimal") else ["IllustrisTNG", "SIMBA", "Astrid"]
    if args.suites:
        suites = [s for s in suites if s in args.suites.split(",")]
    samples = {suite: load(suite) for suite in suites}
    if args.stage == "support":
        table = {suite: {str(s): {str(h): support(samples[suite], s, h) for h in samples[suite][0][s]["horizons"]}
                         for s in SOURCES} for suite in suites}
        save("support", {"cells": table}, started)
        return 0
    save(args.stage + args.tag,
         {"suites": suites, "grid": fc.GRID, **stages[args.stage](args, samples)}, started, args.raw)
    return 0


if __name__ == "__main__":
    sys.exit(main())
