# Checkout Review Order prototype (throwaway)

Browser prototype of the Review Order pages, built to see the Figma designs in a real browser. Not production code and not a spec.

**Source:** Figma file `aeQ6jfFHIa7vEwxe8c6P9T` (Checkout, branch), node `25638:53802`. Frames: `Desktop/Review Order/Review Order`, `Mobile/Review Order/Review Order`, and `Mobile/Drawer`.

**Context pack:** `contexts/vivid-web`. Fonts come from its `assets/fonts/`.

**Run:** open `index.html` in a browser. Under 768px it switches to the mobile layout, and "View Details" opens the drawer.

## Deliberate shortcuts

- Raw hex, px, and rem values instead of tokens (approved for this throwaway).
- Single HTML file with inline CSS and JS, no build step.
- Order summary markup is duplicated for desktop (sidebar) and mobile (inline).
- Assets in `assets/` were exported from Figma. The eye icon and drawer back arrow are hand-written inline SVGs.

## Updates

- Desktop perks use the larger type (16px title, 14px description) per the updated Figma. Mobile and the drawer keep 14px and 12px.

## Differences from the design

- Insurance section uses GT Walsheim; Figma uses Poppins.
- Credit card icon is the plain export, without the gray overlay.
- Gallery arrows do nothing (one image only).
- Choosing "Yes" on ticket protection changes the total to $220.00. Placeholder math, not in Figma.
