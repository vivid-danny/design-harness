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
    parse_coverage,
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

    def test_reads_every_declaration_on_a_line(self):
        # A minified or hand-compacted stylesheet puts several on one line.
        css = ":root { --a: 1; --b: 2; --c: 3; }"
        self.assertEqual(declared_tokens(css), {"--a", "--b", "--c"})

    def test_a_token_with_an_empty_value_is_not_defined(self):
        # Valid CSS, guaranteed-invalid at computed-value time.
        css = ":root { --text-primary: ; --text-secondary: #000; }"
        self.assertEqual(declared_tokens(css), {"--text-secondary"})

    def test_a_conditional_root_does_not_count(self):
        # Tokens only reachable inside an at-rule do not apply by default.
        css = "@media print {\n  :root { --text-primary: #000; }\n}"
        self.assertEqual(declared_tokens(css), set())

    def test_an_unconditional_root_beside_an_at_rule_still_counts(self):
        css = (":root { --text-primary: #000; }\n"
               "@media (min-width: 48rem) { :root { --text-secondary: #111; } }\n")
        self.assertEqual(declared_tokens(css), {"--text-primary"})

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

    def test_names_every_missing_token_in_the_group_finding(self):
        found = audit_pack(FIXTURES / "no-focus", ROLES)
        focus = next(f for f in found if f.group == "focus")
        self.assertEqual(focus.kind, "undeclared")
        self.assertEqual(set(focus.tokens), set(ROLES["focus"]["tokens"]))
        self.assertTrue(all(isinstance(f, Finding) for f in found))

    def test_extra_tokens_are_not_a_finding(self):
        # vivid-web carries type roles neutral does not; a superset is fine.
        self.assertEqual(audit_pack(FIXTURES / "complete", {"type": ROLES["type"]}), [])


class TestParseCoverage(unittest.TestCase):
    def test_reads_group_and_reason(self):
        md = "## Token coverage\n\n- `focus` - VSDS defines no focus token yet.\n"
        self.assertEqual(parse_coverage(md), {"focus": "VSDS defines no focus token yet."})

    def test_stops_at_the_next_heading(self):
        md = (
            "## Token coverage\n\n- `focus` - a real reason that is long enough.\n\n"
            "## Assets\n\n- `chart` - this line belongs to another section.\n"
        )
        self.assertEqual(list(parse_coverage(md)), ["focus"])

    def test_finds_a_numbered_heading(self):
        # Both real packs number their sections.
        md = "## 9. Token coverage\n\n- `chart` - VSDS defines no chart palette.\n"
        self.assertEqual(list(parse_coverage(md)), ["chart"])

    def test_no_section_is_no_declarations(self):
        self.assertEqual(parse_coverage("# A pack\n\nNothing here.\n"), {})


class TestDeclaredAbsent(unittest.TestCase):
    def test_declared_group_is_not_a_finding(self):
        self.assertEqual(audit_pack(FIXTURES / "declared", ROLES), [])

    def test_undeclared_group_is_reported_as_undeclared(self):
        found = audit_pack(FIXTURES / "no-focus", ROLES)
        self.assertTrue(found)
        self.assertTrue(all(f.kind == "undeclared" for f in found))

    def test_one_finding_per_group_not_per_token(self):
        found = audit_pack(FIXTURES / "no-focus", ROLES)
        self.assertEqual([f.group for f in found], ["focus"])

    def test_dark_mode_only_asks_for_colors_the_pack_defines(self):
        # no-focus has no --focus-ring-* in either selector. That is one finding,
        # against focus, not a second one against dark-mode.
        found = audit_pack(FIXTURES / "no-focus", ROLES)
        self.assertNotIn("dark-mode", [f.group for f in found])

    def test_declaring_a_group_that_is_fully_defined_is_stale(self):
        found = audit_pack(FIXTURES / "stale", ROLES)
        self.assertEqual([f.kind for f in found], ["stale-declaration"])
        self.assertEqual(found[0].group, "focus")

    def test_a_too_short_reason_does_not_count_as_declared(self):
        found = audit_pack(FIXTURES / "terse", ROLES)
        self.assertEqual([f.kind for f in found], ["undeclared"])


class TestDarkOnly(unittest.TestCase):
    def test_dark_only_token_does_not_satisfy_the_light_group(self):
        found = audit_pack(FIXTURES / "dark-only", ROLES)
        self.assertTrue(found)
        self.assertIn("text", [f.group for f in found])
        self.assertIn("--text-primary", next(f for f in found if f.group == "text").tokens)


class TestLoadRoles(unittest.TestCase):
    def test_every_group_declares_tokens_and_why(self):
        for group, spec in ROLES.items():
            self.assertTrue(spec["tokens"], f"{group} has no tokens")
            self.assertGreater(len(spec["why"]), 20, f"{group} has no real why")

    def test_a_directory_given_as_the_manifest_exits_two(self):
        self.assertEqual(main(["--roles", str(CONTEXTS)]), 2)

    def test_a_missing_contexts_dir_exits_two(self):
        self.assertEqual(main(["--contexts", "/tmp/no-such-contexts-dir"]), 2)

    def test_a_group_whose_tokens_are_a_string_exits_two(self):
        bad = FIXTURES / "bad-shape-roles.json"
        bad.write_text(json.dumps({"text": {"tokens": "--text-primary", "why": "x" * 30}}))
        try:
            self.assertEqual(main(["--roles", str(bad)]), 2)
        finally:
            bad.unlink()

    def test_malformed_manifest_exits_two_with_a_message(self):
        broken = FIXTURES / "broken-roles.json"
        broken.write_text("{ not json")
        try:
            self.assertEqual(main(["--roles", str(broken)]), 2)
        finally:
            broken.unlink()


if __name__ == "__main__":
    unittest.main()
