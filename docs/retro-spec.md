# Retro: how the harness learns

Spec only. Nothing here is built yet.

The harness does not improve on its own. Every session starts cold from `CLAUDE.md`, so a
rule that is wrong stays wrong until someone edits it. Retro is the loop that turns repeated
corrections into edits: capture is automatic, review is manual, and Danny is the merge gate.

## Capture

A `SessionEnd` hook appends one line to `.harness/sessions.jsonl`:

```json
{"ts": "2026-11-30T14:02:11Z", "session_id": "...", "transcript_path": "~/.claude/projects/-Users-daniel-lopez-vividseats-design-harness/<id>.jsonl", "branch": "vivid-danny/aoi86"}
```

That is the whole write path. Claude Code already stores the full transcript, so the hook
only records a pointer to it. No classification happens at capture time. A hook looking at
one prompt in isolation cannot tell a correction from a new instruction, and guessing wrong
at write time is unrecoverable, because the signal that would have corrected it is the thing
being thrown away.

`~/.cache/claude-brevity/metrics.jsonl` is a second input, already written by the Stop hook.
It is the only existing record of a rule firing.

`.harness/` is gitignored except `retro-*.md`. The log is machine state, the retros are the
record.

## Review

`/retro` is invoked by Danny, never automatically. One session is too few incidents to
separate a pattern from a bad afternoon, and a retro firing at session end asks the model to
judge its own corrections at the moment it is least able to.

Four steps:

1. **Collect.** Read `.harness/sessions.jsonl` for sessions after the last `retro-*.md` date,
   plus brevity metrics for the same window. Report the window and session count before
   reading anything else.
2. **Extract incidents.** From each transcript, pull moments where the harness failed:
   - Danny restating a constraint already written in a file
   - a Stop or `UserPromptSubmit` hook block
   - work called done that was then redone
   - a fabricated token, component, or data value
   - a question asked that a file already answered
   Each incident records the session id, a one-line description, and the file whose rule was
   involved or missing.
3. **Cluster.** Group incidents by the file and rule they implicate. A cluster is the unit of
   proposal, not an individual incident.
4. **Propose.** Write `.harness/retro-<date>.md`. Per cluster: the incident list with session
   ids, the diagnosis in one line, and exactly one candidate diff against a named file and
   line.

## Promotion

A cluster becomes a proposed diff if it cites **two or more incidents across two or more
sessions**. Everything below that threshold goes to a `## Watching` section that carries
forward into the next retro unchanged. One incident the harness spotted by itself is an
anecdote, and a rule written from an anecdote costs context in every future session to prevent
something that happened once.

The threshold governs the harness, not Danny. When he points at a break and asks for the fix,
that is the promotion, and the count is irrelevant. He is the one who sees every session, so
a correction from him already carries the evidence the threshold is a proxy for. Quoting the
rule back at him makes him relitigate his own process, which is the thing this loop exists to
spare him.

The reverse runs at the same time. Any rule with zero triggers across the window is flagged
under `## Candidates for deletion`. An unenforced rule is pure context cost, and a file long
enough to skim is a file that gets skimmed.

## Scope

Retro may propose edits to anything in the repo: `CLAUDE.md`, the quality files, context packs,
skills, prototypes, hook scripts. Accuracy is the target, and a stale fact in a context pack
misleads exactly as much as a bad rule in `CLAUDE.md`.

Three limits:

- **Diffs, never silent writes.** Every proposal is a diff in the retro file. Nothing is
  applied until Danny approves it, per cluster.
- **Pack edits lint.** A proposal touching `contexts/` must pass
  `python3 contexts/lint_packs.py <pack>` before it is offered.
- **Rules and facts only.** Retro proposes edits to what the harness knows and how it behaves.
  It does not propose new features, prototypes, or design work. That is a separate ask.

Approved clusters land as one commit on a branch, with the retro file in the same commit so
the reasoning and the edit travel together.

## The window

The window is how much history `/retro` reads, not when it runs. Danny triggers it, and it
reads every session logged after the date on the most recent `retro-*.md`. There is no
schedule and no minimum cadence.

## Open questions

- Whether `/retro` should refuse, or warn, when the window holds too few sessions for the
  two-incident threshold to mean anything. A thin retro is worse than no retro, because it
  produces proposals that look reviewed and are not.
- Whether `## Watching` entries should expire. An incident that never recurs is noise, but the
  gap between occurrences may be long.
