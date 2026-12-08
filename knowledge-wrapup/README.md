# knowledge-wrapup

An agent skill (Claude Code and Codex) that turns your conversations (and your own notes/PDFs) into a curated, Obsidian-friendly knowledge base — via a strict "knowledge card" middleware layer.

## What it does

![knowledge-wrapup data flow by tier: sources and the vocabulary feed the cards, cards feed the notes and the index, the diary is written beside the main path, and the report leaves the vault](docs/assets/data-flow.drawio.svg)

One command runs the whole pipeline: extract knowledge from the current conversation (or a file), filter it through three gates, match it against your existing notes, write one validated card per surviving candidate, integrate each card into a curated note, append a diary section, and report. Each horizontal band is one tier of stored artifacts; a process sits in the band of the artifact it writes, and the run report sits below the bands because it is not stored. The diagram's editable source is `docs/assets/data-flow.drawio`; the SVG embeds the same XML, so either file opens in draw.io.

The vault is tiered. Knowledge enters from two kinds of source, passes through exactly one intermediate tier, and ends in one curated tier; a navigation file sits on top of the curated tier. Two tiers sit off that path: a vocabulary you maintain, which the skill reads whenever it classifies or validates, and a record the skill writes but never extracts from. Along the path, data moves one tier at a time and never back: a note is built only from cards, and a card only from one source.

| Tier | Artifact | Role | Consumed by |
|---|---|---|---|
| Source | the conversation, or your own file (`.md`, `.txt`, PDF; a copy lands in `sources/`) | raw input; the skill never edits it | Step 1 extraction and, in conversation mode, the diary |
| Vocabulary | `TAXONOMY.md` | the controlled vocabulary of domains and tags; yours to edit, and the skill adds an entry only when nothing fits and announces it | the skill when it assigns a card's domain, the card and note validators, and the index script |
| Intermediate | a card in `cards/` | one validated extraction unit per candidate: one topic, one source, one date; machine-facing, frozen after merge | Step 5 integration; afterwards only the provenance check reads its frontmatter |
| Final | a curated note in `notes/<domain>/` | the knowledge base proper: one living, bilingual note per topic, accumulating every card on that topic | you, and later runs when they match new candidates against it |
| Navigation | `INDEX.md` | the map over the final tier: one line per note, placed and sorted by the index script; derived from the notes | you |
| Record | a diary section in `conversation-<agent>/` | the chronological record of what was discussed, project-specific topics included; a by-product that no step extracts from. In conversation mode it is also the file each card's `source_ref` points at | you; the skill reads today's section only to detect a rerun, and the provenance check only confirms the file still exists |

The run report in the chat is the only output that is not stored in the vault. Each tier is described in detail under Concepts.

## Concepts

The vault is a plain folder (your Obsidian vault) holding four content layers, a vocabulary file, and an index file. Data flows one way: sources feed the diary and the cards; only cards feed the notes. No step extracts from the diary; the skill reads it only to detect a rerun of the same session.

| Layer | Path | What it holds | Written by | Lifecycle |
|---|---|---|---|---|
| Sources | `sources/` | A copy of every file extracted in file mode, so each card's `source_ref` stays valid if the original moves | the skill, file mode only | written once |
| Diary | `conversation-<agent>/conversation-{yyyyMMdd}.md` | One section per run: every topic discussed, project-specific ones included, each with a summary, details, and a translation block | the skill, conversation mode only | append-only; you may edit it, the skill never rewrites it |
| Cards | `cards/{topic}--{yyyyMMdd}.md` | One extraction unit: one topic, one source, one date, English only, fixed schema | the skill | frozen after creation; `status` goes from raw to merged |
| Notes | `notes/<domain>/<topic>.md` | The curated, living note for a topic; every card on that topic merges into it; bilingual when `language` is not `en` | the skill and you | living; your edits are first-class |
| Index | `INDEX.md` | One navigation line per note, grouped by domain and subdomain | the skill, through `update_index.py` | one line refreshed per note |
| Taxonomy | `TAXONOMY.md` | The vocabulary: domains (which folder a note lives in) and the tag registry | you; the skill adds a domain or tag only when nothing fits, and announces it | yours to edit |

### Why cards sit between sources and notes

