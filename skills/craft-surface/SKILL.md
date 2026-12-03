---
name: craft-surface
description: Craft lens for surfaces, depth, and elevation. Use when adding a fill, border, radius, shadow, or overlay, or when deciding what sits above what.
---

# Surface

**Invoke when** you add a fill, a border, a radius, a shadow, or an overlay, or decide what sits above what.
**Read with** the active pack's `design.md` surface, shadow, and elevation tokens. Breakpoints, elevation, and z-index are SCSS-only in both current packs.
**Done when** every fill belongs to a real surface, every layout wrapper paints nothing, and each overlay's anchor was measured against the content it sits beside.

## Rules

- **A layout wrapper paints nothing.** A container that only arranges children carries no fill. In Figma, `createAutoLayout` ships an opaque white fill, so clear `fills` at creation. `skills/check-figma/` fails this as `default-surface`.
- **A fill belongs to a real surface**, meaning something with a border, a radius, or a shadow.
- Depth comes from the pack's elevation scale. Pick a step rather than composing a shadow by hand.
- One elevation step per role. A card, a sheet, and a dialog each sit at a declared step, and nothing floats between two.
- Shadow and border do the same job. Use one, and say which, instead of stacking both to look safe.
- Radius comes from the pack's radius tokens and stays consistent inside one component family.
- A divider and a background change are two ways to separate content. Pick one per boundary.
- **Measure an overlay's anchor in the call that places it, and again after any content change.** Content length moves layout, and a hardcoded offset lands on top of the text it was meant to sit beside.
- An overlay above the whole screen is fine. An opaque overlay above text inside the same card is a bug. `skills/check-figma/` fails that as `overlap`.
- z-index comes from the pack's scale. A new stacking value is a stop, same as any untokened value.

## Related

`skills/check-figma/` catches the surface and overlay defects mechanically. `skills/craft-color/` for which color a surface carries.
