"""Score, split, degradation and end-to-end controls. Expected values and tolerances
were fixed before any catalogue result was computed."""
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
    import sklearn  # noqa: F401
    import h5py  # noqa: F401
except ImportError:
    np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
if np is not None:
    import degrade
    import evaluate as ev
    import forecast as fc
    import synthetic
from analysis.horizon import empirical_crps  # independent stdlib implementation


@unittest.skipIf(np is None, "scientific packages are not installed")
class Scores(unittest.TestCase):
    def test_uniform_matches_reference(self):
        rng = np.random.default_rng(1)
        support, observed, shift = rng.normal(size=37), rng.normal(size=11), rng.normal(size=11)
        got = fc.Forecast(support, shift).crps(observed)
        for value, y, s in zip(got, observed, shift):
            self.assertAlmostEqual(value, empirical_crps(list(support + s), float(y)), places=10)

    def test_weights_match_repetition(self):
        support, counts = [3.0, 1.0, 2.0], [1, 3, 2]
        got = fc.Forecast(support, np.zeros(1), np.array([counts], float)).crps(np.array([2.5]))
        repeated = [v for v, n in zip(support, counts) for _ in range(n)]
        self.assertAlmostEqual(got[0], empirical_crps(repeated, 2.5), places=12)

    def test_degenerate_perfect_and_quantiles(self):
        point = fc.Forecast([0.0], np.array([4.0, 4.0]))
        np.testing.assert_allclose(point.crps(np.array([4.0, 6.5])), [0.0, 2.5])
        ladder = fc.Forecast(np.arange(1.0, 11.0), np.zeros(1))
        self.assertEqual(ladder.quantile(0.5)[0], 5.0)
        self.assertEqual(ladder.quantile(0.95)[0], 10.0)
        self.assertEqual(ladder.pit(np.array([5.0]))[0], 0.45)

    def test_leaf_weights_sum_to_one(self):
        leaves = np.array([[0, 1], [0, 2], [3, 2]])
        weights = fc.leaf_weights(leaves, np.array([[0, 2], [3, 1]]))
        np.testing.assert_allclose(weights.sum(axis=1), 1.0)
        np.testing.assert_allclose(weights[0], [0.25, 0.5, 0.25])

    def test_growth_baselines(self):
        self.assertAlmostEqual(fc.constant_sfr_log_mass(10.0, 1.0, 1.0), np.log10(1e10 + 0.6 * 10 * 1e9))
        short = fc.main_sequence_log_mass(np.array([10.0]), 5.0, 5.001)[0]
        rate = 10 ** ((0.84 - 0.026 * 5.0005) * 10 - (6.51 - 0.11 * 5.0005))
        # The one-step reference omits growth of the rate within the step (about 1e-7 dex).
        self.assertAlmostEqual(short, np.log10(1e10 + 0.6 * rate * 0.001e9), places=6)

    def test_gain(self):
        box = np.arange(27)
        draws = ev.bootstrap_multipliers(20261228, 200)
        self.assertTrue(np.all(draws.sum(axis=1) == 27))
        self.assertEqual(ev.gain(np.ones(27), np.ones(27), box, draws)["gain"], 0.0)
        self.assertAlmostEqual(ev.gain(np.ones(27) / 2, np.ones(27), box, draws)["low"], 0.5)
        self.assertIsNone(ev.gain(np.ones(27), np.zeros(27), box, draws)["gain"])


@unittest.skipIf(np is None, "scientific packages are not installed")
class Splits(unittest.TestCase):
    def test_volumes_disjoint_and_each_tested_once(self):
        plan = ev.fold_plan(20261228)
        self.assertEqual(sorted(b for f in plan for b in f["test"]), list(range(27)))
        for fold in plan:
            groups = [set(fold[k]) for k in ("train", "validation", "calibration", "test")]
            self.assertEqual(sum(map(len, groups)), 27)
            self.assertEqual(len(set().union(*groups)), 27)
        self.assertEqual(plan, ev.fold_plan(20261228))


@unittest.skipIf(np is None, "scientific packages are not installed")
class Operators(unittest.TestCase):
    def setUp(self):
        self.features = synthetic.toy_samples(5, (1,), boxes=1)[0][44]["features"]

    def test_reproducible_paired_and_read_only(self):
        before = {k: v.copy() for k, v in self.features.items()}
        single = degrade.observe(self.features, "noise_mass", 7, 0, 2.0)
        again = degrade.observe(self.features, "noise_mass", 7, 0, 2.0)
        np.testing.assert_array_equal(single["logM"], again["logM"])
        joint = degrade.observe(self.features, "aperture+noise_sfr", 7, 0, 2.0)
        alone = degrade.observe(self.features, "noise_sfr", 7, 0, 2.0)
        np.testing.assert_allclose(joint["logSFR"] - self.features["logSFR_half"],
                                   alone["logSFR"] - self.features["logSFR"])
        for name, value in before.items():
            np.testing.assert_array_equal(value, self.features[name])

    def test_redshift_error_is_common_to_mass_and_sfr(self):
        seen = degrade.observe(self.features, "redshift", 7, 0, 2.0)
        np.testing.assert_allclose(seen["logM"] - self.features["logM"],
                                   seen["logSFR"] - self.features["logSFR"])


@unittest.skipIf(np is None, "scientific packages are not installed")
class EndToEnd(unittest.TestCase):
    """Positive and negative controls through the real pairing and cross-fitting code."""

    def score(self, signal, shuffle=False, leak=False):
        samples = synthetic.toy_samples(11, (1,), signal=signal, noise=0.05, merged=0.0, lost=0.05)
        if shuffle:
            rng = np.random.default_rng(2)
            for box in samples.values():
                label = box[44]["horizons"][1]
                keep = label["fate"] != 2
                growth = label["y_mass"][keep] - box[44]["features"]["logM"][keep]
                label["y_mass"][keep] = box[44]["features"]["logM"][keep] + rng.permutation(growth)
        models = {"B1_knn": ["logM"], "QRF": ["logM", "logSFR"]}
        if leak:
            for box in samples.values():
                label = box[44]["horizons"][1]
                box[44]["features"]["g_r"] = np.nan_to_num(label["y_mass"])
            models["QRF"] = ["logM", "g_r"]
        plan = ev.fold_plan(20261228)[:3]
        scores, meta, _ = ev.run_cell(samples, {"toy": samples}, plan, 44, 1, models, jobs=2)
        return 1 - scores["toy"]["QRF"]["crps"].sum() / scores["toy"]["B1_knn"]["crps"].sum()

    def test_positive_control(self):
        self.assertGreater(self.score(0.25), 0.4)

    def test_no_signal(self):
        self.assertLess(abs(self.score(0.0)), 0.05)

    def test_shuffled_association(self):
        self.assertLess(abs(self.score(0.25, shuffle=True)), 0.05)

    def test_injected_leak_is_detectable(self):
        self.assertGreater(self.score(0.0, leak=True), 0.4)


@unittest.skipIf(np is None, "scientific packages are not installed")
class SfrShift(unittest.TestCase):
    def test_learned_models_are_not_shifted_by_emission_sfr(self):
        samples = synthetic.toy_samples(3, (1,))
        sfr = ev.gather(samples, [0, 1], 44, 1, target="sfr")
        mass = ev.gather(samples, [0, 1], 44, 1)
        self.assertTrue((sfr["base"] == 0).all())
        self.assertTrue((sfr["persist"] > 0).any())
        self.assertTrue((mass["base"] == mass["persist"]).all())


if __name__ == "__main__":
    unittest.main()
