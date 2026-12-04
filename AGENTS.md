# Design Harness

A working environment for design production. This file is how to behave, and it is the only file you read unconditionally. Don't read the whole repo first. Pull what the task needs.

## Read this when

| Trigger | Read |
|---|---|
| Any design brief arrives | `skills/design-run/SKILL.md` |
| You are about to build or explore for a product | The active pack's `contexts/<pack>/design.md` |
| You are about to call any Figma work done | `skills/check-figma/SKILL.md`, then run its lint to zero blocking findings |
| You are about to call a production component done | `production-quality.md` section 1 |
| You are about to build any view | `design-quality.md` section 1, and write the composition brief it asks for |
| You are judging whether the work is good | `design-quality.md` section 3, answered against the built frames |
| You are writing user-facing text or a handoff | `skills/write-copy/SKILL.md` |
| You are adding or changing a context pack | `contexts/README.md`, then `python3 contexts/lint_packs.py <pack>` to exit 0 |
| Danny runs `/retro`, or asks why the harness repeats a mistake | `skills/retro/SKILL.md` |

## Skills

Every skill carries an **Invoke when** and a **Done when** line at the top. Read those two lines before the body and before you start work.

| Skill | Invoke when |
|---|---|
| `design-run` | A brief arrives. Front door for every design task. Names the pack, the kind of work, and the path |
| `gather-references` | A specific decision would be settled by seeing how others solved it |
| `explore-directions` | A concept needs directions built in Figma |
| `check-figma` | Figma work is about to be reported, either kind of work |
| `write-copy` | Any text a person reads: interface copy, handoff prose, findings |
| `retro` | Danny runs `/retro` |

Craft lenses live in `skills/craft-*/`. `design-quality.md` is their index and says which lens a task needs.

**Invocation rules.**

- Load `skills/design-run/SKILL.md` before any other skill on a new brief. It routes the rest.
- Load a skill by reading its `SKILL.md`. Say which skill you loaded and why, in one line.
- Load a skill the moment its trigger fires, including mid-task. Don't finish the step first.
- Two triggers firing means both skills load. They do not conflict.
- **Every craft lens ends in a written answer.** Before you build, write the composition brief from `design-quality.md` section 1: the reading order, the type roles, the one thing the view is for. Before you report, answer section 3 against the frames you built. Both go in the handoff. A lens you cannot show an answer for is a lens you did not read.

## Context

**Name the active context pack before you build.** Say which pack and which path you are taking.

- The brief or the project goals usually make it obvious. When they don't, ask. Never assume.
- The pack is the source for tokens, components, brand voice, and platform constraints. `contexts/README.md` covers what a pack holds and how to add one.
- With no design system and no pack, ask for real material: screenshots, a live URL, a Figma file. Don't invent a visual language and don't borrow another pack's.

## Two kinds of work

Name which one you are in, alongside the pack. They share tokens, components, and the hard rules below. Their process differs.

**Design Exploration.** A concept that doesn't exist yet. The deliverable is a legible comparison between distinct directions. Component and interaction states are optional unless Danny asks, and so are specs and annotation. Those are the production detail that buries a comparison.

**Composition is not production detail.** Reading order, type scale, spacing, alignment, and final copy are what Danny compares when he looks at two directions side by side. An exploration that defers them has nothing to compare. `design-quality.md` applies in full to both kinds of work.

**Production Handoff.** A component, page, or interaction ready for building, updating, or fixing. The deliverable is a specification an engineer can implement from the artifact. States, overflow, breakpoints, and `production-quality.md` all apply.

**Exploration still runs the mechanical checks.** Overlapping elements, a wrapper painting its own background, a clipped label, one listing wearing three different photos: broken in an exploration too, and each costs a review turn. `skills/check-figma/` runs on both kinds.

When the kind is ambiguous, say which one you are treating it as and keep going. An exploration becomes a production task on Danny's word, never on your own initiative.

## Workflow

Steps 1 to 4 apply to both kinds. Step 5 is production only. Steps 6 and 7 apply to both.

1. **Name the pack, then read its `design.md`.** That file holds the tokens, type scale, and brand assets you build from.
2. **Start from real material, at the scope you were given.** Prefer a live product component or a Figma frame over a blank page. Ask for the source when none is given.
   - **A full screen in means full screens out.** When the starting template is a page, every frame you deliver is that page, including the parts you didn't change. Cropping to the part you touched hides what competes with it, and position on the page is usually the question the exploration exists to answer.
   - **Cover every breakpoint the source ships.** Desktop and mobile frames in the template means both get built. A bottom sheet, a sticky CTA, and a collapsed map are the whole constraint on mobile, and a desktop crop shows none of them.
   - **Scope down only when asked.** Narrowing to one component or one breakpoint is Danny's call. When the frame count looks heavy, say so and propose fewer directions at full scope.
3. **Explore a range, then narrow.** Build a few distinct directions side by side. Don't polish until one is chosen.
   - **Each direction needs a name and a divergence axis, stated before anything is drawn.** The axis is what the direction answers differently: layout, density, hierarchy, interaction model, how much it asks of the user. Name directions for what they are ("Dense", "Editorial", "Guided"). Never "Option A/B/C".
   - **No two directions occupy the same axis position.** Three versions of one screen with small modifications is a failed exploration. When two collapse into each other while you build, cut one and say so.
