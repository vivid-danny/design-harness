#!/usr/bin/env python3
"""SessionEnd hook: record a pointer to this session's transcript.

The whole capture layer for retro. Claude Code already writes the full
transcript to disk, so this records where it is and nothing else. No
classification happens here: a hook sees one session with no neighbours, and a
correction looks identical to a new instruction until you can see whether the
same thing comes up again. Guessing at write time is unrecoverable, because the
signal that would have corrected the guess is what gets discarded.

Appends one line per session to `.harness/sessions.jsonl`. `/retro` reads it.

Fails open and silent. Capture is never worth ending a session over.
"""

import datetime
import json
import pathlib
import subprocess
import sys


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        payload = {}

    harness = pathlib.Path(__file__).resolve().parents[2]
    transcript = payload.get("transcript_path") or ""
    if not transcript:
        return 0

    try:
        branch = subprocess.run(
            ["git", "-C", str(harness), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except Exception:
        branch = ""

    entry = {
        "ts": datetime.datetime.now(datetime.timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z"),
        "session_id": payload.get("session_id", ""),
        "transcript_path": transcript,
        "branch": branch,
        "reason": payload.get("reason", ""),
        "cwd": payload.get("cwd", ""),
    }

    log = harness / ".harness" / "sessions.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
