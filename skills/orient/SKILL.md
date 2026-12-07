---
name: orient
description: 生成并维护带提交戳、证据引用和漂移检查的仓库 Agent 导览。
---

# Orient

Every fresh session pays to re-learn the repo. `orient` pays once: it writes a compact **orientation** to `docs/orient/`, then keeps it honest with a commit stamp and incremental refresh. An orientation is not an encyclopedia — it caches what an agent cannot get by looking: the reason behind the shape, the conventions no config confesses, the traps.

**Invocation.** This skill is user-invoked with the host's skill syntax: `/cc:orient <mode>` in Claude Code, `$orient <mode>` in Codex. Agents consume the guide through the `AGENTS.md` pointer; they never regenerate it mid-task.

**Evidence bar.** Every non-obvious claim cites `path:line`; every command cites the file it came from; uncertainty is written `未发现` or `待确认`, never invented. Code is always the source of truth.

## Modes

Parse `$ARGUMENTS`: an optional leading mode (`init` | `refresh` | `check`) and an optional repo root. A bare path means blank mode on that root. Default root: the current directory. Resolve the root with `git rev-parse --show-toplevel`; if the current directory is a subdirectory, operate on the whole repo unless the user names a narrower path. All paths below are relative to the repo root.

- `init` — build the guide from scratch.
- `refresh` — update an existing guide; if none exists, stop and suggest `init`.
- `check` — verify and report only; write nothing. If there is no guide, report `ABSENT` and stop.
- blank — `refresh` when `docs/orient/README.md` carries orient metadata, else `init`.

**Guard:** for `init` and `refresh`, if `docs/orient/` exists but its README is missing or has no orient metadata, stop and ask whether to adopt it (keep the existing pages, add orient metadata, fill gaps), replace it, or abort — never clobber existing docs silently. If the README already carries orient metadata, an explicit `init` must first ask: `refresh` incrementally, or re-run `init` and overwrite. If the target is not a git repo and no repo path was given, ask for the project root; never scan a home directory or an enclosing workspace by accident. `check` never asks: a missing or non-orient guide is `ABSENT`.

**Write policy.** Before writing, determine whether the project keeps generated agent docs local or tracked. Unless the user explicitly asks to track them, keep `docs/orient/` and a generated root `AGENTS.md` local with `.git/info/exclude`. If the local-only policy applies but either path is already tracked, stop and ask. If project policy intentionally tracks these paths, update tracked content and report it; do not change ignore rules. Never `git add`, commit, or push generated docs.

Before init or refresh, read `references/scanning.md`; before any mode, read `references/maintenance.md`. Before writing, read `templates/README.template.md`, `templates/MODULE.template.md`, and `templates/AGENTS.pointer.md`.

## Init

1. **Recon.** Follow `references/scanning.md`. Over ~2,000 tracked files or multiple workspaces, fan out one subagent per package/area only when the user or applicable AGENTS/session policy explicitly permits delegation; otherwise scan sequentially and state the coverage. Require path-cited findings and forbid file writes. Smaller repos: scan directly.
2. **Propose the outline, then wait.** Show the repo shape and size; whether this is a single-area repo; proposed modules (≤10) with paths, page filenames, and one-line responsibilities; commands and their sources; candidate conventions and traps; what will be skipped; which README sections will be omitted; and exactly how the repo-root `AGENTS.md` will change (append, replace the marked block, or create). Ask the user to confirm or adjust boundaries. Write nothing before confirmation.
3. **Write.** Create `docs/orient/README.md` and one page per confirmed module under `docs/orient/modules/<kebab-case>.md`. Treat the repo as one area when it has a single entry point and every top-level source area is ≲200 lines; then skip `modules/` and keep the whole guide in README. Remove template guidance comments from the final files, but keep the `<!-- orient ... -->` metadata block — it is content, not guidance. Ensure every `path:line` citation is covered by that page's `sources`. Respect the budgets in `references/maintenance.md` → Validation. Touch no tracked content outside `docs/orient/` and the marked `AGENTS.md` block.
4. **Wire the pointer.** Append the marked block from `templates/AGENTS.pointer.md` verbatim to the repo-root `AGENTS.md`; if the markers exist, replace only the block; if the file is absent, create it. Never edit its other content.
5. **Verify.** Run `python3 <skill-root>/scripts/validate.py <repo-root>` and every manual item in `references/maintenance.md` → Validation. All checks are gates; fix failures and re-run before reporting.
6. **Report.** Files written (including `AGENTS.md` changes), modules covered, areas skipped, open questions. Offer to verify runtime commands; default read-only. Read-only test/lint runs are fine; build or codegen commands that write artifacts need explicit permission. Never install dependencies or use the network without explicit permission.

