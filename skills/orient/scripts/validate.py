#!/usr/bin/env python3
"""Validate deterministic orient guide invariants. Read-only."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path, PurePosixPath


SCHEMA_VERSION = 1
README_MAX_LINES = 250
MODULE_MAX_LINES = 150
MAX_MODULES = 10
SKILL_ROOT = Path(__file__).resolve().parents[1]
POINTER_TEMPLATE = SKILL_ROOT / "templates" / "AGENTS.pointer.md"
STAMP_RE = re.compile(r"^(?:[0-9a-f]{40}|none)$")
CITATION_RE = re.compile(
    r"(?<![\w./-])([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*):(\d+)(?:-(\d+))?"
)
MODULE_LINK_RE = re.compile(r"\]\((modules/[^)#\s]+\.md)(?:#[^)]*)?\)")
ROOT_NAMES = {"Dockerfile", "Jenkinsfile", "Justfile", "Makefile", "Taskfile", "wscript"}
PLACEHOLDERS = (
    "<项目名>",
    "<workspace",
    "<module",
    "<path>",
    "<command>",
    "<name>",
    "<slug>",
    "<一句话职责。>",
)


def run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def git_text(repo: Path, *args: str) -> str | None:
    result = run_git(repo, *args)
    if result.returncode != 0:
        return None
    return os.fsdecode(result.stdout).strip()


def git_paths(repo: Path, *args: str) -> set[str]:
    result = run_git(repo, *args)
    if result.returncode != 0:
        return set()
    return {os.fsdecode(item) for item in result.stdout.split(b"\0") if item}


def find_repo_root(raw: str) -> tuple[Path, str | None]:
    candidate = Path(raw).expanduser().resolve()
    if not candidate.is_dir():
        return candidate, f"repo path is not a directory: {candidate}"
    top = git_text(candidate, "rev-parse", "--show-toplevel")
    return (Path(top).resolve(), None) if top else (candidate, None)


def existing_paths(repo: Path) -> set[str]:
    paths: set[str] = set()
    for current, dirs, files in os.walk(repo):
        dirs[:] = [name for name in dirs if name != ".git"]
        current_path = Path(current)
        for name in files:
            paths.add((current_path / name).relative_to(repo).as_posix())
    return paths


def glob_regex(pattern: str) -> re.Pattern[str]:
    pattern = pattern.removeprefix("./")
    out: list[str] = []
    index = 0
    while index < len(pattern):
        char = pattern[index]
        if char == "*" and index + 1 < len(pattern) and pattern[index + 1] == "*":
            if index + 2 < len(pattern) and pattern[index + 2] == "/":
                out.append(r"(?:.*/)?")
                index += 3
            else:
                out.append(r".*")
                index += 2
        elif char == "*":
            out.append(r"[^/]*")
            index += 1
        elif char == "?":
            out.append(r"[^/]")
            index += 1
        else:
            out.append(re.escape(char))
            index += 1
    return re.compile(r"^" + "".join(out) + r"$")


def safe_repo_target(repo: Path, path: str) -> Path | None:
    parsed = PurePosixPath(path)
    if parsed.is_absolute() or ".." in parsed.parts:
        return None
    target = (repo / path).resolve()
    try:
        target.relative_to(repo)
    except ValueError:
        return None
    return target


def parse_metadata(text: str) -> tuple[dict[str, object] | None, list[str]]:
    errors: list[str] = []
    prefix = "<!-- orient\n"
    if not text.startswith(prefix):
        return None, ["metadata block must be the first content"]
    end = text.find("\n-->\n", len(prefix))
    if end < 0:
        return None, ["metadata block is not closed"]

    body = text[len(prefix) : end]
    fields: dict[str, object] = {}
    sources: list[str] = []
    in_sources = False
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line == "sources:":
            in_sources = True
            continue
        if in_sources and line.startswith("- "):
            raw_value = line[2:].strip()
            try:
                value = json.loads(raw_value)
            except json.JSONDecodeError:
                errors.append(f"source must be a quoted string: {raw_value}")
                continue
            if not isinstance(value, str) or not value:
                errors.append(f"source must be a non-empty string: {raw_value}")
            else:
                sources.append(value)
            continue

        in_sources = False
        key, separator, raw_value = line.partition(":")
        if not separator or not raw_value.strip():
            errors.append(f"invalid metadata line: {line}")
            continue
        if key in fields:
            errors.append(f"duplicate metadata key: {key}")
            continue
        fields[key] = raw_value.strip()

    unknown = set(fields) - {"schema", "verified-at", "date"}
    if unknown:
        errors.append(f"unknown metadata keys: {', '.join(sorted(unknown))}")

    schema_text = fields.get("schema")
    if schema_text is None:
        errors.append("missing schema")
    else:
        try:
            schema = int(str(schema_text))
        except ValueError:
            errors.append(f"schema is not an integer: {schema_text}")
        else:
            if schema != SCHEMA_VERSION:
                errors.append(f"expected schema {SCHEMA_VERSION}, found {schema}")

    stamp = fields.get("verified-at")
    if not isinstance(stamp, str) or not STAMP_RE.fullmatch(stamp):
        errors.append("verified-at must be a 40-char commit id or none")

    day = fields.get("date")
    if not isinstance(day, str):
        errors.append("missing date")
    else:
        try:
            date.fromisoformat(day)
        except ValueError:
            errors.append(f"date must use YYYY-MM-DD: {day}")

    if not sources:
        errors.append("sources must contain at least one path or glob")

    if errors:
        return None, errors
    return {
        "schema": int(str(schema_text)),
        "verified-at": stamp,
        "date": day,
        "sources": sources,
    }, []


def citation_paths(text: str) -> list[tuple[str, int, int]]:
    found: set[tuple[str, int, int]] = set()
    for match in CITATION_RE.finditer(text):
        path = match.group(1)
        if not path.startswith(".") and "/" not in path and "." not in path and path not in ROOT_NAMES:
            continue
        start = int(match.group(2))
        end = int(match.group(3) or start)
        found.add((path, start, end))
    return sorted(found)


def validate() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".", help="repository root")
    args = parser.parse_args()

    repo, root_error = find_repo_root(args.repo)
    if root_error:
        print(f"FAIL: {root_error}")
        return 1

    errors: list[str] = []
    warnings: list[str] = []

    def error(subject: str, message: str) -> None:
        errors.append(f"{subject}: {message}")

    def warn(subject: str, message: str) -> None:
        warnings.append(f"{subject}: {message}")

    guide_root = repo / "docs" / "orient"
    readme = guide_root / "README.md"
    if not readme.is_file():
        print(f"ABSENT: {readme}")
        return 1

    module_dir = guide_root / "modules"
    module_pages = sorted(module_dir.glob("*.md")) if module_dir.is_dir() else []
    if len(module_pages) > MAX_MODULES:
        error("guide", f"{len(module_pages)} module pages exceeds {MAX_MODULES}")

    pages = [readme, *module_pages]
    texts: dict[Path, str] = {}
    metadata: dict[Path, dict[str, object]] = {}
    for page in pages:
        try:
            text = page.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            error(page.relative_to(repo), f"not UTF-8: {exc}")
            continue
        texts[page] = text
        parsed, meta_errors = parse_metadata(text)
        for message in meta_errors:
            error(page.relative_to(repo), message)
        if parsed:
            metadata[page] = parsed

        line_count = len(text.splitlines())
        limit = README_MAX_LINES if page == readme else MODULE_MAX_LINES
        if line_count > limit:
            error(page.relative_to(repo), f"{line_count} lines exceeds {limit}")

        for placeholder in PLACEHOLDERS:
            if placeholder in text:
                error(page.relative_to(repo), f"template placeholder remains: {placeholder}")

        comments = list(re.finditer(r"<!--.*?-->", text, re.DOTALL))
        for comment in comments[1:]:
            error(page.relative_to(repo), "non-metadata template comment remains")

    stamps = {str(item["verified-at"]) for item in metadata.values()}
    if len(stamps) > 1:
        error("guide", f"pages use inconsistent stamps: {', '.join(sorted(stamps))}")

    has_git = git_text(repo, "rev-parse", "--is-inside-work-tree") == "true"
    head = git_text(repo, "rev-parse", "HEAD") if has_git else None
    tracked = git_paths(repo, "ls-files", "-z") if has_git else set()
    untracked = git_paths(repo, "ls-files", "--others", "--exclude-standard", "-z") if has_git else set()
    existing = existing_paths(repo) if any(stamp == "none" for stamp in stamps) else set()

    if not has_git:
        for page, item in metadata.items():
            if item["verified-at"] != "none":
                error(page.relative_to(repo), "commit stamp requires git")

    source_patterns: dict[Path, list[tuple[str, re.Pattern[str]]]] = {}
    for page, item in metadata.items():
        source_patterns[page] = []
        for source in item["sources"]:
            if not safe_repo_target(repo, source.replace("*", "_").replace("?", "_")):
                error(page.relative_to(repo), f"source escapes repository: {source}")
                continue
            pattern = glob_regex(source)
            source_patterns[page].append((source, pattern))
            allowed_sources = existing if item["verified-at"] == "none" else tracked
            matches = {path for path in allowed_sources if pattern.fullmatch(path)}
            if not matches:
                expected = "tracked" if item["verified-at"] != "none" else "existing"
                error(page.relative_to(repo), f"source matches no {expected} path: {source}")

        for path, start, end in citation_paths(texts[page]):
            if not any(pattern.fullmatch(path) for _, pattern in source_patterns[page]):
                error(page.relative_to(repo), f"citation outside sources: {path}:{start}")

            cited = safe_repo_target(repo, path)
            if cited is None:
                error(page.relative_to(repo), f"cited path escapes repository: {path}")
                continue
            if not cited.is_file():
                error(page.relative_to(repo), f"cited path is missing: {path}")
                continue
            try:
                cited_lines = len(cited.read_text(encoding="utf-8", errors="replace").splitlines())
            except OSError as exc:
                error(page.relative_to(repo), f"cannot read cited path {path}: {exc}")
                continue
            if start < 1 or end < start or end > cited_lines:
                error(
                    page.relative_to(repo),
                    f"citation line out of range: {path}:{start}-{end} (max {cited_lines})",
                )

    readme_text = texts.get(readme, "")
    linked_modules: set[Path] = set()
    for match in MODULE_LINK_RE.finditer(readme_text):
        linked = safe_repo_target(guide_root, match.group(1))
        if linked is None:
            error("README.md", f"module link escapes repository: {match.group(1)}")
            continue
        try:
            linked.relative_to(module_dir.resolve())
        except ValueError:
            error("README.md", f"module link is outside modules/: {match.group(1)}")
            continue
        if not linked.is_file():
            error("README.md", f"module link does not resolve: {match.group(1)}")
        else:
            linked_modules.add(linked.resolve())
    for module in module_pages:
        if module.resolve() not in linked_modules:
            error("README.md", f"module page is not linked: {module.relative_to(guide_root)}")

    headings = [int(value) for value in re.findall(r"^## (\d+)\.", readme_text, re.MULTILINE)]
    if headings and headings != list(range(1, len(headings) + 1)):
        error("README.md", f"numbered sections are not sequential: {headings}")

    top_dirs = {
        path.split("/", 1)[0]
        for path in tracked
        if "/" in path and path.split("/", 1)[0] != "docs"
    }
    for directory in sorted(top_dirs):
        if f"{directory}/" not in readme_text:
            error("README.md", f"top-level tracked directory is not represented: {directory}")

    agents = repo / "AGENTS.md"
    if not agents.is_file():
        error("AGENTS.md", "file is missing")
    elif not POINTER_TEMPLATE.is_file():
        error("skill", f"pointer template is missing: {POINTER_TEMPLATE}")
    else:
        agents_text = agents.read_text(encoding="utf-8")
        starts = [match.start() for match in re.finditer(r"^<!-- orient:start -->$", agents_text, re.M)]
        ends = [match.end() for match in re.finditer(r"^<!-- orient:end -->$", agents_text, re.M)]
        if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
            error("AGENTS.md", "orient pointer markers are missing, unbalanced, or duplicated")
        else:
            block = agents_text[starts[0] : ends[0]].strip()
            expected = POINTER_TEMPLATE.read_text(encoding="utf-8").strip()
            if block != expected:
                error("AGENTS.md", "orient pointer block differs from the template")

    if has_git:
        for page, item in metadata.items():
            stamp = str(item["verified-at"])
            if stamp == "none":
                continue
            ancestor = run_git(repo, "merge-base", "--is-ancestor", stamp, "HEAD")
            if ancestor.returncode != 0:
                error(page.relative_to(repo), f"stamp is unreachable from HEAD: {stamp}")
            elif stamp != head:
                warn(page.relative_to(repo), f"stamp differs from HEAD: {stamp}")

            dirty = run_git(repo, "status", "--porcelain")
            if dirty.returncode == 0 and dirty.stdout:
                changed = git_paths(repo, "diff", "--name-only", "-z", stamp, "--")
                changed |= untracked
                if any(
                    pattern.fullmatch(path)
                    for path in changed
                    for _, pattern in source_patterns.get(page, [])
                ):
                    warn(
                        page.relative_to(repo),
                        "dirty source changes exist; use verified-at: none or report HEAD-only coverage",
                    )

    for message in warnings:
        print(f"WARN: {message}")
    if errors:
        for message in errors:
            print(f"FAIL: {message}")
        print(f"FAIL: {len(errors)} error(s)")
        return 1

    stamp_summary = ", ".join(sorted(stamps)) if stamps else "none"
    print(f"PASS: {len(pages)} page(s), schema={SCHEMA_VERSION}, stamp={stamp_summary}")
    return 0


if __name__ == "__main__":
    sys.exit(validate())
