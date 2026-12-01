#!/usr/bin/env python3
"""Print the number of merged pull requests authored by a GitHub user."""

import argparse
import json
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username", help="GitHub username")
    parser.add_argument("--repo", metavar="OWNER/NAME", help="limit the count to one repository")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", args.username):
        parser.error("expected a GitHub username")
    if args.repo is not None and not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repo):
        parser.error("--repo must be in OWNER/NAME format")

    query = f"is:pr is:merged author:{args.username}"
    if args.repo is not None:
        query += f" repo:{args.repo}"

    try:
        result = subprocess.run(
            ["gh", "api", "--method", "GET", "search/issues", "-f", f"q={query}",
             "-F", "per_page=1"],
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError:
        print("error: GitHub CLI (gh) was not found on PATH", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as error:
        detail = error.stderr.strip() or f"exit status {error.returncode}"
        print(f"error: GitHub search failed: {detail}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"error: could not run gh: {error}", file=sys.stderr)
        return 1

    try:
        response = json.loads(result.stdout)
        count = response["total_count"]
        if type(count) is not int or count < 0:
            raise ValueError("invalid total_count")
    except (ValueError, KeyError, TypeError):
        print("error: GitHub returned an invalid search response", file=sys.stderr)
        return 1

    if response.get("incomplete_results"):
        print("error: GitHub search returned incomplete results", file=sys.stderr)
        return 1

    print(count)
    return 0


if __name__ == "__main__":
    sys.exit(main())
