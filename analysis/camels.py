"""CAMELS SubLink trees: cosmic time, emission-time features and descendant pairs.

Everything a model may see comes from the source snapshot (function `features`).
Later snapshots enter only `follow`, which builds labels. Masses are in solar
masses, star formation rates in solar masses per year, lengths in physical kpc.
"""
import json
import math
from pathlib import Path

import h5py
import numpy as np

SNAPSHOTS = Path(__file__).with_name("snapshots.json")
STARS, GAS, DM = 4, 0, 1
FATES = ("continuing", "merged", "unresolved")
SFR_FLOOR, METAL_FLOOR, MASS_FLOOR = 1e-3, 1e-5, 1e6
ENVIRONMENT_RADIUS = 2000.0  # comoving kpc/h
FIELDS = (
    "SubhaloID DescendantID FirstProgenitorID FirstSubhaloInFOFGroupID RootDescendantID "
    "SnapNum SubfindID SubhaloMassType SubhaloSFR SubhaloSFRinHalfRad SubhaloPos "
    "SubhaloHalfmassRadType SubhaloVelDisp SubhaloVmax SubhaloGasMetallicity "
    "SubhaloGasMetallicityHalfRad SubhaloStarMetallicity SubhaloStellarPhotometrics "
    "SubhaloMassInRadType SubhaloMassInHalfRadType SubhaloBHMass SubhaloBHMdot "
    "SubhaloWindMass Group_M_Crit200"
).split()


def suite_table(suite):
    return json.loads(SNAPSHOTS.read_text(encoding="utf-8"))["suites"][suite]


def cosmic_time(z, h, omega_m, omega_l):
    """Age of a flat matter plus Lambda universe in Gyr; radiation neglected."""
    hubble_time = 977.79222 / (100.0 * h)
    return 2 * hubble_time / (3 * math.sqrt(omega_l)) * math.asinh(
        math.sqrt(omega_l / omega_m) * (1 + z) ** -1.5)


def timeline(suite):
    """Per tree SnapNum: catalogue file number, redshift and age in Gyr."""
    table = suite_table(suite)
    c = table["cosmology"]
    rows = table["snapshots"]
    age = [cosmic_time(r["redshift"], c["HubbleParam"], c["Omega0"], c["OmegaLambda"]) for r in rows]
    return {"file": [r["file"] for r in rows], "z": [r["redshift"] for r in rows],
            "t": age, "h": c["HubbleParam"], "box": c["BoxSize"]}


def nearest_target(times, source, horizon):
    """Snapshot index nearest to t_source + horizon, or None when unsupported.

    Tolerance is min(0.25 Gyr, 20% of the horizon). Horizon "z0" is the last snapshot.
    """
    if horizon == "z0":
        last = len(times["t"]) - 1
        return last if last > source else None
    wanted = times["t"][source] + horizon
    index = min(range(len(times["t"])), key=lambda i: abs(times["t"][i] - wanted))
    supported = index > source and abs(times["t"][index] - wanted) <= min(0.25, 0.2 * horizon)
    return index if supported else None


def load_tree(path):
    """Selected columns of one tree file, plus row indices for the tree links."""
    with h5py.File(path, "r") as f:
        tree = {name: f[name][:] for name in FIELDS if name in f}
    return index_tree(tree)


def index_tree(tree):
    ids = tree["SubhaloID"]
    order = np.argsort(ids, kind="stable")
    ordered = ids[order]
    if np.any(ordered[1:] == ordered[:-1]):
        raise ValueError("duplicate SubhaloID in tree")

    def rows(wanted):
        position = np.clip(np.searchsorted(ordered, wanted), 0, len(ordered) - 1)
        return np.where(ordered[position] == wanted, order[position], -1)

    tree["descendant_row"] = rows(tree["DescendantID"])
    tree["progenitor_row"] = rows(tree["FirstProgenitorID"])
    tree["central_row"] = rows(tree["FirstSubhaloInFOFGroupID"])
    return tree


def follow(tree, source_rows, source_snap, target_snap):
    """Descendant row and fate of each source subhalo at the target snapshot.

    "continuing": the source lies on the main-progenitor branch of the descendant.
    "merged": the descendant exists but its main branch runs through another object.
    "unresolved": the chain ends or skips the target; this is not a claim of destruction.
    """
    snap, down, up = tree["SnapNum"], tree["descendant_row"], tree["progenitor_row"]
    current = np.array(source_rows, dtype=np.int64)
    while True:
        moving = (current >= 0) & (snap[current] < target_snap)
        if not moving.any():
            break
        following = down[current[moving]]
        if np.any((following >= 0) & (snap[following] <= snap[current[moving]])):
            raise ValueError("descendant link does not advance in time")
        current[moving] = following
    resolved = (current >= 0) & (snap[current] == target_snap)
    back = np.where(resolved, current, -1)
    while True:
        moving = (back >= 0) & (snap[back] > source_snap) & (up[back] >= 0)
        if not moving.any():
            break
        back[moving] = up[back[moving]]
    fate = np.where(~resolved, 2, np.where(back == np.asarray(source_rows), 0, 1))
    return np.where(resolved, current, -1), fate


