import unittest
from analysis.horizon import check_groups, empirical_crps, paired_gain, smoke


class HorizonTests(unittest.TestCase):
    def test_reference(self):
        for draws in ([4], [1, 3], [3, 1, 2, 1], [-3, 4, 0]):
            n = len(draws)
            first = sum(abs(x - 2) for x in draws) / n
            second = sum(abs(x-y) for x in draws for y in draws) / (2*n*n)
            self.assertAlmostEqual(empirical_crps(draws, 2), first-second)

    def test_groups(self):
        check_groups(train=[1, 1], validation=[2], test=[3])
        for bad in ([2], [], [None]):
            with self.assertRaises(ValueError):
                check_groups(train=[1], validation=[2], test=bad)

    def test_support(self):
        self.assertIsNone(paired_gain({1: 1}, {1: 0}))
        self.assertEqual(paired_gain({1: 1, 2: 2}, {2: 5, 1: 1}), 0.5)
        with self.assertRaises(ValueError):
            paired_gain({1: 1}, {2: 1})

    def test_invalid(self):
        for draws in ([], [float("nan")], [float("inf")]):
            with self.assertRaises(ValueError):
                empirical_crps(draws, 0)

    def test_smoke(self):
        self.assertFalse(smoke()["science_run"])
