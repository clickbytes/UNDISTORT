"""Toy SubLink trees with a known dependence of later mass on emission-time star formation.

For software controls only. Nothing here is evidence about galaxies.
"""
import numpy as np

import camels

H = 0.6711


def toy_tree(rng, galaxies=60, signal=0.25, noise=0.05, merged=0.1, lost=0.05, last=33, source=10):
    """One volume. Later log mass = log M + signal * standardized log SFR + noise.

    A fraction of galaxies merge into the previous galaxy halfway, and a fraction
    of chains end early. Every chain has one subhalo per snapshot.
    """
    log_m = rng.uniform(9.1, 10.5, galaxies)
    drive = rng.normal(0, 1, galaxies)
    growth = signal * drive + rng.normal(0, noise, galaxies)
    fate = rng.uniform(0, 1, galaxies)
    halfway = source + 2
    rows, ids = [], {}

    def add(g, snap, value):
        ids[(g, snap)] = len(rows) + 1
        rows.append((g, snap, value))

    for g in range(galaxies):
        end = source + 1 if fate[g] < lost else halfway if fate[g] < lost + merged and g else last
        for snap in range(source, end + 1):
            add(g, snap, log_m[g] + (growth[g] if snap > source else 0.0))
    n = len(rows)
    tree = {name: np.zeros(n) for name in camels.FIELDS}
    tree["SubhaloMassType"] = np.zeros((n, 6))
    tree["SubhaloMassInRadType"] = np.zeros((n, 6))
    tree["SubhaloMassInHalfRadType"] = np.zeros((n, 6))
    tree["SubhaloHalfmassRadType"] = np.ones((n, 6))
    tree["SubhaloStellarPhotometrics"] = np.zeros((n, 8))
    tree["SubhaloPos"] = rng.uniform(0, 25000, (n, 3))
    tree["SnapNum"] = np.array([r[1] for r in rows], dtype=np.int64)
    tree["SubhaloID"] = np.arange(1, n + 1, dtype=np.int64)
    for name in ("DescendantID", "FirstProgenitorID", "RootDescendantID", "FirstSubhaloInFOFGroupID"):
        tree[name] = np.full(n, -1, dtype=np.int64)
    for i, (g, snap, value) in enumerate(rows):
        mass = 10**value * H / 1e10
        tree["SubhaloMassType"][i, camels.STARS] = mass
        tree["SubhaloMassInHalfRadType"][i, camels.STARS] = mass / 2
        tree["SubhaloSFR"][i] = 10 ** (0.4 * drive[g])
        tree["SubhaloSFRinHalfRad"][i] = tree["SubhaloSFR"][i] / 2
        tree["SubhaloVelDisp"][i] = 100.0
        tree["FirstSubhaloInFOFGroupID"][i] = i + 1
        next_id = ids.get((g, snap + 1))
        if next_id is None and snap == halfway and lost + merged > fate[g] >= lost and g:
            next_id = ids[(g - 1, snap + 1)] if (g - 1, snap + 1) in ids else None
        tree["DescendantID"][i] = -1 if next_id is None else next_id
        previous = ids.get((g, snap - 1))
        tree["FirstProgenitorID"][i] = -1 if previous is None else previous
    for i in range(n):
        j = i
        while tree["DescendantID"][j] > 0:
            j = tree["DescendantID"][j] - 1
        tree["RootDescendantID"][i] = j + 1
    return camels.index_tree(tree)


def toy_samples(seed, horizons, boxes=27, source_file=44, **options):
    """box -> {source_file: sample}, the same shape the catalogue loader returns."""
    times = camels.timeline("IllustrisTNG")
    out = {}
    for box in range(boxes):
        tree = toy_tree(np.random.default_rng([seed, box]), **options)
        out[box] = {source_file: camels.build_box(tree, times, source_file, horizons, 1e9)}
    return out
