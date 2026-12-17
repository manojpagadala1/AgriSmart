import unittest

from train import _balanced_subset


class BalancedSubsetTests(unittest.TestCase):
    def test_selects_at_most_requested_count_per_class_deterministically(self):
        class Dataset:
            targets = [0] * 5 + [1] * 3

        first = _balanced_subset(Dataset(), 2, seed=7)
        second = _balanced_subset(Dataset(), 2, seed=7)

        self.assertEqual(first.indices, second.indices)
        self.assertEqual(len(first.indices), 4)
        self.assertEqual(sum(index < 5 for index in first.indices), 2)
        self.assertEqual(sum(index >= 5 for index in first.indices), 2)

    def test_rejects_non_positive_class_limit(self):
        class Dataset:
            targets = [0]

        with self.assertRaises(ValueError):
            _balanced_subset(Dataset(), 0, seed=7)


if __name__ == "__main__":
    unittest.main()
