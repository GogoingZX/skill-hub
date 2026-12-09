# Solution file template

This file defines the exact form of a processed solution file. `SKILL.md` defines when and how to produce it.

## Shared rules

The following rules apply to Python and SQL files alike:

1. A file has one header block, followed by one to three solutions.
2. Every solution starts with its own solution block, and the code follows the block directly.
3. A divider line is exactly 100 characters wide. The title of a solution block sits between two `=` lines.
4. The title is `Solution N: <short name of the approach>`. The user's own solution is `Solution N (mine): <short name>`.
5. Comments are in English. A comment line holds one complete sentence; a long sentence breaks only at its own punctuation.
6. Items inside a block are indented by 4 spaces under their item name.
7. Inline comments inside the code mark key steps only. They never restate what the line plainly does.

## Header block

The header holds these items in this order:

| Order | Item | Content | Applies to |
| --- | --- | --- | --- |
| 1 | `Title` | The official title, exactly as LeetCode writes it. For a problem that is not from LeetCode, a short title in title case. | all files |
| 2 | `Link` | The problem link without query parameters, or `Source: not from LeetCode`. | all files |
| 3 | `Difficulty` | `Easy`, `Medium`, or `Hard`, as LeetCode rates it. Omitted for a problem that is not from LeetCode. | all files |
| 4 | `Schema` | Every table: its name, its column table, and the notes below it. | SQL files |
| 5 | `Question` | The problem statement, including constraints and follow-up questions when the problem has them. | all files |
| 6 | `Example N` | `Input`, `Output`, and `Explanation` when the problem gives one. One item per example. | all files |

## Python file

The header is the module docstring. A solution block is made of `#` comment lines, never a triple-quoted string, because a triple-quoted string in the middle of a file is a statement and not a comment. The solution block carries the explanation, so a function that the skill adds has only a one-line docstring.

```python
"""
- Title: Rotate Array
- Link: https://leetcode.com/problems/rotate-array/
- Difficulty: Medium

- Question:
    Given an integer array nums, rotate the array to the right by k steps, where k is non-negative.

- Example 1:
    Input: nums = [1,2,3,4,5,6,7], k = 3
    Output: [5,6,7,1,2,3,4]
    Explanation:
        rotate 1 steps to the right: [7,1,2,3,4,5,6]
        rotate 2 steps to the right: [6,7,1,2,3,4,5]
        rotate 3 steps to the right: [5,6,7,1,2,3,4]
"""


# ==================================================================================================
# Solution 1: Three reversals
# ==================================================================================================
# Idea:
#     Why the approach gives the right answer, written so that the solution can be recalled without reading the code.
# Time: O(n)
#     How the bound follows from the code: which loop runs how many times, and what one iteration costs.
# Space: O(1)
#     What extra memory the code allocates, and why it does or does not grow with the input.
# --------------------------------------------------------------------------------------------------

def rotate_by_reversal(nums: list[int], k: int) -> None:
    ...


# ==================================================================================================
# Solution 2 (mine): Pop from the end and insert at the front
# ==================================================================================================
# Idea:
#     ...
# Time: O(n * (k % n))
#     ...
# Space: O(1)
#     ...
# Review:
#     Approach: not optimal. Simulating one step at a time makes the cost grow with k; reverse or slice instead, see Solution 1.
#     Implementation: correct. The final "return None" is redundant, because a function without a return already returns None.
#     Style: popup is an unclear name; last says what the value is.
# --------------------------------------------------------------------------------------------------

def rotate(nums: list[int], k: int) -> None:
    ...
```

Rules for the `Time` and `Space` items:

1. The first line gives the bound in big-O notation and names every variable it uses.
2. The indented lines derive the bound from the code. A bare bound without a derivation is not allowed.
3. When a library call dominates the cost (a sort, an insert at the front of a list), the derivation names that call and its cost.

## SQL file

The header and every solution block are block comments. `/*` stands alone on its first line and `*/` stands alone on its last line. Text inside a block comment must not contain the two characters that close a comment.

