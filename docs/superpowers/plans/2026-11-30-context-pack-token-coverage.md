# Context Pack Token Coverage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give every context pack a checked list of token roles it must define, so a new pack can't ship missing focus rings, dark mode, chart colors, or motion, and so an agent building in code never silently inherits a visual language from neither product.

**Architecture:** One machine-readable manifest (`contexts/roles.json`) names the required role groups and the exact custom-property names in each. One stdlib Python linter (`contexts/lint_packs.py`) parses every pack's `tokens/*.css` and compares. A pack satisfies a group either by defining every name in it, or by declaring the group absent in its `design.md` with a reason. The linter fails on silence, never on honest absence, because `vivid-web` is an auto-generated export of a design system that genuinely has no dark mode and we are not allowed to invent one.

**Tech Stack:** Python 3 standard library only (`re`, `json`, `pathlib`, `unittest`). No new dependencies; `pytest` is not installed and nothing here needs it. Matches `skills/write-copy/linter.py`, the harness's existing check.

**Spec:** This document. The gap was established by diffing shadcn/radix-nova's token surface (`prototype-playground/app/globals.css`) against `contexts/vivid-web/tokens/` and `contexts/neutral/tokens/`.

## The gap, verified

| Role group | `vivid-web` | `neutral` |
|---|---|---|
| Text, links, surfaces, primary, status, spacing, radius, type | present | present |
| Elevated surface (`--background-paper-elevation`) | present | **missing** |
| Shadow / elevation | present (`--shadow-*`, `scss/_elevation.scss`) | partial (`--shadow-*` only) |
| Focus ring | **missing** | **missing** |
| Categorical chart palette | **missing** | **missing** |
| Motion easing and duration | **missing** | **missing** |
| Dark mode | **missing** | **missing** |

The focus ring is the sharpest one: `CLAUDE.md` requires "visible focus on everything focusable" under WCAG 2.2 AA, and no pack supplies a token to build it from, so every focus state so far has been either invented or skipped.

## Global Constraints

- **Never mint a value for `vivid-web`.** Its `tokens/*.css` are auto-generated from vivid-web-athena ("Do not edit directly"). Any missing role there is either sourced from real material (Athena, the VSDS Figma library) or declared absent. This plan does not change a single generated value.
- **`neutral/` values may be minted**, as its own header already says, and its names mirror `vivid-web` so work re-points by swapping imports. Keep that property: any name added to `neutral` must be a name `vivid-web` could plausibly export.
- Role names use the pack vocabulary already in use (`--text-primary`, `--background-default`), not shadcn's (`--foreground`, `--card`).
- `contexts/README.md` points at `roles.json`; it does not restate the role list. One copy.
- Folders under `contexts/` starting with `_` are not packs. Files are not packs.
- No changes to the `prototype-playground` repo in this plan. Its `metadata.json` default is tracked separately.

## Review Focus

- A `contexts/` entry that isn't a pack (`README.md`, `roles.json`, `.DS_Store`, `_fixtures/`) gets audited as one and reports every group missing. Task 1 pins this.
- A role name appearing only inside a CSS comment (both packs comment heavily, e.g. `/* Primary, the pack's only accent */`) counts as defined. Task 1 strips comments before matching.
- A token defined under the dark selector but never in `:root` passes the light check. Task 4 keys findings by selector.
- `roles.json` malformed or absent: the linter must exit non-zero with a readable message, not a traceback. Task 1.
- A pack whose `design.md` declares a group absent that is in fact fully defined — a stale declaration outliving the fix. Task 2 reports it.

---

### Task 1: Manifest and the missing-token audit

**Files:**
- Create: `contexts/roles.json`
- Create: `contexts/lint_packs.py`
- Create: `contexts/test_lint_packs.py`
- Create: `contexts/_fixtures/<case>/` — one minimal pack per case the tests name (`complete`, `no-focus`, and in later tasks `declared`, `stale`, `terse`, `dark-only`), each with `tokens/colors.css` and `design.md`

**Interfaces:**
- Produces: `load_roles(path: Path) -> dict[str, list[str]]`; `declared_tokens(css: str, selector: str = ":root") -> set[str]`; `Finding = NamedTuple(pack: str, group: str, token: str, kind: str)` where `kind` is `"missing"`; `audit_pack(pack: Path, roles: dict[str, list[str]]) -> list[Finding]`; `packs(contexts_dir: Path) -> list[Path]`; `main(argv: list[str]) -> int`.

