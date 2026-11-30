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


if __name__ == "__main__":
    unittest.main()
