"""Offline integration tests for the GitHub report command-line scripts."""

import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
GH_STUB = """
import json
import os
from pathlib import Path
import sys

Path(os.environ["STUB_GH_ARGS"]).write_text(json.dumps(sys.argv[1:]))
sys.stdout.write(os.environ["STUB_GH_STDOUT"])
sys.stderr.write(os.environ["STUB_GH_STDERR"])
sys.exit(int(os.environ["STUB_GH_EXIT"]))
"""


class ReportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.bin_dir = Path(directory.name)
        self.args_file = self.bin_dir / "gh-args.json"
        stub = self.bin_dir / "gh"
        stub.write_text(
            f"#!/bin/sh\nexec {shlex.quote(sys.executable)} -E -s "
            f"{shlex.quote(str(self.bin_dir / 'stub.py'))} \"$@\"\n"
        )
        stub.chmod(0o755)
        (self.bin_dir / "stub.py").write_text(GH_STUB)

    def run_report(self, script, *args, stdout="", stderr="", status=0):
        self.args_file.unlink(missing_ok=True)
        env = {
            **os.environ,
            "PATH": str(self.bin_dir),
            "STUB_GH_ARGS": str(self.args_file),
            "STUB_GH_STDOUT": stdout,
            "STUB_GH_STDERR": stderr,
            "STUB_GH_EXIT": str(status),
        }
        return subprocess.run(
            [sys.executable, str(ROOT / script), *args],
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def assert_success(self, result, stdout):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, stdout)
        self.assertEqual(result.stderr, "")

    def assert_failure(self, result, message, status=1):
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)

    def gh_args(self):
        return json.loads(self.args_file.read_text())

    def test_merged_prs_counts_with_optional_repository_scope(self):
        for options, query_suffix in (
            ((), ""),
            (("--repo", "org/project"), " repo:org/project"),
        ):
            with self.subTest(options=options):
                result = self.run_report(
                    "merged_prs.py", "octo-cat", *options,
                    stdout='{"total_count":42,"incomplete_results":false}',
                )
                self.assert_success(result, "42\n")
                self.assertEqual(self.gh_args(), [
                    "api", "--method", "GET", "search/issues", "-f",
                    f"q=is:pr is:merged author:octo-cat{query_suffix}",
                    "-F", "per_page=1",
                ])

    def test_merged_prs_rejects_invalid_repository_before_calling_gh(self):
        result = self.run_report("merged_prs.py", "octocat", "--repo", "project")
        self.assert_failure(result, "OWNER/NAME", status=2)
        self.assertFalse(self.args_file.exists())

    def test_merged_prs_rejects_incomplete_or_invalid_response(self):
        for response, message in (
            ('{"total_count":42,"incomplete_results":true}', "incomplete results"),
            ('{"total_count":true}', "invalid search response"),
            ("not json", "invalid search response"),
        ):
            with self.subTest(response=response):
                result = self.run_report("merged_prs.py", "octocat", stdout=response)
                self.assert_failure(result, message)

    def test_accepted_answers_requests_only_answers_for_login(self):
        payload = {"data": {"user": {"repositoryDiscussionComments": {"totalCount": 7}}}}
        result = self.run_report(
            "accepted_answers.py", "octo-cat", stdout=json.dumps(payload),
        )
        self.assert_success(result, "7\n")
        args = self.gh_args()
        self.assertEqual(args[:5], ["api", "graphql", "--hostname", "github.com", "-f"])
        self.assertTrue(args[5].startswith("query="))
        self.assertIn("user(login: $login)", args[5])
        self.assertIn("onlyAnswers: true", args[5])
        self.assertIn("totalCount", args[5])
        self.assertEqual(args[6:], ["-f", "login=octo-cat"])

    def test_accepted_answers_reports_missing_user_and_invalid_count(self):
        for user, message in (
            (None, "was not found"),
            ({"repositoryDiscussionComments": {"totalCount": -1}}, "invalid answer count"),
        ):
            with self.subTest(user=user):
                response = json.dumps({"data": {"user": user}})
                result = self.run_report("accepted_answers.py", "octocat", stdout=response)
                self.assert_failure(result, message)

    def test_repo_stars_requests_filtered_pages_and_sorts_output(self):
        result = self.run_report(
            "repo_stars.py", "octocat",
            stdout="2\toctocat/tiny\n10\toctocat/Zebra\n10\toctocat/apple\n",
        )
        self.assert_success(result, "10\toctocat/apple\n10\toctocat/Zebra\n2\toctocat/tiny\n")
        self.assertEqual(self.gh_args()[:4], [
            "api", "--paginate", "users/octocat/repos?per_page=100", "--jq",
        ])
        query, = self.gh_args()[4:]
        for expression in (".fork == false", ".private == false", ".stargazers_count", ".full_name", "@tsv"):
            self.assertIn(expression, query)

    def test_gh_failure_is_reported_by_each_cli(self):
        for script, message in (
            ("merged_prs.py", "GitHub search failed: request failed"),
            ("accepted_answers.py", "request failed"),
            ("repo_stars.py", "Unable to list repositories"),
        ):
            with self.subTest(script=script):
                result = self.run_report(script, "octocat", stderr="request failed\n", status=5)
                self.assert_failure(result, message)
                self.assertTrue(self.args_file.exists())


if __name__ == "__main__":
    unittest.main()
