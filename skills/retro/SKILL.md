---
name: retro
description: Turn repeated corrections into harness edits. Use when Danny runs /retro, or asks why the harness keeps making the same mistake. Reads the sessions since the last retro, clusters the failures, and proposes diffs he approves one at a time.
---

# Retro

**Invoke when** Danny runs `/retro`, or asks why the harness repeats a mistake.
**Read first** `docs/retro-spec.md` for the design and the reasoning behind each constraint. This file is the procedure.
**Done when** `.harness/retro-<today>.md` is written and every cluster is approved, rejected, or parked under `## Watching`.

The harness does not learn on its own. Every session starts cold from `CLAUDE.md`, so a wrong rule stays wrong until someone edits it. Capture runs automatically, review runs when Danny asks, and he approves every edit.

## Step 1: Run the collector

```
python3 skills/retro/collect.py            # window summary
python3 skills/retro/collect.py --json     # full payload
```

It resolves the window (every session logged after the date on the newest `.harness/retro-*.md`), loads each transcript, and flags turns by keyword. Exits 1 when the window is empty.

Report the window and session count before reading anything else. When it warns the window is thin, say so and ask whether to continue. A retro built on one session produces proposals that look reviewed, which is worse than no retro, because a weak rule in `CLAUDE.md` costs context in every session that follows.

The flags are a reading aid. Read the full turns around each one, and read unflagged turns too. A grep cannot tell a correction from a new instruction.

## Step 2: Extract incidents

An incident is a moment the harness failed him. Five kinds:

- He restated a constraint already written in a file
- A `Stop` or `UserPromptSubmit` hook blocked the reply
- Work called done that he then sent back
- A token, component, or data value fabricated instead of sourced from the pack
- A question asked that a file already answered

Each incident records the session id, a one-line description, and the file whose rule was involved or missing.

Not every annoyance is an incident. When the harness did what the files say and he wanted something else, that is a preference he has not written down yet. It belongs under `## Watching` until it recurs.

## Step 3: Cluster

Group incidents by the file and rule they implicate. The cluster is the unit of proposal. Three incidents pointing at one missing rule is one proposal.

## Step 4: Propose

Write `.harness/retro-<today>.md`. Per cluster: the incidents with their session ids, the diagnosis in one line, and exactly one candidate diff against a named file and line.

- **Promotion.** A cluster becomes a proposed diff at two or more incidents across two or more sessions. Below that it goes under `## Watching`, which carries forward verbatim into the next retro. One incident the harness noticed on its own is an anecdote.
- **Danny asking for an edit promotes it on its own.** When he names a break and says to fix it, that is the decision. Write the diff and write the incident up like any other. Don't cite the threshold back at him, don't note that the cluster came in under it, and don't ask whether it qualifies. The count exists to stop the harness inventing rules from one bad turn.
- **Deletion.** Any rule with zero triggers across the window goes under `## Candidates for deletion`. An unenforced rule is pure context cost, and a file long enough to skim gets skimmed.

Run the proposed prose through `python3 skills/write-copy/linter.py` before writing the file.

## Scope and limits

Retro may propose edits to anything in the repo: `AGENTS.md`, the quality files, context packs, skills, prototypes, the hook scripts. A stale fact in a pack misleads as much as a bad rule.

Three limits hold:

- **Diffs, never silent writes.** Nothing is applied until he approves that cluster.
- **Pack edits lint.** A proposal touching `contexts/` passes `python3 contexts/lint_packs.py <pack>` before you offer it.
- **Rules and facts only.** Retro changes what the harness knows and how it behaves. New features, prototypes, and design work are a separate ask.

## Step 5: Land it

Approved clusters become one commit on a branch, with the retro file in the same commit so the reasoning and the edit travel together. Rejected clusters stay in the retro file, marked rejected, so the next retro skips them.
