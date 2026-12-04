// check-figma lint. Read-only script for the use_figma tool.
//
// Set TARGET to the section or frame you built. Set ENTITIES to the labels that
// must render identically everywhere (section names, product names, row titles).
// Set STRICT to true only when every frame under TARGET was built from scratch;
// cloned production frames carry their own hardcoded values and will flood it.
//
// Returns { target, counts, findings: [{ rule, id, name, detail }] }.
// Zero blocking findings is the exit condition.

const TARGET = "0:0";
const ENTITIES = [];
const STRICT = false;
const IGNORE = []; // node ids you have looked at and judged correct. Say why in the handoff.
const CARD = 220; // px. A container this tall or shorter is a card or a row, not a screen.
const SCREEN_W = 1000, SCREEN_H = 700; // px. At or over either, treat the node as a screen.

const root = await figma.getNodeByIdAsync(TARGET);
if (!root) throw new Error("TARGET not found: " + TARGET);
let pg = root;
while (pg && pg.type !== "PAGE") pg = pg.parent;
if (pg && figma.currentPage.id !== pg.id) await figma.setCurrentPageAsync(pg);

const findings = [];
const add = (rule, node, detail) => {
  if (IGNORE.includes(node.id)) return;
  findings.push({ rule, id: node.id, name: node.name, detail });
};

// Authored means: not inside a component instance. Instance internals belong to
// the design system and are not the agent's to fix.
const authored = (n) => {
  for (let p = n.parent; p && p.type !== "PAGE"; p = p.parent) if (p.type === "INSTANCE") return false;
  return true;
};
const nodes = root.findAll(() => true).filter(authored);
const box = (n) => ({ x: n.absoluteTransform[0][2], y: n.absoluteTransform[1][2], w: n.width, h: n.height });
const hits = (a, b, pad) =>
  a.x + a.w - pad > b.x && b.x + b.w - pad > a.x && a.y + a.h - pad > b.y && b.y + b.h - pad > a.y;
const bound = (n, key) => !!(n.boundVariables && n.boundVariables[key] && n.boundVariables[key].id);
const boundPaint = (n, prop, i) => !!(n.boundVariables && Array.isArray(n.boundVariables[prop]) && n.boundVariables[prop][i]);
// visible on the node is not enough: a node inside a hidden parent still reports true.
const shown = (n) => { for (let p = n; p && p.type !== "PAGE"; p = p.parent) if (p.visible === false) return false; return true; };
const hex = (c) => "#" + [c.r, c.g, c.b].map((v) => Math.round(v * 255).toString(16).padStart(2, "0")).join("");
const opaque = (n) =>
  Array.isArray(n.fills) && n.fills.some((p) => p.visible !== false && p.type !== "IMAGE" && (p.opacity === undefined || p.opacity > 0.9));

// ---------------------------------------------------------------- blocking

// 1. A layout wrapper that paints a background different from the one behind it.
//    createAutoLayout ships an opaque white fill. A container that only arranges
//    children should paint nothing, or at least nothing new; a real surface has a
//    border, a radius, or a shadow to justify the change.
const solid = (n) => {
  if (!Array.isArray(n.fills)) return null;
  const p = n.fills.find((f) => f.visible !== false && f.type === "SOLID" && (f.opacity === undefined || f.opacity > 0.9));
  return p ? hex(p.color) : null;
};
for (const n of nodes) {
  if (n.type !== "FRAME" && n.type !== "COMPONENT") continue;
  if (!n.layoutMode || n.layoutMode === "NONE") continue;
  const mine = solid(n);
  if (!mine) continue;
  const edged =
    (Array.isArray(n.strokes) && n.strokes.length > 0) ||
    (typeof n.cornerRadius === "number" ? n.cornerRadius > 0 : true) ||
    (Array.isArray(n.effects) && n.effects.some((e) => e.visible !== false));
  if (edged) continue;
  let behind = null;
  for (let p = n.parent; p && p.type !== "PAGE" && !behind; p = p.parent) behind = solid(p);
  if (behind && behind !== mine) add("default-surface", n, mine + " sits on " + behind);
}

