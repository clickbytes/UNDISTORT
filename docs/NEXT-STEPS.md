# Next steps and resume state

Updated as the work goes. Last update: 2026-12-28, about 22:30, while runs were still in progress.

## Where the study stands

Source z = 2 (catalogue file 044), target descendant stellar mass. Full tables: [TABLES.md](../analysis/results/TABLES.md); figures in `analysis/results/figures/`. All on development data (CAMELS CV); no confirmatory set was opened.

- **TNG, held-out volumes.** Extra emission-time properties lower CRPS against the best mass-and-epoch model by 26 per cent at 0.5 Gyr falling to 14 per cent at z = 0, with 90 per cent intervals covering 90 to 92 per cent. The horizon is right-censored: it passes at every supported lead. A second same-model implementation agrees at 1 and 2 Gyr within 0.2 points.
- **Without the simulator's `central` flag** the gain over mass and epoch is 24.5, 21, 16, 10, 8 and 8 per cent (added after a partial look). Against mass plus `central` it is below 5 per cent from 5 Gyr on.
- **Zero-fit transfer fails in part.** SIMBA: fails the pass rule at 0.5 to 2 Gyr, passes at 5 Gyr, 8 Gyr and z = 0. ASTRID: fails at every lead, with 55 to 81 per cent coverage of nominal 90 per cent intervals.
- **Method.** The forest beats the best other model on the same properties by 5 per cent or more only at 1 Gyr (5.8 per cent).

## Running or queued

| Job | Output |
|---|---|
| Within-suite training, SIMBA and ASTRID (`python analysis/within_primary.py`) | `within_primary.json` |
| Observation regimes at 2 Gyr, feature groups, fate (`python analysis/pilot.py regimes --horizons 2`, `minimal`, `fate`) | `regimes.json`, `minimal.json`, `fate.json` |

Dropped for time: source files 060, 032 and 072 with transfer, SFR target, regimes at other horizons.

## Reproduce

See [analysis/README.md](../analysis/README.md). Data: `python analysis/fetch.py --suite IllustrisTNG|SIMBA|Astrid` (about 6 GB, checksums in `data/inputs.tsv`). Runs go through `python research.py resources run -- <command>`.

## Waiting on the author

T-0005 thresholds and release boundary; T-0006 which confirmatory data to use; T-0008 how version/0.1 reached main.

## Next three tests, by chance of changing a decision per cost

1. Within-suite training (queued): separates "information does not transfer" from "no information there". Minutes of compute.
2. A small calibration set from the target suite, on a fresh split: does a few volumes of adaptation restore coverage? Under an hour.
3. Confirmation on the three phase-independent TNG L50 volumes, only after T-0006 is decided and the rule is committed.
