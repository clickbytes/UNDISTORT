# Predictive information benchmark — draft protocol

See I-0001. No fit or result has been produced. Numeric thresholds are proposed conventions to be reviewed before seeing outcome data. Freeze actual dataset release, fields, cohort, evaluation strata, seeds, estimators and any threshold amendments in an independent pre-result commit after the feasibility gate.

## Estimand and physical model

Let t_e be cosmic emission time; t_f >= t_e is a chosen later FLRW time slice. For fixed standard cosmology, lookback is the integral of 1/[(1+z) H(z)] over redshift. Propagate redshift and cosmology uncertainties. No causal signal from t_f is available when t_f is beyond the observed emission epoch.

Let X_e be physical state at t_e, O the observed vector, N observer/propagation/selection variables, M the assumed evolution model, F a declared descendant-fate label and Y_f a later target. The observation model is p(O | X_e,N); the evolution kernel is p(Y_f,F | X_e,M). A forecast integrates over p(X_e,N,M | O, selection) with unknown external future events marginalized rather than fitted to the actual trajectory. This is a conceptual factorization; if N and future evolution share causes, retain their dependence in the kernel. A meaningful prediction is a distribution with uncertainty and provenance, not one image.

Selective inclusion changes the estimand; report the selected population, missingness, and support. Do not infer an unobserved individual's exact current state. At z=0 a model output is a scenario on the chosen cosmic time slice. Extended light cones and lens delays can require several emission times.

## Data

Primary candidate: IllustrisTNG catalogue + merger tree across multiple snapshots (TNG100/300 or supported volumes; confirm access and resolution). External candidates CAMELS TNG/SIMBA/ASTRID, EAGLE or Astrid, subject to accessible tree labels, matched fields and adequate support. Official starting points:
- https://www.tng-project.org/data/docs/
- https://camels.readthedocs.io/
- https://www.tng-project.org/data/docs/specifications/

Do not assert that a candidate supplies all needed fields; confirm first. If only one family accessible, report within-model results and leave transfer open. Existing ASAP inputs are development context, never a new independent test just by copying. Reserve no shared development volume as confirmatory. Record URLs/releases, snapshots and physical units, h factors, mass definitions, field version, selection, unique identities, tree convention, SHA-256, license and download/acquisition status. Never commit raw third-party data if rights or size prohibit it.

Targets (in order): log10 stellar mass in solar masses; log10(1+SFR / [solar mass yr^-1]) or prespecified censor-aware sSFR; fate (survives/merges/disrupts/unresolved). Initial primary target stellar mass; other targets secondary until preregistered. Gas-phase metallicity, gas fraction, size and kinematic/morphology descriptors follow only after data gate; define all apertures/calibrations. Mass and SFR predictions conditional on resolved descendant must be labelled and accompanied by fate coverage.

Descendant identity: map each source subhalo through a fixed tree to its main descendant; many ancestors may converge. Track central/satellite, mergers, disruptions and missing labels, and provide conditional target results alongside a fate classifier. Unknown label is not a confirmed disruption. Do not select on future survival for a general-population claim. Keep all related lineages/ancestors within the same split; partition by volume where possible. Assign common descendants as a group before splits, but future grouping metadata is never a feature. Verify no galaxy or correlated merger-family group crosses training/work/test splits. Group rather than row resampling. Use z and source mass/class only as available at emission; no future halo history, merger times, descendant ID, future labels or fitted whole-dataset transforms.

Time: target horizons 0.5, 1, 2, 5, 8 Gyr (10 Gyr optional if supported); separate z=0 predictions. Match nearest out-of-sample later snapshot within min(0.25 Gyr, 20% of target horizon) or mark unsupported. Use actual delta-t; do not interpolate targets from future snapshots in the feature set. Stratify by source redshift, input mass, central/satellite and SFR class defined at emission/observed data; predeclare bins on development set, preserve small/unsupported cells. Same cohort and common support for paired comparisons; record coverage differences.

## Input tiers and comparators

B0: training-only conditional population prior from source redshift/time and horizon.
B1: added source-epoch stellar mass estimate (for mass prediction, include persistence plus a fitted residual distribution); add class only if measured.
B2: training-only nearest-neighbor / regularized probabilistic estimator on the same permitted observed feature set.
B3: where feasible, main-sequence/gas-regulator or UniverseMachine-style baseline under identical information (no future halo track); if missing input, report unexecuted, not defeated.

Select strongest executable baseline on validation, separately by target and horizon, before test. Compare common support and compute budget. Proposed evolution model initially a transparent conditional regression, quantile or empirical distribution with calibration on development; no deep network or new simulator until baseline establishes need. Do not compare mere extra inputs with a weak algorithm and attribute the gain to a new law.