`roles.json` shape, one entry per group:

```json
{
  "focus": {
    "required": true,
    "tokens": ["--focus-ring-color", "--focus-ring-width", "--focus-ring-offset"],
    "why": "CLAUDE.md requires visible focus on everything focusable (WCAG 2.2 AA)."
  }
}
```

Groups and their exact token names:

- `text`: `--text-primary`, `--text-secondary`, `--text-disabled`, `--text-contrast`
- `links`: `--links-enabled`, `--links-pressed`, `--links-disabled`, `--links-contrast`
- `surface`: `--background-default`, `--background-off-white`, `--background-backdrop`, `--background-paper-elevation`, `--surface-divider`
- `primary`: `--primary-lightest`, `--primary-light`, `--primary-main`, `--primary-dark`, `--primary-darkest`, `--primary-contrast`, `--primary-interaction-hover`, `--primary-interaction-selected`
- `status`: `--status-{error,warning,success,info}-{light,main,dark,contrast}` (16 names, written out)
- `shadow`: `--shadow-default-weak`, `--shadow-default-strong`
- `focus`: `--focus-ring-color`, `--focus-ring-width`, `--focus-ring-offset`
- `chart`: `--chart-1` … `--chart-5`
- `motion`: `--ease-standard`, `--ease-emphasized`, `--duration-fast`, `--duration-base`, `--duration-slow`
- `layout`: the 5 `--radius-*` and 11 `--spacing-*` names already in both packs
- `type`: `--font-family` plus, for each of the 14 roles already in both packs, `-font-size`, `-font-weight`, `-line-height`

- [ ] **Step 1: Write the failing tests**

```python
class TestDeclaredTokens(unittest.TestCase):
    def test_ignores_names_inside_comments(self):
        css = "/* --text-primary is the main one */\n:root { --text-secondary: #000; }"
        self.assertEqual(declared_tokens(css), {"--text-secondary"})

    def test_reads_only_the_named_selector(self):
        css = ":root { --text-primary: #000; }\n.dark { --text-contrast: #fff; }"
        self.assertEqual(declared_tokens(css, ".dark"), {"--text-contrast"})

class TestPacks(unittest.TestCase):
    def test_skips_files_and_underscore_dirs(self):
        names = [p.name for p in packs(CONTEXTS)]
        self.assertNotIn("README.md", names)
        self.assertNotIn("_fixtures", names)

class TestAuditPack(unittest.TestCase):
    def test_complete_fixture_has_no_findings(self):
        self.assertEqual(audit_pack(CONTEXTS / "_fixtures" / "complete", ROLES), [])

    def test_reports_each_missing_token_once(self):
        found = audit_pack(CONTEXTS / "_fixtures" / "no-focus", ROLES)
        self.assertEqual({f.token for f in found}, set(ROLES["focus"]["tokens"]))

class TestLoadRoles(unittest.TestCase):
    def test_malformed_manifest_exits_nonzero_with_message(self):
        # main() on a fixture pointing at broken json
        self.assertEqual(main(["--roles", str(BROKEN)]), 2)
```

- [ ] **Step 2: Run them and watch them fail**

Run: `python3 -m unittest discover -s contexts -t . -v`
Expected: FAIL, `ModuleNotFoundError` / `NameError` for the linter module.

- [ ] **Step 3: Write `contexts/roles.json` with the groups above, every token name spelled out**

`required` is `true` for every group in this task. The `why` line is one sentence an agent reads when the linter fails; make it say what breaks, not what's missing.

- [ ] **Step 4: Implement the interfaces in `contexts/lint_packs.py`**

Strip `/* … */` with a non-greedy `re.sub` before matching. Match declarations as `^\s*(--[a-z0-9-]+)\s*:` inside the brace block that follows the requested selector. Glob `tokens/**/*.css` and union the results, since a pack splits roles across files. `main` prints `pack · group · token · why` lines and returns `0` clean, `1` findings, `2` manifest or usage error.

- [ ] **Step 5: Run the tests**

Run: `python3 -m unittest discover -s contexts -t . -v`
Expected: PASS.

- [ ] **Step 6: Run it against the real packs and read the output**

Run: `python3 -I contexts/lint_packs.py`
Expected: exit 1, listing exactly the gaps in the table above. If it reports anything else, the manifest has a name wrong — fix the manifest, not the pack.

- [ ] **Step 7: Commit**

