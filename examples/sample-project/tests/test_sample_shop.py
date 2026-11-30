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


if __name__ == "__main__":
    unittest.main()