- O0: privileged simulation emission state (oracle features, no future information). Upper-information comparator only, not physically observable. A fitted oracle need not empirically outperform all learners.
- O1: emission observable features in ideal/noiseless rendering.
- O2: matched realistic mock photospectra/photometry or catalogue quantities with dust, orientation, wavelength, aperture/PSF, sampling, noise, selection. Begin with documented simple mock; independently render later (e.g. existing SKIRT/iMaNGA/GalaxyGenius tools).
- O3: actual survey observables; forecast distributions only, since labels for the same distant galaxy at today's cosmic time cannot be directly validated.

First tabular pilot can use source stellar mass estimate as measured proxy with controlled error, but call it synthetic observation, not an actual instrument. Paired ablations use same source objects, same random draw seeds across shared channels, same fitting/calibration budgets. Compare Jitter, PSF, aperture, noise, wavelength, dust and selection as separate/joint regimes with correlated parameters and explicit missingness. No selection-on-descendant. Real data uses forward-selected samples, not unsupported extrapolation.

## Scores / candidate operational horizon

Continuous target: CRPS (proper distribution score; lower is better), normalized by a **training-only** scale; report median absolute error as secondary, interval widths, 50/90% interval coverage and PIT/rank reliability. Categorical fate: multiclass Brier, log loss with declared numerical floor and reliability; include base-rate baseline. State units, denominators and missing outcomes. Use paired score differences with lineage/spatial-block bootstrap, seed 20261228, >=2000 replicates; if too few independent volumes, label confidence conditional on available volumes, never claim cosmic variance coverage. Use family/volume-level contrasts separately.

Define gain G(h)=1 - CRPS_model(h)/CRPS_baseline(h), on same cohort and scale; if denominator zero or insufficient support, mark unavailable. Primary success for a target/horizon: G >= 0.05, 95% paired lower bound > 0, and empirical 90% interval coverage in [0.85,0.95]. Report full gain and uncertainty rather than binarizing; also report sharpness. These are engineering pilot thresholds to be frozen, not physical constants. For multiple secondary targets or strata, label exploratory or control false discovery by prespecified method. Test two adjacent supported horizons as one primary joint criterion. Minimum 200 eligible independent lineage groups per cell and adequate group/volume diversity; otherwise mark exploratory/unsupported. Do not manufacture support by duplicated orientations. Effective sample, selection fraction and count of resolved fates are required.

An operational horizon is the longest contiguous prefix of eligible horizon bins meeting success from the first supported bin; report interval from the last passing bin to next valid failing bin, censored beyond the grid, undefined if initial support absent. If the shortest supported point fails, report no demonstrated horizon within sampled range; do not call it physically zero. If bins are missing or skill returns later, report ragged curves and ambiguous horizon; no forced monotonic fit. Test positive skill with and without realistic observation channels. Differences between O0, O1, O2 are **empirical score differences**, not pure mutual information, entropy, or an exact additive error decomposition. They mix estimator limitations with information; no assertion of causal additive fractions.

Controls: lineage shuffle (negative control removing source-target association within strata), synthetic deterministic toy (positive control), permutation leakage test, missing-data and descendant merger fixtures, trivial calibrated prior, fit/transform split check. A failed control invalidates experiment; missing data is blocked. Baseline superiority, no gain, poor calibration, family failure and unsupported cells all remain visible.

## Blind transfer and secondary programmes

Hold out an entire simulation family, not just random rows. Freeze feature schema, transforms, model hyperparameters and calibration from training families; zero-fit target evaluation first. Adaptation, if used, is separate labelled experiment with new held-out split. Compare family discrepancy and resolution with matched selection; similar results across related simulators are not independent observation. For candidate physical descriptors test gas fraction, depletion-to-dynamical-time and specific growth/time ratios, normalized metallicity/yield only if defined and measured at source time. Compare to standard known relations, fit in development only, then ablate; do not call every stable predictor an invariant.

Define minimal measured subset as score noninferior to full O2 (proposed CRPS margin 2% of full score, confidence interval one-sided and same calibration/support), cost recorded, by horizon and target. Test with held-out data; report class failures and unavailable variables. For events forecast calibrated probabilities, not unique hidden past histories.

## Output contract

For each cell: data versions, source/target epoch, horizon tolerance, target/fate, split and seed, estimator/version, measurement regime, support denominator, baseline, score, gain, interval calibration, uncertainty bounds, eligibility reason. Save numeric tables and scripts; record exact commands, config and input checksum, resource receipt, code revision, and all failed attempts in iteration. Emit a scenario distribution only after validity checks; include interval/ensemble samples, conditional assumptions, alternate fates and model shift, not a hallucinated image. Later observations can check population distributions under matched selection; cannot verify individual remote now.