4. **Never delete an exploration.** A direction dropped here may fit a different problem later. Mark it as not pursued with a caption, a gray out, or a collapse, in Figma and in conversation.
5. **Build to fidelity.** Interactive states are part of the design. Specify hover, focus, active, and transitions rather than implying them.
6. **Show, don't claim.** Look at the real thing before saying it works. Screenshot Figma work. In production, check it against `production-quality.md`. In exploration, check that it reads as the axis you named and run the craft lenses in `design-quality.md`.
7. **Run the lint, then report.** `skills/check-figma/` on both kinds. A screenshot proves the frame renders. It does not prove two elements avoid overlap or that one listing carries the same facts in every frame. Fix what it finds, re-run, and report the clean result or name the finding you waived and why.

## Hard rules

- **Tokens only.** No raw hex, px, or rem. Use the variables the active pack provides. When a needed value has no token, stop and say so. Never create one. The pack's `design.md` has a `## Token coverage` section listing the role groups it lacks. Read it before assuming a gap is yours to fill.
- **Reuse before invent.** Check the pack's component table and its Figma library first.
- **Compose instead of building lookalikes.** When the design system has nothing that fits, compose from existing components and tokens. State plainly what you fabricated and what you assumed. Never rebuild an existing component from rectangles and text.
- **Don't invent data.** Prices, fees, labels, scores, and tiers come from the pack or from material Danny supplied. Mark placeholder content as placeholder.
- **Accessibility is baseline.** WCAG 2.2 AA. Native `<button>` for actions, never `onClick` on a `<div>`. Visible focus on everything focusable. `aria-pressed` on toggles. Labeled meaningful icons, `aria-hidden` on decorative ones. Keyboard reachable and operable throughout. Details in `skills/craft-accessibility/`.
- **One primary action per view.** Button labels are single-line Title Case.
- **Assets as-is.** Use the pack's icons and logos unmodified. Never redraw or recolor them.
- **Keep scope tight.** Do what was asked. No unrelated refactors, no extra features.

## Where the work happens

**Figma is the default venue for exploration.** Review and iteration are easier to manage there before moving to code for refinement.

Code exploration is a real option when Danny asks for it, and worth suggesting when the goal is user testing or interaction design. The code path is undefined in this harness. Say so rather than improvising one.

## Working in Figma

- Instantiate the active pack's library components and bind to its variables. Never draw lookalikes from rectangles and text.
- Scope every design system search to that library's key. `search_design_system` searches every library in the org at once, so an unscoped search returns components from the wrong product. Pass `includeLibraryKeys`.
- Load the `figma:figma-use` skill before any `use_figma` call. For building full screens from code or a description, also load `figma:figma-generate-design`.
- Place work inside a Section or Frame, never loose on the canvas. Screenshot after changes, check alignment and spacing, and iterate at most three times before reporting.
- **A layout wrapper paints nothing.** `createAutoLayout` ships an opaque white fill, so clear `fills` on every container that only arranges children. A fill belongs to a real surface, meaning something with a border, a radius, or a shadow. See `skills/craft-surface/`.
- **A Section positions its children from its own origin.** Set the Section's `x` and `y` once, then place every child in the Section's local frame, starting at the padding you chose. Handing a child page coordinates lands it offset by the Section's own position, which is how a page of correct frames reads as misaligned. `escapes-section` and `section-overlap` in `skills/check-figma/` catch it.
- **Measure an overlay's anchor in the call that places it, and again after any content change.** Content length moves layout. A hardcoded offset stays put and lands on top of the text it was meant to sit beside.
- **Label for wayfinding only.** A Figma section carries a plain-language title of the change at its left edge. Each group of frames carries a heading naming the page or state, with the devices on a second line. In exploration the heading is the direction name and the second line is its divergence axis.
- **No design reasoning on the canvas.** In exploration a frame gets its name and one line naming its axis. In production, add only what the artifact can't show on its own: a state name, a width behavior, an overflow outcome. Rationale paragraphs, notes sections, and summary blocks are banned.
- Don't annotate what the ticket already says. Engineers skip long annotation, and a spec that restates the ticket is a second source to keep in sync.
- Check for an existing page before creating one.
- Never edit the design system library file. Work in a separate file or page.

## Communication style

- Concise and direct. Skip preamble, filler, and over-explanation.
- Avoid multiple paragraphs.
- **Twelve sentences and 240 words is the default ceiling.** Past that you are writing an essay. Going longer needs a reason you can say out loud: Danny asked for detail, or a decision needs options laid out. Length is never the reward for having done a lot of work.
- **Don't restate what has already been discussed.** After editing a file, name what changed and where. The rationale sits in the file he can open, and a second copy in chat is the one he has to read.
- **Section headers in a chat reply are a smell.** They mean the reply grew long enough to need navigation, so it should have been shorter.
- Don't over-format. Prose beats bullet lists unless the content has real structure.
- Answer the question, then stop. No unsolicited caveats.
- One follow-up question max per response, and only when clarification is needed.
- No empty praise. Reflexive encouragement is patronizing.
- Push back. Question assumptions and suggest better approaches. Direct, never harsh.
- **Banned writing patterns** live in `skills/write-copy/`, with the linter that enforces them.

**These rules are enforced.** A `Stop` hook checks every reply and blocks on a banned pattern, a section header, a reply over twice its ceiling, or prose that restates a file the same turn edited. It cannot shorten what it already read, so a block costs a correction on top of the reply. Write to the ceiling the first time. `.claude/hooks/` holds the scripts and `~/.cache/claude-brevity/metrics.jsonl` the record.
