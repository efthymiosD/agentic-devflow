# FEAT-003 — Cart item count

Backend feature for `src/sample_shop.py` (`Cart`).

## Requirements

- **REQ-01:** A cart can report the number of distinct SKUs it currently holds
  (`count_items()`); adding a new SKU increases the count.
- **REQ-02:** A new/empty cart reports 0.
- **REQ-03:** The count stays consistent with cart mutations: removing the final unit
  of a SKU decreases the count (per the OQ-1 zero-qty key-deletion semantics approved
  in FEAT-002).

## Constraints

- Public API boundary: methods on `Cart` in `src/sample_shop.py`.
- Existing tests keep passing; public API stays backward compatible.

## Out of scope

- Total unit count (qty sum), discount interaction, persistence, UI.