```bash
git add contexts/roles.json contexts/lint_packs.py contexts/test_lint_packs.py contexts/_fixtures
git commit -m "Add the context pack role manifest and its linter"
```

---

### Task 2: Declared-absent, so honest gaps pass and silent ones don't

**Files:**
- Modify: `contexts/lint_packs.py`
- Modify: `contexts/test_lint_packs.py`
- Create: `contexts/_fixtures/declared/design.md`

**Interfaces:**
- Consumes: `audit_pack`, `Finding` from Task 1.
- Produces: `parse_coverage(design_md: str) -> dict[str, str]` mapping group name to reason; `audit_pack` gains `kind` values `"undeclared"` (missing and unexplained) and `"stale-declaration"` (declared absent but fully defined).

The declaration lives in `design.md` under a `## Token coverage` heading, one line per absent group:

```markdown
## Token coverage

- `dark-mode` — VSDS ships no dark mode. Ask for real material before designing a dark surface; do not invent values.
```

A reason under 20 characters is not a reason; the linter rejects it.

- [ ] **Step 1: Write the failing tests**

```python
class TestParseCoverage(unittest.TestCase):
    def test_reads_group_and_reason(self):
        md = "## Token coverage\n\n- `focus` — VSDS has no focus token yet.\n\n## Next section\n"
        self.assertEqual(parse_coverage(md), {"focus": "VSDS has no focus token yet."})

    def test_stops_at_the_next_heading(self):
        md = "## Token coverage\n\n- `focus` — a real reason that is long enough.\n\n## Assets\n\n- `chart` — not this one.\n"
        self.assertEqual(list(parse_coverage(md)), ["focus"])

class TestDeclaredAbsent(unittest.TestCase):
    def test_declared_group_is_not_a_finding(self):
        self.assertEqual(audit_pack(CONTEXTS / "_fixtures" / "declared", ROLES), [])

    def test_undeclared_group_is_reported_as_undeclared(self):
        found = audit_pack(CONTEXTS / "_fixtures" / "no-focus", ROLES)
        self.assertTrue(all(f.kind == "undeclared" for f in found))

    def test_declaring_a_group_that_is_fully_defined_is_stale(self):
        found = audit_pack(CONTEXTS / "_fixtures" / "stale", ROLES)
        self.assertEqual([f.kind for f in found], ["stale-declaration"])

    def test_a_too_short_reason_does_not_count_as_declared(self):
        found = audit_pack(CONTEXTS / "_fixtures" / "terse", ROLES)
        self.assertTrue(found)
```

- [ ] **Step 2: Run them and watch them fail**

Run: `python3 -m unittest discover -s contexts -t . -v`
Expected: FAIL, `parse_coverage` not defined.

- [ ] **Step 3: Implement `parse_coverage` and fold it into `audit_pack`**

Collapse a group's missing tokens into one `undeclared` finding per group rather than one per token, now that the message is "declare it or define it."

- [ ] **Step 4: Run the tests**

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add contexts/lint_packs.py contexts/test_lint_packs.py contexts/_fixtures
git commit -m "Let a pack declare a token group absent with a reason"
```

---

### Task 3: Close the gaps in `neutral`

**Files:**
- Modify: `contexts/neutral/tokens/colors.css`
- Create: `contexts/neutral/tokens/motion.css`
- Modify: `contexts/neutral/design.md`

**Interfaces:**
- Consumes: `roles.json` from Task 1 as the list of what to add.

Values are minted for this pack, which its header already permits. Add:

- `--background-paper-elevation: #FFFFFF` and a focus group built from the existing accent: `--focus-ring-color: var(--primary-main)`, `--focus-ring-width: 0.125rem`, `--focus-ring-offset: 0.125rem`.
- `--chart-1` … `--chart-5`: five hues distinguishable at AA contrast on both `--background-default` and the dark background, and distinguishable from each other in grayscale. The `dataviz` skill's palette guidance is the reference; do not reuse `--status-*` hues, which carry meaning.
- `motion.css`: `--ease-standard: cubic-bezier(0.22, 1, 0.36, 1)`, `--ease-emphasized: cubic-bezier(0.65, 0, 0.35, 1)`, `--duration-fast: 120ms`, `--duration-base: 200ms`, `--duration-slow: 320ms`. These are the curves the playground minted for itself; taking them here means a prototype stops inventing them.
- A dark mode: every color group above redefined under `:root[data-theme="dark"], .dark`, so a prototype using either convention resolves.

- [ ] **Step 1: Add the tokens, then run the linter**

