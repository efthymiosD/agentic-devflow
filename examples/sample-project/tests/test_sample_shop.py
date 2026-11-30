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


if __name__ == "__main__":
    unittest.main()
