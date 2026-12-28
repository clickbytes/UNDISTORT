# UNDISTORT

**How far ahead can we predict a galaxy’s evolution from the light we receive today?**

A distant galaxy may have merged, stopped forming stars or continued growing since the light left it. We want to estimate which outcomes the observation can distinguish, how long that information remains useful and when the model should abstain.

[Start the investigation](docs/START-HERE.md) · [First experiment](iterations/I-0001.md) · [Scientific roadmap](docs/ROADMAP-RESEARCH.md) · [Evidence and gaps](docs/PRIOR-ART.md)

## First experiment

Follow the same simulated galaxies through merger trees. Give a forecaster only the measurements available at emission. Compare its predicted distribution of later stellar mass with the recorded descendants and with a baseline that already knows mass and epoch.

| Question | Measurement |
| --- | --- |
| [Forecast horizon](questions/Q-0002.md) | How long does extra information improve a calibrated forecast? |
| [Observational loss](questions/Q-0004.md) | Which changes in aperture, noise or resolution reduce later forecast skill? |
| [Shared evolution](questions/Q-0003.md) | Which physical relations still help in an unseen simulation family? |
| [Minimum observations](questions/Q-0005.md) | Which inexpensive measurements preserve that skill? |

A present-epoch forecast represents possible descendants under a specified cosmology. Direct labels for the present state of a distant galaxy are unavailable. [Benchmark and controls](docs/BENCHMARK.md) · [ASAP evidence boundary](docs/ASAP-INTEGRATION.md)

## Run locally

Use Git and the Python version specified in [pyproject.toml](pyproject.toml). The synthetic check needs no catalogue, GPU or submodule. Its output only tests the analysis code.

```sh
python init.py
python research.py start
python analysis/horizon.py --smoke
python research.py context T-0002
```

Begin with [the literature and data audit](tasks/T-0002.md). Inspect [the runbook](docs/START-HERE.md) before fitting a model. The first science run requires traceable catalogues, disjoint lineages and a recorded comparison protocol.

## What the project proposes

<!-- statement -->

The full formulation, with what is assumed and what would refute it, is in [`HYPOTHESIS.md`](HYPOTHESIS.md).

## State

<!-- state -->

## What is happening now

<!-- now -->

## What has been overturned

<!-- overturned -->

## What stands

<!-- standing -->

## What is open, and who has to move it

<!-- open -->

## Recent versions

<!-- versions -->

## What to read

| File | What it is |
| --- | --- |
| [`HYPOTHESIS.md`](HYPOTHESIS.md) | the current formulation |
| [`build/BRIEF.md`](build/BRIEF.md) | full review, leading with what was overturned. Resume with `python research.py start` |
| [`build/paper.md`](build/paper.md) | the paper, assembled from `manuscript/` and the records |
| [`claims/`](claims/README.md) | every claim with its type, status and evidence |
| [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md) | where the thinking forks, and what would close each fork |
| [`TODO.md`](TODO.md) | outstanding work |
| [`VERSIONS.md`](VERSIONS.md) | every released version, with its iteration and decision |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed by version, and which way each change cut |

## Reproducing the numbers

Each number is produced by a command listed in the [analysis guide](analysis/README.md). `python research.py context ID` prints one record and what it rests on; `python research.py check ID` runs the tests a claim names as its evidence.

```sh
python init.py              # once per clone: installs the commit gate and validates
python build.py --check     # before a commit
python build.py --test      # before a version
```

Before editing, read [`AGENTS.md`](AGENTS.md) first. The reasons for the rules are in [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md).

## Citing

[`CITATION.cff`](CITATION.cff). Cite the release tag or, for a draft, the commit you read.

## Licence

Public domain. Everything written for this project (text, data and code) is dedicated to the public domain under [CC0 1.0](LICENSE): no rights are claimed, and anyone may copy, change and use it for any purpose without asking. Third-party material keeps its own licence; it is listed in [`CREDITS.md`](CREDITS.md) and marked file by file in [`REUSE.toml`](REUSE.toml).

If you think I deserve a contribution, please put my name somewhere in credits list. That should warm my heart <3