Run: `python3 -I contexts/lint_packs.py`
Expected: `neutral` reports nothing. `vivid-web` still reports its gaps.

- [ ] **Step 2: Check the dark values against the contrast requirement**

Compute the contrast ratio for `--text-primary`, `--text-secondary`, and `--primary-main` against the dark `--background-default`. Every one must be at least 4.5:1, `--text-secondary` included. Report the numbers; don't assert they pass.

- [ ] **Step 3: Update `contexts/neutral/design.md`**

Add the new groups to its token table and name the dark selector. Keep its existing framing: minted for the pack, nothing built on it is a production handoff.

- [ ] **Step 4: Commit**

```bash
git add contexts/neutral
git commit -m "Give the neutral pack focus, chart, motion, and dark mode tokens"
```

---

### Task 4: Declare or source `vivid-web`'s gaps

**Files:**
- Modify: `contexts/vivid-web/design.md`
- Modify: `contexts/lint_packs.py`, `contexts/test_lint_packs.py` (dark selector check)

**Interfaces:**
- Consumes: `declared_tokens(css, selector)` from Task 1, `parse_coverage` from Task 2.

**This task does not invent Vivid Seats values.** Four groups are missing and each takes a different route:

- `motion` and `chart`: check vivid-web-athena and the VSDS Figma library for an existing scale. If one exists, snapshot it the way `tokens/` was snapshotted. If not, declare absent.
- `focus`: this one is worth asking about rather than declaring, because the accessibility baseline depends on it. Surface it, don't resolve it unilaterally.
- `dark-mode`: declare absent. The export has no dark mode and a consumer ticketing site is not getting one invented in a prototype repo.

- [ ] **Step 1: Write the failing test for the dark-selector rule**

```python
def test_dark_only_token_does_not_satisfy_the_light_group(self):
    found = audit_pack(CONTEXTS / "_fixtures" / "dark-only", ROLES)
    self.assertTrue(found)
```

- [ ] **Step 2: Run it and watch it fail**

Expected: FAIL (the union glob currently counts it).

- [ ] **Step 3: Make the light audit read `:root` only, and add a `dark-mode` group that audits the dark selector**

The `dark-mode` group's tokens are the color groups' names, checked under `:root[data-theme="dark"], .dark`.

- [ ] **Step 4: Run the tests**

Expected: PASS.

- [ ] **Step 5: Add `## Token coverage` to `contexts/vivid-web/design.md`**

One line per group that stays absent, each with its reason and what to do instead. Put it next to the existing conflicts material, not in a new section at the top.

- [ ] **Step 6: Run the linter**

Run: `python3 -I contexts/lint_packs.py`
Expected: exit 0, both packs clean, nothing invented.

- [ ] **Step 7: Commit**

```bash
git add contexts/vivid-web contexts/lint_packs.py contexts/test_lint_packs.py
git commit -m "Declare vivid-web's absent token groups and check dark separately"
```

---

### Task 5: Make it the rule for adding a pack

**Files:**
- Modify: `contexts/README.md`
- Modify: `AGENTS.md` (`CLAUDE.md` is a symlink to it)

**Interfaces:**
- Consumes: `main(argv) -> int` from Task 1 as the command the docs name.

- [ ] **Step 1: Update `contexts/README.md`**

Under "What a pack contains," say that `tokens/` must satisfy `roles.json` or declare the gap in `design.md`, and name the command. Add the `## Token coverage` section to the "Adding a pack" steps. Do not restate the role list; point at the manifest.

- [ ] **Step 2: Add one line to `AGENTS.md`**

In the reading table, the "Adding or changing a context pack" row already points at `contexts/README.md`; add that the check must pass before the pack is used. One line, no new section.

- [ ] **Step 3: Verify the whole thing from clean**

Run: `python3 -m unittest discover -s contexts -t . && python3 -I contexts/lint_packs.py`
Expected: tests PASS, linter exit 0.

- [ ] **Step 4: Commit**

```bash
git add contexts/README.md AGENTS.md
git commit -m "Require token role coverage when adding a context pack"
```

---

## Out of scope

- The `prototype-playground` repo: wiring `metadata.json`'s `context` field, defaulting it to `neutral`, and importing a pack's CSS. That is the next piece, and it depends on this one landing first.
- Replacing the playground's shadcn `globals.css` token layer. A pack maps onto it; this plan doesn't write the mapping.
- `prototypes/checkout/`, which is a declared throwaway with raw hex and is not made to conform by anything here.
