---
name: craft-motion
description: Craft lens for motion. Use when specifying a transition, an animation, an entrance, or an exit.
---

# Motion

**Invoke when** you specify a transition, an animation, an entrance, or an exit.
**Read with** the active pack's `design.md` motion tokens. `neutral` ships them. `vivid-web` declares the group absent and names observed-from-code values instead, so read its `## Token coverage` before reaching for a duration.
**Done when** every animation explains a change and the design still works with all motion removed.

## Rules

- Motion explains a change in state or position. Nothing changed means nothing animates.
- Transitions are short enough to feel immediate. Anything the user waits on is too slow.
- Elements entering ease out. Elements leaving ease in.
- Content is readable before the motion finishes. Nothing essential sits behind an animation.
- Reduced motion is honored. The design still works with every transition removed.
- A motion claim needs a recording or a live interaction. A still frame cannot carry one.

## Related

`skills/craft-states/` for the state changes motion describes.
