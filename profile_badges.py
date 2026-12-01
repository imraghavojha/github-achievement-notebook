"""Print visible GitHub profile achievement slugs, one per line."""

import argparse
import http.client
import re
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen

SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class ProfileBadgeParser(HTMLParser):
    def __init__(self, username):
        super().__init__()
        self.username = username.lower()
        self.profile_url = f"https://github.com/{username}"
        self.is_profile = False
        self.has_achievement_section = False
        self.slugs = {}

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "meta" and attributes.get("property") == "profile:username":
            self.is_profile |= (attributes.get("content") or "").lower() == self.username

        if tag == "a":
            href = attributes.get("href")
        elif tag == "img" and attributes.get("data-hovercard-type") == "achievement":
            href = attributes.get("data-hovercard-url")
        else:
            return
        if not href:
            return

        try:
            link = urlsplit(urljoin(self.profile_url, href))
        except ValueError:
            return
        if link.scheme != "https" or link.netloc.lower() != "github.com":
            return

        if tag == "a" and link.path.rstrip("/").lower() == f"/{self.username}":
            query = parse_qs(link.query)
            if query.get("tab") == ["achievements"]:
                self.has_achievement_section = True
                slugs = query.get("achievement", [])
                if len(slugs) == 1 and SLUG.fullmatch(slugs[0]):
                    self.slugs[slugs[0]] = None
        elif tag == "img":
            parts = link.path.strip("/").split("/")
            if (len(parts) == 5 and parts[0] == "users" and parts[1].lower() == self.username
                    and parts[2] == "achievements" and parts[4] == "detail"
                    and SLUG.fullmatch(parts[3])):
                self.slugs[parts[3]] = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", args.username):
        parser.error("expected a GitHub username")

    badges = ProfileBadgeParser(args.username)
    request = Request(badges.profile_url, headers={"User-Agent": "profile-badges/1.0"})
    try:
        with urlopen(request, timeout=15) as response:
            html = response.read().decode(response.headers.get_content_charset() or "utf-8")
    except HTTPError as error:
        detail = "profile not found" if error.code == 404 else f"GitHub returned HTTP {error.code}"
        parser.exit(1, f"Unable to fetch {args.username}: {detail}\n")
    except (OSError, URLError, http.client.HTTPException, UnicodeError, LookupError) as error:
        parser.exit(1, f"Unable to read profile for {args.username}: {error}\n")

    badges.feed(html)
    badges.close()
    if not badges.slugs and not badges.is_profile:
        parser.exit(1, f"Unable to recognize the GitHub profile for {args.username}\n")
    if not badges.slugs and badges.has_achievement_section:
        parser.exit(1, "Found an Achievements section but could not read any badges\n")
    for slug in badges.slugs:
        print(slug)


if __name__ == "__main__":
    main()
