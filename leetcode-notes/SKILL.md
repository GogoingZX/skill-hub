---
name: leetcode-notes
description: >
  Turn the user's raw LeetCode solution files into finished study notes: look up the
  problem from the link in the file, fill a fixed header (link, difficulty, question,
  examples), label and explain the user's own solution, add better solutions in front
  of it, state and derive the complexity (Python) or the resource cost and optimization
  room (SQL), verify, then rename the file and move it from playground/ into its
  <language>/<topic>/ folder. Trigger ONLY when the user explicitly invokes
  /leetcode-notes or explicitly asks to process, organize, or tidy the solutions in
  playground (for example "整理 playground", "把 playground 里的题解整理一下",
  "process my playground solutions"). Never trigger proactively, and never trigger
  because the user merely edits or discusses a solution file — this skill rewrites
  and moves files.
---

# leetcode-notes

Turn a raw solution file into a study note that the user can review later without opening LeetCode.

The skill works in the repository of the current working directory. That repository has this layout:

```
playground/                 raw solution files waiting to be processed, no subfolders
<language>/<topic>/<file>   processed files; <language> is python or sql
```

Two invocation forms:

- `/leetcode-notes` — process every file directly under `playground/`.
- `/leetcode-notes <file-or-folder>` — process the named files where they are. Use this form to bring already filed solutions up to the current template. A file processed this way keeps its folder unless its topic is wrong.

Read `references/file-template.md` before writing any file. It defines the exact form of the header and of the solution blocks.

## Rules that hold in every step

1. **The user's solution code is never changed.** Not its logic, not its names, not its formatting. Only comments are added around it and inside it. When the user's solution is wrong or slow, say so in its solution block; do not repair it.
2. **A file holds at most 3 solutions.** A better solution written by the skill has the first claim on one place. So the user's own solutions take at most 2 places when such a solution exists, and at most 3 places when the user's own solution is already the best one. When the user has more solutions than places, ask which ones to keep (see "Merge").
3. **Add a solution only when it earns its place.** It must be better than the user's solution (a lower time or space bound, or for SQL a lower resource cost), or it must use a clearly different approach that is worth learning. When the user's solution is already the best one, the file holds only the user's solution.
4. **Order solutions from best to worst.** A better solution goes in front of the user's. When two solutions are equally good, the user's goes first.
5. **Every solution the skill adds is written by the skill and verified** (Step 4). LeetCode's official solutions are not available without login; never claim a solution comes from LeetCode.
6. **A language folder has exactly one level of subfolders.** Never create a folder inside a topic folder.
7. **Never overwrite and never delete.** When the target path already exists, leave the source file in place and report the conflict.
8. **Leave staging and committing to the user.** Run no git command that changes the repository.

## Step 0 — Preconditions

Check that the current repository has a `playground/` folder (first form) or that the named path exists (second form). When the check fails, stop and tell the user what is missing.

## Step 1 — Collect the files

Take the files directly under `playground/`, or the named files. The extension gives the language: `.py` is Python and `.sql` is SQL. List any other file in the report as unsupported and leave it untouched.

For each file, find the problem link in the header comment.

- A LeetCode link: continue with Step 2.
- A line `Source: not from LeetCode`: skip Step 2 and use the question text that the file already holds.
- Neither: leave the file untouched and list it in the report as "no link".

## Step 2 — Look up the problem

Run the bundled script once per file:

```
python3 <skill-dir>/scripts/fetch_problem.py "<link>"
```

The script prints a JSON record with `number`, `title` (the official title, copied into the header as it is), `link`, `file_stem`, `difficulty`, `paid_only`, `topic_tags`, `question_text`, and `example_testcases`.

- Exit code 1 (bad link or unknown problem) or 2 (request failed): leave the file untouched and report it with the script's message. Never fill the header from memory.
- `paid_only` is true: the statement is hidden. Keep the question text the user wrote, fill the other header items, and note it in the report.

### Duplicate check

Before writing anything, look for a filed note of the same problem: a file named `<file_stem>.<extension>` in any topic folder of the same language. For a problem that is not from LeetCode, compare by file name. Skip this check for a file that is processed in place (second invocation form).

When a filed note exists, stop work on this file and ask the user to choose:

- **Merge**: add the user's new solution to the filed note (see "Merge").
- **Skip**: leave the new file in `playground/` untouched and report it.

Never file the same problem twice, and never choose for the user.

## Merge — when the problem is already filed

The filed note is the base. Its header stays, and Steps 3 to 5 apply to it with these changes:

1. Add each solution of the new file as a further `(mine)` solution, with its full solution block and `Review`. A new solution whose code equals a solution already in the note is not added; say so in the report.
2. Rank all solutions again from best to worst.
3. When the note now has more than 3 solutions, remove solutions in this order until the limit holds:
   1. Solutions written by the skill that are not the best solution of the file, worst first.
   2. Never the skill's best solution while it is better than every solution of the user.
   3. Never a solution of the user without asking. When the user's solutions exceed their places (rule 2), list each of them with a short introduction (its approach in one sentence, its complexity or resource cost, whether it is correct, and when it was added if that is known), and ask which ones to keep.
