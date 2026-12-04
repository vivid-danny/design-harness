---
name: craft-accessibility
description: Craft lens for accessibility. Read on every build, in both kinds of work. Covers contrast, targets, focus, and reading order.
---

# Accessibility

**Invoke when** you build anything. Every time, both kinds of work.
**Read with** the active pack's `design.md` accessibility section, which carries the product-specific requirements.
**Done when** contrast, target size, focus, and reading order each have a checked answer rather than an assumption.

## Rules

- WCAG 2.2 AA is the floor: 4.5:1 for body text, 3:1 for large text and UI boundaries.
- Touch targets are 24x24 CSS px minimum, 44x44 where the control sits on its own.
- Color never carries meaning alone. Pair it with text, an icon, or position.
- Focus is visible on everything focusable, and visible against the surface it sits on.
- Reading order matches visual order.
- Native `<button>` for actions, never `onClick` on a `<div>`.
- `aria-pressed` on toggles. Meaningful icons labeled, decorative icons `aria-hidden`.
- Every action is reachable and operable by keyboard.
- An error is tied to its field programmatically, not just placed near it.

## Related

`skills/craft-color/` for the palette that has to clear contrast. `skills/craft-states/` for focus and disabled behavior. `design:accessibility-review` is the deeper audit skill when Danny asks for a full pass.
