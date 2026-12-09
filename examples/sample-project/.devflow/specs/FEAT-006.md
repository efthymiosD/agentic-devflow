# FEAT-006 — Cart summary screen

Frontend feature (the project's first UI surface).

## Requirements

- **REQ-01:** The screen shows each cart item with SKU, unit price, and quantity.
- **REQ-02:** The screen shows the cart total; money is formatted from integer cents
  (e.g. `1250` → `$12.50`).
- **REQ-03:** When the cart holds no items, the screen shows an explicit empty state
  (no items table).

## Constraints

- Self-contained single HTML file (embedded CSS/JS, no build step, no external assets,
  no framework). Sample cart data embedded as JSON mirroring `Cart` semantics
  (`sku`, `price_cents`, `qty`, optional active `discount_pct`).
- No backend changes; backend files untouched.

## Out of scope

- Real cart interactivity (add/remove from the UI), persistence, i18n, responsive
  layouts beyond a simple readable desktop/mobile-stacked layout.
