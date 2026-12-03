---
name: design-run
description: Front door for design work in this harness. Use when a design brief arrives, when Danny asks for directions, concepts, or options for a screen or component, or when a decided component needs building. Names the context pack, the kind of work, and the path, then routes to the phase skills.
---

# Design Run

**Invoke when** any design brief arrives. First skill on every design task, before `gather-references`, `explore-directions`, or any Figma call.
**Skip when** the request is a harness edit, a retro, or a question about a file.
**Read first** `AGENTS.md`, then the active pack's `design.md`. Add `design-quality.md` on any path, `production-quality.md` on a production path.
**Done when** the path's phases have run and the handoff names one concrete next action.

## Step 1: Declare

State two lines, then proceed. Never pick silently.

```
Context: vivid-web. Exploration, full run (references, 3 directions, then your pick).
Brief: a listing row for the seat map panel that makes Deal Score legible at a glance.
```

- **Context.** Which pack under `contexts/`. The brief or the project goals usually make it obvious. When they don't, ask. Never assume Vivid Seats, and never carry the last project's context into this one.
- **Kind.** Exploration or production, per `AGENTS.md`. This sets the finish line, so a wrong call costs the whole run. Ideas, concepts, directions, and options are exploration, and stop at resting state. Build, update, fix, and spec are production, and run the `production-quality.md` gate. A brief carrying both ("explore the tray, then build it") is two runs. Do the exploration and stop for the pick.
- **Path.** One row from the table below.
- **Brief.** Restate it in one sentence: what it is, where it lives, what it has to do. A brief you can't restate in one sentence is a brief you don't understand yet.

## Step 2: Pick the path

| Path | When | Phases |
|---|---|---|
| **Full run** | A concept needs exploring | `gather-references` → `explore-directions` → stop for the pick |
| **Directions only** | Danny has the references, or they aren't needed | `explore-directions` → stop for the pick |
| **References only** | Danny wants to see how others solved it before committing | `gather-references` |
| **Refine a direction** | A direction is chosen and needs detail, states, or copy | `explore-directions` on the single direction, plus `write-copy`. Production: the gate applies |
| **Production task** | A decided component or screen needs building, updating, or fixing | Build against the pack, then run `production-quality.md`. Add `gather-references` when a specific choice is still open |

**Code prototyping is undefined in this harness.** When the brief asks for a working prototype, say the code path isn't built and offer the Figma path. Don't improvise a playground, don't scaffold a build, and don't ship a single HTML file as a substitute.

## Step 3: Check the inputs

This harness designs. It does not research or define problems.

- **Customer and business goals come from the brief.** With none, say so and ask once rather than inventing them. A direction aimed at a goal you made up is worse than no direction.
- **Data comes from the brief or the pack.** Prices, fees, labels, scores, and tiers are never invented. Mark placeholder content as placeholder.
- Thin on both goals and material: ask for the more important one and get on with the rest.

## Step 4: Scope

One thing per run. A brief spanning several components ("the whole checkout") gets narrowed: pick the piece that unblocks the most, say which and why, and offer the rest as follow-up runs.

Scope is about count, never fidelity. Full screens stay full screens, and every breakpoint the source ships gets built. See `AGENTS.md` workflow step 2.

## Step 5: Finish

Run `skills/check-figma/` before reporting any Figma work. Hand off what the path produced, then name one concrete next action. Don't recap the phases.

**Lead with the `design-quality.md` section 3 answers, never with the lint result.** A clean lint says the artifact renders, and says nothing about whether the design is any good. Opening a handoff with it reads as a quality claim the harness has not earned. The lint line goes last, beside the fabrications.

Anything fabricated (a component the design system lacks, a layout with no precedent in the pack) goes in the handoff by name. Burying it is the failure mode that makes an agent's work untrustworthy.
