#!/usr/bin/env python3
"""Count the accepted GitHub Discussion answers visible to an authenticated viewer."""

import argparse
import json
import subprocess

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositoryDiscussionComments(first: 1, onlyAnswers: true) {
      totalCount
    }
  }
}
"""


def count_accepted_answers(login: str) -> int:
    result = subprocess.run(
        ["gh", "api", "graphql", "--hostname", "github.com",
         "-f", f"query={QUERY}", "-f", f"login={login}"],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "GitHub CLI request failed")

    try:
        response = json.loads(result.stdout)
        user = response["data"]["user"]
        if user is None:
            raise RuntimeError(f"GitHub user {login!r} was not found")
        count = user["repositoryDiscussionComments"]["totalCount"]
    except (ValueError, KeyError, TypeError) as exc:
        raise RuntimeError("Unexpected response from GitHub GraphQL") from exc

    if type(count) is not int or count < 0:
        raise RuntimeError("GitHub returned an invalid answer count")
    return count


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Print the number of GitHub Discussion comments authored by USERNAME "
            "that are currently marked as answers and visible to the authenticated "
            "GitHub CLI account. Requires gh authenticated to github.com."
        )
    )
    parser.add_argument("username", metavar="USERNAME")
    args = parser.parse_args()
    try:
        count = count_accepted_answers(args.username)
    except FileNotFoundError:
        parser.exit(1, "accepted_answers.py: GitHub CLI (gh) is required\n")
    except (RuntimeError, OSError) as exc:
        parser.exit(1, f"accepted_answers.py: {exc}\n")
    print(count)


if __name__ == "__main__":
    main()
