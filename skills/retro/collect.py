#!/usr/bin/env python3
"""Collect the retro window: sessions since the last retro, with their transcripts.

Mechanical half of `/retro`. Resolves the window, loads each session's
transcript, and pulls out the turns worth reading. Judgement stays in the skill:
this marks candidates with a cheap keyword pass and never decides what counts as
an incident, because a grep cannot tell a correction from a new instruction and a
false negative here is invisible.

    python3 skills/retro/collect.py              # window summary
    python3 skills/retro/collect.py --json       # full payload for the model
    python3 skills/retro/collect.py --since 2026-11-01

Exits 1 when the window holds no sessions.
"""

import argparse
import datetime
import json
import pathlib
import re
import sys

HARNESS = pathlib.Path(__file__).resolve().parents[2]
SESSIONS = HARNESS / ".harness" / "sessions.jsonl"
BREVITY = pathlib.Path.home() / ".cache" / "claude-brevity" / "metrics.jsonl"

# Cheap signals that a turn is worth the model reading in full. Deliberately
# over-inclusive: a missed turn is a lost lesson, an extra turn costs tokens.
CORRECTION_HINTS = re.compile(
    r"\b(no[,.]|not what|didn'?t (ask|answer|say)|you (missed|ignored|forgot|didn'?t)"
    r"|i (said|asked|told you)|again\b|stop\b|wrong\b|actually\b|that'?s not"
    r"|why (did|are) you|re-?read|instead of|i thought\b)",
    re.IGNORECASE,
)


def read_jsonl(path: pathlib.Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def last_retro_cutoff() -> str | None:
    """Timestamp the window opens after: when the newest retro file was written.

    The date in the filename is not enough. Two retros in one day are normal
    while the harness is young, and a date-only cutoff drops every session
    logged on that same day, including the one that asked for the retro.
    """
    newest = None
    for f in (HARNESS / ".harness").glob("retro-*.md"):
        m = re.search(r"retro-(\d{4}-\d{2}-\d{2})", f.name)
        if not m:
            continue
        written = datetime.datetime.fromtimestamp(
            f.stat().st_mtime, tz=datetime.timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ")
        # A file edited later than its own date still opens the window at its date,
        # never before it.
        stamp = max(written, m.group(1) + "T00:00:00Z")
        newest = stamp if newest is None else max(newest, stamp)
    return newest


def normalize_since(value: str) -> str:
    """A bare date from --since means the end of that day, as it always has."""
    return value if "T" in value else value + "T23:59:59Z"


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(parts)
    return ""


def load_transcript(path_str: str) -> dict:
    """Pull user turns, tool names, and hook blocks out of one transcript."""
    path = pathlib.Path(path_str).expanduser()
    if not path.exists():
        return {"missing": True, "path": str(path)}

    user_turns, tools, blocks = [], [], []
    for rec in read_jsonl(path):
        msg = rec.get("message") or {}
        role = msg.get("role") or rec.get("type")
        body = text_of(msg.get("content"))

        if role == "user" and body:
            # Hook feedback arrives as a user turn. It is evidence, but it is
            # the harness talking, not Danny, so it never counts as a
            # correction he had to make.
            if "Stop hook feedback" in body or "hook blocking error" in body:
                blocks.append(body[:400])
                continue
            if "<system-reminder>" in body or body.startswith("<local-command"):
                continue
            user_turns.append({
                "text": body[:1200],
                "flagged": bool(CORRECTION_HINTS.search(body[:1200])),
            })
        elif role == "assistant":
            for block in msg.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    tools.append(block.get("name", ""))

    return {
        "missing": False,
        "path": str(path),
        "user_turn_count": len(user_turns),
        "flagged_turns": [t for t in user_turns if t["flagged"]],
        "all_turns": user_turns,
        "tools_used": sorted(set(t for t in tools if t)),
        "hook_blocks": blocks,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="full payload")
    ap.add_argument("--since", help="override the window start (YYYY-MM-DD or full timestamp)")
    args = ap.parse_args()

    opened = normalize_since(args.since) if args.since else last_retro_cutoff()
    sessions = read_jsonl(SESSIONS)
    if opened:
        sessions = [s for s in sessions if s.get("ts", "") > opened]

    if not sessions:
        print(
            f"No sessions in the window (opens after {opened or 'the beginning'}).\n"
            "Nothing to retro. Run some work first.",
            file=sys.stderr,
        )
        return 1

    loaded = []
    for s in sessions:
        entry = dict(s)
        entry["transcript"] = load_transcript(s.get("transcript_path", ""))
        loaded.append(entry)

    brevity = [
        b for b in read_jsonl(BREVITY)
        if not opened or str(b.get("ts", b.get("timestamp", "")))[:10] > opened
    ]

    payload = {
        "window_opens_after": opened,
        "window_closes": datetime.date.today().isoformat(),
        "session_count": len(loaded),
        "transcripts_missing": sum(1 for s in loaded if s["transcript"].get("missing")),
        "flagged_turn_count": sum(
            len(s["transcript"].get("flagged_turns", [])) for s in loaded
        ),
        "hook_block_count": sum(
            len(s["transcript"].get("hook_blocks", [])) for s in loaded
        ),
        "brevity_events": brevity,
        "sessions": loaded,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Window: after {opened or 'the beginning'} through {payload['window_closes']}")
    print(f"Sessions: {payload['session_count']}"
          f" ({payload['transcripts_missing']} transcript(s) missing)")
    print(f"Flagged turns: {payload['flagged_turn_count']}")
    print(f"Hook blocks: {payload['hook_block_count']}")
    print(f"Brevity events: {len(brevity)}")
    if payload["session_count"] < 3:
        print("\nThin window. Fewer than three sessions rarely clears the "
              "two-incident threshold; expect a short retro.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
