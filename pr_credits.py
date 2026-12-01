"""Show the GitHub identities credited on each commit in a pull request."""

import argparse
import json
import subprocess

QUERY = """
query($owner:String!, $repo:String!, $number:Int!, $endCursor:String) {
  repository(owner:$owner,name:$repo) {
    pullRequest(number:$number) {
      commits(first:50,after:$endCursor) {
        pageInfo {hasNextPage endCursor}
        nodes {commit {oid authors(first:100) {
          totalCount nodes {name user {login}}
        }}}
      }
    }
  }
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", metavar="OWNER/REPO")
    parser.add_argument("number", type=int)
    args = parser.parse_args()
    parts = args.repository.split("/")
    if len(parts) != 2 or not all(parts) or args.number < 1:
        parser.error("expected OWNER/REPO and a positive PR number")
    owner, repo = parts
    cmd = ["gh", "api", "graphql", "--paginate", "--slurp", "-f", "query=" + QUERY,
           "-f", "owner=" + owner, "-f", "repo=" + repo, "-F", f"number={args.number}"]
    try:
        pages = json.loads(subprocess.check_output(cmd, text=True))
        for page in pages:
            pr = page["data"]["repository"]["pullRequest"]
            if pr is None:
                parser.exit(1, "Pull request not found\n")
            for node in pr["commits"]["nodes"]:
                commit = node["commit"]
                authors = commit["authors"]
                names = ["@" + a["user"]["login"] if a["user"] else a["name"]
                         for a in authors["nodes"]]
                if authors["totalCount"] > len(names):
                    names.append(f"(+{authors['totalCount'] - len(names)} more)")
                print(commit["oid"][:12], ", ".join(names))
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Unable to read pull request credits: {exc}\n")


if __name__ == "__main__":
    main()