A card normalizes any source (conversation, note, PDF) into one schema, so integration only ever reads cards. Each card is bounded (one topic, one source, one date), validated before it may proceed, and frozen afterwards, which keeps provenance exact: a card says what was extracted, from where, and when. A note is the opposite: unbounded, accumulating, and edited by you. Keeping the two apart is what lets the skill rerun safely and merge without losing track of where each claim came from.

### Inside a card and a note

| Section | In a card | In a note | Purpose |
|---|---|---|---|
| Frontmatter | `topic`, `type`, `domain`, `tags`, `source`, `source_ref`, `confidence`, `date`, `status`, optional `scope` | `topic`, `domain`, `tags`, `status`, optional `scope` | Machine-readable identity; `topic` is the dedupe anchor and equals the note's filename |
| Body | Fixed headings per `type` (concept, term, howto, gotcha, tutorial) | One `> [!summary]` callout, then the same headings as the card type | Teaches the topic so it re-teaches months later without the conversation |
| References | 0 to 3 external links, ordered and annotated | The union of all merged cards' links | Where to read more, outside the vault |
| Related | `[[wikilinks]]` to neighbouring topics | The same | Graph edges inside the vault; a link to a note that does not exist yet is a to-learn item |
| Sources | Not present; a card has exactly one `source_ref` in its frontmatter | One line per merged card's source | Where each claim came from |
| Pending verification | Not present | Only while two sources disagree; the note's `status` is then `disputed` | Conflicts are shown to you, never resolved silently |
| Translation | Never | Appended when `language` is not `en`, mirroring the English structure | Native-quality reading in your language |

Full schema and worked examples: `references/card-spec.md`. Note format and merge procedure: `references/integration-rules.md`.

### How a candidate meets the vault

Step 3 assigns every surviving candidate exactly one relation to the existing notes, and integration acts on it:

| Relation | Meaning | Integration |
|---|---|---|
| new | no note covers it | create the note |
| corroborates | the same content is already recorded, from an independent source | add one source line, nothing else |
| supplements | new information, no contradiction | append to the existing note with an inline source marker |
| conflicts | contradicts the existing note | record both claims under Pending verification and mark the note disputed |

A replayed source (the same conversation run twice) is a duplicate, not a corroboration: it is skipped and reported.

### Gates

Rules that code can check are not left to discipline. Each gate prints OK or FAIL with reasons, and a FAIL blocks the next step:

| Script | Checks | When |
|---|---|---|
| `validate_card.py` | schema, enums, section order, taxonomy membership, privacy, typography | every card, before integration |
| `validate_note.py` | the same on notes, plus translation presence and structure mirroring | every note the run created or touched |
| `validate_diary.py` | topic structure, a summary per topic, a translation block per topic | the staged diary section, before it is appended |
| `update_index.py` | places and sorts the INDEX line; refuses unknown domains | every integrated note |
| `check_provenance.py` | every `source_ref` still points at an existing file | report only, at the end of the run |

### How a run proceeds

The data-flow diagram above shows where data goes; the two flowcharts below show the control logic of one run: the order of the steps, where the skill decides, and what happens when a gate fails. The first is the whole run; its sub-flow box expands into the second, the unit that turns one candidate into a card and then into a note.

![One run of knowledge-wrapup: config check, extraction, three gates, matching, the per-candidate unit, the diary with its rerun guard, and the report](docs/assets/run-overview.drawio.svg)

Two decisions shape every run. Zero surviving candidates is a normal outcome, so the run skips straight to the diary and the report. In file mode no diary is written, and in conversation mode a rerun of the same session is detected and skipped rather than recorded twice.

![The card-to-note unit: write the card, validate it, merge it into the note, validate the note, freeze the card, next candidate](docs/assets/card-unit.drawio.svg)

Each candidate is finished as one unit before the next one starts (SKILL.md Step 4b): both validators are hard gates, so a failing card or note is fixed and re-validated in place, never deferred to an end-of-run batch. Editable sources: `docs/assets/run-overview.drawio` and `docs/assets/card-unit.drawio`.

## Usage

| Command | Effect |
|---|---|
| `/knowledge-wrapup` | Wrap up the current conversation: diary + cards + integration |
| `/knowledge-wrapup <file-or-folder>` | Extract from your own notes or a PDF (no diary entry) |

