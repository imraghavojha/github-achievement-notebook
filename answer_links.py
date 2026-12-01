"""List the accepted GitHub Discussion replies visible for an account."""

import argparse
import json
import subprocess

QUERY = """
query($login:String!, $endCursor:String) {
  user(login:$login) {
    repositoryDiscussionComments(first:100, onlyAnswers:true, after:$endCursor) {
      nodes {url}
      pageInfo {hasNextPage endCursor}
    }
  }
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    args = parser.parse_args()
    try:
        pages = json.loads(subprocess.check_output(
            ["gh", "api", "graphql", "--paginate", "--slurp",
             "-f", "query=" + QUERY, "-f", "login=" + args.username], text=True))
        for page in pages:
            user = page["data"]["user"]
            if user is None:
                parser.exit(1, "GitHub user not found\n")
            for comment in user["repositoryDiscussionComments"]["nodes"]:
                print(comment["url"])
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Unable to list discussion answers: {error}\n")


if __name__ == "__main__":
    main()
