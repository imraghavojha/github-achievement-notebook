"""Compare two GitHub achievement snapshots for the same user."""

import argparse
import json
from pathlib import Path


COUNT_FIELDS = ("merged_prs", "accepted_answers")


def load_snapshot(path):
    try:
        with path.open(encoding="utf-8") as stream:
            snapshot = json.load(stream)
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error

    if not isinstance(snapshot, dict):
        raise ValueError(f"{path}: expected a JSON object")
    username = snapshot.get("username")
    if not isinstance(username, str) or not username.strip():
        raise ValueError(f"{path}: username must be a nonempty string")
    if "top_repo" not in snapshot:
        raise ValueError(f"{path}: top_repo is required")
    repo = snapshot["top_repo"]
    if repo is not None and (not isinstance(repo, str) or not repo.strip()):
        raise ValueError(f"{path}: top_repo must be a nonempty string or null")
    for field in (*COUNT_FIELDS, "top_stars"):
        count = snapshot.get(field)
        if type(count) is not int or count < 0:
            raise ValueError(f"{path}: {field} must be a nonnegative integer")
    if repo is None and snapshot["top_stars"] != 0:
        raise ValueError(f"{path}: top_stars must be zero when top_repo is null")
    return snapshot


def describe_leader(repo, stars):
    return "none" if repo is None else f"{repo} ({stars} stars)"


def compare_snapshots(before, after):
    if before["username"].casefold() != after["username"].casefold():
        raise ValueError(
            f"snapshots describe different users: {before['username']} and {after['username']}"
        )
    lines = [f"GitHub user: {after['username']}"]
    for field in COUNT_FIELDS:
        change = after[field] - before[field]
        lines.append(f"{field}: {before[field]} -> {after[field]} ({change:+d})")

    old_repo, new_repo = before["top_repo"], after["top_repo"]
    old_stars, new_stars = before["top_stars"], after["top_stars"]
    if old_repo is None and new_repo is None:
        lines.append("Leading repository: none")
    elif old_repo and new_repo and old_repo.casefold() == new_repo.casefold():
        lines.append(f"{new_repo} stars: {old_stars} -> {new_stars} ({new_stars - old_stars:+d})")
    else:
        old_leader = describe_leader(old_repo, old_stars)
        new_leader = describe_leader(new_repo, new_stars)
        lines.append(f"Leading repository changed: {old_leader} -> {new_leader}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        report = compare_snapshots(load_snapshot(args.before), load_snapshot(args.after))
    except ValueError as error:
        parser.error(str(error))
    print(report)


if __name__ == "__main__":
    main()