// 2. Overlap. In an auto-layout flow this is always a bug. For an overlay it is a
//    bug when the overlay covers text inside the same card, which is what happens
//    when a hardcoded offset meets content of a different length. An overlay over
//    the screen behind it is a sheet, a tray, or a toast, and is fine.
const ancestors = (n) => { const out = []; for (let p = n; p && p.type !== "PAGE"; p = p.parent) out.push(p); return out; };
const sharedCard = (a, b) => {
  const up = ancestors(b).map((x) => x.id);
  for (const p of ancestors(a)) if (up.includes(p.id)) return p.height <= CARD;
  return false;
};
const texts = root.findAll((d) => d.type === "TEXT" && d.visible && d.width > 0);
for (const n of nodes) {
  if (!("children" in n) || !n.children || n.children.length < 2) continue;
  const kids = n.children.filter((c) => c.visible);
  if (n.layoutMode && n.layoutMode !== "NONE") {
    const flow = kids.filter((c) => c.layoutPositioning !== "ABSOLUTE");
    for (let i = 0; i < flow.length; i++)
      for (let j = i + 1; j < flow.length; j++)
        if (hits(box(flow[i]), box(flow[j]), 2)) add("flow-overlap", flow[i], "overlaps sibling " + flow[j].name);
  }
  const floating = kids.filter((c) => c.layoutPositioning === "ABSOLUTE" || !n.layoutMode || n.layoutMode === "NONE");
  for (const o of floating) {
    if (!opaque(o) && !("children" in o && o.findAll((d) => opaque(d)).length)) continue;
    const ob = box(o);
    const owned = new Set(("children" in o ? o.findAll(() => true) : []).map((d) => d.id));
    for (const t of texts) {
      if (owned.has(t.id)) continue;
      if (!hits(ob, box(t), 3)) continue;
      if (!sharedCard(o, t)) continue;
      add("overlap", o, "covers " + JSON.stringify(t.characters.slice(0, 28)));
      break;
    }
  }
}

// 3. No text escapes sideways or off the top. Content taller than the viewport is
//    a scroll and a container pushed sideways is a horizontal scroll; a text node
//    outside its clip is a clipped label, which reads as a glitch.
for (const n of nodes) {
  if (n.type !== "TEXT") continue;
  if (!n.visible || !n.parent || !("clipsContent" in n.parent) || !n.parent.clipsContent) continue;
  const a = box(n), b = box(n.parent);
  const out = Math.round(Math.max(0, a.x + a.w - (b.x + b.w)) + Math.max(0, b.x - a.x) + Math.max(0, b.y - a.y));
  if (out > 2) add("escapes-clip", n, "outside " + n.parent.name + " by " + out + "px");
}

// 4. Nothing escapes its Section. A Figma Section positions its children from its
//    own origin, so page coordinates handed to a child land offset by the section's
//    own x and y. The frames then sit outside the band that names them, and the
//    page reads as misaligned however correct each frame is on its own.
const sectionsHere = [root].concat(nodes).filter((n) => n.type === "SECTION");
for (const sec of sectionsHere) {
  for (const c of sec.children) {
    const over = Math.round(
      Math.max(0, -c.x) + Math.max(0, -c.y) +
      Math.max(0, c.x + c.width - sec.width) + Math.max(0, c.y + c.height - sec.height)
    );
    if (over > 2) add("escapes-section", c, "outside " + sec.name + " by " + over + "px");
  }
}

// 5. Sections do not overlap each other. Two bands of work stacked on one another
//    is unreadable at page zoom, and it is the same mistake as rule 4 seen from
//    the page rather than from inside one section.
let pageOf = root;
while (pageOf && pageOf.type !== "PAGE") pageOf = pageOf.parent;
const bands = pageOf ? pageOf.children.filter((c) => c.type === "SECTION") : [];
for (let i = 0; i < bands.length; i++) {
  for (let j = i + 1; j < bands.length; j++) {
    const a = bands[i], b = bands[j];
    if (a.x + a.width > b.x && b.x + b.width > a.x && a.y + a.height > b.y && b.y + b.height > a.y) {
      add("section-overlap", a, "overlaps " + b.name);
    }
  }
}

