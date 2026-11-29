# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.9.0] - 2026-11-30

### Fixed
- **fix-phantom-step-headers-from-decimal-and-date-numbers** —
  `src/agent_explain/parser.py:39-42` accepted any digit run before a
  separator as a step number, so a decimal sub-number (`## 2.1 Design
  notes`) parsed as step 2 titled "1 Design notes" and a date header
  (`## 2026-07-17 Plan kickoff`) parsed as step 2026 — reproduced on the
  shipped v0.8.0 CLI as ids `[2026, 1, 2]`. The separator must now terminate
  the number token, so both shapes stay document structure while
  `## Step 1: ...`, `## 1. ...` and `## Step 2 - ...` keep parsing.
- **fix-duplicate-step-ids-on-restarted-numbering** — step ids were taken
  from the number written in the plan, so a plan that restarts numbering per
  phase emitted `[1, 2, 1, 2]` (reproduced on v0.8.0). `--json` is the
  pre-approval gate contract, and a consumer keyed by `step_id` silently
  collapsed four steps into two. Ids are now positional in document order in
  both the header and numbered-list parsers, matching the paragraph fallback.
- **fix-empty-plan-exits-zero-vacuously** — an empty plan printed
  `{"steps": []}` with `confidence_note` "No steps parsed from the plan." and
  exited 0 (reproduced on v0.8.0), which a gate reads as "nothing to review".
  The CLI now reports "no steps parsed" on stderr and exits 2 without
  rendering a projection. `project()` keeps its documented empty-plan return
  value for library callers.
- **fix-non-utf8-plan-traceback** — a plan saved as Windows-1252/latin-1
  raised `UnicodeDecodeError` through typer and printed a full traceback,
  exit 1 (reproduced on v0.8.0). The CLI now reports a one-line "cannot read
  <path> as UTF-8 text" error and exits 2.
- **remove-dead-low-risk-pattern-table** — `src/agent_explain/risk_rules.py`
  compiled a `_LOW_PATTERNS` table that `classify_risk` never read
  (`grep -rn "_LOW_PATTERNS" src tests` hit only the definition) while the
  module docstring advertised a third rule tier. The table is gone and the
  docstring now states the real contract: high, then medium, everything else
  low.

