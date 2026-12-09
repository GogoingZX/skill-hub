#!/usr/bin/env python3
"""Rebuild the problem index in a notebook repository's README.md.

The script scans the processed solution files under python/ and sql/, reads each file's name and header, and writes one table per language as the body of the "## Index" section of README.md.
Everything outside that section is left unchanged.
The section is found by its heading and not by HTML comment markers, because some Markdown editors display HTML comments as visible text.
The script reads only local files, so the index always matches the files on disk.
No third-party dependencies.

Typical usage example:

    python3 update_index.py /path/to/notebook-repository

Exit code 0 = the index was written; 1 = README.md has no "## Index" heading, or a solution file lacks a header item.
"""

import argparse
import pathlib
import re
import sys

SECTION_HEADING = "## Index"
SECTION_NOTE = "The `leetcode-notes` skill rebuilds this section from the files after every run. Do not edit it by hand."
LANGUAGES = (("python", "Python", ".py"), ("sql", "SQL", ".sql"))
NUMBER_RE = re.compile(r"^(\d{4})-")
TITLE_RE = re.compile(r"^- Title: (.+?)\s*$", re.MULTILINE)
LINK_RE = re.compile(r"^- Link: (\S+)\s*$", re.MULTILINE)
DIFFICULTY_RE = re.compile(r"^- Difficulty: (\w+)\s*$", re.MULTILINE)
SOLUTION_RE = re.compile(r"^(?:# )?Solution \d+( \(mine\))?:", re.MULTILINE)
TABLE_HEAD = "| No. | Problem | Difficulty | Topic | Solutions | LeetCode |\n| --- | --- | --- | --- | --- | --- |"


def read_entry(path: pathlib.Path, root: pathlib.Path) -> dict:
    """Read the index fields of one solution file.

    Args:
        path: The solution file, at <root>/<language>/<topic>/<name>.
        root: The repository root.

    Returns:
        A dict with the keys number, title, path, difficulty, topic, total, mine, and link.
        number, difficulty, and link are empty strings for a problem that is not from LeetCode.

    Raises:
        ValueError: The file has no Title item, or no solution block.
    """
    text = path.read_text(encoding="utf-8")
    title = TITLE_RE.search(text)
    if title is None:
        raise ValueError(f"no '- Title:' item in {path.relative_to(root)}")
    solutions = SOLUTION_RE.findall(text)
    if not solutions:
        raise ValueError(f"no solution block in {path.relative_to(root)}")
    number = NUMBER_RE.match(path.name)
    link = LINK_RE.search(text)
    difficulty = DIFFICULTY_RE.search(text)
    return {
        "number": number.group(1) if number else "",
        "title": title.group(1),
        "path": path.relative_to(root).as_posix(),
        "difficulty": difficulty.group(1) if difficulty else "",
        "topic": path.parent.name,
        "total": len(solutions),
        "mine": sum(1 for mark in solutions if mark),
        "link": link.group(1) if link else "",
    }


def collect_entries(root: pathlib.Path, folder: str, extension: str) -> list[dict]:
    """Collect the entries of one language, sorted by number, with unnumbered problems last.

    Args:
        root: The repository root.
        folder: The language folder name, such as python.
        extension: The file extension of that language, such as .py.

    Returns:
        One entry per file found at <root>/<folder>/<topic>/<name><extension>.

    Raises:
        ValueError: A file lacks a header item that the index needs.
    """
    entries = [read_entry(path, root) for path in (root / folder).glob(f"*/*{extension}")]
    return sorted(entries, key=lambda entry: (entry["number"] == "", entry["number"], entry["title"].lower()))


def render_table(heading: str, entries: list[dict]) -> str:
    """Render the entries of one language as a Markdown section.

    Args:
        heading: The language name shown in the section heading.
        entries: The entries of that language, already sorted.

    Returns:
        A level-3 heading with the number of problems, followed by the table.
    """
    rows = []
    for entry in entries:
        link = f"[link]({entry['link']})" if entry["link"] else "not from LeetCode"
        rows.append(
            f"| {entry['number']} | [{entry['title']}]({entry['path']}) | {entry['difficulty']} | {entry['topic']} "
            f"| {entry['total']} ({entry['mine']} mine) | {link} |"
        )
    return "\n".join([f"### {heading} ({len(entries)})", "", TABLE_HEAD] + rows)


def build_index(root: pathlib.Path) -> str:
    """Build the tables of the Index section.

    Args:
        root: The repository root.

    Returns:
        One section per language, separated by a blank line.

    Raises:
        ValueError: A file lacks a header item that the index needs.
    """
    sections = [render_table(heading, collect_entries(root, folder, extension)) for folder, heading, extension in LANGUAGES]
    return "\n\n".join(sections)


def replace_index_section(readme: str, index: str) -> str:
    """Replace the body of the README's Index section.

    The section starts at the heading line "## Index" and ends before the next level-2 heading, or at the end of the file.

    Args:
        readme: The current text of README.md.
        index: The new index text.

    Returns:
        The README text with the note and the new index as the body of the section.

    Raises:
        ValueError: The README has no "## Index" heading.
    """
    lines = readme.split("\n")
    if SECTION_HEADING not in lines:
        raise ValueError(f"README.md must contain the heading line '{SECTION_HEADING}'")
    start = lines.index(SECTION_HEADING)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    body = ["", SECTION_NOTE, "", index, ""]
    return "\n".join(lines[: start + 1] + body + lines[end:])


def main() -> int:
    """Run the command line interface."""
    parser = argparse.ArgumentParser(description="Rebuild the problem index in README.md.")
    parser.add_argument("root", help="the root folder of the notebook repository")
    args = parser.parse_args()

    root = pathlib.Path(args.root).resolve()
    readme_path = root / "README.md"
    try:
        index = build_index(root)
        updated = replace_index_section(readme_path.read_text(encoding="utf-8"), index)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    readme_path.write_text(updated, encoding="utf-8")
    print(f"index written: {index.count(' mine) |')} problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
