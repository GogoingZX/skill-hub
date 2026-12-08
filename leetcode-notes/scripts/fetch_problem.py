#!/usr/bin/env python3
"""Fetch one LeetCode problem as JSON, given its link.

The LeetCode website reads problem data from a GraphQL endpoint that needs no login for free problems.
This script asks that endpoint for one problem and prints the fields that a solution file's header needs.
The endpoint is not documented by LeetCode, so its fields can change without notice.
No third-party dependencies.

Typical usage example:

    python3 fetch_problem.py https://leetcode.com/problems/jump-game/

Exit code 0 = the problem was found; 1 = the link is not a problem link or the problem does not exist;
2 = the request failed (network error or an unexpected response).
"""

import argparse
import html.parser
import json
import re
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://leetcode.com/graphql"
QUERY = (
    "query($slug: String!) { question(titleSlug: $slug) {"
    " questionFrontendId title titleSlug difficulty isPaidOnly content exampleTestcases topicTags { slug } } }"
)
SLUG_RE = re.compile(r"/problems/([a-z0-9]+(?:-[a-z0-9]+)*)(?:[/?#]|$)")
BLOCK_TAGS = {"p", "pre", "ul", "ol", "div", "table", "tr"}


class _TextExtractor(html.parser.HTMLParser):
    """Collect the visible text of an HTML fragment, keeping its line structure."""

    def __init__(self):
        """Create an extractor with an empty buffer."""
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "br":
            self.parts.append("\n")
        elif tag == "li":
            self.parts.append("- ")
        elif tag == "sup":
            self.parts.append("^")
        elif tag == "sub":
            self.parts.append("_")

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS:
            self.parts.append("\n\n")
        elif tag == "li":
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data)


def slug_from_link(link: str) -> str:
    """Return the problem name part of a LeetCode problem link.

    Args:
        link: A link such as https://leetcode.com/problems/jump-game/description/?envType=study-plan-v2.

    Returns:
        The problem name used in the link, such as jump-game.

    Raises:
        ValueError: The link has no /problems/<name> part.
    """
    match = SLUG_RE.search(link)
    if match is None:
        raise ValueError(f"not a LeetCode problem link: {link}")
    return match.group(1)


def html_to_text(fragment: str) -> str:
    """Convert a problem statement from HTML to plain text.

    Args:
        fragment: The HTML of the problem statement.

    Returns:
        The visible text, with one blank line between blocks and no trailing spaces.
    """
    extractor = _TextExtractor()
    extractor.feed(fragment)
    extractor.close()
    text = "".join(extractor.parts).replace("\xa0", " ")
    lines = [line.rstrip() for line in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def build_record(question: dict) -> dict:
    """Turn the endpoint's question object into the record this script prints.

    Args:
        question: The value of data.question in the endpoint's response.

    Returns:
        A dict with the keys number, title, slug, link, file_stem, difficulty, paid_only, topic_tags,
        question_text, and example_testcases.
        question_text is empty for a paid problem, because the endpoint hides its statement.
    """
    number = question["questionFrontendId"].zfill(4)
    slug = question["titleSlug"]
    return {
        "number": number,
        "title": question["title"],
        "slug": slug,
        "link": f"https://leetcode.com/problems/{slug}/",
        "file_stem": f"{number}-{slug}",
        "difficulty": question["difficulty"],
        "paid_only": question["isPaidOnly"],
        "topic_tags": [tag["slug"] for tag in question["topicTags"]],
        "question_text": html_to_text(question["content"] or ""),
        "example_testcases": question["exampleTestcases"] or "",
    }


def fetch_question(slug: str) -> dict:
    """Request one problem from the endpoint.

    Args:
        slug: The problem name used in the link.

    Returns:
        The value of data.question in the response, which is None when the problem does not exist.

    Raises:
        OSError: The request failed.
        ValueError: The response is not the expected JSON.
    """
    body = json.dumps({"query": QUERY, "variables": {"slug": slug}}).encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    request = urllib.request.Request(ENDPOINT, data=body, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if "data" not in payload or payload["data"] is None:
        raise ValueError(f"unexpected response: {json.dumps(payload)[:200]}")
    return payload["data"]["question"]


def main() -> int:
    """Run the command line interface."""
    parser = argparse.ArgumentParser(description="Fetch one LeetCode problem as JSON.")
    parser.add_argument("link", help="the problem link, for example https://leetcode.com/problems/jump-game/")
    args = parser.parse_args()

    try:
        slug = slug_from_link(args.link)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1

    try:
        question = fetch_question(slug)
    except (OSError, ValueError) as error:
        print(f"request failed: {error}", file=sys.stderr)
        return 2

    if question is None:
        print(f"problem not found: {slug}", file=sys.stderr)
        return 1

    print(json.dumps(build_record(question), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