[0.9.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.9.0

## [0.8.0] - 2026-10-25

### Fixed
- **fix-docs-explain-subcommand-invocation-drift** — every documented
  invocation now matches the shipped CLI. v0.7.0 removed the `explain`
  subcommand but updated only the module docstring and this changelog, so the
  README Usage block, `docs/demo.sh`, `docs/demo.tape` and
  `docs/demo-results.json` kept documenting `agent-explain explain <plan>` —
  which exits 2 with `File 'explain' does not exist` (reproduced live). The
  documented form is now the bare `agent-explain <plan.md>`, the stale "the
  v0.6.0 CLI requires the `explain` subcommand" sentence is gone, and the
  recorded demo command was regenerated from a real run. Covered by
  `tests/test_docs_invocation.py`, which also replays the recorded command.
- **fix-version-surface-drift-incomplete** — the v0.6.0 lockstep test pinned
  only `web/site.json` `content_version`, so three other surfaces were left at
  `0.6.0` on the v0.7.0 tag: `web/site.json`
  `meta.implementation_version`, the site's demo caption,
  `docs/demo-results.json` `version` and the `uv.lock` root package entry.
  `tests/test_version.py` now asserts all of them, plus a sweep rejecting any
  version literal in the site content or demo record that disagrees with
  `__version__`; the stale `[Unreleased]` compare link was repointed at v0.7.0.
- **fix-release-assets-never-attached** — `release.yml` uploaded the built
  distributions only to the Actions artifact store, so the v0.6.0 and v0.7.0
  releases carried zero assets (and v0.5.0 carried a mis-versioned
  `agent_explain-0.4.0` wheel). The workflow now creates the release when
  absent and attaches `dist/*.whl`, `dist/*.tar.gz` and `dist/checksums.txt`
  with `--clobber` so the step is idempotent. Covered by
  `tests/test_release_workflow.py`.
- **fix-format-drive-letter-false-low** — the scoped disk-format rule added in
  v0.5.0 ended with `\b` after its `[a-z]:` alternative, but a drive target is
  always followed by whitespace, a `/` or end-of-input, so no word boundary
  exists and the branch was dead: `format C:` classified LOW, the same class as
  a read-only step, for a destructive disk-format command. The drive-letter
  branch now carries its own lookahead; `/dev/`, `sd*`, `nvme`, `hd`, `disk`
  and `drive` behave as before and benign "format the code/output" steps stay
  non-HIGH. Covered by `tests/test_risk_rules.py`.

[0.8.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.8.0

## [0.7.0] - 2026-09-18

### Fixed
- The documented primary invocation `agent-explain plan.md` now works.
  v0.6.0 only accepted the plan file as an argument of the `explain`
  subcommand, so the bare documented form failed with
  `No such command 'plan.md'` (reproduced live). The projection is now the
  app's single command (typer collapses a one-command app onto the root).
  **Breaking:** the `explain` subcommand prefix — an undocumented workaround
  for this very bug — is removed; `agent-explain explain plan.md` now treats
  `explain` as the (nonexistent) plan path. A bare `agent-explain` prints a
  usage hint instead of crashing, and `--version` works without a plan file.
- Offline (air-gapped) use degrades instead of crashing: both tiktoken
  encodings (`cl100k_base` and the `gpt2` fallback) download their BPE from
  the network on first use, so an offline first run raised an opaque error
  through every projection. When no encoding can be loaded, counts fall back
  to the bytes/4 approximation (warned once on stderr) — ranges and the
  confidence note stay honest.

[0.7.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.7.0

## [0.6.0] - 2026-09-04

### Fixed
- Version-surface drift: the deployed marketing site still showed
  `v0.3.0` while the package shipped `0.5.0` — bumped
  `web/site.json` `content_version` to `0.6.0` (no prefix, matching
  `__version__`) so the live site tracks the shipped tag.
- Added a `--version` flag to the CLI (the version-surface completeness
  gap — a user could not verify the installed version via the CLI).
- Added `tests/test_version.py` asserting `__version__` ==
  `pyproject.toml` version == `web/site.json` `content_version` ==
  CHANGELOG head == `--version` output; fails on the v0.5.0 tag.

[0.6.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.6.0


## [0.5.0] - 2026-08-25

### Fixed
- **fix-step-body-absorbs-non-step-sections** — `_parse_by_headers` and `_parse_by_numbered_list` now bound each step's body at the next *any* markdown header line (`^#{1,6}\s`), not just the next step-header match. Previously, non-step sections appearing between or after steps (`## Notes`, `## Background`, `## References`, `## Appendix`) were folded into the preceding step's `raw_text`; the absorbed prose was then mined by `extract_file_paths`, so bare paths mentioned only in Notes/Background (e.g. `config.py`, `helpers.py`, `utils.py`) were appended to that step's `file_paths` / `files_touched`, and — for files existing next to the plan — `estimate_file_tokens` flipped the step's basis to the 0.70 "sampled" confidence. This re-broke the "sampled = a real referenced file was read" honesty invariant fixed in v0.2.0/v0.3.0/v0.4.0, and the false `files_touched` + basis propagated into the `--json` output consumed by pre-approval gates. Contiguous step behaviour is unchanged (the next step header is itself an any-header, and the body still bounds at the next recognized item). Covered by regression tests.
- **fix-url-hostpath-extracted-as-file-path** — `extract_file_paths` now masks bare URL spans (`https?://` and `ftp://` scheme + host + path) before running `_BARE_PATH_RE`, mirroring the v0.4.0 backtick-masking approach, so URL interiors (e.g. `https://example.com/api`, `https://github.com/repo/blob/main/app.py`) are never mined as bare paths. The scheme's `:` is not in the path char class, so `_BARE_PATH_RE` previously started matching at the host; the `_looks_like_path` URL guard (`startswith("http(s)://")`) never fired because the scheme was already stripped, and the `if "/" in s: return True` branch accepted the host+path. Additionally, `_looks_like_path` now rejects candidates whose first segment looks like a domain (`host.tld/path`), covering scheme-less bare host+path in prose too; single-segment files like `auth.py` are unaffected (the guard requires a `/`). Previously a bare URL in prose was added to `files_touched` / `total_files_touched` and propagated into the `--json` gate output; the shipped `test_no_false_positive_urls` only asserted `"http"` was absent (always true post-scheme-strip) so it passed while the bug shipped — it now asserts `paths == []`. Covered by regression tests.
- **fix-format-verb-false-high-risk** — `_HIGH_PATTERNS` no longer includes the bare `format` token (it matched benign "format the code/output/date" steps and, via the most-dangerous-pattern-wins rule, classified them HIGH alongside `rm -rf` / `git push --force` / `mkfs`, degrading the risk-class signal the launch hook and `--json` gate rely on). `fdisk` and `mkfs` are retained, and a scoped pattern `\bformat\s+(?:/dev/|sd[a-z]|nvme|hd|disk|drive|[a-z]:)\b` preserves HIGH coverage for direct disk-format commands; code/output/string formatting now falls through to the existing MEDIUM `run`/`make` patterns (or LOW). Covered by regression tests.

## [0.4.0] - 2026-08-12

### Fixed
- **fix-backtick-commands-extracted-as-paths** — `extract_file_paths` now masks backtick-quoted code spans before running `_BARE_PATH_RE`, so command interiors (e.g. `python manage.py migrate`, `pytest tests/`, `node server.js --port 3000`) are no longer mined for bare paths like `manage.py`/`server.js`. Separately, `_looks_like_path` now rejects candidates containing internal whitespace, so a whole command string ending in an extension (e.g. `docker compose up app.py`, `pip install -r requirements.txt`) is not accepted as a single path. Previously these false paths — the most common agent-plan input (run/test commands) — flipped `basis="sampled"` (the 0.70 high-confidence basis) and inflated `files_touched` for files the plan never referenced, re-breaking the v0.2.0/v0.3.0 "sampled honesty" invariant; the false `files_touched` + basis also propagated into the `--json` output consumed by pre-approval gates. Real bare paths in prose *outside* backticks are unaffected (masking is surgical). Covered by 5 regression tests that fail without the fix.

## [0.3.0] - 2026-08-07

### Fixed
- **fix-directory-sampling-as-file** — `estimate_file_tokens` now guards `os.path.getsize` with `os.path.isfile`, so only *regular files* are sampled. Previously, a directory path — which `extract_file_paths` extracts whenever a path is backtick-quoted with a trailing or internal slash (e.g. `` `src/` ``, `` `migrations/` ``, see `test_extract_directory_paths`) — made `getsize` succeed and return the directory's *inode* size (64 bytes on macOS APFS, ~4096 on Linux ext4), yielding a tiny positive token count that falsely flipped `sampled=True` and reported `basis="sampled"` (the 0.70 high-confidence basis) with a misleadingly small token range, when no real file content was measured. Non-regular candidates (directories, FIFOs, sockets, symlinks-to-dirs, broken symlinks) now fall through to `None` → `basis="static"`, keeping the honesty invariant ("sampled" = a real local file size was read) intact. This is distinct from the v0.2.0 `m4_fix_file_path_cwd` fix (which resolved *where* plan-referenced paths are read — plan dir vs cwd; this fixes *what* is sampled — regular files only, not directory inodes). Covered by a regression test.

## [0.2.0] - 2026-08-03

### Fixed
- **m4_fix_file_path_cwd** — file-size sampling now resolves plan-referenced relative paths against the plan file's directory (not the CLI process's working directory). Previously the "sampled" confidence basis silently degraded to "static" whenever `agent-explain` was run from any directory other than the plan's, because `estimate_file_tokens` called `os.path.getsize` on the raw relative string. The plan file's parent is now threaded through `parse_plan -> analyze_step -> estimate_step_tokens`, with a cwd/as-is fallback. Covered by a regression test.

## [0.1.0] - 2026-07-17

### Added
- **m1_parse_project** — parse a markdown coding-agent plan into ordered steps and emit a skeleton table (step id, raw text, tool verbs, file paths).
- **m2_estimate_risk** — per-step token estimation (tiktoken + sampled local file sizes) and rule-based risk-class; emit the full projection table with token ranges, tool-call counts, risk-class, files touched, and a confidence basis.
- **m3_calibrate_demo** — calibrate the estimator against 3-5 real captured runs, emit an accuracy note, ship a 10-minute demo and bilingual README with animated hero/atlas SVG pairs, and draft a Show HN post.
- CLI entry point `agent-explain` with rich table output and `--json` mode for piping into a pre-approval gate.
- Rule-based `risk_rules` (delete/move file = high; shell-exec / network = medium-high; read-only = low) — no LLM call in v0.1.
- Ranges + confidence basis on every projection (never a point estimate) as the direct mitigation for the hardest technical falsifier ("estimates can't beat eyeballing").

[Unreleased]: https://github.com/SuperMarioYL/agent-explain/compare/v0.9.0...HEAD
[0.5.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.5.0
[0.4.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.4.0
[0.3.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.3.0
[0.2.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.2.0
[0.1.0]: https://github.com/SuperMarioYL/agent-explain/releases/tag/v0.1.0