// 6. A container holding one control with dead space beside it. A row whose only
//    child is a button or an icon wastes the width it claimed and reads as a layout
//    error. Fill and hug are decisions; the default you got is not one.
for (const n of nodes) {
  if (n.type !== "FRAME" || !n.layoutMode || n.layoutMode === "NONE") continue;
  const kids = n.children.filter((c) => c.visible);
  if (kids.length !== 1) continue;
  // A text slot legitimately runs long and empty: an input is not a control.
  if (kids[0].type === "TEXT") continue;
  const slack = n.layoutMode === "HORIZONTAL"
    ? n.width - (n.paddingLeft || 0) - (n.paddingRight || 0) - kids[0].width
    : n.height - (n.paddingTop || 0) - (n.paddingBottom || 0) - kids[0].height;
  if (slack > 48) add("lone-control", n, "one child, " + Math.round(slack) + "px of dead space");
}

// 7. Padding drift. Sibling surfaces under one parent that pad themselves
//    differently read as broken rather than varied.
const padOf = (n) => [n.paddingTop, n.paddingRight, n.paddingBottom, n.paddingLeft].join("/");
for (const n of nodes) {
  if (!("children" in n) || !n.children) continue;
  // Only real surfaces are compared: a wrapper that pads nothing is not a sibling
  // card, and a stroke or a radius is what makes a container a surface.
  // An absolutely positioned overlay is not a sibling card. A sheet, a popover or a
  // bar sits above the flow and pads itself for its own job, so comparing it with
  // the page sections underneath reported drift on every overlay in the file.
  const sibs = n.children.filter((c) =>
    c.visible && c.type === "FRAME" && c.layoutMode && c.layoutMode !== "NONE" &&
    c.layoutPositioning !== "ABSOLUTE" &&
    ((Array.isArray(c.strokes) && c.strokes.length > 0) ||
     (typeof c.cornerRadius === "number" && c.cornerRadius > 0)) &&
    padOf(c) !== "0/0/0/0");
  if (sibs.length < 2) continue;
  const seenPad = [...new Set(sibs.map(padOf))];
  if (seenPad.length > 1) add("padding-drift", n, "siblings pad " + seenPad.join(" vs "));
}

// 8. Type sprawl. More than three text styles inside one composed surface means
//    nobody decided the hierarchy. Weight carries emphasis before size does.
//    A screen is exempt: it holds many surfaces and many styles by design. A body
//    swapped into a design system shell is not exempt, which is where modal and
//    sheet content hides from every other rule here.
// A Figma style id looks like "S:<key>,<n>:<n>" and carries a comma of its own,
// so the set is compared as a list. Joining on a comma and splitting it back
// counted every style twice and failed any surface holding two of them.
const styleSet = (n) => [...new Set(n.findAll((d) => d.type === "TEXT" && d.visible && authored(d))
  .map((d) => (typeof d.textStyleId === "string" ? d.textStyleId : "mixed")).filter(Boolean))].sort();
const sameSet = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
for (const n of nodes) {
  if (n.type !== "FRAME" && n.type !== "COMPONENT") continue;
  if (!n.layoutMode || n.layoutMode === "NONE") continue;
  if (n.width >= SCREEN_W || n.height >= SCREEN_H) continue;
  const mine = styleSet(n);
  if (!mine.length) continue;
  // Report the outermost container only: a wrapper and its single child carry the
  // same styles, and two findings for one defect is two findings to triage.
  if (n.parent && ("findAll" in n.parent) && sameSet(styleSet(n.parent), mine)) continue;
  if (mine.length > 3) add("type-sprawl", n, mine.length + " text styles in one surface");
}

