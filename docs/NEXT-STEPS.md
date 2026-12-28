# Next steps and resume state

Updated as the work goes. Last update: 2026-12-28, about 22:30, while runs were still in progress.

## Where the study stands

Numbers below are preliminary until `analysis/results/TABLES.md` and the I-0001 Result section are written. All use development data (CAMELS CV); no confirmatory set was opened.

- **TNG, source z = 2, 1 and 2 Gyr.** Adding emission-time properties to mass and epoch lowers CRPS by about 25 and 24 per cent (registered contrast). A second implementation by the same model family agrees within 0.2 points (`analysis/results/verify_primary.json`).
- **Part of that gain is a simulator label.** Against mass plus the `central` flag the gain is about 15 and 9 per cent; the forest without `central` beats mass and epoch by about 21 and 16 per cent (`analysis/results/main_widegrid.json`). This addition was made after a partial look.
- **Zero-fit transfer from TNG mostly fails or degrades** (first cells, 0.5 to 2 Gyr): ASTRID loses to mass alone at 0.5 and 1 Gyr with 55 to 61 per cent coverage of nominal 90 per cent intervals; SIMBA gains about 17 per cent at 1 and 2 Gyr, none at 0.5 Gyr, with coverage near 81 per cent.
- **Two different shifts** (`analysis/results/shift.json`): SIMBA inputs differ from TNG (gas metallicity lower by 0.7 dex, sizes by 0.27 dex); ASTRID inputs are close but mass growth over 2 Gyr is slower (median 0.35 against 0.49 dex).

## Running or queued

| Job | Output | Command |
|---|---|---|
| Transfer, source file 044 | `analysis/results/main.json` | `python analysis/pilot.py main --sources 44` |
| Within-suite training, SIMBA and ASTRID | `within_primary.json` | `python analysis/within_primary.py` |
| Observation regimes 2 Gyr, feature groups, fate | `regimes.json`, `minimal.json`, `fate.json` | `python analysis/pilot.py regimes --horizons 2`, `minimal`, `fate` |

Dropped for time: transfer for source file 060, SFR target, source files 032 and 072, regimes at other horizons.

## Reproduce

See [analysis/README.md](../analysis/README.md). Data: `python analysis/fetch.py --suite IllustrisTNG|SIMBA|Astrid` (about 6 GB, checksums in `data/inputs.tsv`). Runs go through `python research.py resources run -- <command>`.

## Waiting on the author

T-0005 thresholds and release boundary; T-0006 which confirmatory data to use; T-0008 how version/0.1 reached main.

## Next three tests, by chance of changing a decision per cost

1. Within-suite training (queued): separates "information does not transfer" from "no information there". Minutes of compute.
2. A small calibration set from the target suite, on a fresh split: does a few volumes of adaptation restore coverage? Under an hour.
3. Confirmation on the three phase-independent TNG L50 volumes, only after T-0006 is decided and the rule is committed.
