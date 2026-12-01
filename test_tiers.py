import unittest

from tiers import tier_progress


class TierBoundaryTests(unittest.TestCase):
    def test_threshold_edges(self):
        cases = {
            "Pull Shark": (2, 16, 128, 1024),
            "Pair Extraordinaire": (1, 10, 24, 48),
            "Galaxy Brain": (2, 8, 16, 32),
            "Starstruck": (16, 128, 512, 4096),
        }
        tiers = ("Locked", "Default", "Bronze", "Silver", "Gold")
        for name, thresholds in cases.items():
            for index, threshold in enumerate(thresholds):
                current = tiers[index + 1]
                for delta in (-1, 0, 1):
                    count = threshold + delta
                    with self.subTest(achievement=name, threshold=threshold, count=count):
                        if delta == -1:
                            expected = (name, tiers[index], current, 1)
                        elif current == "Gold":
                            expected = (name, current, None, 0)
                        else:
                            expected = (
                                name, current, tiers[index + 2],
                                thresholds[index + 1] - count,
                            )
                        self.assertEqual(tier_progress(name, count), expected)


if __name__ == "__main__":
    unittest.main()
