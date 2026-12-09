# Changelog — leetcode-notes

Format: [Keep a Changelog](https://keepachangelog.com/) spirit; versions follow [SemVer](https://semver.org/) — MAJOR: breaks compatibility with the file template or the repository layout, MINOR: adds behavior rules, PATCH: wording, fixes, and documentation only.

## [1.1.0] — 2026-12-10

### Added
- Duplicate check (`SKILL.md` Step 2): before a file is written, the skill looks for a filed note of the same problem in every topic folder of the same language. When one exists, the skill stops and asks the user to merge or to skip, so the same problem is never filed twice under two topics.
- Merge (`SKILL.md`, new section): the filed note is the base, the user's new solution is added as a further `(mine)` solution, all solutions are ranked again, and the topic is re-evaluated. When the note exceeds 3 solutions, the skill removes its own solutions that are not the best one first, never removes its best solution while it beats the user's, and asks the user which of their own solutions to keep, with a short introduction of each.
- `Title` header item (`references/file-template.md`): the official title, placed first in the header.
- Problem index (`SKILL.md` Step 7, `scripts/update_index.py`, `tests/test_update_index.py`): the script reads the name and the header of every filed note and rewrites one table per language as the body of the `## Index` section of the repository's `README.md`. The section is found by its heading, not by HTML comment markers, because some Markdown editors (Typora) display HTML comments as visible text. Tests 12 → 19.

### Changed
- Rule 2 (at most 3 solutions): a better solution written by the skill has the first claim on one place, so the user's own solutions take at most 2 places when such a solution exists, and at most 3 otherwise. Before, the skill added nothing when the user already had 3 solutions.
- The report step is now Step 8 and names the index and any duplicate that waits for the user's choice.

## [1.0.1] — 2026-12-09

### Added
- `README.md`: the description of the skill for people (what it does, usage, the repository layout it expects, verification, folder layout, limitations, maintenance).
- `CHANGELOG.md`: this file, now the single version source of the skill.

## [1.0.0] — 2026-12-09

### Added
- `SKILL.md`: the procedure in eight steps (preconditions, collect the files, look up the problem, write the file, verify, file it, update the recurring issues, report) and the eight rules that hold in every step, among them: the user's solution code is never changed, a file holds at most 3 solutions, nothing is overwritten or deleted.
- Two invocation forms: `/leetcode-notes` processes every file under `playground/`; `/leetcode-notes <file-or-folder>` processes the named files where they are.
- `references/file-template.md`: the exact form of the header block and the solution blocks for Python and SQL files.
- `scripts/fetch_problem.py`: fetches one problem as JSON from its link through LeetCode's GraphQL endpoint, standard library only; exit code 1 for a bad link or an unknown problem, 2 for a failed request.
- `tests/test_fetch_problem.py`: unit tests for the script.
- `recurring-issues.md` maintenance in the user's repository: issues that the reviews raise in two or more files, one table per language.
