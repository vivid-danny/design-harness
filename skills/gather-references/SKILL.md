---
name: gather-references
description: Collect competitive examples and design references before exploring directions. Use when a specific visual or flow decision would be settled by seeing how others solved it, or when Danny supplies inspiration to work from. Searches Mobbin and reports what the references show.
---

# Gather References

**Invoke when** you can name the decision a reference would settle: how dense this row should be, where price sits relative to score, what a selected state looks like when the set is long.
**Skip when** the pack already answers it, or the decision is unnamed. A search without a decision behind it is ceremony.
**Read first** the active pack's `design.md` reference set, which names the competitors. This skill holds no product names of its own.
**Done when** the evidence answers the named decision. Stop there.

## Step 1: Use supplied material first

Screenshots, links, or a Figma file from Danny are the reference set. Work from those before reaching for Mobbin.

## Step 2: Search, near to far

Each ring answers a different question. Stopping at the first gives you convention. Skipping to the last gives you something unbuildable.

| Ring | What it holds | Reach for it |
|---|---|---|
| 1. Direct competitors | Named in the active pack's `design.md` | Every project, even when you expect to reject what they do. A competitor pattern surfaces in review either way |
| 2. Adjacent industries | Commerce, booking, anything with a cart, checkout, seat or date selection, or a fee breakdown | Same mechanics, different domain, so the pattern transfers without the convention |
| 3. Unrelated products | Productivity, games, finance, anything | The near rings converged and the convention itself is the question. Lower hit rate. Judge each one on whether the mechanic survives the move |

Most runs end in ring 1 or 2. Say which ring each reference came from, so Danny can see whether the set is all convention or holds a real alternative.

## Step 3: Query Mobbin

`search_screens` for a single screen, `search_flows` for a multi-step journey, `search_sections` for a website section.

- `platform: "web"` for web work, `"ios"` for app work. Match the pack, not the device you are imagining.
- `output_destination: "design_tool"` when the results feed Figma.
- Keep `task_intent` identical across every call in one run.
- One screen or one journey per call, in plain language, starting with what kind of screen it is. Name a specific app to filter to it.
- Don't stack multiple intents into one query, don't add elements Danny didn't ask about, and don't pad with style words like "modern" or "clean".

## Step 4: Look at the image

**Open the item and look at the image before describing it.** Search results give titles and metadata, which are leads rather than evidence. A claim about what a screen looks like requires having looked at it. A claim about motion requires a recording or a live interaction, which Mobbin stills can't give, so don't make one.

When an image won't load, use another source and say the first was inaccessible. Never describe what was behind a gate.

## Step 5: Report

Lead with the finding. Three references that answer the decision beat twelve that illustrate the topic.

Per reference: what it does, and what that implies for the decision you named. Cite it as a markdown link to its `mobbin_url`. Separate what you observed from what you inferred.

**Popularity proves nothing about usability.** A pattern in four products means four teams shipped it. Say "common" when it is common. Never say "proven". This applies hardest to a competitor, whose pattern carries the most weight in review while proving the least.

## Saving images

Inline previews are low-resolution and for your reading only. When Danny wants a reference saved, embedded, or pasted into Figma, download from `image_url`, the high-resolution file. Those URLs expire after 30 days, so download rather than linking. Cite with `mobbin_url`.
