# Distilling Design Excellence

A harness for collaborating with agents on interface work. Agents left on their own do not produce high quality interfaces. They need context and clear rules for how to execute. This harness makes agent output more consistent and better than it is without one.

## What it is for

The harness meets the design process where it is and executes at a consistent quality bar. Today it supports design production: Figma mockups, components, documentation, and handoff assets. It will grow to cover more of the product process.

## How it is put together

| Layer | Files | What belongs there |
|---|---|---|
| Standards | `production-quality.md`, `design-quality.md`, `skills/craft-*/` | The gate for when something is done, and the craft lenses for whether it is good |
| Behavior | `AGENTS.md`, `skills/` | Process, tool reach, and prohibitions |
| Context | `contexts/<pack>/` | Tokens, components, voice, and platform facts for one product |

The test for a new rule: a rule naming a color, a typeface, or a domain concept belongs in a context pack. So does a rule that would be wrong on an internal tool. Not everything designed here is Vivid Seats branded.

## Running it

Give the agent a brief. It loads `skills/design-run/`, states the pack and the path, and builds. When the brief leaves the pack unclear it asks. It never assumes the product.

## File map

```
CLAUDE.md               symlink to AGENTS.md (Claude Code loads it by name)
AGENTS.md               how the harness behaves, plus how to talk to Danny
production-quality.md   the gate a production component clears before it is done
design-quality.md       the craft index; routes to the lenses
skills/                 process skills and craft lenses, loaded per trigger
contexts/               packaged product contexts: tokens, assets, design reference
.claude/hooks/          the checks that enforce the communication style
```

## Skills

| Skill | Invoke when |
|---|---|
| `design-run` | A brief arrives. Front door, routes everything else |
| `gather-references` | A named decision would be settled by precedent |
| `explore-directions` | A concept needs directions in Figma, each on its own divergence axis |
| `check-figma` | Figma work is about to be reported |
| `write-copy` | Any text a person reads |
| `retro` | `/retro` runs |
| `craft-hierarchy`, `craft-typography`, `craft-layout`, `craft-color`, `craft-surface`, `craft-states`, `craft-content`, `craft-motion`, `craft-accessibility` | The lens a task touches. `design-quality.md` routes |

Every skill opens with **Invoke when** and **Done when**. Those two lines are the contract.

## The two rules doing the most work

**Every direction needs a named divergence axis, stated before anything is drawn, and no two directions may sit at the same position.** Three versions of one screen with small modifications is a failed exploration. This rule stops the most common way the work goes mediocre.

**Every design system search is scoped to the active pack's library key.** The org runs six Figma libraries. An unscoped search returns components from the wrong product, and the agent will not notice.

## Keeping it honest

A `Stop` hook checks every reply against the communication style and logs the measurements to `~/.cache/claude-brevity/metrics.jsonl`. Without a record, every edit to `AGENTS.md` is a guess about whether the wording carried weight.

## Credit

The harness pattern comes from [Will Newton](https://x.com/willdjthrill/status/2098205382195953873). The divergence-axis rule and the prose linter are adapted from [Emil Kowalski](https://github.com/emilkowalski/skills) and [Blake Cyze](https://github.com/blakecyze/skills).
