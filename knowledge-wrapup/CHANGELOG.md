# Changelog — knowledge-wrapup

Format: [Keep a Changelog](https://keepachangelog.com/) spirit; versions follow [SemVer](https://semver.org/) — MAJOR: breaks card/pipeline compatibility, MINOR: adds behavior rules, PATCH: wording/fix only.

> Precision note: versions 1.0.0–1.4.0 predate this repo's git history and are reconstructed retroactively; timestamps are deliberately coarse ("date + period") because exact times were not recorded. From v1.4.0 on, git history is the precise source of truth.

## [1.18.2] — 2026-10-17

### Added
- README: a level-1 data-flow diagram of the pipeline and vault (`docs/assets/data-flow.drawio` editable source, `docs/assets/data-flow.drawio.svg` with the XML embedded) replaces the ASCII sketch and is laid out as six horizontal tier bands, a tier table (source, vocabulary, intermediate, final, navigation, record) states what consumes each artifact, that data moves one tier at a time along the main path, that the vocabulary is read rather than derived, and that the diary is never extracted from but is read by the rerun guard and is the card's `source_ref` target in conversation mode, and a new Concepts section explains the vault layers (sources, diary, cards, notes, INDEX.md, TAXONOMY.md), why the card layer exists, the anatomy of a card versus a note, the four integration relations, and the validator gates, then a "How a run proceeds" subsection with two flowcharts (`docs/assets/run-overview.drawio`, `docs/assets/card-unit.drawio`, each with its `.drawio.svg`): the control logic of one run with its decisions and the rerun guard, and the per-candidate card-to-note unit with its fix-and-revalidate loops. Summaries plus pointers only; the canonical rules stay in card-spec.md, integration-rules.md, and SKILL.md.

## [1.18.1] — 2026-10-17

### Fixed
- Soft-wrap conversion of the skill's own documents (user decision 2026-10-17): SKILL.md, README.md, TODO.md, CHANGELOG.md, the three references, the evals documents, the eval fixture TAXONOMY.md, and the note template were still hard-wrapped at a fixed column while markdown-style U2 (soft-wrap rule) and the 1.17.0 validator warning forbid it for new prose. Every paragraph, list item, and quote line is now one physical line; frontmatter, code fences, tables, and headings are untouched, and the character content is unchanged. Prose inside ```markdown example fences was converted too, so the worked examples demonstrate the form they prescribe. The eval conversation transcripts were already soft-wrapped and were not touched. This closes the mixed-file state that T4 (engineering repo docs rule) would otherwise have produced on every future edit.

## [1.18.0] — 2026-09-30

### Changed
- **markdown-style T4 rewritten** (user ruling 2026-08-07, applied 2026-09-30): engineering repo docs no longer follow a hard-wrap house style inferred from existing files. Only a convention the user has explicitly stated for a repository overrides a universal rule; newly written prose is soft-wrapped, already-committed content keeps its form unless the user asks for a conversion. The matching bullet under "Scope & precedence" was aligned.

### Fixed
- `references/markdown-style.md` was itself hard-wrapped, contradicting its own U2; unwrapped to one physical line per paragraph/list item.
- markdown-style: removed the CJK one-line sentence duplicated at the end of U7 (U2 is its canonical home); removed the second mention of the originating review from U2 (the document's own U6 allows one); documented that U1's full-width-digit ban is reviewed by hand rather than linted, and why.

## [1.17.0] — 2026-07-26

### Added
- **U2 hard-wrap validator warning** (user request, 2026-07-26): `check_style` now flags prose lines broken mid-sentence at a fixed column (EN: a 50–90 char line ending in a letter/comma with a lowercase continuation; CJK: a line ending in an ideograph with an ideograph continuation) — WARN level, pointing to U2. Frontmatter, code fences, callout titles, tables, and headings are exempt. Merged cards keep their existing warning suppression, so the legacy hard-wrapped card stock (immutable under the freeze rule) stays quiet while every new card and note is checked. Closes the enforcement gap that let hard-wrapped cards ship as late as 2026-07-17 with U2 already in force (spec + discipline was not enough — the rule is now at validator level).

### Fixed
- `assets/templates/TAXONOMY.md` header prose and Rules items were themselves hard-wrapped and seeded the defect into every new vault; unwrapped to one physical line per paragraph/list item. The live vault's TAXONOMY.md and six curated notes (hard-wrapped callout bodies and paragraphs predating the 2026-07-12 soft-wrap conversion) were fixed the same way.

## [1.16.0] — 2026-07-25

### Changed
- **Removed card-level same-day extension** (user design discussion, 2026-07-25): a card is now never edited after creation, not even same-day. Previously, a second same-day extraction on the same topic would flip the existing merged card back to `raw` and absorb the new content — which left `source_ref` (single-valued) silently misattributing part of the card to the wrong source. Now every extraction always gets its own new card file; a same-day same-topic collision gets a disambiguating filename suffix (`{topic}--{yyyyMMdd}-2.md`, `-3.md`, ...). Each card's one `source_ref` is therefore always accurate by construction — no multi-source field needed, no spec_version bump. `status: merged` is now a true terminal state (no re-arming case at all; the sole post-creation edit path remains the privacy scrub, which never touches status). Rationale: cards exist to be a bounded, dated, immutable extraction/validation unit distinct from the note's unbounded living accumulation — letting a card be reopened, even within a day, eroded that distinction and was the direct cause of the source_ref ambiguity this change removes. Resolves the TODO.md deferred item.
- `validate_card.py`: `FILENAME_RE` and the topic+date consistency check now accept the optional `-<n>` disambiguator; SKILL.md Step 3's same-day sibling-listing glob widened to surface disambiguated siblings too; card-spec.md file-naming section rewritten accordingly.
- `evals/expected-conversation-b.md` updated: conversation B's idempotency content now expects its own `idempotency--{run-date}-2.md` card (merged into the note via a second, independent supplements-relation pass) instead of extending A's card.
- Tests 59 → 61 (same-day disambiguated filename passes; wrong-topic disambiguated filename still fails topic+date consistency).

### Note
- The 2026-07-25 eval run (v1.15.0 verification) predates this change and exercised the now-removed same-day-extension path — it is not a valid regression run for this behavior. A fresh eval pass is recommended before relying on this rule in production.

## [1.15.0] — 2026-07-25

### Fixed
- Diary worked example in `references/integration-rules.md` rewritten to the form the template and validator actually require (`> [!summary]` callout per topic, bullet-list Details) — the old bold-label prose form would fail `validate_diary.py`'s hard gate if followed verbatim.
- `card-spec.md`'s own `validate_card.py` example was missing `--privacy-denylist`, unlike every other invocation in the repo (SKILL.md, evals/README) — copying it verbatim silently disabled the identifier check.
- `CHAR_BLACKLIST_RE` broadened to match what U1 / the machine-checkable subset section actually document: dingbat circled digits (`➀-➉`) and full-width digits (`０-９`) were named as forbidden but not enforced.
- `check_provenance.py` docstring pointed at a nonexistent "SKILL.md Step 6.5" — corrected to "Step 6, item 5".

### Added
- Tests for the U7 structure-mirroring warnings in `validate_note.py` (ordered-list and table count mismatch/match) and for the broadened char-blacklist characters — this logic had zero coverage before. Tests 54 → 59.

## [1.14.0] — 2026-07-25

### Added
- File-mode provenance form pinned (closes the ambiguity surfaced by the 2026-07-25 eval run, the first under the v1.12.0 privacy gate): extracted sources are copied into `<vault>/sources/` and `source_ref` is vault-relative (`sources/<file>`) — an absolute path trips the privacy gate, a repo-relative one breaks `check_provenance.py`; the in-vault copy is the only form satisfying both. evals/README step 2 pinned to match.
- Same-day re-integration guard (card-spec): re-integrating an extended card applies only the NEW material to the note; re-appending previously merged content is a defect.
- Step 4b states explicitly that Step 5 runs once per card (INDEX update and merged flip included — no end-of-run batching); note template gains the missing `## Related` section (canonical tail order References → Related → Sources).

### Changed
- Dedup pass per the README one-canonical-home rule — five full restatements reduced to one-line summaries plus pointers: diary file-missing semantics (canonical: integration-rules), soft-wrap rule (canonical: markdown-style U2, which now carries the full statement and rationale), never-invent-URL (canonical: card-spec), evidence ordering (canonical: integration-rules), duplicate-vs-corroboration (canonical: integration-rules). The freed lines offset the new file-mode/per-card rules, keeping SKILL.md size flat (288 → 292 lines) despite three added behaviors.

## [1.13.0] — 2026-07-24

### Added
- Diary privacy-scrub exception codified: the append-only rule's sole exception is a privacy scrub (integration-rules, canonical; SKILL.md Step 5b pointer) — minimal in-place substitution, announced in the run report. Retroactively legitimizes the 2026-07-21 vault scrub, which edited a diary file and two frozen cards under the card-spec exception.
- Eval protocol hardened: validator invocations pin `--privacy-denylist "alan"` (conversation A deliberately carries a personal name in an example) and the close-out requires zero warnings, not just exit 0. Expected checklists backfilled for the v1.10–v1.12 rules: concept-first topic naming on the gotcha card, depth standard, destructive five-part form with marked enrichment, claim-scope attribution.

### Fixed
- `validate_card.py` filename/topic regexes now accept the optional `--<id>` suffix v1.10.0 itself sanctions (`python-inline-script-deps--pep723` was failing its own spec); tags still reject `--`.
- Crammed-enumeration heuristic no longer false-positives on ratio data followed by 、 (e.g. "4/4、加拿大 4/4").
- `validate_note.py` PREFLIGHT_RE recognizes generic preflight language ("check … first", 核对), not only git-specific forms — jupyter-kernels' compliant rm-rf guidance no longer warns.

### Changed
- Merged cards suppress Level-2 warnings: the freeze rule makes advisory warnings unactionable on `status: merged`, so audits stay signal-bearing; errors still apply, and a same-day flip back to `raw` re-arms the warnings.
- SKILL.md Step 5 inner list renumbered (the duplicate "5b" label is gone; "Step 5b" now unambiguously means the diary step); card-spec frontmatter heading corrected to "fields required unless marked optional".
- Tests 47 → 54 (topic/tag suffix, merged-card suppression ×2, ratio no-warn + crammed still-warns, generic-preflight pass).

## [1.12.0] — 2026-07-21

### Added
- Privacy gate (A1): `check_privacy` in `validate_card.py`, shared with `validate_note.py`. Flags absolute home paths carrying a real-looking username (`/Users/<name>/…`, placeholders exempt) and a configurable `--privacy-denylist` of the user's own identifiers as errors; non-example emails as warnings. `card-spec.md` gains the "synthetic identifiers and private data" rule; SKILL.md Step 0 gains an optional `privacy_denylist` config key, passed to both validators in Steps 4 and 5b.
- Claim-scope field (A2): optional `scope` (`universal | versioned | observed | policy`) with conditional `last_verified`, validated by `check_scope` when present (never required — a judgment field, Level-2 enforcement, so no spec_version bump and no migration of existing cards/notes). `validate_note.py` additionally warns on absolute-word titles (Never/Always/Cannot/Nothing/Every) unless `scope: universal`. Documented in `card-spec.md`.
- References policy (A3): a present-but-empty `## References` heading warns (`check_references`, shared) — omit it or write `none — <why>`. Tail-section order pinned **References → Related → Sources** (A4); `validate_note.py` warns on any other order. Destructive-command heuristic: a note whose body has a destructive command (`reset --hard`, `rm -rf`, `branch -D`, `gc --prune`, `push --force`, `DROP`, …) but lacks both recovery and preflight language warns to apply the five-part form. All documented in `card-spec.md`.
- Tests: 13 new cases (scope enum, versioned-needs-last_verified, privacy home path / placeholder-exempt / denylist, absolute-title, empty-references, destructive-without-recovery, tail-order) — suite 34 → 47.

## [1.11.0] — 2026-07-21

### Added
- Depth standard in `references/card-spec.md` ("teach, don't digest"): where the source supports it, concept/term/howto/gotcha notes give the mechanism (not only the *what*), a breakdown of the load-bearing terms/parameters/flags, and a self-standing worked example; listing conclusions the reader must already understand is the shallow-digest failure of the re-teach test.
- Five-part form for **destructive operations** (`reset --hard`, `rm -rf`, `branch -D`, `gc --prune`, `push --force`, `DROP`, removing an inner `.git`, …): command breakdown → when it applies (+ safer alternative) → consequences → recovery written as if already executed (followable steps + what is NOT recoverable) → cautions. A bare destructive command fails the completeness standard.
- Enrichment-vs-provenance policy: a note is no deeper than its source unless knowledge is added beyond the conversation; added knowledge sets the card to `confidence: discussed` (never `verified`) and must carry a real reference; a source too thin for faithful capture or citable enrichment yields a `> [!todo] thin source` stub plus a report flag, not a confident shallow note. SKILL.md Step 4 points to these as gates. (Validator enforcement of the destructive-command heuristic lands with the pending validator pass.)

## [1.10.0] — 2026-07-20

### Added
- `topic` naming rule in `references/card-spec.md`: name the concept by ITS NAME (`bessel-correction-sample-variance`), never by an implementation detail — an API parameter, formula fragment, symbol, or spec number (`ddof`, `n-minus-1`, `pep-723-…` leading). Spec/standard numbers go as a `--<id>` suffix anchor, never the head; most topics have no number and take no suffix. Fixes glance-unreadable filenames (the line: name = "what it's CALLED", not "how it's DONE").

## [1.9.0] — 2026-07-19

Implements the accepted findings of `docs/codex-compatibility-and-reliability-review.md` (KW-01…KW-10, with KW-03/KW-04/KW-07/KW-08 deliberately scoped lighter than proposed).

### Added
- Codex support (KW-01): user-level symlink at `~/.agents/skills/`, `agents/openai.yaml` with `allow_implicit_invocation: false`, and the `$knowledge-wrapup` explicit form documented alongside `/knowledge-wrapup`.
- Cross-agent diary (KW-06, minimal model): diary dir is `conversation-<agent>/` — `conversation-claude/` under Claude, `conversation-codex/` under Codex; historical paths never renamed.
- `scripts/validate_diary.py` (KW-04): CLI hard gate for the staged diary section (style checks, topic structure, English summary vs translation mirror) — replaces "call check_style or eyeball it".
- File-mode source rules (KW-07): supported extensions, recursive lexicographic traversal, explicit reporting of unsupported/unreadable files, PDF page locators.
- Optional `vault_name` config key (KW-10); Step 3 fallback triggers on CLI *failure* (not just absence), prefers `rg` over `grep`, and names the search backend in the report.
- Executable eval protocol (KW-08, deterministic half): `evals/README.md`, `evals/vault-fixture/`, per-conversation assertion checklists, and a `tests/` unittest suite for all four scripts (27 tests).

### Changed
- Version governance (KW-02): `version` removed from SKILL.md frontmatter — this changelog is the single version source (the field had drifted to 1.7.0 while releases reached 1.8.1, and it blocks Codex validation).
- `update_index.py` (KW-05): `### <level2>` lookup is now bounded to its `## <level1>` section (same-named subdomains can no longer collide), and entries are kept alphabetical by title per integration-rules; INDEX contract now documents the two-level structure.
- Duplicate vs corroboration (KW-03, rule-level instead of run manifests): a replayed `source_ref` is a duplicate — no source line, no diary append; `corroborates` is reserved for independent agreeing sources. Diary gains a rerun guard; Step 3 starts by listing today's already-written cards (closes the TODO sibling-session item, recorded 2026-07-16).
- Validators (KW-04): card sections checked for order (not just presence), dates must be real calendar dates; `validate_note.py` gains `--vault` TAXONOMY domain/tag checks, empty-field detection, and a `spec_version` check. Report-only audit of the live vault passed clean (141 cards, 125 notes, 285 provenance refs), so the stricter checks land as errors.
- Worked examples aligned with the ordered-References rule (KW-09) in card-spec and integration-rules (note format + diary example).

## [1.8.1] — 2026-07-11

### Changed
- Example/Steps rule (card-spec): examples are written in best-practice form from the start; load-bearing practices are named explicitly with what they prevent. Trigger: the decorators note initially shipped its example without `@functools.wraps` — the canonical practice was missing precisely where a beginner would copy from (user proposal, approved 2026-07-11).

## [1.8.0] — 2026-07-11

### Changed
- Gate 2 (non-trivial) gains the **fundamentals exception**: well-documented textbook material passes when the conversation shows personal friction evidence (repeated questions / misunderstanding / learned-and-forgotten); such notes are tagged `fundamentals`, filed by subject domain (no generic "learning" folders), and written around the friction point. Rationale (user decision, 2026-07-11): one vault as SSOT beats a separate cheatsheet layer whose read-time routing cost compounds; the friction requirement keeps the signal-to-noise line versus official docs.

## [1.7.0] — 2026-07-07

### Added
- Spec-governance ground rule (user-mandated after a real deviation): the spec binds during execution; mid-run friction is flagged and proposed, never self-resolved; rule changes require prior user approval. Trigger incident: a diary section was written Chinese-only against the bilingual convention, then a post-hoc rule change was offered — rejected.

## [1.6.0] — 2026-07-07

### Added
- Code-presentation rule (layout rule 10): inline code only for short fragments inside a sentence; anything multi-line, commented, or copy-paste-ready gets a fenced code block — in the translation section too. Code is language-neutral: duplicate blocks verbatim (comments may be translated); never compress a block into inline code or replace it with a "see the English section above" reference.

## [1.5.0] — 2026-07-07

### Added
- "Links follow content" rule for Related wikilinks: a dangling link must promise a three-gate-passing note. No habitual links to project machinery, tool-overview placeholders, or unrequested hub pages. Dangling-link dispositions codified: fill / leave as signpost / delete — never write a thin note just to clear the unresolved list. (Distilled from three real cleanups: knowledge-base-automation, the obsidian MOC proposal, [[obsidian]].)

## [1.4.0] — 2026-07-05 (late evening) / 2026-07-06 (early)

### Added
- Layout rules for reading experience: `> [!summary]` callout per note/diary topic, `> [!warning]` for gotchas, no walls of text, `---` between diary topics, translation sections demote headings (no duplicate H1).
- **CJK no-hard-wrap rule**: one Chinese paragraph = one physical line (renderers turn newlines into spaces, corrupting CJK text).
- Decision-table format pinned in Step 6: fixed column structure (`# | Candidate | Reusable | Non-trivial | Self-contained | Relation | Outcome`), fixed cell conventions, no ad-hoc symbols — closing a drift observed across three real runs.

## [1.3.0] — 2026-07-05 (evening)

### Added
- Completeness standard: cards/notes must re-teach the topic without the conversation; brevity belongs to the diary Summary field only.
- References switched to ordered lists everywhere (cards, notes, diary), renumbered after merging.

## [1.2.0] — 2026-07-05 (afternoon)

### Added
- Tag governance: `## Tags` controlled registry in TAXONOMY.md; validator rejects unregistered tags and tags duplicating the note's domain; target 2–4 tags per card (hard limit 1–5); reuse-first, register-and-announce for new tags.

## [1.1.0] — 2026-07-05 (afternoon)

### Added
- Diary restructured to topic blocks: `### Topic:` × (Summary / Details / Open items / References / Card), project-only topics included.
- Presentation rules: tables for comparisons/enumerations, Mermaid for flows/DAGs/architecture.
- Translation mirroring rule: translations mirror the English structure field for field; structure mismatch is a defect; language-neutral content (URLs, wikilinks, code) not duplicated.

### Changed
- Taxonomy: `technology/git` and `technology/obsidian` split out by user direction; rule 3 amended to allow user-directed splits.

## [1.0.0] — 2026-07-05 (morning)

### Added
- Initial release: four-layer pipeline (sources → diary → cards → notes), three extraction gates, four merge relations with conflict surfacing, `validate_card.py` hard gate, five card templates, bilingual output, config-driven first-run setup, regression evals.
- Same-day same-topic rule codified from testing: extend the existing card (raw → re-validate → re-integrate) instead of inventing a second filename.
