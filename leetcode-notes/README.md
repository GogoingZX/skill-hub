# leetcode-notes

An agent skill (Claude Code) that turns your raw LeetCode solution files into finished study notes that you can review later without opening LeetCode.

## What it does

One command processes every raw solution file: it looks up the problem from the link in the file, writes a fixed header, explains and reviews your own solution, adds a better solution when one exists, verifies every solution against the problem's examples, and files the note under its language and topic.

```mermaid
flowchart LR
    A["Raw file in playground"] --> B["Look up the problem"]
    B --> C["Write header and solution blocks"]
    C --> D["Verify on the examples"]
    D --> E["Rename and move to language and topic folder"]
    E --> F["Update recurring-issues.md"]
    F --> H["Rebuild the index in README.md"]
    H --> G["Report"]
```

A processed file holds these parts:

| Part | Content |
|---|---|
| Header | The official title, the link, the difficulty, the schema (SQL only), the question, and every example, copied from the problem statement. |
| Your solutions | Each marked `(mine)`, with the idea, the complexity and its derivation (Python) or the resource cost and optimization room (SQL), and a `Review` of the approach, the implementation, and the style. |
| Added solutions | Written by the skill, placed in front of yours, and present only when they are better or clearly different. A file holds at most 3 solutions. |

The skill guarantees the following:

- Your solution code is never changed. The skill only adds comments, and it confirms after writing that the code lines are identical.
- Nothing is overwritten or deleted. When the target path already exists, the source file stays in place and the report names the conflict.
- A problem is never filed twice. When a note of the same problem exists under any topic, the skill asks you to merge the new solution into it or to skip the file.
- The header is never filled from memory. When the lookup fails, the file stays untouched.
- No git command that changes the repository is run. Staging and committing stay with you.

The full procedure is in [SKILL.md](SKILL.md), and the exact form of a processed file is in [references/file-template.md](references/file-template.md).

## Usage

Run the skill from the root of your solutions repository.

| Command | Effect |
|---|---|
| `/leetcode-notes` | Processes every file directly under `playground/` and moves each one to `<language>/<topic>/`. |
| `/leetcode-notes <file-or-folder>` | Processes the named files where they are. Use this form to bring already filed solutions up to the current template. |

The skill runs only on an explicit request. Editing or discussing a solution file does not trigger it.

## What your repository needs

The skill expects this layout in the repository of the current working directory:

```
playground/                 raw solution files waiting to be processed, no subfolders
<language>/<topic>/<file>   processed files; <language> is python or sql
recurring-issues.md         issues that the reviews raise in two or more files; the skill creates it
README.md                   holds the problem index in its "## Index" section; the skill rewrites that section
```

A raw file must meet these conditions:

- Its extension is `.py` (Python) or `.sql` (SQL). Any other file is reported as unsupported.
- Its header comment holds the LeetCode problem link, or the line `Source: not from LeetCode` together with the question text. A file with neither is reported as "no link".

A processed file is named `<number>-<title-slug>.<extension>`, for example `0189-rotate-array.py`.

## Verification

| Language | How the solutions are checked |
|---|---|
| Python | Every solution, yours included, runs on every example from a throwaway script outside the repository. |
| SQL | Every solution runs on a local PostgreSQL or DuckDB when one is installed, on tables built from the examples only. Without an engine the queries are not run, and the report says "not run". The skill never installs an engine. |

Added SQL solutions are always PostgreSQL. A query of yours that does not run on PostgreSQL stays unchanged and gets a `Dialect note`.

## Layout

```
leetcode-notes/
├── SKILL.md                     # procedure the model follows
├── references/
│   └── file-template.md         # exact form of the header and the solution blocks
├── scripts/
│   ├── fetch_problem.py         # fetches one problem as JSON from its link
│   └── update_index.py          # rebuilds the problem index in the repository's README.md
└── tests/
    ├── test_fetch_problem.py    # unit tests for fetch_problem.py (python3 -m unittest)
    └── test_update_index.py     # unit tests for update_index.py
```

## Limitations

- `fetch_problem.py` reads LeetCode's GraphQL endpoint, which LeetCode does not document. Its fields can change without notice, and the script then exits with code 2.
- The statement of a paid problem is hidden. The skill keeps the question text that you wrote and fills the other header items.
- LeetCode's official solutions are not available without login. Every added solution is written and verified by the skill.

## Maintenance

- After modifying `scripts/`, run `python3 -m unittest discover -s tests` from this folder. The tests need no network access.
- Each rule lives in exactly one file: the procedure in `SKILL.md`, the file form in `references/file-template.md`. This README only summarizes and points to them.
- Versioning: [CHANGELOG.md](CHANGELOG.md) is the single version source. `SKILL.md` carries no version field.
