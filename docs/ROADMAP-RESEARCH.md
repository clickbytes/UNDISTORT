# UNDISTORT research roadmap

Research question: what can the observable past actually tell us about the later state of a galaxy?

This is a research compendium, not a new cosmological simulation, a telescope image editor or a claim to observe remote simultaneity. Use published tools and existing datasets. Proceed through the gates in order; record all outcomes, including negative and unavailable ones. The scores below are ordinal planning judgments, not probabilities, results or established originality.

| Track | Question / owner record | Innovation potential (1–5) | Discovery potential (1–5) | Feasibility (1–5) | Priority |
|---|---|---:|---:|---:|---|
| HORIZON | Q-0002: calibrated descendant forecast curves | 4 | 5 | 4 | P0 |
| DISTORTION | Q-0004: effect of observation on future-target skill | 4 | 5 | 4 | P0 |
| INVARIANTS | Q-0003: additional transferable descriptors | 4 | 5 | 3 | P0 |
| MINIMAL-STATE | Q-0005: feature sufficiency by horizon and cost | 3 | 4 | 4 | P1 |
| BRANCH | Q-0006: events, identity and stochastic divergence | 3 | 4 | 3 | P1 |
| CLOCK | Q-0007: independently observable chemical clocks | 3 | 4 | 2 | P1 |
| NOW | Q-0008: scenarios and population validation | 2 | 3 | 3 | P2 |
| OPTICS / rendering | established tools, not research claims by themselves | 1 | 1 | 4 | support |
| New cosmological simulation | out of scope unless necessity demonstrated | 1 | 2 | 1 | deferred |

## Experimental sequence

| Stage | Required output | Pass / stop rule |
|---|---|---|
| R00 | Full-text prior-art matrix; access, license, checksums; define exact task, cohort, split and time mapping | If the same question and evaluation already exist, reuse their result and narrow to a genuinely unanswered test. If data lack outcomes or provenance, stop. |
| R01 | Synthetic fixtures and deterministic leakage, missingness, merger and score tests | All tests pass; never evidence of nature. |
| R02 | First within-family retrospective forecast benchmark; baseline, oracle, observed tiers | I-0001 frozen before training; material skill plus calibration on held-out lineages, report nulls. |
| R03 | Blind family transfer; simulation discrepancy stress test | No target-family fitting; report abstentions, failure and adaptation separately. |
| R04 | Paired observation degradation: information loss versus horizon | Same targets and support; vary one operator and joint effects; independent rendering. |
| R05 | Physically motivated descriptors vs existing gas-regulator and main-sequence models | Baseline comparisons, ablations, multiplicity correction, blind family. |
| R06 | Minimal feature sets and acquisition cost | Prespecified noninferiority bounds, coverage by subgroup, independent holdout. |
| R07 | Event branches and descendant identities | Fate probability calibration, multiple tree definitions, no survivor-only conclusion. |
| R08 | Chemical clocks from ASAP / stellar population synthesis | Independent transfer only, selection and aperture checks, no unobserved isotope proxy. |
| R09 | Independent observation-domain checks | Synthetic vs real observables, selection matched; low-redshift population prediction only. |
| R10 | DFID integration, uncertainty maps and scenario visualizations | Explicit forecast not observation; multiple scenarios, calibration and provenance. |
| R11 | Reproduction / skeptical review | Independent scripts or reviewers, complete records, nulls and counterexamples, author release review. |

## Physical layers / factor registry

Each family is a potential effect or nuisance, not a mandatory parameter. Start with low-dimensional observed features. Promote a factor only after data availability, relevance and ablation justify it.

| Layer | Candidate factors |
|---|---|
| Cosmology and causal geometry | expansion history H(z), cosmological and peculiar redshift, gravitational shifts, lensing magnification/shear and time delays, luminosity/angular distance, surface-brightness dimming, light-cone width, cosmology uncertainty |
| Instrument and survey | telescope orbit/barycentric motion, pointing jitter, vibration, focus and PSF, throughput/filter bandpasses, spectral LSF/resolution, aperture and spatial sampling, exposure/background, read/photon noise, detector systematics, calibration, blending, masks, saturation, selection/completeness and redshift failures |
| Radiative transfer | orientation/inclination, extinction and scattering, dust geometry/emission, stellar populations and nebular emission, IGM absorption, AGN contamination, wavelength coverage, degeneracies and model discrepancy |
| Nuclear and atomic | isotope decay chains, initial abundances and replenishment, stellar nucleosynthesis/yields, ionization/recombination, line excitation, element ratios, metallicity calibrations, temperature/density, dust depletion; no assumption that elemental ratios measure individual radioactive isotopes |
| Stellar populations | IMF, age distribution, formation rate and history, stellar lifetimes, mass return, binaries, remnants, feedback, extinction, stochastic sampling, chemical mixing |
| Discrete events | mergers, tidal stripping, interactions, supernovae/hypernovae, AGB winds, neutron-star mergers, black-hole activity, bursts, quenching/rejuvenation; rates and distributions rather than inferred unique histories |
| Galaxy and halo dynamics | halo assembly and potential, angular momentum, rotation/dispersion, size/morphology, baryon fraction, gas accretion/cooling/heating/outflows/recycling, environment, ram-pressure stripping, tidal fields, magnetic/turbulent processes, feedback, subgrid and resolution |
| Inference | domain shift, missingness, censoring, selection, common evidence roots, tree identity, uncertainty in redshift, simulation discrepancy, calibration, multiplicity, leakage, model/feature uncertainty and irreducible model-conditional divergence |

ASAP maintains its own broader materia-evolution catalog; use that registry instead of duplicating its tests. See [integration](ASAP-INTEGRATION.md).

## Compute and agent handoff

The initial workload is tabular/catalogue-based, not a GPU-scale hydrodynamic run. Target the author's workstation (16 CPU cores, 128 GB RAM, RTX 3070 Ti) but detect actual resources; begin with <=8 CPU workers and <=32 GB estimated RAM, deterministic seeds, streaming/column-pruned reads and bounded catalogue samples; use managed resource commands before compute. Escalate only after profiling and permission. No large raw snapshots, recursive dependency clone, or training runs before the data gate. Store large third-party inputs outside Git, with manifest/checksums and license. Small generated result tables may be committed with reproducing code and version metadata.

Start: `python research.py start`, `python research.py work`, `python research.py context T-0002`. Read I-0001 and the benchmark. Finish the prior-art gate, then run schema/split smoke checks. Keep submission on the version branch; never tag or release from an agent. The author decides formulation and release.