// 9. The sandwich. Text above and below the same control group leaves no reading
//    order: the user cannot tell which words the control belongs to.
for (const n of nodes) {
  if (n.type !== "FRAME" || n.layoutMode !== "VERTICAL") continue;
  const kids = n.children.filter((c) => c.visible);
  for (let i = 1; i < kids.length - 1; i++) {
    const mid = kids[i];
    if (mid.type !== "FRAME" && mid.type !== "INSTANCE") continue;
    const controls = mid.type === "INSTANCE" ? 1
      : mid.children.filter((c) => c.type === "INSTANCE" && c.visible).length;
    if (!controls) continue;
    if (kids[i - 1].type === "TEXT" && kids[i + 1].type === "TEXT")
      add("sandwich", mid, "text above and below " + mid.name);
  }
}

// 10. Content drift. One entity, one set of facts, in every frame it appears in.
//    Prices and images are what drift, because they are set per frame by hand.
if (ENTITIES.length) {
  const frames = ("children" in root ? root.children : []).filter((c) => c.type === "FRAME");
  const seen = new Map();
  for (const f of frames) {
    for (const t of f.findAll((n) => n.type === "TEXT" && shown(n))) {
      const label = ENTITIES.find((e) => t.characters.trim() === e);
      if (!label) continue;
      let holder = t.parent;
      while (holder && holder.parent && holder.parent !== f && holder.parent.height <= CARD) holder = holder.parent;
      if (holder.height > CARD) holder = t.parent;
      const money = [...new Set(holder.findAll((n) => n.type === "TEXT" && shown(n))
        .map((n) => n.characters.trim()).filter((c) => /^\$[\d,]+/.test(c)))].sort().join(",");
      const imgs = [...new Set(holder.findAll((n) => shown(n) && Array.isArray(n.fills) && n.fills.some((p) => p.type === "IMAGE"))
        .flatMap((n) => n.fills.filter((p) => p.type === "IMAGE").map((p) => p.imageHash)))].sort().join(",");
      if (!seen.has(label)) seen.set(label, []);
      seen.get(label).push({ frame: f.name, id: t.id, money, imgs });
    }
  }
  // Money is only compared under STRICT: a cart row legitimately shows a total
  // where a listing row shows a unit price, and that is not drift.
  for (const [label, rows] of seen) {
    for (const field of STRICT ? ["money", "imgs"] : ["imgs"]) {
      const vals = [...new Set(rows.map((r) => r[field]).filter(Boolean))];
      if (vals.length < 2) continue;
      add("content-drift", { id: rows[0].id, name: label }, field + " differs: " + vals.join("  vs  "));
    }
  }
}

// ------------------------------------------------------- strict, opt in only

if (STRICT) {
  for (const n of nodes) {
    for (const [prop, styleProp, rule] of [["fills", "fillStyleId", "raw-fill"], ["strokes", "strokeStyleId", "raw-stroke"]]) {
      if (!Array.isArray(n[prop])) continue;
      if (typeof n[styleProp] === "string" && n[styleProp] !== "") continue;
      n[prop].forEach((p, i) => {
        if (p.type !== "SOLID" || p.visible === false || boundPaint(n, prop, i)) return;
        add(rule, n, prop + "[" + i + "] = " + hex(p.color));
      });
    }
    for (const key of ["itemSpacing", "paddingLeft", "paddingRight", "paddingTop", "paddingBottom",
      "topLeftRadius", "topRightRadius", "bottomLeftRadius", "bottomRightRadius"]) {
      if (!(key in n) || typeof n[key] !== "number" || n[key] === 0) continue;
      if (!bound(n, key)) add("raw-spacing", n, key + " = " + n[key]);
    }
    if (n.type === "TEXT" && (typeof n.textStyleId !== "string" || n.textStyleId === "")) {
      add("no-text-style", n, JSON.stringify(n.characters.slice(0, 40)));
    }
  }
}

const counts = {};
for (const f of findings) counts[f.rule] = (counts[f.rule] || 0) + 1;
const BLOCKING = ["default-surface", "flow-overlap", "overlap", "escapes-clip", "escapes-section", "section-overlap",
  "lone-control", "padding-drift", "type-sprawl", "sandwich", "content-drift"];
return {
  target: root.name,
  authoredNodes: nodes.length,
  counts,
  blocking: findings.filter((f) => BLOCKING.includes(f.rule)).length,
  findings: findings.slice(0, 120)
};
