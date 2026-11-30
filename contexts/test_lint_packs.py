"""Checks for the context pack role linter.

Run from the repo root: python3 -m unittest discover -s contexts -t .
"""

import json
import unittest
from pathlib import Path

from contexts.lint_packs import (
    DEFAULT_ROLES,
    Finding,
    audit_pack,
    declared_tokens,
    load_roles,
    main,
    packs,
)

CONTEXTS = Path(__file__).resolve().parent
FIXTURES = CONTEXTS / "_fixtures"
ROLES = load_roles(DEFAULT_ROLES)


class TestDeclaredTokens(unittest.TestCase):
    def test_ignores_names_inside_comments(self):
        css = "/* --text-primary is the main one */\n:root { --text-secondary: #000; }"
        self.assertEqual(declared_tokens(css), {"--text-secondary"})

    def test_reads_only_the_named_selector(self):
        css = ":root { --text-primary: #000; }\n.dark { --text-contrast: #fff; }"
        self.assertEqual(declared_tokens(css, ".dark"), {"--text-contrast"})

    def test_ignores_var_references_on_the_value_side(self):
        css = ":root { --focus-ring-color: var(--primary-main); }"
        self.assertEqual(declared_tokens(css), {"--focus-ring-color"})


class TestPacks(unittest.TestCase):
    def test_skips_files_and_underscore_dirs(self):
        names = [p.name for p in packs(CONTEXTS)]
        self.assertNotIn("README.md", names)
        self.assertNotIn("roles.json", names)
        self.assertNotIn("_fixtures", names)

    def test_finds_the_real_packs(self):
        names = [p.name for p in packs(CONTEXTS)]
        self.assertIn("vivid-web", names)
        self.assertIn("neutral", names)


class TestAuditPack(unittest.TestCase):
    def test_complete_fixture_has_no_findings(self):
        self.assertEqual(audit_pack(FIXTURES / "complete", ROLES), [])

    def test_reports_each_missing_token_once_per_group_that_requires_it(self):
        found = audit_pack(FIXTURES / "no-focus", ROLES)
        self.assertEqual({f.token for f in found}, set(ROLES["focus"]["tokens"]))
        # A color token is required twice: by its own group and by dark-mode.
        self.assertEqual({f.group for f in found}, {"focus", "dark-mode"})
        self.assertEqual(len(found), 2 * len(ROLES["focus"]["tokens"]))
        self.assertTrue(all(isinstance(f, Finding) for f in found))

    def test_extra_tokens_are_not_a_finding(self):
        # vivid-web carries type roles neutral does not; a superset is fine.
        self.assertEqual(audit_pack(FIXTURES / "complete", {"type": ROLES["type"]}), [])


class TestLoadRoles(unittest.TestCase):
    def test_every_group_declares_tokens_and_why(self):
        for group, spec in ROLES.items():
            self.assertTrue(spec["tokens"], f"{group} has no tokens")
            self.assertGreater(len(spec["why"]), 20, f"{group} has no real why")

    def test_malformed_manifest_exits_two_with_a_message(self):
        broken = FIXTURES / "broken-roles.json"
        broken.write_text("{ not json")
        try:
            self.assertEqual(main(["--roles", str(broken)]), 2)
        finally:
            broken.unlink()


if __name__ == "__main__":
    unittest.main()
