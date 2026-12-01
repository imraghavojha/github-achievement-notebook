"""Calculate GitHub achievement tiers from supplied counts."""

import argparse
from bisect import bisect_right

# Thresholds are in Default, Bronze, Silver, Gold order.
ACHIEVEMENTS = {
    "pull-shark": ("Pull Shark", (2, 16, 128, 1024)),
    "pair-extraordinaire": ("Pair Extraordinaire", (1, 10, 24, 48)),
    "galaxy-brain": ("Galaxy Brain", (2, 8, 16, 32)),
    "starstruck": ("Starstruck", (16, 128, 512, 4096)),
}
TIERS = ("Locked", "Default", "Bronze", "Silver", "Gold")


def tier_progress(metric, count):
    """Return the achievement name, current tier, next tier, and remaining count."""
    key = "-".join(metric.casefold().replace("_", " ").split())
    if key not in ACHIEVEMENTS:
        raise ValueError("unknown metric {!r}; choose from {}".format(
            metric, ", ".join(ACHIEVEMENTS)
        ))
    if count < 0:
        raise ValueError("count must be nonnegative")

    name, thresholds = ACHIEVEMENTS[key]
    reached = bisect_right(thresholds, count)
    if reached == len(thresholds):
        return name, TIERS[reached], None, 0
    return name, TIERS[reached], TIERS[reached + 1], thresholds[reached] - count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metric", help=", ".join(ACHIEVEMENTS))
    parser.add_argument("count", type=int, help="nonnegative achievement count")
    args = parser.parse_args()

    try:
        name, current, next_tier, remaining = tier_progress(args.metric, args.count)
    except ValueError as error:
        parser.error(str(error))

    target = f" to {next_tier}" if next_tier else " (highest tier reached)"
    print(f"{name}: {current} | {remaining} remaining{target}")


if __name__ == "__main__":
    main()
