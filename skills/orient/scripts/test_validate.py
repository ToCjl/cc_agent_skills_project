#!/usr/bin/env python3
"""Small invariant tests for orient/scripts/validate.py."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import validate


class ValidateHelpersTest(unittest.TestCase):
    def test_glob_matches_zero_or_more_directories(self):
        pattern = validate.glob_regex("src/**/README.md")
        self.assertTrue(pattern.fullmatch("src/README.md"))
        self.assertTrue(pattern.fullmatch("src/ems/README.md"))
        self.assertFalse(pattern.fullmatch("src/ems/main.c"))

    def test_metadata_requires_current_schema(self):
        text = """<!-- orient
schema: 1
verified-at: none
date: 2026-11-24
sources:
  - "src/**"
-->
"""
        parsed, errors = validate.parse_metadata(text)
        self.assertEqual(errors, [])
        self.assertEqual(parsed["schema"], validate.SCHEMA_VERSION)

        legacy = text.replace("schema: 1\n", "")
        parsed, errors = validate.parse_metadata(legacy)
        self.assertIsNone(parsed)
        self.assertIn("missing schema", errors)

    def test_citations_ignore_urls_and_times(self):
        text = "`src/main.c:12-14` `Makefile:3` http://host:8080 12:30"
        self.assertEqual(
            validate.citation_paths(text),
            [("Makefile", 3, 3), ("src/main.c", 12, 14)],
        )

    def test_safe_target_rejects_traversal(self):
        repo = Path("/tmp/example")
        self.assertIsNone(validate.safe_repo_target(repo, "../outside.c"))
        self.assertIsNone(validate.safe_repo_target(repo, "/etc/passwd"))
        self.assertEqual(validate.safe_repo_target(repo, "src/main.c"), Path("/tmp/example/src/main.c"))

    def test_cli_accepts_minimal_valid_guide(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            (repo / "src").mkdir()
            (repo / "src" / "main.c").write_text("int main(void) { return 0; }\n")
            (repo / "docs" / "orient").mkdir(parents=True)
            (repo / "docs" / "orient" / "README.md").write_text(
                """<!-- orient
schema: 1
verified-at: none
date: 2026-11-24
sources:
  - "src/**"
-->

# Guide

See `src/main.c:1`.
"""
            )
            shutil.copyfile(
                validate.POINTER_TEMPLATE,
                repo / "AGENTS.md",
            )
            result = subprocess.run(
                [sys.executable, str(Path(validate.__file__)), str(repo)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cli_rejects_legacy_schema(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            (repo / "src").mkdir()
            (repo / "src" / "main.c").write_text("int main(void) { return 0; }\n")
            (repo / "docs" / "orient").mkdir(parents=True)
            (repo / "docs" / "orient" / "README.md").write_text(
                """<!-- orient
verified-at: none
date: 2026-11-24
sources:
  - "src/**"
-->

# Guide
"""
            )
            shutil.copyfile(
                validate.POINTER_TEMPLATE,
                repo / "AGENTS.md",
            )
            result = subprocess.run(
                [sys.executable, str(Path(validate.__file__)), str(repo)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("missing schema", result.stdout)

    def test_cli_rejects_citation_outside_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            (repo / "src").mkdir()
            (repo / "src" / "main.c").write_text("int main(void) { return 0; }\n")
            (repo / "docs").mkdir()
            (repo / "docs" / "other.md").write_text("outside\n")
            (repo / "docs" / "orient").mkdir()
            (repo / "docs" / "orient" / "README.md").write_text(
                """<!-- orient
schema: 1
verified-at: none
date: 2026-11-24
sources:
  - "src/**"
-->

# Guide

See `docs/other.md:1`.
"""
            )
            shutil.copyfile(
                validate.POINTER_TEMPLATE,
                repo / "AGENTS.md",
            )
            result = subprocess.run(
                [sys.executable, str(Path(validate.__file__)), str(repo)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("citation outside sources", result.stdout)


if __name__ == "__main__":
    unittest.main()