```sql
/*
- Title: Rising Temperature
- Link: https://leetcode.com/problems/rising-temperature/
- Difficulty: Easy

- Schema:
    Table: Weather
    +---------------+---------+
    | Column Name   | Type    |
    +---------------+---------+
    | id            | int     |
    | recordDate    | date    |
    | temperature   | int     |
    +---------------+---------+
    id is the column with unique values for this table.

- Question:
    Write a solution to find all dates' id with higher temperatures compared to its previous calendar dates (yesterday).

- Example 1:
    Input:
        Weather table:
        +----+------------+-------------+
        | id | recordDate | temperature |
        +----+------------+-------------+
        | 1  | 2015-01-01 | 10          |
        | 2  | 2015-01-02 | 25          |
        +----+------------+-------------+
    Output:
        +----+
        | id |
        +----+
        | 2  |
        +----+
    Explanation:
        In 2015-01-02, the temperature was higher than the previous day (10 -> 25).
*/


/*
====================================================================================================
Solution 1 (mine): Self join on the previous calendar day
====================================================================================================
Idea:
    Why the query gives the right answer.
Resource cost:
    Table reads: how many times each table is read.
    Join: each join, what it matches, and how many rows it can produce.
    Sort or group: each ORDER BY, GROUP BY, DISTINCT, and window function that needs sorting or hashing.
Optimization:
    Room: yes or no.
    Cause: the step or the logic of the query that costs more than the problem needs.
    Fix: the change to make.
    Gain: what improves after the change (fewer table reads, one fewer sort, less memory, fewer rows carried).
Review:
    Approach: whether the way of solving the problem is the best one, and what to use instead when it is not.
    Implementation: whether the query is correct, and which steps are redundant, missing, or simpler in another form.
    Style: at most two short remarks on naming, layout, and consistency.
Dialect note:
    What PostgreSQL rejects in this query, and why.
    Before:
        the lines of the query as the user wrote them
    After:
        the same lines in PostgreSQL syntax
*/

SELECT ...
```

Rules for the `Review` item, for Python and SQL alike:

1. `Review` appears only in a block of the user's own solution. Its purpose is to improve the user's problem solving and coding, so `Approach` and `Implementation` carry the weight and `Style` stays short.
2. Position: the last item of a Python block, after `Space`. In a SQL block, after `Optimization` and before `Dialect note`.
3. Each line starts with its verdict. `Approach`: `optimal`, `sound`, or `not optimal`. `Implementation`: `correct` or `wrong`. Then name the concrete point and the concrete change; never give general advice.
4. `Approach` judges the idea: is it the best known way, is it more general or more special than the problem needs, and what the better idea is.
5. `Implementation` judges the code as written: a wrong result with the smallest input that shows it, an unhandled edge case, a redundant step, a simpler equivalent form.
6. `Style` gives at most two remarks. When nothing is worth changing, write `Style: clear.`
   - Python: judge against the Google Python Style Guide. When the user's own guide exists at `~/Desktop/ai-workspace/docs/python-style-guide.md`, read it first: it records the user's choices where they differ from Google (for example a code line width of 120), and those choices win.
   - Python: never remark on a missing docstring of the user's solution function, because the solution block already explains the function.
   - SQL: Google publishes no SQL style guide, and the user has decided to adopt no other standard. Limit the remarks to consistency inside the file (keyword case, one form for the same operation) and to names that hide the intent.
7. State each fact once. Correctness belongs to `Review`, cost belongs to `Time`, `Space`, `Resource cost`, and `Optimization`. When a point is already made there, `Review` refers to it instead of repeating it.
8. A claim that a solution is wrong must be confirmed by running it, or else be marked as unconfirmed.
9. The user's code is never changed. A better form is described in the review, or shown by another solution in the file.

Rules for the `Dialect note` item:

1. The SQL dialect of this notebook is PostgreSQL. Every solution the skill adds uses PostgreSQL syntax only, and every subquery in FROM has an alias.
2. `Dialect note` appears only in a block of the user's own solution, and only when that solution does not run on PostgreSQL as written. The user's code stays unchanged; the note shows the changed lines so that the user can compare.
3. `Before` and `After` show only the lines that change, with enough surrounding lines to locate them.

Rules for the `Resource cost` and `Optimization` items:

1. `Resource cost` lists only the steps the query has. A query with no join has no `Join` line.
2. `Optimization` always has the `Room` line. When `Room` is `no`, one more line says why the query is already as cheap as the problem allows, and the `Cause`, `Fix`, and `Gain` lines are omitted.
3. When another solution in the same file is the fix, the `Fix` line names it, for example `Fix: see Solution 1.`
4. The analysis comes from the logic of the query, not from a measured execution plan. Never state a measured number, and never claim what a specific database's optimizer does.
