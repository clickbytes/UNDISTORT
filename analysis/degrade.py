"""Synthetic observation operators on emission-time catalogue quantities.

These are stipulated perturbations, not an instrument or radiative-transfer model:
results describe this measurement model only. Each operator draws from its own
stream keyed by (seed, box, operator), so combined regimes reuse the same draws.
Image-level effects (PSF, pointing jitter, vibration) need rendered images and are
not represented here.
"""
import math
import zlib

import numpy as np

NOISE_DEX = {"logM": 0.2, "logSFR": 0.3, "logZgas": 0.1, "logZstar": 0.1, "logR": 0.1,
             "logSig": 0.08, "g_r": 0.1, "U_V": 0.1, "logMgas": 0.3}
SELECTION_LOG_MASS = 9.5
PHOTOZ_SIGMA = 0.05
SOLAR_METALLICITY = 0.0127


def stream(seed, box, name):
    return np.random.default_rng([seed, box, zlib.crc32(name.encode())])


def luminosity_distance(z, omega_m=0.3, steps=2000):
    """Flat matter plus Lambda, in units of c/H0."""
    z = np.atleast_1d(np.asarray(z, float))
    grid = np.linspace(0.0, max(float(z.max()), 1e-6), steps)
    inverse = 1 / np.sqrt(omega_m * (1 + grid) ** 3 + 1 - omega_m)
    integral = np.concatenate([[0], np.cumsum((inverse[1:] + inverse[:-1]) / 2 * np.diff(grid))])
    return (1 + z) * np.interp(z, grid, integral)


def noisy(names):
    def apply(f, rng, z):
        for name in names:
            f[name] = f[name] + rng.normal(0, NOISE_DEX[name], len(f[name]))
        return f
    return apply


def aperture(f, rng, z):
    """Mass, star formation and gas metallicity within the stellar half-mass radius."""
    for name in ("logM", "logSFR", "logZgas"):
        f[name] = f[name + "_half"].copy()
    return f


def dust(f, rng, z):
    """Toy screen reddening both colors; optical depth grows with metals, gas and inclination."""
    n = len(f["logM"])
    cos_i = np.clip(rng.uniform(0, 1, n), 0.2, 1.0)
    column = 10 ** (f["logMgas"] - 9.5) / np.maximum(10 ** f["logR"] / 3.0, 0.3) ** 2
    a_v = 0.3 * np.clip(10 ** f["logZgas"] / SOLAR_METALLICITY, 0, 3) * np.clip(column, 0, 9) ** 0.5 / cos_i
    a_v = np.clip(a_v, 0, 3)
    f["g_r"] = f["g_r"] + 0.3 * a_v
    f["U_V"] = f["U_V"] + 0.55 * a_v
    return f


def redshift(f, rng, z):
    """Photometric redshift error: a common luminosity-distance shift in mass, SFR and gas mass."""
    wrong = np.clip(z + rng.normal(0, PHOTOZ_SIGMA * (1 + z), len(f["logM"])), 0.05, None)
    shift = 2 * np.log10(luminosity_distance(wrong) / luminosity_distance(z))
    for name in ("logM", "logSFR", "logMgas"):
        f[name] = f[name] + shift
    return f


OPERATORS = {
    "noise_mass": noisy(["logM"]),
    "noise_sfr": noisy(["logSFR"]),
    "noise_other": noisy(["logZgas", "logZstar", "logR", "logSig", "g_r", "U_V", "logMgas"]),
    "aperture": aperture,
    "dust": dust,
    "redshift": redshift,
}
# Order in which combined operators act: what the telescope collects, then estimation errors.
ORDER = ("aperture", "dust", "redshift", "noise_mass", "noise_sfr", "noise_other")
REGIMES = {"O1": (), "O2": ORDER, **{name: (name,) for name in ORDER}}
for first in ("aperture", "noise_mass"):
    for second in ("noise_sfr", "noise_other", "dust", "redshift"):
        REGIMES[f"{first}+{second}"] = tuple(x for x in ORDER if x in (first, second))


def observe(features, regime, seed, box, z):
    """Copy of the features as measured under a named regime; the input is not modified."""
    out = {k: np.array(v, dtype=float, copy=True) for k, v in features.items()}
    for name in REGIMES[regime]:
        out = OPERATORS[name](out, stream(seed, box, name), z)
    return out


def selected(features):
    """Mass-limited survey applied to the measured mass."""
    return features["logM"] >= SELECTION_LOG_MASS


def shrinkage(true_train, observed_train, observed_test, bins=30):
    """E[true | observed] estimated on training galaxies (binned, monotone interpolation)."""
    edges = np.unique(np.quantile(observed_train, np.linspace(0, 1, bins + 1)))
    centers, means = [], []
    for low, high in zip(edges[:-1], edges[1:]):
        inside = (observed_train >= low) & (observed_train <= high)
        if inside.sum() >= 5:
            centers.append(observed_train[inside].mean())
            means.append(true_train[inside].mean())
    if len(centers) < 2 or not math.isfinite(sum(means)):
        return observed_test.copy()
    return np.interp(observed_test, centers, np.maximum.accumulate(means))