Under Codex the explicit form is `$knowledge-wrapup`; implicit invocation is disabled (`agents/openai.yaml`), so the skill never fires from a prompt match.

Run it whenever a valuable discussion wraps up — running twice on the same conversation is safe (duplicates are recognized and skipped). Zero cards is a normal outcome for casual conversations.

## First run

The skill asks two questions and remembers the answers in `~/.config/knowledge-wrapup/config.json`:

1. **Vault path** — where the knowledge base lives (an Obsidian vault or any folder).
2. **Language** — `en` for English-only output; any other language code (e.g. `zh-CN`) keeps English as the writing language and appends a natural, native-quality translation to notes and diary entries.

A third, optional key — `vault_name`, the vault's registered name in Obsidian — defaults to the last component of the vault path.

It then creates the missing skeleton (`INDEX.md`, `TAXONOMY.md`, the agent's `conversation-<agent>/` directory, `cards/`, `notes/`) without touching existing files.

Recommended one-time Obsidian settings (the skill suggests, never changes them):

- Enable the **File Recovery** core plugin — protects against accidental deletions.
- Add `cards/` to **Settings → Files & links → Excluded files** — keeps the middleware layer out of search results and the graph.

## What gets extracted (and what doesn't)

Extracted only if **all three** hold: reusable in other projects, non-trivial (you couldn't have written it before the conversation), and self-contained. Never extracted: project-specific decisions, single-repo code fixes, personal preferences, things your notes already cover, small talk.

Every run ends with a decision table showing each candidate and why it was kept or dropped — quality stays auditable.

## Your files, your rules

- The diary is **append-only**; the skill never rewrites what's there. Edit it freely.
- Notes are yours to edit; the skill merges into them and never "corrects" you. If a note is restructured beyond recognition, the skill reports instead of guessing.
- Deleted a diary file? Nothing breaks — knowledge lives in cards and notes; only the provenance trail is affected, and the run report will tell you. Recovery: `obsidian history:restore` (File Recovery) or Obsidian Sync.
- Conflicting information from different sources is never silently resolved: both claims are recorded under **⚠️ Pending verification** and flagged to you.

## Layout

```
knowledge-wrapup/
├── SKILL.md                     # pipeline the model follows
├── agents/openai.yaml           # Codex metadata (explicit invocation only)
├── references/
│   ├── card-spec.md             # card schema + examples + counter-examples
│   ├── integration-rules.md     # merge rules, formats, translation quality
│   └── markdown-style.md        # universal typography rules (U1–U7)
├── scripts/
│   ├── validate_card.py         # hard gate for every card
│   ├── validate_note.py         # hard gate for every touched note
│   ├── validate_diary.py        # hard gate for the staged diary section
│   ├── update_index.py          # sorted, bounded INDEX.md maintenance
│   └── check_provenance.py      # report-only source_ref integrity check
├── assets/templates/            # card/note/diary/taxonomy templates
├── docs/assets/                 # diagrams: data flow, run overview, card unit (.drawio + .drawio.svg)
├── evals/                       # regression protocol + fixture vault + assertions
└── tests/                       # unit tests for the scripts (python3 -m unittest)
```

## Maintenance

- `TAXONOMY.md` in your vault is the classification vocabulary — edit it freely; the skill announces any domain it adds.
- **One canonical home per rule.** Every rule lives in exactly one file (typography → markdown-style.md, card schema → card-spec.md, merge/formats → integration-rules.md, pipeline flow → SKILL.md). Any other file may restate it only as a one-line summary plus a pointer — never a reworded full copy, and examples must demonstrate the canonical form. When a restatement and its canonical home disagree, the restatement is the defect (the ordered-References example drift fixed in 1.9.0 was this class).
- After modifying scripts, run `python3 -m unittest discover -s tests`. After modifying SKILL.md or references, run the regression protocol in `evals/README.md` against a scratch vault — never the real one.
- Versioning: CHANGELOG.md is the single version source (SemVer — MINOR for new behavior rules, PATCH for wording fixes, MAJOR if card or pipeline compatibility breaks); tag releases in git. SKILL.md carries no version field.
