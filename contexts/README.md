# Contexts

A context pack holds everything true about one product. The harness itself (`AGENTS.md`, the quality files, `skills/`) holds everything true about how Danny works. Swapping packs is how one harness designs for Vivid Seats Web one day and an internal tool the next without dragging Vivid's palette and voice along.

**Read this when** you are adding or changing a pack.
**Done when** `python3 contexts/lint_packs.py <pack>` exits 0.

## Packs

| Pack | Product | Figma library |
|---|---|---|
| `vivid-web/` | Vivid Seats consumer web | VS Web Design System |
| `neutral/` | None. Unbranded work with no design system | none |

The org runs other libraries that may each become a pack: Vivid Seats App Design System, Distribution Design System (carries a `Partner Config` collection for white-labeled partner sites), PGM Design System, QCI Emails, Transactional Emails.

## What a pack contains

- **`design.md`** is required. Platform facts, token reference, component selection table, domain logic, accessibility specifics, assets, open conflicts, and the Figma file key plus library key for scoping searches. A pack with no `design.md` is not a pack, and the agent will not infer one.
- **A reference set** in `design.md`, where the pack has competitors worth naming: who they are and which adjacent industries share the mechanics. `gather-references` reads it and holds no product names of its own. Internal tools often have no ring 1 at all, which gets stated rather than left blank.
- **`tokens/`** with the `.css` files the prototypes import, plus whatever a token group needs that CSS variables can't carry. For `vivid-web` that is `scss/`, because media queries can't read `var()` so breakpoints have no CSS equivalent. The `.css` files must satisfy `roles.json`.
- **`assets/`** with fonts, logos, and icons.

## Required token roles

`roles.json` names the role groups a pack must cover and the exact custom properties in each: text, links, surfaces, primary, status, shadow, focus, chart, motion, layout, type, and dark mode. Run the check from the repo root:

```
python3 contexts/lint_packs.py            # every pack
python3 contexts/lint_packs.py neutral    # one pack
```

A pack satisfies a group two ways, and only two. Define every token in it, or declare the group absent in `design.md` under a `## Token coverage` heading, one line per group, each naming what to do instead:

```markdown
- `dark-mode` - VSDS has no dark theme. Don't invent dark values; ask for real material first.
```

**The check fails on silence rather than on absence.** `vivid-web` is an auto-generated export of a design system with no dark mode, no chart palette, and no motion scale. Forcing those into existence to satisfy a linter is the invention the tokens-only rule exists to prevent. What the check won't allow is leaving the gap unsaid, so an agent meets it mid-build and fills it with a hex value.

A reason shorter than 20 characters doesn't count as one. A group declared absent that the pack in fact defines in full is reported as a stale declaration: delete the line.

## The neutral pack

`neutral/` is for work with no product behind it: greenfield concepts, internal tools, prototypes. It carries a token set, a type scale, and the accessibility baseline, and deliberately nothing else: no platform facts, no voice, no domain logic, no assets, no references. Its token names mirror `vivid-web`, so work built on it can be re-pointed at a real pack by swapping imports.

**It is not a default.** Name the pack, and ask when the brief leaves it unclear. `neutral/` is what you reach for when the answer comes back "there isn't one." Its values were written for the pack rather than taken from a product, so nothing built on it is a production handoff.

## Adding a pack

1. Start from real material: screenshots of the live product, a URL, an existing Figma file, or an exported token set. Never invent a visual language from nothing, and never seed a new pack by copying another product's values.
2. With no design system at all, say so and ask for material rather than designing from a blank page.
3. Write `design.md`, then `tokens/`, then `assets/`.
4. Write the `## Token coverage` section. Most real design systems are missing at least one group, and saying which is part of handing the pack over.
5. Run `python3 contexts/lint_packs.py <pack>` to exit 0. The pack is unusable until then.

## Rules for the agent

- Name the active pack before building. Ask when the brief and project goals leave it unclear.
- Read only the active pack. Never borrow components, tokens, or voice across packs.
- Scope every `search_design_system` call to the active pack's library key. Unscoped searches return components from every library in the org.
- Non-branded work gets no brand spin. An internal tool does not inherit consumer voice or palette because that is the pack you used last.

## Why packs are files instead of skills

A pack looks like it could be a skill: a description, some instructions, a folder of resources. It is a file set on purpose. Skills get selected when their description matches the request, and the first rule here is that the agent names the pack and asks when the brief leaves it unclear. Matching on "this sounds like consumer web" is the inference that rule exists to prevent.
