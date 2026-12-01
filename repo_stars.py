"""List a GitHub user's public, non-fork repositories by descending star count."""

import argparse
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", args.username):
        parser.error("expected a GitHub username")
    try:
        result = subprocess.run(
            ["gh", "api", "--paginate", f"users/{args.username}/repos?per_page=100",
             "--jq", ".[] | select(.fork == false and .private == false) | [.stargazers_count, .full_name] | @tsv"],
            text=True, stdout=subprocess.PIPE, check=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Unable to list repositories: {error}\n")
    rows = [line.split("\t", 1) for line in result.stdout.splitlines()]
    for stars, name in sorted(rows, key=lambda row: (-int(row[0]), row[1].lower())):
        print(f"{stars}\t{name}")


if __name__ == "__main__":
    main()
