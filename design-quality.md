# Design Quality

The craft lens, and the index to it. Applies to both kinds of work in `AGENTS.md`. An exploration and a production build are judged by the same craft questions.

Read the active pack's `contexts/<pack>/design.md` alongside any lens. The pack holds the product facts the lenses refer to.

**One exemption: deliberate low fidelity.** When Danny asks for wireframes, a greybox, or a sketch, these lenses wait. Low fidelity is a request, never a default, and never something you deliver on your own.

## 1. The composition brief, before you build

Write three lines per view before you draw it. They go in the handoff.

- **Goal.** The one thing this view exists to get done. Everything else is support, and you cut what supports nothing.
- **Reading order.** First, second, third, named out loud. Size, weight, and color enforce that order.
- **Type roles.** The named roles from the pack this view uses. Three in one surface is the working ceiling, and a fourth needs its reason written here.

A brief naming two goals describes two views. Split it or cut one.

## 2. Pick the lens

Read the lenses a task touches. Read all nine before calling a full screen done.

| Lens | Read when | Skill |
|---|---|---|
| Hierarchy | Anything with more than one element competing for attention | `skills/craft-hierarchy/` |
| Typography | Any text, any type scale decision | `skills/craft-typography/` |
| Layout | Spacing, grouping, alignment, density | `skills/craft-layout/` |
| Color | Applying brand, status, or accent color | `skills/craft-color/` |
| Surface | Fills, borders, radius, shadow, elevation, overlays | `skills/craft-surface/` |
| States | Anything interactive, loading, empty, or disabled | `skills/craft-states/` |
| Content | Any user-facing text, empty state, or error | `skills/craft-content/` |
| Motion | Any transition, animation, or entrance | `skills/craft-motion/` |
| Accessibility | Every build, every time | `skills/craft-accessibility/` |

## 3. The check, before you report

Answer these against the frames you built, not against what you meant to build. One sentence each, in the handoff.

- Can you name the reading order by pointing at the frame?
- How many distinct type styles does the view carry, and is each one defensible?
- Is every gap a group boundary? Space inside a group stays tighter than space between groups.
- Does any container hold one control with dead space beside it?
- Do sibling containers use the same padding?
- Is there exactly one primary action, and does it serve the goal in the brief?
- Does the view survive deleting its longest string?

A "no" is a finding. Fix it, or name it in the handoff as waived with the reason.

## How the three files divide

- `design-quality.md` and the craft lenses ask whether the work is good.
- `production-quality.md` asks whether it is buildable. Production work only.
- `skills/check-figma/` asks whether the artifact is mechanically broken. Both kinds of work.

A build clears all three before handoff.

**A clean lint is not a quality claim.** `skills/check-figma/` finds broken artifacts, never bad design. Reporting zero findings as the headline tells Danny the work is sound when nothing has checked whether it is. Lead the handoff with the section 3 answers and put the lint result last.
