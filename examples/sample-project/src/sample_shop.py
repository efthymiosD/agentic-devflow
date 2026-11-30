"""Sample project for DevFlow acceptance tests (M2+).

Intentionally tiny: one module with a public API and an invariant, so a full DevFlow
feature run (intake → plan approval → implementation → verification → Mark as Done)
can be exercised end-to-end without domain noise.
"""


class Cart:
    """Shopping cart with a money invariant: totals never go negative."""

    def __init__(self):
        self._items = {}

    def add(self, sku: str, price_cents: int, qty: int = 1) -> None:
        if price_cents < 0:
            raise ValueError("price_cents must be non-negative")
        if qty <= 0:
            raise ValueError("qty must be positive")
        self._items[sku] = (price_cents, self._items.get(sku, (price_cents, 0))[1] + qty)

    def total_cents(self) -> int:
        return sum(price * qty for price, qty in self._items.values())

    def items(self) -> dict:
        return dict(self._items)
