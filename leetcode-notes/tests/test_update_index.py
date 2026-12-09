"""Offline tests for update_index.py, run against a small repository built in a temporary folder."""

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import update_index

PYTHON_FILE = '''"""
- Title: {title}
- Link: https://leetcode.com/problems/{slug}/
- Difficulty: {difficulty}
"""


# ====
# Solution 1: Added
# ====

def added():
    pass


# ====
# Solution 2 (mine): Own
# ====

def own():
    pass
'''

SQL_FILE = """/*
- Title: Peak Timestamp
- Source: not from LeetCode
*/


/*
====
Solution 1 (mine): Running sum
====
*/

SELECT 1
"""

README = "# notebook\n\nintro\n\n## Index\n\nold\n\n## Next\n\ntail\n"


def make_repository(folder: str) -> pathlib.Path:
    """Create a repository with two Python files, one SQL file, and a README with an Index section."""
    root = pathlib.Path(folder)
    (root / "python" / "greedy").mkdir(parents=True)
    (root / "python" / "two-pointers").mkdir(parents=True)
    (root / "sql" / "window-function").mkdir(parents=True)
    (root / "python" / "greedy" / "0055-jump-game.py").write_text(
        PYTHON_FILE.format(title="Jump Game", slug="jump-game", difficulty="Medium"))
    (root / "python" / "two-pointers" / "0015-3sum.py").write_text(
        PYTHON_FILE.format(title="3Sum", slug="3sum", difficulty="Medium"))
    (root / "sql" / "window-function" / "peak-timestamp.sql").write_text(SQL_FILE)
    (root / "README.md").write_text(README)
    return root


class BuildIndexTest(unittest.TestCase):
    """Check the generated tables."""

    def test_rows_are_sorted_by_number_and_carry_every_field(self):
        with tempfile.TemporaryDirectory() as folder:
            index = update_index.build_index(make_repository(folder))
        lines = index.splitlines()
        self.assertEqual(lines[0], "### Python (2)")
        self.assertEqual(
            lines[4],
            "| 0015 | [3Sum](python/two-pointers/0015-3sum.py) | Medium | two-pointers | 2 (1 mine) "
            "| [link](https://leetcode.com/problems/3sum/) |")
        self.assertTrue(lines[5].startswith("| 0055 | [Jump Game](python/greedy/0055-jump-game.py)"))

    def test_problem_without_link_is_marked(self):
        with tempfile.TemporaryDirectory() as folder:
            index = update_index.build_index(make_repository(folder))
        self.assertIn(
            "|  | [Peak Timestamp](sql/window-function/peak-timestamp.sql) |  | window-function | 1 (1 mine) "
            "| not from LeetCode |", index)

    def test_file_without_title_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            root = make_repository(folder)
            (root / "python" / "greedy" / "0134-gas-station.py").write_text("# Solution 1 (mine): x\n")
            with self.assertRaises(ValueError):
                update_index.build_index(root)

    def test_file_outside_a_topic_folder_is_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            root = make_repository(folder)
            (root / "python" / "loose.py").write_text("x = 1\n")
            self.assertIn("### Python (2)", update_index.build_index(root))


class ReplaceIndexSectionTest(unittest.TestCase):
    """Check that only the Index section changes."""

    def test_text_outside_the_section_is_kept(self):
        updated = update_index.replace_index_section(README, "NEW")
        self.assertEqual(
            updated,
            "# notebook\n\nintro\n\n## Index\n\n" + update_index.SECTION_NOTE + "\n\nNEW\n\n## Next\n\ntail\n")

    def test_running_twice_gives_the_same_text(self):
        once = update_index.replace_index_section(README, "NEW")
        self.assertEqual(update_index.replace_index_section(once, "NEW"), once)

    def test_section_at_the_end_of_the_file(self):
        updated = update_index.replace_index_section("# notebook\n\n## Index\n\nold\n", "NEW")
        self.assertEqual(updated, "# notebook\n\n## Index\n\n" + update_index.SECTION_NOTE + "\n\nNEW\n")

    def test_level_3_headings_inside_the_section_do_not_end_it(self):
        once = update_index.replace_index_section(README, "### Python (1)\n\nrow")
        self.assertEqual(update_index.replace_index_section(once, "### Python (1)\n\nrow"), once)

    def test_missing_heading_is_an_error(self):
        with self.assertRaises(ValueError):
            update_index.replace_index_section("# notebook\n", "NEW")


if __name__ == "__main__":
    unittest.main()