def environment(position, box, radius=ENVIRONMENT_RADIUS):
    """Number of other sample galaxies within `radius` in a periodic box."""
    count = np.zeros(len(position))
    for i, p in enumerate(position):
        d = np.abs(position - p)
        d = np.minimum(d, box - d)
        count[i] = np.sum(np.einsum("ij,ij->i", d, d) <= radius * radius) - 1
    return count


def log10(x, floor):
    return np.log10(np.maximum(x, floor))


def stellar_mass(tree, rows, h):
    return tree["SubhaloMassType"][rows, STARS] * 1e10 / h


def features(tree, rows, redshift, h, box):
    """Emission-time columns only. Names ending in `_half` are the aperture versions."""
    def mass(name, column):
        return log10(tree[name][rows, column] * 1e10 / h, MASS_FLOOR)

    colors = tree.get("SubhaloStellarPhotometrics")
    colors = np.zeros((len(rows), 8)) if colors is None else colors[rows]
    size = tree["SubhaloHalfmassRadType"][rows, STARS] / (1 + redshift) / h
    black_hole = tree.get("SubhaloBHMass")
    black_hole = np.zeros(len(rows)) if black_hole is None else black_hole[rows] * 1e10 / h

    def column(name):
        values = tree.get(name)
        return np.zeros(len(rows)) if values is None else values[rows]

    return {
        "logM": mass("SubhaloMassType", STARS),
        "logSFR": log10(column("SubhaloSFR"), SFR_FLOOR),
        "logZgas": log10(column("SubhaloGasMetallicity"), METAL_FLOOR),
        "logZstar": log10(column("SubhaloStarMetallicity"), METAL_FLOOR),
        "logR": log10(size, 1e-2),
        "logSig": log10(column("SubhaloVelDisp"), 1.0),
        "g_r": colors[:, 4] - colors[:, 5],
        "U_V": colors[:, 0] - colors[:, 2],
        "r_mag": colors[:, 5],
        "logMgas": mass("SubhaloMassInRadType", GAS),
        "central": (tree["central_row"][rows] == rows).astype(float),
        "logM_half": mass("SubhaloMassInHalfRadType", STARS),
        "logSFR_half": log10(column("SubhaloSFRinHalfRad"), SFR_FLOOR),
        "logZgas_half": log10(column("SubhaloGasMetallicityHalfRad"), METAL_FLOOR),
        "logM200": log10(column("Group_M_Crit200") * 1e10 / h, MASS_FLOOR),
        "logMdm": mass("SubhaloMassType", DM),
        "logVmax": log10(column("SubhaloVmax"), 1.0),
        "logMbh": log10(black_hole, 1e4),
        "logBHMdot": log10(column("SubhaloBHMdot"), 1e-8),
        "logMgas_tot": mass("SubhaloMassType", GAS),
        "logMwind": log10(column("SubhaloWindMass") * 1e10 / h, MASS_FLOOR),
        "neighbors": environment(tree["SubhaloPos"][rows], box),
    }


def build_box(tree, times, source_file, horizons, mass_cut, grid=None):
    """One box, one source epoch: features and labels for every supported horizon.

    `grid` is the reference timeline that fixes target epochs for every suite, so
    that a model and the suite it is transferred to see the same catalogue numbers.
    """
    grid = grid or times
    source = times["file"].index(source_file)
    h = times["h"]
    here = np.flatnonzero(tree["SnapNum"] == source)
    rows = here[stellar_mass(tree, here, h) >= mass_cut]
    out = {"features": features(tree, rows, times["z"][source], h, times["box"]),
           "source_row": rows, "age": times["t"][source], "z": times["z"][source], "horizons": {}}
    for horizon in horizons:
        reference = nearest_target(grid, grid["file"].index(source_file), horizon)
        if reference is None:
            continue
        target = times["file"].index(grid["file"][reference])
        descendant, fate = follow(tree, rows, source, target)
        found = descendant >= 0
        mass = np.full(len(rows), np.nan)
        sfr = np.full(len(rows), np.nan)
        root = np.full(len(rows), -1, dtype=np.int64)
        mass[found] = stellar_mass(tree, descendant[found], h)
        sfr[found] = tree["SubhaloSFR"][descendant[found]]
        fate = np.where(found & ~(mass > 0), 2, fate)
        keep = fate != 2
        root[keep] = tree["RootDescendantID"][descendant[keep]]
        out["horizons"][horizon] = {
            "fate": fate, "root": root, "dt": times["t"][target] - times["t"][source],
            "age_target": times["t"][target],
            "y_mass": np.where(keep, np.log10(np.where(keep, mass, 1.0)), np.nan),
            "y_sfr": np.where(keep, np.log10(1 + np.where(keep, sfr, 0.0)), np.nan),
        }
    return out
