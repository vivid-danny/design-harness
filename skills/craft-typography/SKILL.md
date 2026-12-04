---
name: craft-typography
description: Craft lens for type. Use when setting any text, choosing a size or weight, or adding a type role to a component.
---

# Typography

**Invoke when** you set text, choose a size or weight, or add a type role.
**Read with** the active pack's `design.md` type scale section, which names the roles and their paired line heights.
**Done when** every text node is bound to a named role from the pack, and the component uses the fewest sizes that carry the hierarchy.

## Rules

- Fewer sizes, stronger hierarchy. Three in a component is usually enough.
- Weight carries emphasis before size does.
- Text color encodes relationship: primary, secondary, tertiary. Name what a fourth level means before adding it.
- Bind line height and letter spacing to the type scale. A size without its paired line height is half a decision.
- All caps is for labels only. It slows reading at any length past a word or two.
- Every text element maps to a named role from the pack. A size and weight chosen locally that happens to look close is a fabrication.

## Related

`skills/craft-hierarchy/` for the order the scale serves. `production-quality.md` section 1.2 for overflow, truncation, and localization.
