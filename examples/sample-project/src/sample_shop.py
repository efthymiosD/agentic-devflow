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
        Failed calls never partially apply state: validation runs to
        completion before any mutation, so a rejected code (a second code
        while one is active, a malformed code, or an unknown code) leaves
        the cart exactly as it was.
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

    def remove_item(self, sku: str, qty: int = 1) -> None:
        """Remove qty units of sku from the cart.

        Note: re-adding a previously fully-removed SKU starts a fresh entry
        priced by the new add() call (add() semantics, not removal history).

        Validates before any mutation (failed calls leave the cart
        unchanged — no partial removal). Raises ValueError for:
        - qty that is not a positive integer (OQ-2 accepted default),
        - a SKU not in the cart (REQ-02), naming the unknown SKU,
        - removing more units than the cart holds (REQ-03).
        On success the stored quantity is reduced; per OQ-1's accepted
        default the SKU key is deleted once the quantity reaches zero,
        so items() only lists SKUs actually in the cart. Totals are
        recomputed by total_cents(), so any active discount continues
        to apply to the remaining items.
        """
        if not isinstance(qty, int) or qty <= 0:
            raise ValueError("qty must be a positive integer")
        if sku not in self._items:
            raise ValueError(f"unknown SKU {sku!r}: not in the cart")
        price_cents, current_qty = self._items[sku]
        if qty > current_qty:
            raise ValueError(
                f"cannot remove {qty} unit(s) of {sku!r}: only {current_qty} "
                "in the cart (insufficient quantity)"
            )
        remaining = current_qty - qty
        if remaining == 0:
            del self._items[sku]
        else:
            self._items[sku] = (price_cents, remaining)

    def has_items(self) -> bool:
        """Return True iff the cart holds at least one SKU (REQ-01).

        Key-presence semantics, consistent with count_items() and
        FEAT-002's OQ-1 zero-qty key-deletion behavior: a new/empty cart
        reports False (REQ-02); adding any item makes it True; removing
        the final unit of the last SKU makes it False again. Read-only;
        depends only on the cart's SKU key set, never on quantities,
        prices, or any active discount state.
        """
        return len(self._items) > 0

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

    def count_items(self) -> int:
        """Return the number of distinct SKUs currently in the cart.

        Per OQ-1's accepted default (FEAT-003 plan v1), this counts the
        keys of items() — the distinct SKUs actually in the cart — not
        the total unit count (qty sum), which is explicitly out of scope.
        The count is independent of prices, quantities, and any active
        discount state. It is 0 for a new/empty cart, and it decreases
        when the final unit of a SKU is removed, which relies on
        FEAT-002's OQ-1 zero-qty key-deletion semantics (remove_item
        deletes a SKU's key once its quantity reaches zero, so the key
        set always equals the SKUs actually in the cart); if that
        default were ever revised, this method's semantics would change
        with it.
        """
        return len(self._items)
