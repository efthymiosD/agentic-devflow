# FEAT-001 — Cart discount codes

Backend feature for `src/sample_shop.py` (`Cart`).

## Requirements

- **REQ-01:** A cart can accept a percentage discount code. After a valid code is
  applied, `total_cents()` returns the original total minus that percentage.
- **REQ-02:** Invalid discount codes are rejected with an explicit, typed error:
  unknown code, or malformed code (not in the expected format).
- **REQ-03:** The cart total must never become negative as a result of a discount.

## Constraints

- Public API boundary: methods on `Cart` in `src/sample_shop.py`.
- No persistence layer; discount codes are provided in memory.
- Existing tests in `tests/test_sample_shop.py` must keep passing.

## Out of scope

- Per-item discounts, stacking multiple discounts, persistence, any UI.
