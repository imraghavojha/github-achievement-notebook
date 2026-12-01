import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).with_name("diff_snapshots.py")


class DiffSnapshotsTests(unittest.TestCase):
    def run_diff(self, **changes):
        before = dict(username="octocat", merged_prs=4, accepted_answers=2,
                      top_repo="octocat/example", top_stars=10)
        with TemporaryDirectory() as directory:
            before_path = Path(directory) / "before.json"
            after_path = Path(directory) / "after.json"
            before_path.write_text(json.dumps(before), encoding="utf-8")
            after_path.write_text(json.dumps({**before, **changes}), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(before_path), str(after_path)],
                capture_output=True, text=True,
            )

    def test_reports_signed_changes_for_same_leader(self):
        result = self.run_diff(username="Octocat", merged_prs=6, accepted_answers=1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("merged_prs: 4 -> 6 (+2)", result.stdout)
        self.assertIn("accepted_answers: 2 -> 1 (-1)", result.stdout)
        self.assertIn("octocat/example stars: 10 -> 10 (+0)", result.stdout)

    def test_reports_each_leader_with_its_own_stars(self):
        result = self.run_diff(top_repo="octocat/other", top_stars=25)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            "Leading repository changed: octocat/example (10 stars) -> octocat/other (25 stars)",
            result.stdout,
        )
        self.assertNotIn("+15", result.stdout)

    def test_rejects_different_users(self):
        result = self.run_diff(username="hubot")
        self.assertEqual(result.returncode, 2)
        self.assertIn("snapshots describe different users", result.stderr)

    def test_rejects_an_invalid_count(self):
        result = self.run_diff(merged_prs=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("merged_prs must be a nonnegative integer", result.stderr)


if __name__ == "__main__":
    unittest.main()
