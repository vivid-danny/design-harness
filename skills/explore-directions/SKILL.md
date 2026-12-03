---
name: explore-directions
description: Build multiple distinct design directions in Figma from a design system library. Use when a concept needs exploring before committing, when Danny asks for options or directions for a screen or component, or when a chosen direction needs refining into states and detail. Enforces a named divergence axis per direction.
---

# Explore Directions

**Invoke when** a concept needs directions Danny can choose between, or a chosen direction needs refining.
**Read first** `AGENTS.md`, the active pack's `design.md`, and `design-quality.md`. Load `figma:figma-use` before any `use_figma` call, and `figma:figma-generate-design` when building a full screen.
**Skip** `production-quality.md`. It is a production gate.
**Done when** every direction sits at a different axis position, `skills/check-figma/` reports zero blocking findings, and the handoff table is written.

The value is the divergence. Three versions of one screen with small modifications teaches Danny nothing and wastes the review. Draw what the comparison needs and stop: states, specs, and annotation arrive after the pick, as a separate run.

**Composition is what the comparison is made of.** Reading order, type scale, spacing, alignment, and final copy are not production detail, and deferring them leaves nothing on the canvas to choose between. Write the composition brief from `design-quality.md` section 1 for every view before you draw it.

## Phase 1: Ground the work

Before touching Figma, know four things:

- **The design system.** Which library, and its library key for scoping searches.
- **The surrounding context.** Where this renders, against what background, beside what neighbors, at what sizes.
- **The real material.** A live component, a production screenshot, or a Figma frame. Per `AGENTS.md`, never start from a blank page.
- **The content.** Real names, real prices, real dates from the brief or a fixture.

## Phase 2: Name the directions

**Do this before anything is drawn.** State the set as a list, each with a name and an axis:

```
1. Dense: information density. Every fact visible, nothing progressive.
2. Guided: how much the interface decides. Surfaces one recommendation, hides the rest behind a control.
3. Editorial: visual weight of the hero value. The headline number leads at display size, supporting facts recede.
```

- Default 3. More only when Danny asks. Past 5 the comparison dilutes.
- **Names describe the direction, and a reader decodes them from the resting frame alone.** "Dense", "Compact", "Guided", "On Exit". Never "Option A/B/C", never "Version 1/2/3". A name that only makes sense after reading the axis line, like "Offered" for a prompt the system raises, has failed the test. Rename it.
- **The axis is what the direction answers differently.** Layout, density, hierarchy, interaction model, how much the interface decides, how much the user has to read.
- **One line per direction.** The frames carry the argument. An axis needing a paragraph isn't an axis yet.
- **No two directions share an axis position.** Two directions differing only in accent color, spacing, or copy are one direction. Replace one with a real alternative.
- Shared tokens are not convergence. Every direction should look like it could ship in this product.

- **Name the slot before you name the treatment.** For each direction, say where its entry point sits on the page and what it displaces. Two directions whose entry points occupy the same slot are one direction wearing two styles, however different the overlay behind them is. Cut one or move it.

**Gate:** every direction has a name and a stated axis, and no two sit at the same position. A direction whose axis you can't state in a phrase is not a direction yet.

## Phase 3: Build in Figma

- **Scope every `search_design_system` call to the active pack's library key** via `includeLibraryKeys`. Unscoped searches return components from every library in the org, so you will instantiate the wrong product's button without noticing.
- Instantiate library components and bind fills, spacing, and type to the library's variables. Never rebuild an existing component from rectangles and text.
- Place work inside a Section or Frame, never loose on the canvas. Check for an existing page before creating one.
- Never edit the design system library file. Work in a separate file or page.
- Each direction gets its own frame, labeled with its name and a one-line axis so the canvas reads without the chat. That label is the only text you add. No rationale paragraphs, no notes section, no summary block.
- **The axis shows in the resting frame.** A direction whose first frame looks like its neighbors, and diverges only two states later, reads as one concept with three endings. Build the resting state so the difference is visible before anything is clicked.
- Clear `fills` on every layout wrapper at creation. See `skills/craft-surface/`.

**When the library has nothing that fits:** compose from existing components and tokens, keep going, and record what you fabricated. Component gaps are normal. Don't stall for permission.

**Content realism.** Real names, plausible numbers and dates, strings at the length they occur in the product. Placeholder text hides every layout problem you are hunting. Domain values (scores, tiers, fee rules, status labels) come only from the pack or a fixture Danny supplied.

**States are optional here, and the brief decides.** The resting state is the floor. Draw more when the direction lives in them: an interaction concept, a selection model, a tray that only exists open. Draw one when the comparison is about layout or hierarchy and a state matrix would pad the canvas. A full hover, focus, active, and disabled set is production work.

## Phase 4: Look at it

Screenshot each direction and inspect it. Check alignment, spacing, and whether it still reads as the axis you named. Run the craft lenses `design-quality.md` routes you to.

Real content at real length is the one production concern that belongs here. A direction that only holds at placeholder length is not a direction.

Then answer `design-quality.md` section 3 against each direction's frames. Those answers go in the handoff ahead of the lint result.

Iterate at most three times, then report. A direction still failing after three passes gets said out loud rather than polished quietly.

**Two directions that converged while you built them become one. Cut the other and say so.**

Then run `skills/check-figma/` to zero blocking findings.

## Phase 5: Hand off

Short. A table, then the file location. No cell runs past a line.

| Direction | Axis | When it wins | What it costs |
|---|---|---|---|
| Dense | Information density | The user is comparing many listings fast | Heavy on a small screen; nothing recedes |
| Guided | How much the interface decides | First-time buyers who don't know what to compare | Hides detail power users want |

Then:

- **Fabrications**, by name. Every component or layout with no basis in the library, and what you assumed building it.
- **Open questions** the directions surfaced.
- The Figma link.
- The lint result, or the finding you waived and why.

**Don't pre-pick a favorite.** The choice is Danny's. Asked which you would pick, answer with a reason rooted in the product and the audience rather than aesthetics.

**Never delete a direction he passes on.** Caption it as not pursued, gray it out, or collapse it. A direction dropped here may fit a different problem later.
