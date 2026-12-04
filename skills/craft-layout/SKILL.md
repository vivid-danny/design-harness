---
name: craft-layout
description: Craft lens for spacing, grouping, alignment, and density. Use when arranging elements, setting padding or gaps, or deciding how a layout reflows.
---

# Layout

**Invoke when** you arrange elements, set padding or gaps, or decide how a layout reflows.
**Read with** the active pack's `design.md` spacing and breakpoint tokens.
**Done when** every spacing value is a token, grouping reads from proximity alone, and the layout holds at the narrowest supported viewport.

## Rules

- Spacing is built on a base unit of 8, subdivided to 4 and 2 for micro adjustments. Use the pack's spacing tokens, which usually encode this.
- A value outside the scale is a stop. Say so rather than typing a number.
- Spacing encodes grouping. Space inside a group is always tighter than space between groups.
- Proximity is the grouping signal. Elements near each other read as one unit whatever the borders say.
- White space is a density control. Add it to let the eye rest, never to fill the frame.
- Align optically. Icons, punctuation, and round shapes need the eye rather than the math.
- Apply the rules the same way every time. Inconsistent spacing reads as broken rather than varied.
- Fill and hug are deliberate on every frame. The default you got is not a decision.

## Related

`production-quality.md` section 1.1 for width behavior and breakpoint outcomes. `skills/craft-surface/` for the borders and fills that sit under the arrangement.