**Completion:** the outline was confirmed; all files pass validation; `AGENTS.md` points at the guide; the report is delivered.

## Refresh

1. **Diff.** Follow `references/maintenance.md` → Refresh: metadata missing or unparseable → rebuild; stamp equals `HEAD` with clean source inputs → fresh; stamp unreachable (rebase/force-push) → rebuild; otherwise diff since the stamp and match changed files against `sources`.
2. **Re-scan only affected areas.** Update affected pages in place and leave unaffected prose byte-identical except for the stamp; never rewrite content the diff did not affect, except structural repairs (broken links, section numbering, placeholders) on any page. Re-check README navigation, commands, module links, and routes even when its own sources did not change — it is the index.
3. **Stamp.** Use one consistent stamp from `references/maintenance.md`: `HEAD` for clean or non-source dirty worktrees, `none` when a dirty-source scan was included. The stamp is a verification claim, not an edit date.
4. **Re-wire and validate.** Ensure the pointer block exists and matches the template; run `python3 <skill-root>/scripts/validate.py <repo-root>` and the manual Validation items.
5. **Report.** Pages rewritten, pages checked-but-unchanged, and anything unverifiable.

No outline gate on refresh unless the module map must change (a package added, removed, split, or merged) — then ask before restructuring. Never delete orphan pages silently; report them and ask.

**Completion:** every page has a consistent, truthful stamp; validation passes; the report names what changed.

## Check

First confirm `docs/orient/README.md` exists and carries orient metadata; if not, report `ABSENT` and stop. Run `python3 <skill-root>/scripts/validate.py <repo-root>` and follow `references/maintenance.md` → Check for semantic gates the script cannot judge. Report a table of page, stamp, status (`FRESH` / `DRIFT` / `BROKEN` / `UNVERSIONED`), and issues. Write nothing. `BROKEN` = a cited path/command/link/pointer/metadata is missing, a citation is outside `sources`, schema is unsupported, or history was rewritten. `DRIFT` = sources changed since the stamp; the page may still be accurate and needs review. `UNVERSIONED` = no git history or a provisional dirty-source scan (`verified-at: none`). Finish with a clear PASS/FAIL and the exact fixes.

**Completion:** every page and structural check was evaluated; the report is delivered; nothing was written.

## Rules

- **Orientation, not inventory.** No file-by-file or function-by-function catalogs. If one command or one file already answers it, link instead of copying. Link existing README/CONTRIBUTING/ADR; never restate them.
- **Cache the invisible.** Write the why, the unwritten convention, the trap. Skip language/framework defaults and anything the environment already states.
- **Bounded.** Respect the budgets in `references/maintenance.md` → Validation; merge thin areas and never pad a page.
- **Safe.** Follow `references/scanning.md` → Safety. Inspect mixed command/credential files structurally, redact values, never copy secrets into the guide, and skip vendored, generated, build output, and large binaries.
- **Chinese by default.** Write the guide in Chinese unless the user asks otherwise; keep paths, commands, identifiers, and quoted code verbatim.

## Resources

- `references/scanning.md` — read before init/refresh: scale, entry points, module boundaries, conventions, traps, evidence log, safety.
- `references/maintenance.md` — read before any mode: metadata, refresh algorithm, check statuses, validation checklist, pointer contract, failure modes.
- `scripts/validate.py` — run during init/refresh/check; validates deterministic metadata, budget, pointer, link, citation, source-coverage, and git-stamp invariants without writing.
- `templates/README.template.md` / `templates/MODULE.template.md` — mandatory before writing any page.
- `templates/AGENTS.pointer.md` — the exact pointer block; copy verbatim.
