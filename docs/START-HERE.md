# Start the UNDISTORT investigation

Work from the repository root. Read [AGENTS.md](../AGENTS.md). Check the remote, branch, status and recent commits. Keep local edits. The initial draft is on **version/0.1**. If the project has advanced, follow the current handoff. The first main snapshot allows a fresh clone to inspect and test the project before any release.

```sh
git status --short --branch
git branch -avv
git log -5 --oneline
```

For a clean new clone with the initial version branch available, use `git switch version/0.1` before study edits. Run `python init.py` once per clone. Do not initialize a new fork.

```sh
python research.py start
python research.py handoff
python research.py work
python research.py context T-0002
python research.py context I-0001
python build.py --check
python analysis/horizon.py --smoke
python -m unittest tests.test_horizon
```

## First autonomous session

1. **R00 — assess the gap.** Read [the formulation](../HYPOTHESIS.md), [prior art](PRIOR-ART.md) and [the benchmark](BENCHMARK.md). For each close paper record methods pages, available inputs at prediction time, descendant labels, horizon, calibration and held-out families. Compare the strongest precedent with Q-0002. Record reuse, extension, unresolved overlap or a reason to stop. Keep reading levels accurate.
2. **Check actual data access.** Inspect [ASAP](ASAP-INTEGRATION.md) at the pinned revision only. Look for an accessible catalogue with stellar mass, times and descendant links. Start with one small volume. Document units, selection, missing fates, tree convention, checksums and prior use. Populate [the data register](../data/inputs.tsv) for obtained external files. Keep outcome holdouts sealed. If blocked, record the missing field or permission and try an alternate public catalogue.
3. **R01 — extend the controls.** Run the synthetic check above. It exercises empirical CRPS, a persistence comparator and group overlap rejection. Add tests for catalogue joins, missing descendants, many-to-one mergers, shuffle controls and split isolation. Leave [T-0003](../tasks/T-0003.md) open until a catalogue pipeline exists.
4. **R02 — run a development pilot.** Record the exact input set, split, baseline selection, prediction, tolerances, paired intervals and failure rules before measurement. Commit predictions separately. Compare the same estimator with and without added measurements, then competing estimators with identical inputs. Report both comparisons. Use [I-0001](../iterations/I-0001.md) and keep [T-0005](../tasks/T-0005.md) visible for author decisions. Preserve blind data until criteria are fixed.
5. **R03 onward.** Follow [the roadmap](ROADMAP-RESEARCH.md). Test transfer to a held-out family, matched observation degradation and counterexamples to shared evolution. If a direction is blocked, continue independent work. Record negative results and failed controls separately.

## Handoff

Update study records through the repository CLI. Provide a reproducible command, revision, inputs, sample counts, uncertainty and limitations for each reported result. Write a discovery assessment identifying the closest precedent, distinct prediction, strongest rival explanation, attempted refutation and next independent test. Separate engineering checks, exploratory findings, model-conditional evidence and external observation checks. Use English in the repository and Polish for the author. Run the build, validation and tests. Leave the version open until its actual iteration and release conditions hold.
