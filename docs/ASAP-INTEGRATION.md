# ASAP integration and evidence boundary

ASAP (Age-dependent Stability of Atomic Populations): https://github.com/clickbytes/ASAP

Pinned origin commit: `8380e40548349cdc2f6456edd0af1a0c28ad9a9a` (ASAP main as checked 2026-12-28), up through iteration I-0141 **in ASAP's namespace**.

Git submodule: `dependencies/ASAP`. Initialize only that submodule if needed:
```sh
git submodule update --init dependencies/ASAP
git -C dependencies/ASAP rev-parse HEAD
```
Do not recursively initialize ASAP's nested modules by default. CI for UNDISTORT must not require them. No automatic upstream tracking or auto-accepting new findings; update the gitlink only in a reviewed commit with changed-source IDs and check command. Treat the upstream repo as read-only; respect each source license. Do not execute arbitrary upstream scripts before inspection. Keep separate namespaces for IDs (ASAP:I-0141 is not UNDISTORT:I-0141).

## Transfer register (initial, provisional)

Review upstream HYPOTHESIS, README, docs and actual owner records at the pinned revision before importing values. The items below are prompts for evidence verification, **not claims of UNDISTORT**.

| ASAP source | As understood at planning | UNDISTORT action |
|---|---|---|
| ASAP:I-0133 | SDSS oxygen-proxy result is selection-sensitive; sign unidentifiable under bounds. | Model selection, aperture and common support. No claimed chemical trend. |
| ASAP:I-0141 | MaNGA aperture pilot; not a seeing-matched independent correction. | Use instrument ablations and matched observing conditions. |
| ASAP:I-0130 | Synthetic conditional uranium-ratio age feasibility has multiple ranges. | Test identifiability on realistic chemistry; not a cosmic/observed age constraint. |
| ASAP:I-0139 | [O III] spacing sensitive to processing; no evidence of alpha drift. | Treat calibration/nuisance as controls; do not infer new constants. |
| ASAP:I-0126 | Masked line prediction promising for sulfur in development fields. | Require independent field/site and increment to future forecast; do not double count. |
| ASAP:I-0117 / I-0119 | Simulation density-blend pilot conditional on mock generator. | Use only as development comparator; hold out new families/volumes. |
| ASAP:I-0127 | Close-state matching gate failed for butterfly pilot. | No stochastic limit from that run; use valid shadow data or remain blocked. |
| ASAP:I-0132 | Interpolation improved numerical fidelity, not direction identifiability. | Distinguish interpolation from forecasting. |

Follow ASAP's `docs/MATTER-EVOLUTION-PARAMETERS.md`, `research/parameter-catalog.json`, `docs/NEXT-STEPS.md` and owner ledger for context, not duplication. No independent support is created by a submodule. For each later transfer record owner SHA, source path/ID, exact statement, reading limit, assumptions, comparability, shared evidence root, independent falsifier, and consumer scope. No upstream writes are authorized in this task.

DFID (https://github.com/clickbytes/DFID) is a later presentation/integration consumer; do not couple the benchmark to UI, modify DFID, or add another submodule before there is an actual forecast product.
