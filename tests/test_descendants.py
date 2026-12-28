"""Catalogue joins, identity, units and leakage controls on hand-built trees."""
import math
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
    import h5py  # noqa: F401
except ImportError:  # the framework tests run on the standard library alone
    np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
if np is not None:
    import camels


def tree(rows, snaps=34):
    """rows: (id, snapshot, descendant, first progenitor, mass in 1e10 Msun/h)."""
    n = len(rows)
    out = {name: np.zeros(n) for name in camels.FIELDS}
    out["SubhaloMassType"] = np.zeros((n, 6))
    out["SubhaloMassInRadType"] = np.zeros((n, 6))
    out["SubhaloMassInHalfRadType"] = np.zeros((n, 6))
    out["SubhaloHalfmassRadType"] = np.ones((n, 6))
    out["SubhaloStellarPhotometrics"] = np.zeros((n, 8))
    out["SubhaloPos"] = np.arange(3 * n, dtype=float).reshape(n, 3)
    for column, name in enumerate(("SubhaloID", "SnapNum", "DescendantID", "FirstProgenitorID")):
        out[name] = np.array([r[column] for r in rows], dtype=np.int64)
    out["RootDescendantID"] = out["SubhaloID"].copy()
    out["FirstSubhaloInFOFGroupID"] = out["SubhaloID"].copy()
    out["SubhaloMassType"][:, camels.STARS] = [r[4] for r in rows]
    return camels.index_tree(out)


@unittest.skipIf(np is None, "numpy and h5py are not installed")
class Identity(unittest.TestCase):
    def setUp(self):
        # 1 -> 3 -> 4 is the main branch; 2 merges into 3; 5 ends; 6 skips snapshot 11.
        self.tree = tree([(1, 10, 3, -1, 2.0), (2, 10, 3, -1, 1.0), (3, 11, 4, 1, 3.5),
                          (4, 12, -1, 3, 4.0), (5, 10, -1, -1, 1.0), (6, 10, 7, -1, 1.0),
                          (7, 12, -1, 6, 1.5)])

    def test_fates(self):
        row, fate = camels.follow(self.tree, [0, 1, 4, 5], 10, 11)
        self.assertEqual(list(fate), [0, 1, 2, 2])
        self.assertEqual(list(row), [2, 2, -1, -1])
        row, fate = camels.follow(self.tree, [0, 1, 5], 10, 12)
        self.assertEqual(list(fate), [0, 1, 0])
        self.assertEqual(list(row), [3, 3, 6])

    def test_backward_link_rejected(self):
        with self.assertRaises(ValueError):
            camels.follow(tree([(1, 10, 2, -1, 1.0), (2, 9, -1, -1, 1.0)]), [0], 10, 11)

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            tree([(1, 10, -1, -1, 1.0), (1, 11, -1, -1, 1.0)])

    def test_units(self):
        mass = camels.stellar_mass(self.tree, np.array([0]), 0.6711)
        self.assertAlmostEqual(math.log10(mass[0]), math.log10(2e10 / 0.6711), places=10)


@unittest.skipIf(np is None, "numpy and h5py are not installed")
class Time(unittest.TestCase):
    def test_age_against_quadrature(self):
        h, om = 0.6711, 0.3
        a = np.linspace(1e-6, 1.0, 400001)
        integrand = 1 / (a * np.sqrt(om / a**3 + 1 - om))
        area = float(np.sum((integrand[1:] + integrand[:-1]) / 2 * np.diff(a)))
        expected = area * 977.79222 / (100 * h)
        self.assertAlmostEqual(camels.cosmic_time(0.0, h, om, 1 - om), expected, delta=0.001)

    def test_target_tolerance(self):
        times = {"t": [1.0, 1.5, 2.3, 4.0]}
        self.assertEqual(camels.nearest_target(times, 0, 0.5), 1)
        self.assertIsNone(camels.nearest_target(times, 1, 1.0))  # 0.2 Gyr off is allowed only to 0.2
        self.assertEqual(camels.nearest_target(times, 0, 3.0), 3)
        self.assertEqual(camels.nearest_target(times, 0, "z0"), 3)
        self.assertIsNone(camels.nearest_target(times, 3, 1.0))


@unittest.skipIf(np is None, "numpy and h5py are not installed")
class Leakage(unittest.TestCase):
    def test_features_ignore_later_snapshots(self):
        import synthetic
        clean = synthetic.toy_tree(np.random.default_rng(3))
        times = camels.timeline("IllustrisTNG")
        first = camels.build_box(clean, times, 44, (1, 2), 1e9)
        later = clean["SnapNum"] > 10
        for name in ("SubhaloMassType", "SubhaloSFR", "SubhaloVelDisp", "SubhaloPos",
                     "Group_M_Crit200", "SubhaloGasMetallicity"):
            clean[name][later] = clean[name][later] * 3.0
        second = camels.build_box(clean, times, 44, (1, 2), 1e9)
        for name, values in first["features"].items():
            np.testing.assert_array_equal(values, second["features"][name], err_msg=name)
        self.assertFalse(np.allclose(first["horizons"][1]["y_mass"], second["horizons"][1]["y_mass"],
                                     equal_nan=True))


if __name__ == "__main__":
    unittest.main()
