"""Offline tests for fetch_problem.py: link parsing, HTML conversion, and record building."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import fetch_problem


class SlugFromLinkTest(unittest.TestCase):
    """Check that the problem name is read from every common link form."""

    def test_plain_link(self):
        self.assertEqual(fetch_problem.slug_from_link("https://leetcode.com/problems/jump-game/"), "jump-game")

    def test_link_without_trailing_slash(self):
        self.assertEqual(fetch_problem.slug_from_link("https://leetcode.com/problems/jump-game"), "jump-game")

    def test_link_with_description_and_query(self):
        link = "https://leetcode.com/problems/jump-game/description/?envType=study-plan-v2&envId=top-interview-150"
        self.assertEqual(fetch_problem.slug_from_link(link), "jump-game")

    def test_link_with_digits(self):
        link = "https://leetcode.com/problems/the-latest-login-in-2020/"
        self.assertEqual(fetch_problem.slug_from_link(link), "the-latest-login-in-2020")

    def test_non_problem_link_is_rejected(self):
        with self.assertRaises(ValueError):
            fetch_problem.slug_from_link("https://leetcode.com/problemset/")


class HtmlToTextTest(unittest.TestCase):
    """Check that the statement keeps its text and line structure."""

    def test_paragraphs_are_separated_by_one_blank_line(self):
        self.assertEqual(fetch_problem.html_to_text("<p>First.</p>\n\n<p>Second.</p>"), "First.\n\nSecond.")

    def test_entities_and_inline_tags(self):
        fragment = "<p>Given <code>nums</code>, where <code>1 &lt;= n &lt;= 10<sup>4</sup></code>.</p>"
        self.assertEqual(fetch_problem.html_to_text(fragment), "Given nums, where 1 <= n <= 10^4.")

    def test_list_items(self):
        self.assertEqual(fetch_problem.html_to_text("<ul><li>one</li><li>two</li></ul>"), "- one\n- two")

    def test_preformatted_block_keeps_its_lines(self):
        fragment = "<pre><strong>Input:</strong> nums = [2,3]\n<strong>Output:</strong> true\n</pre>"
        self.assertEqual(fetch_problem.html_to_text(fragment), "Input: nums = [2,3]\nOutput: true")

    def test_non_breaking_space_becomes_a_space(self):
        self.assertEqual(fetch_problem.html_to_text("<p>a&nbsp;b</p>"), "a b")


class BuildRecordTest(unittest.TestCase):
    """Check the record that the script prints."""

    QUESTION = {
        "questionFrontendId": "55",
        "title": "Jump Game",
        "titleSlug": "jump-game",
        "difficulty": "Medium",
        "isPaidOnly": False,
        "content": "<p>Return <code>true</code>.</p>",
        "exampleTestcases": "[2,3,1,1,4]\n[3,2,1,0,4]",
        "topicTags": [{"slug": "array"}, {"slug": "greedy"}],
    }

    def test_free_problem(self):
        record = fetch_problem.build_record(self.QUESTION)
        self.assertEqual(record["number"], "0055")
        self.assertEqual(record["file_stem"], "0055-jump-game")
        self.assertEqual(record["link"], "https://leetcode.com/problems/jump-game/")
        self.assertEqual(record["topic_tags"], ["array", "greedy"])
        self.assertEqual(record["question_text"], "Return true.")

    def test_paid_problem_has_empty_statement(self):
        question = dict(self.QUESTION, isPaidOnly=True, content=None, exampleTestcases=None)
        record = fetch_problem.build_record(question)
        self.assertTrue(record["paid_only"])
        self.assertEqual(record["question_text"], "")
        self.assertEqual(record["example_testcases"], "")


if __name__ == "__main__":
    unittest.main()
