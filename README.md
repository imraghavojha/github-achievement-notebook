# GitHub achievement notebook

Small command-line tools for checking the activity behind GitHub profile achievements. Run them from a terminal with Python 3 and an authenticated GitHub CLI.

GitHub awards and displays the badges. Counts from search depend on which repositories the signed-in account can access.

## Check an account

Install [GitHub CLI](https://cli.github.com/), run `gh auth login`, then clone this repository. The reports use Python's standard library.

```sh
python3 snapshot.py octocat > before.json
python3 progress_report.py before.json
python3 profile_badges.py octocat
```

The Markdown report estimates tiers from the saved counts. The profile command reads the badges GitHub actually displays. To compare activity later, save a second snapshot and run `python3 diff_snapshots.py before.json after.json`.

## Inspect the underlying activity

| Command | Result |
| --- | --- |
| `python3 merged_prs.py USERNAME --repo OWNER/REPO` | Merged PRs the user opened in one repository. Omit the repository option for the account-wide count. |
| `python3 pr_credits.py OWNER/REPO NUMBER` | GitHub identities credited on each commit in a PR |
| `python3 accepted_answers.py USERNAME` | Number of visible accepted Discussion replies |
| `python3 answer_links.py USERNAME` | Direct links to those replies |
| `python3 repo_stars.py USERNAME` | Public source repositories ranked by stars |
| `python3 tiers.py starstruck 11` | Estimated tier and distance to the next threshold for a supplied count |

The [achievement guide](docs/achievements.md) lists the thresholds and their sources. Run the offline tests with `python3 -m unittest discover -v`.
