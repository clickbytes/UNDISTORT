"""Tables and figures from analysis/results/*.json. Computes no new statistic.

    python analysis/report.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).resolve().parent / "results"
FIGURES = RESULTS / "figures"
SERIES = ("#257de0", "#f47230", "#00b894", "#f2a600")
SUITES = ("IllustrisTNG", "SIMBA", "Astrid")
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
LABELS = {"information": "Extra emission-time properties (vs best mass + epoch model)",
          "method": "Forest vs best other model on the same properties"}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "lines.linewidth": 2, "lines.markersize": 6, "savefig.dpi": 160, "figure.dpi": 100})


def read(name):
    path = RESULTS / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def fmt(value, digits=3):
    return "-" if value is None else f"{value:.{digits}f}"


def percent(g):
    if not g or g.get("gain") is None:
        return "-"
    return f"{100 * g['gain']:+.1f} [{100 * g['low']:+.1f}, {100 * g['high']:+.1f}]"


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def cells_of(result, source):
    """Supported (horizon key, cell) pairs of one source epoch, in grid order."""
    order = ["0.5", "1", "2", "5", "8", "z0"]
    by_h = result["cells"].get(str(source), {})
    return [(h, by_h[h]) for h in order if h in by_h and "status" not in by_h[h]]


def lead(cell, suite):
    return cell[suite]["support"]["dt_gyr"]


def figure_gain(main, source):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, contrast in zip(axes, ("information", "method")):
        for color, suite, shift in zip(SERIES, SUITES, (-0.08, 0.0, 0.08)):
            points = [(lead(c, suite) + shift, c[suite]["contrasts"][contrast])
                      for _, c in cells_of(main, source) if suite in c and contrast in c[suite]["contrasts"]]
            points = [(x, g) for x, g in points if g["gain"] is not None]
            if not points:
                continue
            x = [p[0] for p in points]
            y = [100 * g["gain"] for _, g in points]
            error = [[100 * (g["gain"] - g["low"]) for _, g in points],
                     [100 * (g["high"] - g["gain"]) for _, g in points]]
            ax.errorbar(x, y, yerr=error, color=color, marker="o", capsize=2, label=suite)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.axhline(5, color=MUTED, linewidth=1, linestyle=":")
        ax.set_title(LABELS[contrast], fontsize=9)
        ax.set_xlabel("lead time (Gyr)")
    axes[0].set_ylabel("CRPS gain (%), 95% volume bootstrap")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False)
    fig.text(0.99, 0.01, "dotted line: 5% usefulness threshold. SIMBA and Astrid: trained on TNG only.",
             ha="right", color=MUTED, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    fig.savefig(FIGURES / f"gain_source{source}.png")
    plt.close(fig)


def figure_coverage(main, source):
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.axhspan(85, 95, color=GRID, alpha=0.6, linewidth=0)
    ax.axhline(90, color=MUTED, linewidth=1)
    for color, suite in zip(SERIES, SUITES):
        points = [(lead(c, suite), 100 * c[suite]["models"][c[suite]["proposed_model"]]["in90"])
                  for _, c in cells_of(main, source) if suite in c]
        ax.plot(*zip(*points), color=color, marker="o", label=suite)
    ax.set_xlabel("lead time (Gyr)")
    ax.set_ylabel("coverage of the 90% interval (%)")
    ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout()
    fig.savefig(FIGURES / f"coverage_source{source}.png")
    plt.close(fig)


def figure_crps(main, source):
    names = (("B1_persist", "persistence"), ("B1_forest", "mass forest"), ("B3_mainseq", "main sequence"),
             ("QRF", "forest, all properties"))
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for color, (model, label) in zip(SERIES, names):
        points = [(lead(c, "IllustrisTNG"), c["IllustrisTNG"]["models"][model]["crps"])
                  for _, c in cells_of(main, source)]
        ax.plot(*zip(*points), color=color, marker="o", label=label)
    ax.set_xlabel("lead time (Gyr)")
    ax.set_ylabel("mean CRPS of log descendant mass (dex)")
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIGURES / f"crps_source{source}.png")
    plt.close(fig)


def figure_bars(values, title, xlabel, path):
    """One series of signed values with intervals, largest first."""
    values = sorted(values, key=lambda v: v[1]["gain"])
    fig, ax = plt.subplots(figsize=(7, 0.32 * len(values) + 1.2))
    y = range(len(values))
    ax.barh(list(y), [100 * g["gain"] for _, g in values], color=SERIES[0], height=0.62)
    ax.errorbar([100 * g["gain"] for _, g in values], list(y),
                xerr=[[100 * (g["gain"] - g["low"]) for _, g in values],
                      [100 * (g["high"] - g["gain"]) for _, g in values]],
                fmt="none", ecolor=INK, elinewidth=1, capsize=2)
    ax.set_yticks(list(y), [name for name, _ in values])
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.grid(axis="y", visible=False)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main_tables(main):
    out = ["## Descendant stellar mass: all supported cells\n",
           "CRPS in dex. Gains in per cent with a 95% interval from a paired bootstrap over volumes. "
           "SIMBA and Astrid are zero-fit transfer of TNG-trained models (common features only).\n"]
    rows = []
    for source in sorted(main["cells"], key=int):
        for horizon, cell in cells_of(main, source):
            for suite in SUITES:
                if suite not in cell:
                    continue
                c = cell[suite]
                model = c["proposed_model"]
                m = c["models"]
                rows.append([source, horizon, fmt(lead(cell, suite), 2), suite, c["n"], c["lineage_groups"],
                             fmt(c["merged_fraction"], 2), c["support"]["unresolved"],
                             fmt(m["B1_persist"]["crps"]), fmt(m["BEST_mass_epoch"]["crps"]),
                             fmt(m[model]["crps"]), fmt(m[model]["in50"], 2), fmt(m[model]["in90"], 2),
                             percent(c["contrasts"].get("information")),
                             percent(c["contrasts"].get("information_same_learner")),
                             percent(c["contrasts"].get("method"))])
    out.append(table(["source file", "horizon", "lead Gyr", "suite", "n", "lineages", "merged", "unresolved",
                      "CRPS persist", "CRPS mass+epoch", "CRPS forest", "cov50", "cov90",
                      "information gain", "info gain, same learner", "method gain"], rows))
    out.append("\n## Controls and descriptor contrasts, primary source\n")
    rows = []
    for horizon, cell in cells_of(main, 44):
        for suite in SUITES:
            c = cell.get(suite)
            if not c:
                continue
            rows.append([horizon, suite] + [percent(c["contrasts"].get(k)) for k in
                                            ("shuffled_control", "shuffled_control_common", "privileged",
                                             "invariants", "invariants_vs_common", "common_features",
                                             "information_vs_mass_central", "common_without_central")])
    out.append(table(["horizon", "suite", "shuffled control", "shuffled control, common", "privileged O0 vs O1",
                      "dimensionless vs mass", "dimensionless vs raw common", "raw common vs mass",
                      "information vs mass+central", "common without central vs mass+epoch"], rows))
    out.append("\n## Operational horizon under the registered pass rule\n")
    rows = [[key, name, v["last_passing"] if v["last_passing"] is not None else "undefined",
             v["first_failing"] or "-", "yes" if v["censored_beyond_grid"] else "no",
             "yes" if v["skill_returns_later"] else "no",
             ", ".join(f"{h}:{'pass' if f else 'fail'}" for h, f in v["pass_by_horizon"].items())]
            for key, by_name in main["operational_horizons"].items() for name, v in by_name.items()]
    out.append(table(["source/suite", "contrast", "last passing", "first failing", "right-censored",
                      "skill returns later", "by horizon"], rows))
    out.append("\n## Subgroups, primary source, horizons 1 and 2 Gyr\n")
    rows = []
    for horizon, cell in cells_of(main, 44):
        if horizon not in ("1", "2"):
            continue
        for suite in SUITES:
            for name, g in cell.get(suite, {}).get("subgroups", {}).items():
                rows.append([horizon, suite, name, g["n"], fmt(g.get("crps")), fmt(g.get("coverage90"), 2),
                             percent(g.get("gain"))])
    out.append(table(["horizon", "suite", "group", "n", "CRPS", "cov90", "information gain"], rows))
    return out


def fate_tables(fate):
    rows, reliability = [], []
    for source, by_h in fate["cells"].items():
        for horizon, cell in by_h.items():
            for suite, c in cell.items():
                chosen = c["forecast_model"]
                rows.append([source, horizon, suite, c["n"], "/".join(fmt(x, 2) for x in c["frequency"]),
                             fmt(c["base_rate"]["brier"]), fmt(c["mass_only"]["brier"]), fmt(c[chosen]["brier"]),
                             fmt(c[chosen]["log_loss"]), percent(c["vs_mass_only_brier"]),
                             fmt(c["mass_central"]["brier"]), percent(c["vs_mass_central_brier"])])
                if source == "44" and horizon in ("2", "z0"):
                    reliability += [[horizon, suite, f"{b['bin'][0]}-{b['bin'][1]}", b["n"], fmt(b["forecast"], 2),
                                     fmt(b["observed"], 2)] for b in c["merge_reliability"]]
    return ["## Fate: continuing / merged / unresolved\n",
            table(["source", "horizon", "suite", "n", "frequencies", "Brier base rate", "Brier mass", "Brier model",
                   "log loss model", "Brier gain vs mass", "Brier mass+central", "gain vs mass+central"], rows),
            "\n### Merger probability reliability\n",
            table(["horizon", "suite", "bin", "n", "mean forecast", "observed"], reliability)]


def sfr_tables(sfr):
    rows = []
    for source, by_h in sfr["cells"].items():
        for horizon, cell in by_h.items():
            for suite, c in cell.items():
                model = c["proposed_model"]
                rows.append([source, horizon, suite, c["n"], fmt(c["models"]["B1_persist"]["crps"]),
                             fmt(c["models"]["BEST_mass_epoch"]["crps"]), fmt(c["models"][model]["crps"]),
                             fmt(c["models"][model]["in90"], 2), percent(c["contrasts"].get("information"))])
    return ["## Secondary target: descendant log10(1 + SFR)\n",
            table(["source", "horizon", "suite", "n", "CRPS persist", "CRPS mass+epoch", "CRPS forest", "cov90",
                   "information gain"], rows)]


def regime_tables(regimes):
    rows = []
    for horizon, cells in regimes["cells"].items():
        for label, c in cells.items():
            loss = c.get("loss_vs_O1", {}).get("QRF")
            rmse = c.get("emission_mass_rmse")
            change = c.get("forecast_change_from_correction", {}).get("QRF")
            rows.append([horizon, label, c["n"], fmt(c["models"]["QRF"]["crps"]), fmt(c["models"]["QRF"]["in90"], 2),
                         percent(loss), percent(c["contrasts"].get("information")),
                         f"{rmse['measured']:.3f} -> {rmse['corrected']:.3f}" if rmse else "-", percent(change)])
    two = regimes["cells"].get("2", {})
    bars = [(label, c["loss_vs_O1"]["QRF"]) for label, c in two.items()
            if "loss_vs_O1" in c and label != "O1" and "|" not in label]
    if bars:
        figure_bars(bars, "Skill lost to each synthetic observation operator, 2 Gyr, TNG",
                    "CRPS gain relative to O1 (%); negative = worse", FIGURES / "regimes_2gyr.png")
    return ["## Synthetic observation operators, TNG (exploratory)\n",
            "Operators act on catalogue numbers. They are not an instrument model.\n",
            table(["horizon", "regime", "n", "CRPS forest", "cov90", "vs O1", "information gain",
                   "emission mass RMSE", "forecast change from correction"], rows)]


def minimal_tables(minimal):
    rows = []
    for horizon, cell in minimal["cells"].items():
        for name, c in cell.items():
            rows.append([horizon, name, fmt(c["crps"]), fmt(c["coverage90"], 2), percent(c["gain_over_mass_only"]),
                         fmt(c["crps_ratio_to_full_upper95"]), "yes" if c["noninferior_2pct"] else "no"])
    two = minimal["cells"].get("2", {})
    bars = [(name[4:], c["gain_over_mass_only"]) for name, c in two.items() if name.startswith("add_")]
    if bars:
        figure_bars(bars, "Value of one measurement group added to stellar mass, 2 Gyr, TNG",
                    "CRPS gain over the mass-only forest (%)", FIGURES / "features_2gyr.png")
    return ["## Measurement groups, TNG (exploratory)\n",
            table(["horizon", "model", "CRPS", "cov90", "gain over mass only", "CRPS ratio to full, upper 95%",
                   "within 2% of full"], rows)]


def within_tables(within):
    rows = []
    for suite, sources in within["cells"].items():
        for source, by_h in sources.items():
            for horizon, c in by_h.items():
                m = c["models"]
                rows.append([suite, source, horizon, c["n"], fmt(m["BEST_mass_epoch"]["crps"]),
                             fmt(m["QRF"]["crps"]), fmt(m["QRF"]["in90"], 2),
                             percent(c["contrasts"].get("information"))])
    return ["## Trained and tested inside one transfer suite (exploratory)\n",
            table(["suite", "source", "horizon", "n", "CRPS mass+epoch", "CRPS forest", "cov90",
                   "information gain"], rows)]


def own_suite_tables(within):
    rows = []
    for suite, by_h in within["cells"].items():
        for horizon, c in by_h.items():
            m, k = c["models"], c["contrasts"]
            rows.append([suite, horizon, c["n"], fmt(m["BEST_mass_epoch"]["crps"]), fmt(m["QRF"]["crps"]),
                         fmt(m["QRF"]["in90"], 2), percent(k.get("information")),
                         percent(k.get("information_vs_mass_central")), percent(k.get("common_without_central"))])
    return ["## Trained and tested inside SIMBA and ASTRID, source file 044 (exploratory)\n",
            "Common features, cross-fitted on each suite's own volumes.\n",
            table(["suite", "horizon", "n", "CRPS mass+epoch", "CRPS forest", "cov90", "information gain",
                   "vs mass+central", "without central"], rows)]


def central_table(main, own):
    rows = []
    sources = [("fitted on TNG" if s != "IllustrisTNG" else "within TNG", s, h, c[s])
               for h, c in main["cells"].get("44", {}).items() for s in ("IllustrisTNG", "SIMBA", "Astrid") if s in c]
    sources += [("own suite", s, h, c) for s, by_h in (own or {}).get("cells", {}).items() for h, c in by_h.items()]
    for how, suite, horizon, cell in sorted(sources, key=lambda r: (r[1], r[0])):
        groups = cell.get("subgroups", {})
        if "central" not in groups or "satellite" not in groups:
            continue
        rows.append([suite, how, horizon] + [v for g in ("central", "satellite") for v in
                    (groups[g]["n"], percent(groups[g].get("gain")), fmt(groups[g].get("coverage90"), 2))])
    return ["## Central and satellite galaxies, source file 044\n",
            "Gain of the forest against the best mass-and-epoch model inside each group.\n",
            table(["suite", "training", "horizon", "n central", "gain central", "cov90",
                   "n satellite", "gain satellite", "cov90"], rows)]


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    out = ["# Pilot result tables", "",
           "Generated by `python analysis/report.py` from the JSON files beside it. Development data only.", ""]
    result = read("main")
    extra = read("main_secondary")
    if result and extra:
        # Source epochs run separately; they never overlap the main file.
        result["cells"].update({k: v for k, v in extra["cells"].items() if k not in result["cells"]})
        result["operational_horizons"].update(
            {k: v for k, v in extra["operational_horizons"].items() if k not in result["operational_horizons"]})
    if result:
        out += main_tables(result)
        for source in (44, 60):
            if cells_of(result, source):
                figure_gain(result, source)
                figure_coverage(result, source)
                figure_crps(result, source)
    for name, build in (("fate", fate_tables), ("sfr", sfr_tables), ("regimes", regime_tables),
                        ("minimal", minimal_tables), ("within", within_tables),
                        ("within_primary", own_suite_tables)):
        stage = read(name)
        if stage:
            out += build(stage)
    if result:
        out += central_table(result, read("within_primary"))
    (RESULTS / "TABLES.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    print("wrote", RESULTS / "TABLES.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
