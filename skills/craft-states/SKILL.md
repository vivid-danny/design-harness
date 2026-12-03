---
name: craft-states
description: Craft lens for interaction and data states. Use when a component is interactive, loads data, can be empty, or can be disabled.
---

# States

**Invoke when** a component is interactive, loads data, can be empty, or can be disabled.
**Read with** the active pack's `design.md` and, on production work, `production-quality.md` sections 1.3 and 1.4.
**Done when** every state is visibly different from default at a glance and nothing important lives only in hover.

## Rules

- Every state is visibly different from default at a glance. A slight tint is not a state.
- Disabled says why it is disabled and what would enable it.
- Pending confirms the system heard the user. Blocking a second click is a separate concern from reassurance.
- Nothing depends on hover. Touch has no hover.
- A state is distinguishable without perceiving hue.
- Loading keeps the component's footprint. A page collapsing around a fetch is a layout bug.
- Empty, error, and first-use are states, and each one has a drawn outcome.

## Related

`production-quality.md` section 1.3 lists the required state set per component type, and 1.4 the remote-data moments. This lens is about whether the states read.
