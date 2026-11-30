#!/usr/bin/env python3
"""Check that every context pack defines the token roles a pack must define.

`roles.json` names the groups and the exact custom properties in each. A pack
satisfies a group by defining every name in it, or by declaring the group absent
in its `design.md` under `## Token coverage` with a reason. The check fails on
silence, never on honest absence: `vivid-web` is an auto-generated export of a
design system that has no dark mode, and inventing one is the thing the harness
exists to prevent.

Usage:
    python3 lint_packs.py                 # audit every pack under contexts/
    python3 lint_packs.py neutral         # audit one pack
    python3 lint_packs.py --json
    python3 lint_packs.py --roles path/to/roles.json

Exit: 0 clean, 1 findings, 2 manifest or usage error.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

CONTEXTS = Path(__file__).resolve().parent
DEFAULT_ROLES = CONTEXTS / "roles.json"

COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
COVERAGE_HEADING = re.compile(
    r"^##+\s*(?:\d+\.\s*)?Token coverage\s*$", re.MULTILINE | re.IGNORECASE
)
COVERAGE_ENTRY = re.compile(r"^-\s*`([a-z0-9-]+)`\s*[-:\u2014]\s*(.+?)\s*$", re.MULTILINE)
NEXT_HEADING = re.compile(r"^##", re.MULTILINE)
DECLARATION = re.compile(r"(?:^|[;{])\s*(--[a-z0-9-]+)\s*:\s*([^;}]*)")
AT_RULE = re.compile(r"@[a-z-]+[^{;]*", re.IGNORECASE)
MIN_REASON = 20


class Finding(NamedTuple):
    pack: str
    group: str
    tokens: tuple[str, ...]
    kind: str
    why: str
    reason: str = ""


def load_roles(path: Path = DEFAULT_ROLES) -> dict:
    """Read the manifest. Raises ValueError with a readable message."""
    try:
        roles = json.loads(Path(path).read_text())
    except OSError as exc:
        raise ValueError(f"Cannot read the role manifest at {path}: {exc.strerror}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}")
    if not isinstance(roles, dict) or not roles:
        raise ValueError(f"{path} must be an object of role groups")
    for group, spec in roles.items():
        if not isinstance(spec, dict) or "tokens" not in spec or "why" not in spec:
            raise ValueError(f"{path}: group '{group}' needs 'tokens' and 'why'")
        if not isinstance(spec["tokens"], list) or not all(
            isinstance(tok, str) for tok in spec["tokens"]
        ):
            raise ValueError(f"{path}: group '{group}' tokens must be a list of names")
    return roles


def strip_at_rules(css: str) -> str:
    """Remove every at-rule and its whole block.

    A token reachable only inside `@media print` or `@supports (...)` does not
    apply by default, so a pack must not be credited for it. Nested at-rules go
    with their parent. At-rules without a block (`@import`, `@charset`) are
    dropped too, since they declare nothing.
    """
    out: list[str] = []
    i = 0
    while i < len(css):
        match = AT_RULE.match(css, i)
        if not match:
            out.append(css[i])
            i += 1
            continue
        j = match.end()
        if j < len(css) and css[j] == "{":
            depth = 0
            while j < len(css):
                if css[j] == "{":
                    depth += 1
                elif css[j] == "}":
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
                j += 1
        elif j < len(css) and css[j] == ";":
            j += 1
        i = j
    return "".join(out)


def declared_tokens(css: str, selector: str = ":root") -> set[str]:
    """Custom properties declared with a value in the blocks for `selector`.

    Comments are stripped, at-rule blocks are removed (see `strip_at_rules`), and
    a declaration with an empty value does not count: `--x: ;` is valid CSS that
    resolves to the guaranteed-invalid value, so the pack has not supplied it.

    A selector list matches when any of its selectors is the one asked for, so
    `:root[data-theme="dark"], .dark` is found by either half.
    """
    css = strip_at_rules(COMMENT.sub("", css))
    wanted = {s.strip() for s in selector.split(",") if s.strip()}
    found: set[str] = set()
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        heads = {s.strip() for s in match.group(1).split(",") if s.strip()}
        if heads & wanted:
            found.update(
                name for name, value in DECLARATION.findall(match.group(2))
                if value.strip()
            )
    return found


def parse_coverage(design_md: str) -> dict[str, str]:
    """Groups a pack's design.md declares absent, mapped to the stated reason.

    The section is "## Token coverage", one "- `group` - reason" line per group.
    Everything after the next heading belongs to another section.
    """
    start = COVERAGE_HEADING.search(design_md)
    if not start:
        return {}
    rest = design_md[start.end():]
    end = NEXT_HEADING.search(rest)
    section = rest[: end.start()] if end else rest
    return {m.group(1): m.group(2).strip() for m in COVERAGE_ENTRY.finditer(section)}


def pack_css(pack: Path) -> str:
    """Every token stylesheet in the pack, concatenated."""
    return "\n".join(
        p.read_text() for p in sorted((pack / "tokens").glob("**/*.css"))
    )


def packs(contexts_dir: Path = CONTEXTS) -> list[Path]:
    """Pack directories. Files and `_`-prefixed directories are not packs."""
    return sorted(
        p for p in contexts_dir.iterdir()
        if p.is_dir() and not p.name.startswith((".", "_"))
    )


def audit_pack(pack: Path, roles: dict) -> list[Finding]:
    """Findings for one pack, one per role group.

    A group is satisfied by defining every token in it, or by a `## Token coverage`
    entry in design.md giving a real reason. `undeclared` is a group that is
    neither; `stale-declaration` is a group declared absent that the pack in fact
    defines in full, which is a declaration outliving the fix.

    The dark-mode group asks only for colors the pack defines in light. A pack
    that does not define a color at all has one finding against that color's own
    group, not a second one here.
    """
    css = pack_css(pack) if (pack / "tokens").is_dir() else ""
    design = pack / "design.md"
    declared = parse_coverage(design.read_text()) if design.is_file() else {}
    light = declared_tokens(css)

    findings: list[Finding] = []
    for group, spec in roles.items():
        if not spec.get("required", True):
            continue
        selector = spec.get("selector", ":root")
        required = spec["tokens"]
        if selector != ":root":
            required = [t for t in required if t in light]
        present = light if selector == ":root" else declared_tokens(css, selector)
        missing = tuple(t for t in required if t not in present)
        reason = declared.get(group, "")
        is_declared = len(reason) >= MIN_REASON

        if is_declared and not missing and required:
            findings.append(
                Finding(pack.name, group, (), "stale-declaration", spec["why"], reason)
            )
        elif missing and not is_declared:
            findings.append(
                Finding(pack.name, group, missing, "undeclared", spec["why"], reason)
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", nargs="*", help="pack names; default every pack")
    parser.add_argument("--roles", default=str(DEFAULT_ROLES))
    parser.add_argument("--contexts", default=str(CONTEXTS))
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)

    try:
        roles = load_roles(Path(args.roles))
    except ValueError as exc:
        print(f"lint_packs: {exc}", file=sys.stderr)
        return 2

    contexts_dir = Path(args.contexts)
    try:
        selected = packs(contexts_dir)
    except OSError as exc:
        print(f"lint_packs: cannot read {contexts_dir}: {exc.strerror}", file=sys.stderr)
        return 2
    if args.pack:
        by_name = {p.name: p for p in selected}
        missing = [n for n in args.pack if n not in by_name]
        if missing:
            print(f"lint_packs: no such pack: {', '.join(missing)}", file=sys.stderr)
            return 2
        selected = [by_name[n] for n in args.pack]

    findings = [f for pack in selected for f in audit_pack(pack, roles)]

    if args.as_json:
        print(json.dumps([f._asdict() for f in findings], indent=2))
    else:
        report(findings, selected)
    return 1 if findings else 0


def report(findings: list[Finding], selected: list[Path]) -> None:
    if not findings:
        print(f"{len(selected)} pack(s) checked, every required role defined.")
        return
    for f in findings:
        print(f"{f.pack} · {f.group} · {f.kind}")
        if f.kind == "stale-declaration":
            print("    declared absent in design.md, but every token is defined. "
                  "Remove the Token coverage entry.")
        else:
            print(f"    {', '.join(f.tokens)}")
            print(f"    {f.why}")
            print("    Define these, or declare the group in design.md under "
                  "'## Token coverage' with a reason.")
    print(f"\n{len(findings)} finding(s) across {len({f.pack for f in findings})} pack(s).")


if __name__ == "__main__":
    sys.exit(main())
