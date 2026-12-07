# Maintaining the guide

## Metadata

Every generated page starts with this block as its first content, before the title:

```markdown
<!-- orient
schema: 1
verified-at: <40-char commit sha | none>
date: <YYYY-MM-DD>
sources:
  - "<path-or-glob>"
-->
```

- `schema` is the orient metadata version. Current version is `1`. A missing schema is legacy and requires migration; a newer schema is `BROKEN` until the skill supports it.
- `verified-at` is the commit at which the page's content was last checked against the code. After a successful refresh, every page carries the same stamp. It is a **source-coverage claim**, not a re-read of every sentence: the page was checked when its `sources` last changed. If refresh finds a validation defect, fix it before stamping.
- `date` is the date that verification happened (the stamp date), not the date the page's content last changed.
- `sources` are the paths or globs the page describes. Match them as git pathspecs, e.g. `git diff --name-only <stamp> -- <sources>`. Make them broad enough to catch relevant change: a module page covers its package/directory plus any shared manifest or config it cites. README covers structural inputs plus every source/config path it cites; move code detail to a module page when that would over-expand the index.
- Every `path:line` citation must match at least one of its page's `sources`; every `sources` path/glob must match an existing path. With a commit stamp, the match must be tracked; with `verified-at: none`, untracked source paths are allowed. Generated paths are valid only when their generator is cited. A citation outside `sources` is `BROKEN`.
- No git or provisional dirty-source scan: use `verified-at: none`. Refresh rescans the whole guide; check falls back to path validation and reports `UNVERSIONED`.

Suggested README sources: workspace manifests, CI config, tracked top-level docs (`README*`, `CONTRIBUTING*`, tracked `AGENTS.md`), Docker/compose files, and top-level structural directories. Exclude a local-only generated `AGENTS.md`. Do **not** include every source file; module pages already cover those. In a single-area repo where README carries the module detail, include that source directory in README's `sources`.

## Refresh

1. Parse metadata from README and every module page.
   - missing `schema` → migrate metadata after successful refresh
   - `schema < 1` → migrate and revalidate
   - `schema > 1` → stop; the guide needs a newer orient skill
2. Check `git status --porcelain`. If dirty changes touch page sources, either include tracked diffs with `git diff --name-only <stamp> -- <sources>` plus untracked paths, or report that the guide covers committed `HEAD` only. Never imply the guide matches uncommitted work that was not read.
3. For each page:
   - metadata missing or unparseable → rebuild the page; never guess a stamp.
   - stamp equals `HEAD` → fresh.
   - stamp is unreachable (`git merge-base --is-ancestor <stamp> HEAD` fails) → rebuild the page.
   - otherwise run `git diff --name-only <stamp> -- <sources>` and include untracked paths from `git status`; match every changed path against `sources`.
4. Re-scan only affected areas. Update affected pages in place. Leave unaffected prose byte-identical except for the stamp; structural repairs (broken links, section numbering, placeholders) are allowed on any page.
5. Re-check README navigation, commands, module links, and change routes even when its own `sources` did not match. It is the index; a module rewrite can invalidate it.
6. Stamp all pages consistently. If the worktree is clean, or dirty changes do not touch page sources, use `HEAD` and today's date. If dirty changes touching sources were scanned, use `verified-at: none` and report the guide as provisional. If dirty source changes were not scanned, keep the `HEAD` stamp and say the guide does not cover them.
7. Ensure the `AGENTS.md` pointer block exists and matches the template. Run Validation. Report pages rewritten, pages checked-but-unchanged, and anything unverifiable.

If the module map changes (package added, removed, split, or merged), ask the user before adding, deleting, or merging pages. Report orphan pages instead of deleting them silently.

## Check

If `docs/orient/README.md` is missing, report `ABSENT (no guide)` and stop. If it exists without orient metadata, report `ABSENT (not an orient guide)` and stop; adopt or replace it via `init` only after asking the user. Run `python3 <skill-root>/scripts/validate.py <repo-root>`; deterministic failures are `BROKEN`.

Classify each page:

- `FRESH` — stamp equals `HEAD`, or the diff since the stamp touches nothing in `sources`.
- `DRIFT` — the diff since the stamp touches `sources`. The page may still be accurate; it needs review or a refresh.
- `BROKEN` — a cited path, command source, module link, metadata block, pointer block, or expected schema is missing/unsupported, or history was rewritten.
- `UNVERSIONED` — no git history or a provisional dirty-source scan (`verified-at: none`); only structural, path, and source-coverage checks apply.

Then verify:

