# Scanning a repo

Read-only reconnaissance. The goal is a navigation model, not a full read of the codebase.

## 1. Inventory

Start from the repo root (`git rev-parse --show-toplevel`). Record the scale and shape before reading code:

- `git rev-parse HEAD` — the stamp to write.
- `git ls-files | wc -l` — scale; over ~2,000 files, consider fan-out only when delegation is authorized.
- `git ls-files | sed 's#/.*##' | sort | uniq -c | sort -rn | head -40` — weight per top-level area.
- `ls -la` — top-level layout.

Never eyeball counts. Compute file and LOC numbers from `git ls-files` / `wc -l`, and scope every count explicitly (“3 JS files under `src/`”, not “two source files”). Exclude `docs/orient/` from repo-size counts and say so.

Before opening manifests, CI, configs, or scripts, locate likely secret-bearing files with a filename-only search. Read only command or structural sections. If a file mixes commands with credentials, do not dump the whole file; redact values in output. If safe extraction is impossible, mark the command or claim `待确认`.

Find the manifests, CI, and existing docs before inferring anything:

- Node/JS: `package.json`, `pnpm-workspace.yaml`, `turbo.json`, `nx.json`, `lerna.json`
- Python: `pyproject.toml`, `setup.cfg`, `tox.ini`, `requirements*.txt`
- Rust: `Cargo.toml`, `Cargo.lock` (manager/version only)
- Go: `go.mod`, `go.work`
- JVM: `pom.xml`, `build.gradle*`, `settings.gradle*`
- Other: `Makefile`, `Justfile`, `Taskfile*`, `Dockerfile`, `compose*.yml`
- CI: `.github/workflows/**`, `.gitlab-ci.yml`, `Jenkinsfile`, `azure-pipelines.yml`
- Docs: `README*`, `CONTRIBUTING*`, `ARCHITECTURE*`, `docs/**`, ADR directories

Extract commands from script definitions and CI steps, not from prose. Record the source path for every command.

## 2. Entry points and the main path

Locate the places a process or feature starts:

- server bootstrap, `main`, `bin/`, `cmd/`, `app/`
- HTTP routes, handlers, controllers, GraphQL resolvers
- UI root, router, page/layout entry
- CLI parsers and subcommands
- queue consumers, workers, cron jobs, event handlers

Trace **one representative path** end to end: trigger → entry → orchestration → domain logic → persistence/external call → response/side effect. Write it as 5–10 steps, naming files. Note where config and environment enter, and where the main side effects happen. A second path only when it reveals a genuinely different shape.

## 3. Module boundaries

Prefer workspace packages (`packages/*`, `apps/*`, Cargo workspace members, Go modules, Gradle subprojects). Otherwise use top-level source directories. A module is a surface a change can be localized to, not every folder.

- Skip: `node_modules`, `vendor`, `dist`, `build`, `target`, `coverage`, generated code, test fixtures, assets, `.git`.
- Merge areas under ~200 lines or with a single public entry into a neighbour.
- Cap at 10 pages. Summarize the rest in README's repo map.
- For each module, record: path, one-line responsibility, public entry, direct dependencies, where its tests live.

Tests are part of the module they exercise; do not give them a separate page unless they are a shared harness or a separate test package.

## 4. Conventions

Write a convention only when it is:

1. not enforced by the language, framework, or tooling, and
2. consistent across at least 3 examples, and
3. likely to be violated by a competent newcomer.

Formatting and architecture are not conventions: link the formatter/linter config, and describe module shape in README's architecture section. A convention is a local rule a newcomer would otherwise violate (naming, error shape, logging, state ownership, dependency injection, import layout, test style, feature flags, generated-code rules). Cite 2–3 representative paths for each. If tooling enforces it, link the config instead of describing it. If fewer than 3 examples exist, write “未发现跨模块约定” and name what was checked; never pad the section.

## 5. Traps

Hunt for the things that bite on the first change:

- generated files that look editable; the codegen command that owns them
- generated outputs that do not exist until a build runs; cite the generator, not the missing output
- generated output not covered by `.gitignore`; a build leaves an untracked tree
- build/codegen steps required before tests or typechecking
- migrations, backfills, and data-shape assumptions
- legacy and replacement paths coexisting; which one is live
- flaky, slow, or environment-dependent tests
- required services, ports, credentials, or seed data
- large files and directories that should not be read whole
- unsafe scripts, destructive commands, version pins, platform quirks
- duplicate source/runtime copies that have diverged; trace which copy is packaged or executed
- vendored patches and local forks

Each trap: what bites, how to avoid it, and the path that proves it.

## 6. Existing docs

Read the README, CONTRIBUTING, ARCHITECTURE, and ADRs. Link them from the guide; never restate them. If they conflict with the code, code wins — record the conflict as a trap. Do not edit them.

## 7. Evidence log

Keep a scratch table while scanning: `claim | path:line | confidence`. Every non-obvious claim in the final guide must trace to a row. Drop claims that cannot be sourced; mark genuinely open questions `待确认`. The log is a working aid: keep it in-session and do not write it to disk. If the user asks for an audit trail, add a short `## 证据` appendix to the guide, not a separate file.

Absence claims are legitimate, but they must name what was searched: write “未发现 HTTP 服务（已查 `src/`、`package.json`、`Dockerfile`）” rather than a bare “无”. No search, no absence claim.

For a large repo, fan out with one subagent per package/area only when the user or applicable AGENTS/session policy explicitly permits delegation. Otherwise scan sequentially and state the coverage in the report. Give each authorized subagent this checklist and require a structured return:

- module name, paths, responsibility, public entry, dependencies, test location
- 2–3 conventions with citations
- traps with citations
- open questions

Forbid subagents from writing files. The main agent dedupes, resolves contradictions, and re-checks contested claims against the code.

## 8. Safety

Treat any file containing authentication fields as sensitive regardless of its name, including CI, README, config, and scripts. Use filename-only searches such as `rg -l -i 'password|passwd|secret|token'`; do not print matching values. When a file mixes commands and credentials, inspect line ranges or enabled command sections and redact values before reporting. Never copy a secret value into the guide. If an existing doc contains credentials, link it with a warning or omit it.

Do not open key material or credential stores. Read lockfiles only for the package manager and version. Do not run install or network commands during scanning. Skip vendored, generated, and build-output trees; inspect large binaries by size/type only.
