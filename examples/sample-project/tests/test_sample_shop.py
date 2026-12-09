"""Existing regression tests for the sample project (stdlib unittest)."""
import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from sample_shop import Cart


class TestCartBaseline(unittest.TestCase):
    def test_total_sums_items(self):
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.add("SKU-2", 250)
        self.assertEqual(cart.total_cents(), 1250)

    def test_negative_price_rejected(self):
        with self.assertRaises(ValueError):
            Cart().add("SKU-1", -1)


class TestCartDiscountCodes(unittest.TestCase):
    """BV-002 / BV-003 (FEAT-001, ST-01): discount-code validation."""

    def test_BV002_unknown_code_rejected(self):
        # Well-formed SAVE-<pct> but absent from the fixed catalog.
        cart = Cart()
        cart.add("SKU-1", 500, 2)  # total 1000 cents
        with self.assertRaises(ValueError) as ctx:
            cart.apply_discount("SAVE-50")
        self.assertIn("SAVE-50", str(ctx.exception))
        # Failed call must not partially apply state.
        self.assertEqual(cart.total_cents(), 1000)

    def test_BV003_malformed_codes_rejected(self):
        malformed = ["DISCOUNT-10", "SAVE-", "SAVE-abc", "SAVE-0", "SAVE-101"]
        for code in malformed:
            with self.subTest(code=code):
                cart = Cart()
                cart.add("SKU-1", 500, 2)  # total 1000 cents
                with self.assertRaises(ValueError) as ctx:
                    cart.apply_discount(code)
                self.assertIn("SAVE-<pct>", str(ctx.exception))
                # Failed call must not partially apply state.
                self.assertEqual(cart.total_cents(), 1000)

    def test_OQ1_second_discount_rejected(self):
        # Accepted default: a second apply_discount while one is active
        # raises ValueError (stacking is out of scope).
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.apply_discount("SAVE-10")  # valid catalog code; stores state only
        with self.assertRaises(ValueError) as ctx:
            cart.apply_discount("SAVE-20")
        self.assertIn("already active", str(ctx.exception))
        self.assertEqual(cart.items(), {"SKU-1": (500, 2)})


