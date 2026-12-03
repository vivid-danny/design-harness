---
name: check-figma
description: Lint a Figma section or frame for the mechanical defects a reviewer should never have to catch. Run before reporting any Figma work, in exploration and production alike.
---

# Check Figma

**Invoke when** you are about to report Figma work, in either kind of work. Run it before the handoff, never after.
**Read first** nothing. This skill is self-contained.
**Done when** `findings` comes back with zero blocking entries, or the handoff names each waived finding with its reason.

A machine check. `design-quality.md` and `production-quality.md` ask whether the work is good. This asks whether the artifact is broken in a way a script can see. Every rule below comes from a defect that reached a real review and was caught by Danny rather than by the agent that drew it. An agent that screenshots its own work and still misses them is confirming it rather than looking at it.

## Running it

`lint.js` is a read-only script for `use_figma`. Set the four constants at the top, run it, read `findings`.

| Constant | Set it to |
|---|---|
| `TARGET` | The node id of the section or frame you built |
| `ENTITIES` | The labels that must render identically everywhere: section names, product names, row titles |
| `STRICT` | `true` only when every frame under `TARGET` was built from scratch. Cloned production frames carry their own hardcoded values and will flood it |
| `IGNORE` | Node ids you have looked at and judged correct. Name them in the handoff with the reason |

It reports on **authored** nodes only. Anything inside a component instance belongs to the design system and is outside your scope.

## Blocking rules

| Rule | Fails when | Why it matters |
|---|---|---|
| `default-surface` | An auto-layout frame paints a background different from the one behind it, with no border, radius, or shadow to justify it | `createAutoLayout` ships an opaque white fill. Left in place, wrappers paint their own background wherever the page is not white |
| `overlap` | An opaque overlay covers text inside the same card | A control positioned against one content length collides when the content changes. A sheet or toast over the screen behind it is fine, so only same-card collisions fail |
| `flow-overlap` | Two siblings in one auto-layout flow intersect | In flow this is always a bug |
| `escapes-clip` | A text node sits outside its clipping ancestor | A clipped label reads as a glitch. Containers pushed sideways are horizontal scroll and do not fail |
| `escapes-section` | A Section's child sits outside the Section's bounds | A Section positions its children from its own origin. Page coordinates handed to a child land offset by the Section's x and y, so the frames drift out of the band that names them |
| `section-overlap` | Two Sections on the page intersect | Bands of work stacked on each other are unreadable at page zoom however correct each frame is |
| `content-drift` | One entity shows different images across frames | The same listing wearing three different seat views destroys the comparison the work exists to support |

## Strict rules, opt in

`raw-fill`, `raw-stroke`, `raw-spacing`, `no-text-style`, and a money comparison in `content-drift`. These check the tokens-only rule against the artifact rather than the intent. They are off by default because a frame cloned from production is full of values somebody else hardcoded, and 273 findings you cannot act on is the same as none.

Money is strict-only for a second reason: a cart row showing a total where a listing row shows a unit price is correct rather than drift.

## Prevent, don't just detect

Three of these cost less to avoid than to find. The first two live in `skills/craft-surface/`.

- **Surfaces.** Clear `fills` on every layout wrapper at creation. A container that only arranges children paints nothing.
- **Overlays.** Measure the anchor in the same call that places the overlay, and again after any content change. Content length moves layout. A hardcoded offset stays put.
- **Sections.** Position a Section's children from the Section's own origin, starting at the padding you chose, never in page coordinates. Set the Section's `x` and `y` once, then lay the children out in the local frame. Read a child's `x` back after placing it: a value near the Section's page position means you used the wrong origin.

## Outside its scope

Contrast ratios, touch target sizes, hierarchy, reading order, and whether the direction is any good. Those belong to `design-quality.md` and a human.
