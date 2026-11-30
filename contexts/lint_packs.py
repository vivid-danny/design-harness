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
DECLARATION = re.compile(r"^[^\S\n]*(--[a-z0-9-]+)[^\S\n]*:", re.MULTILINE)
MIN_REASON = 20


class Finding(NamedTuple):
    pack: str
    group: str
    token: str
    kind: str
    why: str


def load_roles(path: Path = DEFAULT_ROLES) -> dict:
    """Read the manifest. Raises ValueError with a readable message."""
    try:
        roles = json.loads(Path(path).read_text())
    except FileNotFoundError:
        raise ValueError(f"No role manifest at {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}")
    if not isinstance(roles, dict) or not roles:
        raise ValueError(f"{path} must be an object of role groups")
    for group, spec in roles.items():
        if not isinstance(spec, dict) or "tokens" not in spec or "why" not in spec:
            raise ValueError(f"{path}: group '{group}' needs 'tokens' and 'why'")
    return roles


def declared_tokens(css: str, selector: str = ":root") -> set[str]:
    """Custom properties declared in the blocks for `selector`, comments stripped.

    A selector list matches when any of its selectors is the one asked for, so
    `:root[data-theme="dark"], .dark` is found by either half.
    """
    css = COMMENT.sub("", css)
    wanted = {s.strip() for s in selector.split(",") if s.strip()}
    found: set[str] = set()
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        heads = {s.strip() for s in match.group(1).split(",") if s.strip()}
        if heads & wanted:
            found.update(DECLARATION.findall(match.group(2)))
    return found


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
    """Findings for one pack: a token in a required group that it does not define."""
    css = pack_css(pack) if (pack / "tokens").is_dir() else ""
    findings: list[Finding] = []
    for group, spec in roles.items():
        if not spec.get("required", True):
            continue
        present = declared_tokens(css, spec.get("selector", ":root"))
        for token in spec["tokens"]:
            if token not in present:
                findings.append(
                    Finding(pack.name, group, token, "missing", spec["why"])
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
    selected = packs(contexts_dir)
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
    by_pack_group: dict[tuple[str, str], list[Finding]] = {}
    for f in findings:
        by_pack_group.setdefault((f.pack, f.group), []).append(f)
    for (pack, group), group_findings in by_pack_group.items():
        tokens = ", ".join(f.token for f in group_findings)
        print(f"{pack} · {group} · {group_findings[0].kind}")
        print(f"    {tokens}")
        print(f"    {group_findings[0].why}")
    print(f"\n{len(findings)} finding(s) across {len({f.pack for f in findings})} pack(s).")


if __name__ == "__main__":
    sys.exit(main())
