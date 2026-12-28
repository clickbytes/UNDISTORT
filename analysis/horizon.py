"""Small scoring primitives for UNDISTORT. The CLI runs synthetic checks only."""
import argparse
import json
from math import fsum, isfinite


def empirical_crps(draws, observed):
    """CRPS of an equally weighted empirical distribution, in target units."""
    values = sorted(draws)
    n = len(values)
    if not n or not isfinite(observed) or not all(map(isfinite, values)):
        raise ValueError("finite observations and nonempty finite draws required")
    absolute = fsum(abs(x - observed) for x in values) / n
    spread = fsum((2 * i + 1 - n) * x for i, x in enumerate(values)) / (n * n)
    return absolute - spread


def check_groups(**splits):
    """Call with globally unique connected lineage IDs, before feature fitting."""
    seen = set()
    for name, ids in splits.items():
        current = set(ids)
        if not current or None in current or "" in current:
            raise ValueError(f"missing groups in {name}")
        if seen.intersection(current):
            raise ValueError(f"lineage overlap in {name}")
        seen.update(current)


def paired_gain(model, baseline):
    """Inputs map the same unique evaluation IDs to per-object losses."""
    if not model or model.keys() != baseline.keys():
        raise ValueError("evaluation cohorts differ or are empty")
    for losses in (model, baseline):
        if any(not isfinite(x) or x < 0 for x in losses.values()):
            raise ValueError("invalid loss")
    denominator = fsum(baseline.values())
    return 1 - fsum(model.values()) / denominator if denominator else None


def smoke():
    check_groups(train=["a", "b"], test=["c", "d"])
    try:
        check_groups(train=["a"], test=["a"])
    except ValueError:
        pass
    else:
        raise RuntimeError("leakage control failed")
    # Hand-built fixture with a known score. No fitted model or real galaxies.
    rows = [("c", 1, 2), ("d", 3, 4)]
    baseline = {k: empirical_crps([x], y) for k, x, y in rows}
    forecast = {k: empirical_crps([x, x + 2], y) for k, x, y in rows}
    gain = paired_gain(forecast, baseline)
    if gain != 0.5 or paired_gain(baseline, baseline) != 0:
        raise RuntimeError("score control failed")
    return {"fixture": "synthetic_only", "scoring": "pass",
            "lineage_overlap_rejected": True, "science_run": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", required=True, action="store_true")
    parser.parse_args()
    print(json.dumps(smoke(), indent=2))
