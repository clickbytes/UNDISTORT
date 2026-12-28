# Discovery assessment

State on 2026-12-28. Development data only (CAMELS CV, source z = 2, descendant stellar mass). Written by the same model family that ran the analysis, so it is not an independent review. Numbers: [TABLES.md](../analysis/results/TABLES.md).

**Bottom line: no established discovery.** One candidate is worth a confirmatory test (B: a forecast fitted on TNG does not carry to other simulation families although each is predictable from itself up to 5 Gyr). The rest is a replication with a sharper measurement, one mixed result and two ideas the pilot did not support.

## Scores

0 to 4, not averaged; ND is not determined. 0: none, or contradicted by the evidence. 1: weak (already done, one narrow condition). 2: moderate (one reproducible pilot, or partial support). 3: strong (several conditions or suites, or separates two explanations). 4: established (independently confirmed, or for feasibility runnable now on a workstation). Levels: replication, simulation-dependent candidate (holds only inside named simulations), exploratory.

| Direction | Originality | Scientific value | Evidence | Robustness | Feasibility | Level |
|---|---|---|---|---|---|---|
| A. Extra emission-time properties forecast descendant mass better than mass and epoch (C-0004, Q-0002) | 1: [precedents](PRIOR-ART.md) measured this | 1: confirms and calibrates a known effect | 2: reproducible, one family | 2: survives controls and wider grids; shrinks without `central`; fails in part on transfer | 4 | replication |
| B. A forecast fitted on TNG is miscalibrated on another simulation family (C-0008) | 2: not found for descendant lead-time curves | 3: separates missing information from a mapping that differs between simulations | 2: one reproducible pilot | 2: every lead for ASTRID, 1 and 2 Gyr for SIMBA; one source suite | 4 | simulation-dependent candidate |
| C. Dimensionless descriptors make the forecast transfer (C-0005, Q-0003) | 2 | 2 | 2 | 1: helps against mass alone on SIMBA, not on ASTRID up to 2 Gyr | 4 | exploratory, mixed |
| D. A finite forecast horizon in Gyr | 1: construction borrowed from weather forecasting | 1 | 1: right-censored in TNG | 1: depends on which baseline is used | 3 | not established |
| E. The forest is a better method than neighbours or ridge on the same inputs | 0 | 0 | 2 | 0: at least 5 per cent only at 1 Gyr | 4 | not supported |

## Card A: information in extra properties

- **Claim.** In CAMELS IllustrisTNG volumes not used for fitting, ten emission-time properties give a lower CRPS for log10 descendant stellar mass than the best mass-and-epoch model, at every lead from 0.5 Gyr to z = 0.
- **Effect.** 25.3 per cent [23.7, 26.7] at 1 Gyr and 23.7 [22.2, 25.1] at 2 Gyr; 14.2 [13.0, 15.4] at z = 0. 90 per cent intervals cover 90 to 92 per cent. About 7,600 galaxies in 4,370 lineages, 27 volumes.
- **Rival explanation.** The gain is halo bookkeeping. `central` marks satellites, which merge far more often, and the baseline lacks it. Against mass plus `central` the gain is 15.4 per cent at 1 Gyr, 9.5 at 2 Gyr and 3.1 at z = 0. Without `central` the forest still beats mass and epoch by 21.2, 16.1 and 7.7 per cent.
- **Refutation attempts.** Shuffled extra properties give under 1 per cent. Wider baseline grids change nothing material. A second implementation agrees within 0.2 points.
- **Closest work.** Torrey et al. 2015, section 5.2 (S-0014): about 20 per cent less scatter from extra properties. Gao et al. 2025 (S-0015): environment reduces scatter.
- **Difference.** Per-galaxy predictive distributions, proper score, calibration and a lead-time curve. That is a measurement refinement.
- **Biggest weakness.** One code, one resolution, noiseless catalogue values, phases already seen in ASAP.
- **Validity.** M* at least 1e9 Msun at z = 2, the CAMELS volume and resolution.