4. Re-evaluate the topic from the new Solution 1. When it changes, move the note to the new topic folder.
5. Verify every solution of the merged note (Step 4). Only then move the new file out of `playground/`: its content now lives in the note.

## Step 3 — Write the file

Build the file in this order, following `references/file-template.md`:

1. **Header.** Fill `Title`, `Link`, `Difficulty`, `Schema` (SQL), `Question`, and every `Example` from the record. Copy the statement's wording; do not paraphrase it.
2. **The user's solutions.** Mark each one `(mine)`. Write its solution block: the idea, then for Python the time and space complexity with their derivations, for SQL the resource cost, the optimization room, and a dialect note when one is needed. End the block with the `Review` item: a short verdict on the approach, the implementation, and the style, written to help the user improve. Add inline comments at the key steps. Keep comments the user already wrote.
3. **Added solutions.** Apply rules 2 to 5 above. Write each added solution in the file's language. SQL is always PostgreSQL: when the user's own query does not run on PostgreSQL, keep it unchanged and add a `Dialect note` to its block. Give an added Python function a descriptive name that differs from the user's function names. Code and comments that the skill adds follow the same style standard that the `Review` item applies (see `references/file-template.md`): for Python that includes a one-line docstring, two spaces before an inline comment, and no statement that does nothing.

For an unfinished user solution (an empty body, a stub), keep it as it is, state in its block that it is unfinished, and add a working solution in front of it.

## Step 4 — Verify

Python: run every solution in the file, the user's included, on every example of the problem, and compare with the expected output. Call the functions from a throwaway script outside the repository; do not add test code to the solution file.

- An added solution fails: fix it or remove it. Never file an unverified added solution.
- The user's solution fails: keep the code, and state in its block which example fails and why.

SQL: check for a local engine with `command -v psql duckdb`. With PostgreSQL, build the tables from the examples and run every solution. With only DuckDB, do the same, but treat the run as a check of the result and not of the dialect: DuckDB accepts some syntax that PostgreSQL rejects (a subquery in FROM without an alias, a quoted string as a column alias), so still check each query against PostgreSQL's rules by reading it. With no engine, do not run the queries, and say "not run" in the report. Never install an engine or a parser to make the check possible.

A run must leave nothing behind and must not touch the user's data. These conditions are mandatory:

- DuckDB: start it without a database file, so that it uses an in-memory database, and run it non-interactively with `-c`. Never pass a file name, and never run `ATTACH`, `COPY`, `EXPORT`, `INSTALL`, or `LOAD`.
- PostgreSQL: never connect to an existing database of the user. Run only when a throwaway database can be created for the run and dropped after it; otherwise treat PostgreSQL as not available.
- Both: create only the tables of the problem, filled with the rows of the examples, and read and write nothing else.
- Any helper script for the run lives outside the repository.

A user's query that fails only because of its dialect is reported as such, and gets a `Dialect note`.

After writing, confirm that the user's code is unchanged: compare the file's code lines, comments removed, with the original's.

## Step 5 — File it

1. **Name.** The file name is `<file_stem>.<extension>`, for example `0189-rotate-array.py`. A problem that is not from LeetCode keeps a lowercase hyphenated name without a number.
2. **Topic.** Pick one topic: the main technique of Solution 1. List the existing folders under the language folder first and reuse one whenever it fits. Create a new topic folder only when none fits; name it in lowercase with hyphens. `topic_tags` from the record are candidates, not the answer.
3. **Move.** Move the file to `<language>/<topic>/<name>`. Nothing stays in `playground/` for a processed file.

## Step 6 — Update the recurring issues

`recurring-issues.md` in the repository root lists the issues that the reviews raise in two or more files, one table per language, with the columns `Issue`, `Do instead`, `Seen in`, and `Last seen`. Create the file with that layout when it is missing.

After the files of this run are written, compare each new `Review` and `Dialect note` with the file:

1. The issue is already listed: add the file's number or name to `Seen in`, unless it is there already, and set `Last seen` to today's date.
2. The issue is not listed, but the review of at least one other file in the repository raises the same issue: add a row that names every file that shows it.
3. The issue appears in one file only: add nothing.

Never remove a row and never remove a file from `Seen in`: the file is a history, and an old `Last seen` date is how the user sees that a habit is gone. Word an issue as a habit that can recur, not as the story of one solution.

## Step 7 — Update the index

Rebuild the problem index in the repository's `README.md`:

```
python3 <skill-dir>/scripts/update_index.py <repository-root>
```

The script reads the name and the header of every filed note and rewrites the body of the README's `## Index` section, from that heading to the next level-2 heading. Never edit that section by hand. Exit code 1 means that the `## Index` heading is missing or that a note lacks its `Title` item: fix the cause and run the script again. Run it also after a file was moved or renamed outside a normal run.

## Step 8 — Report

Report one row per file: its new path, which solutions were added and why, whether each solution passed the examples (or "not run" for SQL), which rows of `recurring-issues.md` were added or updated, whether the index was rebuilt, and anything left undone (no link, unsupported file, request failed, duplicate waiting for the user's choice, path conflict, paid problem). State plainly what was not verified.