- every inline path citation exists; when a line number is cited, the file exists and the line is in range. Citations of generated artifacts (`dist/`, build output) are exempt when the guide names the generator or command; prefer citing the generator source.
- every page metadata block uses `schema: 1`
- every inline code/config path citation is covered by that page's `sources`; every `sources` path/glob matches an existing path; with a commit stamp it must be tracked, while `verified-at: none` may include untracked paths
- every project command recommended in 快速上手 or 常见改动入口 names a source file that exists and contains the script/step; a `npm run <script>` command is sourced by the `<script>` key even when the literal string does not appear. Prohibitions (“don't run `npm install`”) and skill commands (`$orient check`) are exempt.
- absence claims (`未发现`, `无`, `未声明`) name either `repo-wide` (with the coverage statement) or the exact paths searched
- quantitative claims (file counts, LOC) are computed from `git ls-files` and scoped explicitly (e.g. “3 JS files under `src/`”)
- every `modules/*.md` link in README resolves, and every module page is linked
- exactly one pointer block in `AGENTS.md`; markers balanced; content matches the template contract
- every page has metadata; no template placeholders (`<项目名>`, `<path>`) or template guidance comments remain (the `<!-- orient ... -->` metadata block is content); command metavariables in code spans are allowed
- budgets: apply the limits in Validation below
- README section numbers are sequential after any omission, and every section named in the opening reading-order still exists
- if `git status --porcelain` is non-empty, report whether the stamp covers committed `HEAD` only or is provisional `none`
- top-level tracked directories are represented in README's repo map, directly or by their children; flag new or removed areas

Report a table: page, stamp, status, issues. Finish with PASS/FAIL and the exact fixes. Write nothing in check mode.

## Validation (init and refresh)

Run this before reporting completion:

- [ ] `python3 <skill-root>/scripts/validate.py <repo-root>` exits successfully.
- [ ] Every non-obvious claim cites an existing `path:line`; absence claims name what was searched.
- [ ] Every page citation is covered by its `sources`, and every source path/glob matches an existing path; commit-stamped sources are tracked, while `none` may include untracked paths.
- [ ] Every recommended project command names an existing source file or script key; prohibitions and skill commands are exempt.
- [ ] Every module page is linked from README; every link resolves.
- [ ] No template placeholders or guidance comments remain; command metavariables are allowed. The `<!-- orient ... -->` metadata block is content, not guidance, and must stay.
- [ ] README and module pages carry `schema: 1` metadata with the current stamp.
- [ ] README is ≤250 lines (multi-module typically 150–250; single-area typically 60–120; never padded); module pages are at most 150; at most 10 modules.
- [ ] README section numbers are sequential after any omission, and every section named in the opening reading-order still exists.
- [ ] `AGENTS.md` contains exactly one balanced orient block and no other content was changed.
- [ ] No tracked content outside `docs/orient/` and the marked `AGENTS.md` block was modified. Under a local-only policy, `.git/info/exclude` may change to exclude generated paths and must be reported.
- [ ] Dirty source changes are not stamped as verified `HEAD`; a scan that included them uses `verified-at: none`.

## Pointer block contract

Use `templates/AGENTS.pointer.md` verbatim. Append it to the repo-root `AGENTS.md`:

- If the markers are absent, append an empty line and then the block: the file's existing trailing newline, one more newline, the block, and a final newline.
- If the markers are present, replace only the content between them.
- If `AGENTS.md` is absent, create it containing the block.
- Never reorder, rewrite, or delete the file's other content.
- Keep the block short: `AGENTS.md` is loaded every turn, so it earns even harder pruning than the guide.

The block must tell the agent to read `docs/orient/README.md` before exploring, to treat a stamp that differs from or is unreachable from `HEAD` as a lead rather than truth, and to use the orient refresh mode (`/cc:orient refresh` in Claude Code, `$orient refresh` in Codex) instead of hand-editing the guide.

## Failure modes

- **No git.** Use `verified-at: none`; refresh rescans; check reports `UNVERSIONED` and relies on path, command, and source-coverage validation. If the target is not a project repo at all, ask for the root instead of scanning it.
- **Rebase or force-push.** A stamp that is no longer an ancestor of `HEAD` is unreachable: rebuild the page from scratch, then stamp at `HEAD`.
- **Legacy or newer schema.** Missing/older schema is migrated during refresh; a newer schema is `BROKEN` and requires a newer orient skill.
- **Monorepo.** One page per workspace package or app; README maps packages to pages. Shared tooling gets a page only when it is a real change surface.
- **Existing `docs/orient/` from another tool.** Inspect it; do not overwrite. If the directory exists with no README, or a README without orient metadata, ask whether to adopt its structure (add orient metadata, fill gaps) or replace it.
- **Huge repo.** Fan out per package only when delegation is authorized; otherwise scan sequentially. Cap at 10 pages and summarize the rest in README's repo map. Never let page count grow with directory count.
- **Orphan page.** A page whose module no longer exists: report it and ask before deleting or merging.
- **Dirty worktree.** Tracked changes appear in `git diff <stamp>` but untracked files do not. Include both and use `verified-at: none`, or keep the `HEAD` stamp and say the guide does not cover them.
- **Generated output citation.** `dist/` and similar paths may not exist before a build. Cite the generator and treat the output path as a trap, not a source citation.
- **Conflicting existing docs.** Code wins; record the conflict as a trap and link the stale doc.
- **Local-only generated docs.** Use `.git/info/exclude` for `docs/orient/` and an untracked generated `AGENTS.md`; report the exclusion and never stage generated output. If either path is already tracked, ask before changing tracking policy.
