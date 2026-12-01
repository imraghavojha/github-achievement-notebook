"""Turn a saved account snapshot into a Markdown achievement progress table."""

import argparse
from pathlib import Path

from diff_snapshots import load_snapshot
from tiers import tier_progress


def render(snapshot):
    rows = ["| Achievement | Count | Estimated tier | Next target |",
            "| --- | ---: | --- | --- |"]
    for metric, field in [("pull-shark", "merged_prs"), ("galaxy-brain", "accepted_answers"),
                          ("starstruck", "top_stars")]:
        count = snapshot[field]
        name, current, next_tier, remaining = tier_progress(metric, count)
        target = f"{remaining} to {next_tier}" if next_tier else "Highest tier"
        rows.append(f"| {name} | {count} | {current} | {target} |")
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        snapshot = load_snapshot(args.snapshot)
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    print(render(snapshot))


if __name__ == "__main__":
    main()
