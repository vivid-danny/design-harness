---
name: craft-color
description: Craft lens for color use. Use when applying brand, status, or accent color, or when a surface is reading as busy.
---

# Color

**Invoke when** you apply brand, status, or accent color, or a surface reads as busy.
**Read with** the active pack's `design.md` semantic color tokens and status roles.
**Done when** one element on the surface holds the highest saturation, and every colored element answers what it tells the user.

## Rules

- The highest-saturation element on the surface is what the user looks at first. Three elements in brand color means no primary action.
- Most of the surface is neutral. Color reads as a signal only against quiet.
- Each color means one thing everywhere. Status colors report status, primary marks the primary action, and neither gets borrowed for emphasis.
- Error, warning, success, and info are reserved. They never run decoratively.
- Every colored element answers what it tells the user. A tint for visual interest spends a signal you will want later.
- Color never carries meaning alone. Pair it with text, an icon, or position.
- Semantic tokens before primitives. Reach for a primitive only when the pack says the semantic layer has no role for it.

## Related

`skills/craft-accessibility/` for contrast ratios. `skills/craft-surface/` for background and divider color. `skills/craft-hierarchy/` for which element earns the saturation.
