# Next steps and resume state

Last update: 2026-12-28, after the last run of the session.

## Where the study stands

Source z = 2 (catalogue file 044), target descendant stellar mass. Full tables: [TABLES.md](../analysis/results/TABLES.md); figures in `analysis/results/figures/`. All on development data (CAMELS CV); no confirmatory set was opened.

- **TNG, held-out volumes.** Extra emission-time properties lower CRPS against the best mass-and-epoch model by 26 per cent at 0.5 Gyr falling to 14 per cent at z = 0, with 90 per cent intervals covering 90 to 92 per cent. The horizon is right-censored: it passes at every supported lead. A second same-model implementation agrees at 1 and 2 Gyr within 0.2 points.
- **Without the simulator's `central` flag** the gain over mass and epoch is 24.5, 21, 16, 10, 8 and 8 per cent (added after a partial look). Against mass plus `central` it is below 5 per cent from 5 Gyr on.
- **Zero-fit transfer fails in part.** SIMBA: fails the pass rule at 0.5 to 2 Gyr, passes at 5 Gyr, 8 Gyr and z = 0. ASTRID: fails at every lead, with 55 to 81 per cent coverage of nominal 90 per cent intervals.
- **The information is there in every suite.** Trained on themselves, SIMBA and ASTRID give 21 to 41 per cent gain over mass and epoch with calibrated intervals (`within_primary.json`). The fitted mapping, not the information, fails to transfer; for central galaxies the transferred forecast is worse than mass alone.
- **Which measurement adds most to stellar mass, TNG.** At 1 Gyr size and velocity dispersion (15.8 per cent; `central` 12.0); at 2 Gyr `central` (16.1; size and dispersion 12.7); colours and gas mass least (4.5 and 4.8 at 2 Gyr). Observing cost was not quantified: size needs resolved imaging, dispersion needs spectroscopy, and the observable counterpart of `central` is a noisy group membership from a redshift survey, so its value here is an upper limit of unknown looseness.
- **Synthetic observation operators, 2 Gyr.** The full set costs 16 per cent in CRPS; the information gain falls from 23.7 to 20.3 per cent. Halving the emission-mass error by correction improves the forecast by 0.5 per cent.
- **Fate.** Mergers are predictable and this transfers, but mass plus `central` explains all of the transferable part. Within TNG the other properties add 20, 15 and 6 per cent at 0.5, 1 and 2 Gyr.
- **Method.** The forest beats the best other model on the same properties by 5 per cent or more only at 1 Gyr (5.8 per cent).

## Not run

Descendant mass at source files 060, 032 and 072; the SFR target; observation operators at leads other than 2 Gyr; UniverseMachine and a gas-regulator model. Nothing is running or queued.

## Reproduce

See [analysis/README.md](../analysis/README.md). Data: `python analysis/fetch.py --suite IllustrisTNG|SIMBA|Astrid` (about 6 GB, checksums in `data/inputs.tsv`). Runs go through `python research.py resources run -- <command>`.

## Waiting on the author

T-0005 thresholds and release boundary; T-0006 which confirmatory data to use; T-0008 how version/0.1 reached main.

## Next three tests, by chance of changing a decision per cost

1. Adaptation on a fresh split: recalibrate the TNG-trained forecast with a few volumes of SIMBA or ASTRID and measure whether coverage and gain return. Under an hour. If they do, the limitation is calibration only and candidate B weakens.
2. Repeat the within-suite and transfer comparison at source files 060 and 072. About two hours. Tests whether B is special to z = 2.
3. Confirmation on the three phase-independent TNG L50 volumes, only after T-0006 is decided and the rule is committed. Needs a download of tens of gigabytes.
