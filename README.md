# skill-hub

A library of reusable agent skills for development workflows and automation. Each top-level folder is one self-contained skill: a set of instructions, plus the scripts and reference files they need, that an agent such as Claude Code loads when the skill is invoked.

## Skills

| Skill | What it does | Invocation | Agents |
|---|---|---|---|
| [knowledge-wrapup](knowledge-wrapup/README.md) | Extracts reusable knowledge from a conversation or a file into validated knowledge cards, then merges the cards into curated notes in an Obsidian-friendly knowledge base. | `/knowledge-wrapup` or `/knowledge-wrapup <file-or-folder>` | Claude Code, Codex |
| [leetcode-notes](leetcode-notes/README.md) | Turns raw LeetCode solution files into finished study notes, verifies every solution, and files each note under its language and topic. | `/leetcode-notes` or `/leetcode-notes <file-or-folder>` | Claude Code |

Both skills run only when you invoke them explicitly, because both write files.

## Install

Claude Code loads personal skills from `~/.claude/skills/`. A symbolic link from that directory to a skill folder in this repository installs the skill, and every later edit in the repository takes effect without a reinstall.

The steps are:

1. Clone this repository to a permanent location. The links break when the repository moves.
2. Make sure that `~/.claude/skills/<skill-name>` does not exist yet. When that path is already a directory, `ln` creates the link inside it instead of failing, and the skill does not load.
3. From the repository root, create one link per skill that you want:

   ```
   ln -s "$(pwd)/knowledge-wrapup" ~/.claude/skills/knowledge-wrapup
   ln -s "$(pwd)/leetcode-notes" ~/.claude/skills/leetcode-notes
   ```

4. Start a new Claude Code session. The skill appears under its slash command.

The parts of the command are:

| Part | Meaning |
|---|---|
| `ln` | The program that creates links between files. |
| `-s` | Creates a symbolic link (a pointer to a path) instead of a hard link. |
| `"$(pwd)/knowledge-wrapup"` | The link target: the absolute path of the skill folder. `$(pwd)` expands to the current directory, and a symbolic link needs an absolute target to work from any location. |
| `~/.claude/skills/knowledge-wrapup` | The link itself. Its name must equal the skill name. |

To uninstall a skill, remove its link. The repository is not affected.

## Skill folder conventions

Every skill folder follows the same layout:

| Path | Required | Reader | Content |
|---|---|---|---|
| `SKILL.md` | yes | the agent | Frontmatter (`name`, `description` with the trigger conditions) and the procedure that the agent follows. |
| `README.md` | yes | people | What the skill does, how to invoke it, the folder layout, and how to maintain it. |
| `CHANGELOG.md` | yes | people | The version history. It is the only place where the version is recorded; versions follow [SemVer](https://semver.org/). |
| `references/` | no | the agent | Specifications and templates that `SKILL.md` tells the agent to read. |
| `scripts/` | no | the agent | Scripts that the procedure runs. Standard library only, no third-party dependencies. |
| `tests/` | when `scripts/` exists | people | Unit tests for the scripts, run with `python3 -m unittest discover -s tests` from the skill folder. |
| `assets/`, `docs/`, `evals/` | no | varies | Output templates, diagrams, and regression material. |

Each rule lives in exactly one file. `README.md` summarizes and points to `SKILL.md` and `references/`; it never restates a rule in full.

## Adding a skill

1. Create a folder named after the skill, in lowercase with hyphens.
2. Add the required files from the conventions table.
3. Add a row to the Skills table in this file.
4. Install the skill with a symbolic link, as described under Install.

## License

[GNU Affero General Public License v3.0](LICENSE).