class TestCartDiscountAppliedTotal(unittest.TestCase):
    """BV-001 / BV-004 (FEAT-001, ST-02): discounted totals and the
    non-negative clamp, exercised through the Cart public API."""

    def test_BV001_valid_discount_reduces_total(self):
        # add("SKU-1", 500, 2); add("SKU-2", 250) -> pre-discount total 1250.
        # SAVE-20 applies 20% floored to the cent: 1250 - (1250 * 20 // 100)
        # = 1250 - 250 = 1000.
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.add("SKU-2", 250)
        cart.apply_discount("SAVE-20")  # must not raise
        self.assertEqual(cart.total_cents(), 1000)

    def test_BV004_total_never_negative(self):
        # 100% of a 100-cent total floors the result at 0 cents.
        cart = Cart()
        cart.add("SKU-1", 100)
        cart.apply_discount("SAVE-100")  # must not raise
        self.assertEqual(cart.total_cents(), 0)

    def test_BV004_clamp_invariant_for_totals_and_pcts(self):
        # Invariant line of BV-004: the result is never negative for ANY
        # valid pct against ANY total (discount = total * pct // 100,
        # result clamped at 0). Verified with tiny totals and every valid
        # catalog code through the public API.
        totals = [0, 1, 2, 3, 5, 7, 99, 100, 123]
        codes = ["SAVE-10", "SAVE-20", "SAVE-25", "SAVE-100"]
        for total in totals:
            for code in codes:
                with self.subTest(total=total, code=code):
                    cart = Cart()
                    if total > 0:
                        cart.add("SKU-1", total)
                    cart.apply_discount(code)  # must not raise
                    self.assertGreaterEqual(cart.total_cents(), 0)
                    pct = cart._DISCOUNT_CATALOG[code]
                    expected = max(total - (total * pct // 100), 0)
                    self.assertEqual(cart.total_cents(), expected)


class TestCartRemoveItem(unittest.TestCase):
    """BV-001 / BV-002 / BV-003 (FEAT-002, ST-01): Cart.remove_item,
    exercised only through the Cart public API."""

    def test_BV001_remove_quantity_updates_items_and_total(self):
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.remove_item("SKU-1", qty=1)  # must not raise
        self.assertEqual(cart.items(), {"SKU-1": (500, 1)})
        self.assertEqual(cart.total_cents(), 500)

    def test_BV002_unknown_sku_rejected(self):
        cart = Cart()
        cart.add("SKU-1", 500, 2)  # total 1000 cents
        with self.assertRaises(ValueError) as ctx:
            cart.remove_item("SKU-UNKNOWN", qty=1)
        # Explicit, typed error naming the unknown SKU.
        self.assertIn("SKU-UNKNOWN", str(ctx.exception))
        # Failed call must not partially mutate state.
        self.assertEqual(cart.items(), {"SKU-1": (500, 2)})
        self.assertEqual(cart.total_cents(), 1000)

    def test_BV003_over_removal_rejected_no_partial_removal(self):
        cart = Cart()
        cart.add("SKU-1", 500, 2)  # 2 units held, total 1000 cents
        with self.assertRaises(ValueError) as ctx:
            cart.remove_item("SKU-1", qty=3)  # 3 > 2 units held
        # Explicit error describing the over-removal / insufficient quantity.
        self.assertIn("insufficient quantity", str(ctx.exception))
        # No partial removal: cart state identical to before the call.
        self.assertEqual(cart.items(), {"SKU-1": (500, 2)})
        self.assertEqual(cart.total_cents(), 1000)

    def test_OQ1_final_unit_removal_deletes_sku_key(self):
        # Accepted default: once quantity reaches zero the SKU key is
        # deleted, so items() lists only SKUs actually in the cart.
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.add("SKU-2", 250, 1)
        cart.remove_item("SKU-1", qty=2)
        self.assertEqual(cart.items(), {"SKU-2": (250, 1)})
        self.assertEqual(cart.total_cents(), 250)

    def test_OQ2_qty_validation_rejects_non_positive_and_non_integer(self):
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        for qty in [0, -1, 1.5]:
            with self.subTest(qty=qty):
                with self.assertRaises(ValueError) as ctx:
                    cart.remove_item("SKU-1", qty=qty)
                self.assertIn("positive integer", str(ctx.exception))
                # Failed call leaves the cart unchanged.
                self.assertEqual(cart.items(), {"SKU-1": (500, 2)})
                self.assertEqual(cart.total_cents(), 1000)

    def test_OQ2_qty_defaults_to_one(self):
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.remove_item("SKU-1")  # default qty=1
        self.assertEqual(cart.items(), {"SKU-1": (500, 1)})
        self.assertEqual(cart.total_cents(), 500)

    def test_discount_applies_to_remaining_items_after_removal(self):
        # Discounts are unaffected: total_cents() applies the active
        # discount to the remaining items.
        cart = Cart()
        cart.add("SKU-1", 500, 2)
        cart.apply_discount("SAVE-20")
        cart.remove_item("SKU-1", qty=1)  # 1 unit at 500 cents remains
        # 500 - (500 * 20 // 100) = 400.
        self.assertEqual(cart.total_cents(), 400)


class TestCartCountItems(unittest.TestCase):
    """BV-001 / BV-002 / BV-003 (FEAT-003, ST-01): Cart.count_items,
    exercised only through the Cart public API."""

    def test_BV001_count_reflects_distinct_skus(self):
        # The count is distinct SKUs, not total units: qty=2 of one SKU
        # counts as 1, and adding a new SKU increases the count by one.
        cart = Cart()
        cart.add("SKU-1", 500, qty=2)
        # Intermediate observable output per the manifest: extra units
        # of an already-present SKU do not raise the count.
        self.assertEqual(cart.count_items(), 1)
        cart.add("SKU-2", 250)
        self.assertEqual(cart.count_items(), 2)

    def test_BV002_empty_cart_count_is_zero(self):
        # A newly constructed / empty cart reports a count of 0.
        self.assertEqual(Cart().count_items(), 0)

    def test_BV003_count_decreases_after_final_unit_removed(self):
        # The count stays consistent with mutations: removing the final
        # unit of a SKU drops the count, per FEAT-002's OQ-1 zero-qty
        # key-deletion semantics (the SKU key is deleted, so only
        # SKU-2 remains).
        cart = Cart()
        cart.add("SKU-1", 500, qty=1)
        cart.add("SKU-2", 250, qty=1)
        self.assertEqual(cart.count_items(), 2)
        cart.remove_item("SKU-1")  # final unit of SKU-1; must not raise
        self.assertEqual(cart.count_items(), 1)

    def test_count_items_independent_of_discount_state(self):
        # Consistency (additive): the count depends only on the cart's
        # SKU key set, never on any active discount state.
        cart = Cart()
        cart.add("SKU-1", 500, qty=2)
        cart.add("SKU-2", 250)
        self.assertEqual(cart.count_items(), 2)
        cart.apply_discount("SAVE-20")  # must not raise
        self.assertEqual(cart.count_items(), 2)


class TestCartHasItems(unittest.TestCase):
    """BV-001 / BV-002 (FEAT-005, ST-01): Cart.has_items, exercised only
    through the Cart public API."""

    def test_BV001_has_items_true_when_stocked(self):
        # REQ-01: a cart holding at least one SKU reports True.
        cart = Cart()
        self.assertFalse(cart.has_items())
        cart.add("SKU-1", 500)  # must not raise
        self.assertTrue(cart.has_items())

    def test_BV002_has_items_false_when_empty_or_emptied(self):
        # REQ-02: a new/empty cart reports False; after adding an item
        # and removing the final unit of the only SKU, it reports False
        # again (relies on the OQ-1 zero-qty key-deletion semantics).
        cart = Cart()
        self.assertFalse(cart.has_items())
        cart.add("SKU-2", 250, qty=1)
        cart.remove_item("SKU-2", qty=1)  # must not raise
        self.assertFalse(cart.has_items())


if __name__ == "__main__":
    unittest.main()