## Card B: transfer between simulation families

- **Claim.** A quantile forest fitted on TNG and applied without adaptation is overconfident on ASTRID at every lead and on SIMBA at 1 and 2 Gyr. TNG was the only source suite. Framed after the transfer results were seen.
- **Effect.** ASTRID: gain against mass and epoch -9.8 per cent at 0.5 Gyr and -1.9 at 1 Gyr, 90 per cent intervals covering 55 to 81 per cent; the mass-only forecast covers 85 to 91 per cent. SIMBA: -1.3, 16.9 and 17.0 per cent at 0.5, 1, 2 Gyr with coverage 93, 81 and 81 (mass-only 87, 85, 83); from 5 Gyr it covers 86 to 90 and passes.
- **Central galaxies.** The strongest objection to reading the aggregate numbers as transfer of skill: for centrals the transferred forest is worse than mass and epoch in SIMBA at every lead (61 per cent at 0.5 Gyr, 11 at 1, about 4 later) and in ASTRID up to 2 Gyr (38, 23, 7). The positive totals come from satellites, which the baseline cannot identify. This is not because centrals there are unpredictable: each suite's own forest gains 13 to 37 per cent on its centrals at 0.5 to 5 Gyr, and within TNG both groups gain.
- **Rival explanations.** Different feature definitions or subgrid scales (SIMBA gas metallicity is 0.7 dex lower at log M 9 to 9.5); a different growth law (ASTRID median mass gain over 2 Gyr is 0.35 dex against 0.49). Both are descriptive medians.
- **Alternative excluded.** That SIMBA and ASTRID simply hold less information: trained on themselves (0.5 to 5 Gyr) the forest beats mass and epoch by 40.6 to 20.5 per cent in SIMBA and 31.5 to 21.7 in ASTRID, with 90 to 92 per cent coverage. Without `central`: 38.0 to 12.5 and 29.9 to 10.8.
- **Closest work.** Cross-suite domain shift is reported for field-level cosmology and halo-mass inference (see PRIOR-ART); no descendant forecast transfer was found in these searches.
- **Biggest weakness.** Shared phases, one resolution, one source epoch; adaptation was not tried.
- **Cheapest next test.** Recalibrate with a few target-suite volumes on a fresh split.

## Negative results with their ranges

- **Dimensionless ratios.** Inside TNG they lose 9 to 14 per cent against the raw common features, while still beating mass alone. On zero-fit transfer against the mass-only forest they gain 3 to 16 per cent on SIMBA at every lead, and on ASTRID lose 0 to 3 per cent up to 2 Gyr and gain 3 to 5 per cent after. Against the raw common features they help at 0.5 Gyr (17 per cent SIMBA, 8 per cent ASTRID) and hurt at 1 Gyr and later. No uniform transfer advantage of this set is shown; other descriptors were not tried.
- **Merger forecasts.** Fate is predictable and the gain over mass alone transfers (30 to 42 per cent at 2 Gyr), but a forecast from mass and `central` only matches or beats the transferred full forecast. This is the known fact that satellites merge. Within TNG extra properties add 20 per cent over mass plus `central` at 0.5 Gyr and under 2 from 5 Gyr.
- **Horizon.** No first failure appears up to z = 0 in TNG under the registered rule, so no horizon in Gyr is claimed.

## Variants tried

For mass, per cell: 5 mass-and-epoch models, 3 same-input comparators (one of them constant star formation), 5 forest variants and, added after the audit, 3 more. 6 leads, 3 suites. Added after seeing preliminary TNG numbers: the mass-plus-`central` baseline, the forest without `central`, a common-feature shuffle and wider grids. Added after seeing the transfer failure: within-suite training, the shift table and claim C-0008. Added after seeing the fate results: the mass-plus-`central` fate comparator. None of these changes a registered contrast. No multiplicity correction: treat every number outside the registered contrasts as exploratory.
