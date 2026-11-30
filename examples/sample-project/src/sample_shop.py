"""Sample project for DevFlow acceptance tests (M2+).

Intentionally tiny: one module with a public API and an invariant, so a full DevFlow
feature run (intake → plan approval → implementation → verification → Mark as Done)
can be exercised end-to-end without domain noise.
"""


import re


class Cart:
    """Shopping cart with a money invariant: totals never go negative."""

    # Fixed in-memory discount-code catalog (OQ-2 accepted default):
    # codes are "SAVE-<pct>" where <pct> is an integer 1-100.
    # NOTE: SAVE-50 is intentionally absent so that well-formed-but-unknown
    # codes exist to be rejected (BV-002).
    _DISCOUNT_CATALOG = {
        "SAVE-10": 10,
        "SAVE-20": 20,
        "SAVE-25": 25,
        "SAVE-100": 100,
    }

    _CODE_PATTERN = re.compile(r"^SAVE-(\d+)$")

    def __init__(self):
        self._items = {}
        self._discount_pct = None  # no active discount

    def apply_discount(self, code: str) -> None:
        """Validate and activate a discount code from the in-memory catalog.

        Stores the discount percentage only; totals are adjusted in
        total_cents() (out of scope for this step). Raises ValueError for:
        - a second code while one is already active (stacking is out of scope),
        - malformed codes (not "SAVE-<pct>" with pct an integer 1-100),
        - well-formed but unknown codes (absent from the catalog).
        Failed calls never partially apply state.
        """
        if self._discount_pct is not None:
            raise ValueError(
                "a discount is already active; stacking multiple discounts "
                "is not supported"
            )
        if not isinstance(code, str):
            raise ValueError(
                "discount code must be a string in the format SAVE-<pct> "
                "(e.g. SAVE-20), where <pct> is an integer from 1 to 100"
            )
        match = self._CODE_PATTERN.match(code)
        pct = int(match.group(1)) if match else None
        if pct is None or not 1 <= pct <= 100:
            raise ValueError(
                f"malformed discount code {code!r}: expected the format "
                "SAVE-<pct> (e.g. SAVE-20), where <pct> is an integer "
                "from 1 to 100"
            )
        if code not in self._DISCOUNT_CATALOG:
            raise ValueError(
                f"unknown discount code {code!r}: not in the cart's catalog"
            )
        self._discount_pct = pct

    def add(self, sku: str, price_cents: int, qty: int = 1) -> None:
        if price_cents < 0:
            raise ValueError("price_cents must be non-negative")
        if qty <= 0:
            raise ValueError("qty must be positive")
        self._items[sku] = (price_cents, self._items.get(sku, (price_cents, 0))[1] + qty)

    def total_cents(self) -> int:
        """Return the cart total in integer cents.

        With an active discount (applied via apply_discount), the total is
        the pre-discount total minus the percentage, floored to the cent:
        discount = total * pct // 100 (integer math only, OQ-3 accepted
        default). The result is clamped at 0 so it is never negative for
        any total and any valid pct (REQ-03).
        """
        total = sum(price * qty for price, qty in self._items.values())
        if self._discount_pct is None:
            return total
        discount = total * self._discount_pct // 100
        return max(total - discount, 0)

    def items(self) -> dict:
        return dict(self._items)
