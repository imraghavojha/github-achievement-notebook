"""Print a JSON snapshot of a GitHub user's achievement activity."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


SCRIPT_DIR = Path(__file__).resolve().parent


def run_script(script, username):
    try:
        result = subprocess.run(
            [sys.executable, script, username],
            cwd=SCRIPT_DIR,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as error:
        detail = error.stderr.strip() or f"exit status {error.returncode}"
        raise RuntimeError(f"{script} failed: {detail}") from error
    except (OSError, UnicodeError) as error:
        raise RuntimeError(f"could not read results from {script}: {error}") from error
    return result.stdout.strip()


def parse_count(output, script):
    if not re.fullmatch(r"[0-9]+", output):
        raise ValueError(f"{script} returned an invalid count")
    return int(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username", help="GitHub username")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", args.username):
        parser.error("expected a GitHub username")

    try:
        merged_prs = parse_count(run_script("merged_prs.py", args.username), "merged_prs.py")
        accepted_answers = parse_count(
            run_script("accepted_answers.py", args.username), "accepted_answers.py"
        )
        repositories = run_script("repo_stars.py", args.username)
        top_repo = None
        top_stars = 0
        if repositories:
            stars, separator, name = repositories.splitlines()[0].partition("\t")
            if not separator or not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", name):
                raise ValueError("repo_stars.py returned an invalid repository row")
            top_repo = name
            top_stars = parse_count(stars, "repo_stars.py")
    except (RuntimeError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")

    print(json.dumps({
        "username": args.username,
        "merged_prs": merged_prs,
        "accepted_answers": accepted_answers,
        "top_repo": top_repo,
        "top_stars": top_stars,
    }, indent=2))


if __name__ == "__main__":
    main()
