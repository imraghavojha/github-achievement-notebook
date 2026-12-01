import unittest

from profile_badges import ProfileBadgeParser


PROFILE_HTML = """
<meta property="profile:username" content="sample-user">
<a href="/sample-user?tab=achievements">Achievements</a>
<a href="/sample-user?achievement=starstruck&amp;tab=achievements">Badge</a>
<a href="https://github.com/sample-user?tab=achievements&amp;achievement=starstruck">Duplicate</a>
<img data-hovercard-type="achievement"
     data-hovercard-url="/users/sample-user/achievements/pair-extraordinaire/detail?hovercard=1">
<a href="https://example.com/sample-user?tab=achievements&amp;achievement=unrelated">External</a>
<a href="/another-user?tab=achievements&amp;achievement=unrelated">Other profile</a>
"""


class ProfileBadgeParserTest(unittest.TestCase):
    def test_extracts_distinct_profile_badges_in_page_order(self):
        parser = ProfileBadgeParser("Sample-User")
        parser.feed(PROFILE_HTML)
        parser.close()

        self.assertTrue(parser.is_profile)
        self.assertTrue(parser.has_achievement_section)
        self.assertEqual(list(parser.slugs), ["starstruck", "pair-extraordinaire"])


if __name__ == "__main__":
    unittest.main()
