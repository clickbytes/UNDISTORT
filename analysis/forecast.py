"""Probabilistic forecasters and proper scores on weighted empirical distributions.

A forecast is a sorted support shared by all test objects, one row of weights per
object (or uniform weights), and a per-object shift. Learners model the change of
log stellar mass, so the shift is the mass measured at emission time.
"""
import numpy as np
from scipy import sparse
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import Ridge

RETURN_FRACTION = 0.4
TREES = 200
GRID = {"knn": (25, 50, 100, 200), "forest": (5, 20, 50), "ridge": (0.1, 1.0, 10.0, 100.0)}


class Forecast:
    def __init__(self, support, shift, weights=None):
        order = np.argsort(support, kind="stable")
        self.support = np.asarray(support, float)[order]
        self.shift = np.asarray(shift, float)
        self.weights = None if weights is None else np.asarray(weights, float)[:, order]
        if not len(self.support) or not np.isfinite(self.support).all() or not np.isfinite(self.shift).all():
            raise ValueError("forecast needs a finite nonempty support and finite shifts")
        if self.weights is not None:
            total = self.weights.sum(axis=1, keepdims=True)
            if self.weights.shape != (len(self.shift), len(self.support)) or np.any(total <= 0):
                raise ValueError("invalid forecast weights")
            self.weights = self.weights / total
            self.cumulative = np.cumsum(self.weights, axis=1)
        else:
            m = len(self.support)
            self.uniform = np.arange(1, m + 1) / m

    def crps(self, observed):
        """E|X-y| - E|X-X'|/2, in target units. Lower is better."""
        y = np.asarray(observed, float) - self.shift
        v = self.support
        if self.weights is None:
            m = len(v)
            prefix = np.concatenate([[0.0], np.cumsum(v)])
            below = np.searchsorted(v, y)
            absolute = (y * (2 * below - m) - 2 * prefix[below] + prefix[-1]) / m
            spread = np.sum((2 * np.arange(m) + 1 - m) * v) / m**2
            return absolute - spread
        absolute = np.sum(self.weights * np.abs(v[None, :] - y[:, None]), axis=1)
        spread = np.sum(self.weights * v * (2 * self.cumulative - self.weights - 1), axis=1)
        return absolute - spread

    def quantile(self, p):
        """Smallest support value whose cumulative weight reaches p."""
        if self.weights is None:
            index = np.searchsorted(self.uniform, p - 1e-12)
            return self.shift + self.support[min(index, len(self.support) - 1)]
        index = np.minimum((self.cumulative < p - 1e-12).sum(axis=1), len(self.support) - 1)
        return self.shift + self.support[index]

    def pit(self, observed):
        """Mid-distribution value F(y-) + P(X=y)/2."""
        y = np.asarray(observed, float) - self.shift
        below = self.support[None, :] < y[:, None]
        equal = self.support[None, :] == y[:, None]
        weights = self.weights if self.weights is not None else 1.0 / len(self.support)
        return np.sum(weights * (below + 0.5 * equal), axis=1)


def summarize(forecast, y):
    """Per-object scores."""
    q05, q25, q50 = (forecast.quantile(p) for p in (0.05, 0.25, 0.5))
    q75, q95 = forecast.quantile(0.75), forecast.quantile(0.95)
    tiny = 1e-9
    return {"crps": forecast.crps(y), "abserr": np.abs(q50 - y),
            "in50": ((y >= q25 - tiny) & (y <= q75 + tiny)).astype(float), "width50": q75 - q25,
            "in90": ((y >= q05 - tiny) & (y <= q95 + tiny)).astype(float), "width90": q95 - q05,
            "pit": forecast.pit(y)}


def standardize(train, *others):
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    scale = np.where(scale > 0, scale, 1.0)
    return [(x - center) / scale for x in (train, *others)]


def neighbors(train_x, test_x, k):
    """Indices of the k nearest training rows (Euclidean, standardized inputs)."""
    a, b = standardize(train_x, test_x)
    distance = (b**2).sum(axis=1)[:, None] + (a**2).sum(axis=1)[None, :] - 2 * b @ a.T
    k = min(k, len(a))
    return np.argpartition(distance, k - 1, axis=1)[:, :k]


def knn_weights(train_x, test_x, k):
    index = neighbors(train_x, test_x, k)
    weights = np.zeros((len(test_x), len(train_x)))
    np.put_along_axis(weights, index, 1.0 / index.shape[1], axis=1)
    return weights


def leaf_weights(train_leaves, test_leaves):
    """Meinshausen (2006) weights: co-membership in leaves, averaged over trees."""
    m, trees = train_leaves.shape
    width = int(max(train_leaves.max(), test_leaves.max())) + 1
    offset = np.arange(trees) * width
    columns_train = (train_leaves + offset).ravel()
    counts = np.bincount(columns_train, minlength=width * trees)
    a = sparse.csr_matrix((1.0 / counts[columns_train], (np.repeat(np.arange(m), trees), columns_train)),
                          shape=(m, width * trees))
    n = len(test_leaves)
    b = sparse.csr_matrix((np.ones(n * trees), (np.repeat(np.arange(n), trees), (test_leaves + offset).ravel())),
                          shape=(n, width * trees))
    return np.asarray((b @ a.T).todense()) / trees


def fit_forest(train_x, train_d, leaf, seed, jobs):
    return RandomForestRegressor(n_estimators=TREES, min_samples_leaf=leaf, max_features=0.5,
                                 random_state=seed, n_jobs=jobs).fit(train_x, train_d)


def forest_weights(model, train_x, test_x):
    return leaf_weights(model.apply(train_x), model.apply(test_x))


def ridge_point(train_x, train_d, alpha, *others):
    scaled = standardize(train_x, *others)
    model = Ridge(alpha=alpha).fit(scaled[0], train_d)
    return [model.predict(x) for x in scaled[1:]]


def fit_classifier(train_x, labels, leaf, seed, jobs):
    return RandomForestClassifier(n_estimators=TREES, min_samples_leaf=leaf, max_features="sqrt",
                                  random_state=seed, n_jobs=jobs).fit(train_x, labels)


def constant_sfr_log_mass(log_mass, log_sfr, dt, returned=RETURN_FRACTION):
    """Mass if the emission-time star formation rate persisted for dt Gyr."""
    return np.log10(10**log_mass + (1 - returned) * 10**log_sfr * dt * 1e9)


def main_sequence_log_mass(log_mass, age_start, age_end, returned=RETURN_FRACTION, steps=200):
    """Growth along the Speagle et al. (2014, Eq. 28) main sequence; uses mass and epoch only.

    log SFR = (0.84 - 0.026 t) log M - (6.51 - 0.11 t), t = age of the universe in Gyr.
    Calibrated over log M 9.7-11.1; extrapolated outside it.
    """
    mass = 10**np.asarray(log_mass, float)
    step = (age_end - age_start) / steps
    for i in range(steps):
        t = age_start + (i + 0.5) * step
        rate = 10**((0.84 - 0.026 * t) * np.log10(mass) - (6.51 - 0.11 * t))
        mass = mass + (1 - returned) * rate * step * 1e9
    return np.log10(mass)


def brier_log(probability, label, floor=1e-3):
    """Multiclass Brier score and log loss per object; probabilities are floored."""
    p = np.clip(probability, floor, None)
    p = p / p.sum(axis=1, keepdims=True)
    truth = np.eye(p.shape[1])[label]
    return ((p - truth) ** 2).sum(axis=1), -np.log(p[np.arange(len(label)), label])
