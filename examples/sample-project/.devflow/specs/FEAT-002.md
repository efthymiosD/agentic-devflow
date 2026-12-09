# FEAT-002 — Cart item removal

Backend feature for `src/sample_shop.py` (`Cart`).

## Requirements

- **REQ-01:** A cart can remove a quantity of an item by SKU (`remove_item(sku, qty=1)`).
  Removing 1 of 2 units leaves 1 unit and the total reflects it.
- **REQ-02:** Removing an unknown SKU is rejected with an explicit, typed error.
- **REQ-03:** Removing more units than the cart holds is rejected with an explicit,
  typed error; the cart is left unchanged (no partial removal).

## Constraints

- Public API boundary: methods on `Cart` in `src/sample_shop.py`.
- Existing tests in `tests/` must keep passing; public API stays backward compatible.

## Out of scope

- Removing the last unit vs deleting the SKU key semantics beyond what tests observe;
  discounts interaction; persistence; UI.
