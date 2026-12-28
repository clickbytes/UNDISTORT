# Changelog

What changed in what a reader is given, by version. Every entry says which way it cut for the hypothesis: `[for]`, `[against]` or `[neutral]`. A reader is told to weigh the authors' judgement by that ratio, and `python research.py stat` counts it. An entry says what was overturned, not only what was added.

Version numbers: `0.Y.Z`, where `Y` is the iteration and `Z` an erratum to it. Whether the formulation in HYPOTHESIS.md changed is not in the number: a decision record says so, and [VERSIONS.md](VERSIONS.md) shows it. `1.0.0` is reserved for the first formulation with explicit assumptions, its core claims derived, and at least one falsifiable prediction that was not put in by hand. Tooling and rules take no number. A version is in progress until this file has a section for it.

## Unreleased

- [neutral] D-0002 drafts the first falsifiable formulation, separates observation from physical evolution, selects Q-0002, and sets a prior-art-first benchmark. No scientific result or overturned claim.
- [for] In held-out IllustrisTNG volumes, emission-time properties forecast descendant stellar mass at z = 2 better than mass and epoch at every lead up to z = 0 (C-0004, development data).
- [against] The TNG-fitted forecast is miscalibrated on ASTRID at every lead and fails the pass rule on SIMBA up to 2 Gyr, although each suite is predictable from itself up to 5 Gyr (C-0008). For central galaxies the transferred forecast is worse than mass alone at short leads.
- [against] Merger forecasts that transfer across suites are matched by stellar mass plus the simulator's central flag alone; within IllustrisTNG the other properties add to them at short leads.
- [against] The predicted loss of at least a third of the information gain under degraded observables did not occur at 2 Gyr; it was one seventh.
