"""Structural tests for the FEAT-006 cart summary screen (src/cart.html).

Verification is STRUCTURAL, as disclosed in the approved feature plan
(RUN-20261208-007): there is no JS runtime/test harness in this project and
none may be added (no-build / no-external-assets constraint), so the approved
behavior scenarios BV-001..BV-003 are asserted over the shipped HTML's stable
`data-testid` hooks and rendered text, parsed with the stdlib html.parser.

src/cart.html carries the three approved design variants (discount active,
empty, no discount) as static alternate renderings, one per
`section[data-cart-variant]`; each scenario is asserted within its own
variant section, mirroring the approved mockups' per-file structure.
"""

import json
import unittest
from html.parser import HTMLParser
from pathlib import Path

CART_HTML = Path(__file__).resolve().parent.parent / "src" / "cart.html"


class _Node:
    """Minimal DOM node: tag, attributes, parent link, children (nodes/str)."""

    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []


_VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("#document", {}, None)
        self._stack = [self.root]

    def _append(self, tag, attrs):
        node = _Node(tag, attrs, self._stack[-1])
        self._stack[-1].children.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        node = self._append(tag, attrs)
        if tag not in _VOID_TAGS:
            self._stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self._append(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self._stack) - 1, 0, -1):
            if self._stack[i].tag == tag:
                del self._stack[i:]
                break

    def handle_data(self, data):
        if data:
            self._stack[-1].children.append(data)


def _iter(node):
    yield node
    for child in node.children:
        if isinstance(child, _Node):
            yield from _iter(child)


def _text(node):
    parts = []
    for child in node.children:
        if isinstance(child, _Node):
            parts.append(_text(child))
        else:
            parts.append(child)
    return "".join(parts)


def parse_cart_html():
    builder = _TreeBuilder()
    builder.feed(CART_HTML.read_text(encoding="utf-8"))
    builder.close()
    return builder.root


def find_variant_section(root, variant):
    """Return the section[data-cart-variant="<variant>"] node, or None."""
    for node in _iter(root):
        if node.tag == "section" and node.attrs.get("data-cart-variant") == variant:
            return node
    return None


def find_by_testid(scope, testid):
    """All descendants of `scope` with the given data-testid."""
    return [
        n for n in _iter(scope)
        if n.tag != "#document" and n.attrs.get("data-testid") == testid
    ]


def load_embedded_json(root, element_id):
    """Parse the JSON content of a <script type="application/json"> block."""
    for node in _iter(root):
        if (
            node.tag == "script"
            and node.attrs.get("type") == "application/json"
            and node.attrs.get("id") == element_id
        ):
            return json.loads(_text(node))
    raise AssertionError(f"missing <script type=application/json id={element_id!r}>")


class TestCartView(unittest.TestCase):
    """Structural contract of src/cart.html per approved design APPR-0001."""

    @classmethod
    def setUpClass(cls):
        cls.root = parse_cart_html()

    # --- BV-001: happy path with discount active -------------------------

    def test_BV001_discount_render(self):
        section = find_variant_section(self.root, "discount-active")
        self.assertIsNotNone(section, "discount-active variant section missing")

        table = find_by_testid(section, "cart-items-table")
        self.assertEqual(len(table), 1, "cart-items-table missing")
        self.assertEqual(table[0].tag, "table")

        # One row per item, with SKU / unit price / quantity hooks.
        for sku, unit_price, qty in (("SKU-1", "$5.00", "2"), ("SKU-2", "$2.50", "1")):
            rows = find_by_testid(section, f"cart-row-{sku}")
            self.assertEqual(len(rows), 1, f"cart-row-{sku} missing")
            self.assertEqual(rows[0].tag, "tr")
            self.assertEqual(
                _text(find_by_testid(section, f"cart-sku-{sku}")[0]), sku
            )
            self.assertEqual(
                _text(find_by_testid(section, f"cart-unit-price-{sku}")[0]), unit_price
            )
            self.assertEqual(
                _text(find_by_testid(section, f"cart-qty-{sku}")[0]), qty
            )

        # Struck-through original total, rendered as a real <del>.
        original = find_by_testid(section, "cart-total-original")
        self.assertEqual(len(original), 1, "cart-total-original missing")
        self.assertEqual(original[0].tag, "del", "original total must be struck-through")
        self.assertIn("$12.50", _text(original[0]))

        # Discounted total.
        discounted = find_by_testid(section, "cart-total-discounted")
        self.assertEqual(len(discounted), 1, "cart-total-discounted missing")
        self.assertIn("$10.00", _text(discounted[0]))

        # Discount row with the discount code.
        discount_row = find_by_testid(section, "cart-discount-row")
        self.assertEqual(len(discount_row), 1, "cart-discount-row missing")
        self.assertIn("SAVE-20", _text(discount_row[0]))

        # No bare cart-total hook in the discount-active variant (design spec §6).
        self.assertEqual(find_by_testid(section, "cart-total"), [])

    # --- BV-002: empty cart ---------------------------------------------

    def test_BV002_empty_render(self):
        section = find_variant_section(self.root, "empty")
        self.assertIsNotNone(section, "empty variant section missing")

        empty_panel = find_by_testid(section, "cart-empty")
        self.assertEqual(len(empty_panel), 1, "cart-empty missing")
        self.assertEqual(empty_panel[0].attrs.get("role"), "status")

        message = find_by_testid(section, "cart-empty-message")
        self.assertEqual(len(message), 1, "cart-empty-message missing")
        self.assertEqual(_text(message[0]), "Your cart is empty.")

        # No items table rendered in the empty variant (zero <table> elements).
        tables = [n for n in _iter(section) if n.tag == "table"]
        self.assertEqual(tables, [], "empty variant must render no <table> elements")
        self.assertEqual(find_by_testid(section, "cart-items-table"), [])

    # --- BV-003: no discount active --------------------------------------

    def test_BV003_no_discount_render(self):
        section = find_variant_section(self.root, "no-discount")
        self.assertIsNotNone(section, "no-discount variant section missing")

        # Exactly one total hook, with the "$%d.%02d"-formatted figure.
        total = find_by_testid(section, "cart-total")
        self.assertEqual(len(total), 1, "cart-total missing")
        self.assertIn("$12.50", _text(total[0]))

        # None of the discount hooks may appear in this variant's DOM.
        self.assertEqual(find_by_testid(section, "cart-total-discounted"), [])
        self.assertEqual(find_by_testid(section, "cart-total-original"), [])
        self.assertEqual(find_by_testid(section, "cart-discount-row"), [])

        # No struck-through (<del>) original figure rendered.
        self.assertEqual(
            [n for n in _iter(section) if n.tag == "del"], [],
            "no <del> element allowed in the no-discount variant",
        )

        # The items table still renders both item rows with all hooks.
        table = find_by_testid(section, "cart-items-table")
        self.assertEqual(len(table), 1, "cart-items-table missing")
        self.assertEqual(len(find_by_testid(section, "cart-row-SKU-1")), 1)
        self.assertEqual(len(find_by_testid(section, "cart-row-SKU-2")), 1)
        self.assertEqual(
            _text(find_by_testid(section, "cart-unit-price-SKU-1")[0]), "$5.00"
        )

    # --- supporting structural contract (embedded datasets, a11y floor) ---

    def test_embedded_sample_datasets_mirror_cart_semantics(self):
        discount = load_embedded_json(self.root, "cart-sample-data-discount-active")
        self.assertEqual(
            discount,
            {
                "items": [
                    {"sku": "SKU-1", "price_cents": 500, "qty": 2},
                    {"sku": "SKU-2", "price_cents": 250, "qty": 1},
                ],
                "discount_pct": 20,
                "discount_code": "SAVE-20",
                "total_cents": 1250,
                "discounted_total_cents": 1000,
            },
        )
        empty = load_embedded_json(self.root, "cart-sample-data-empty")
        self.assertEqual(
            empty, {"items": [], "discount_pct": None, "total_cents": 0}
        )
        no_discount = load_embedded_json(self.root, "cart-sample-data-no-discount")
        self.assertEqual(
            no_discount,
            {
                "items": [
                    {"sku": "SKU-1", "price_cents": 500, "qty": 2},
                    {"sku": "SKU-2", "price_cents": 250, "qty": 1},
                ],
                "discount_pct": None,
                "total_cents": 1250,
            },
        )

    def test_single_h1_and_captioned_scoped_table(self):
        h1s = [n for n in _iter(self.root) if n.tag == "h1"]
        self.assertEqual(len(h1s), 1, "exactly one h1 per page")
        self.assertEqual(_text(h1s[0]), "Your cart")

        for variant in ("discount-active", "no-discount"):
            section = find_variant_section(self.root, variant)
            self.assertEqual(len(find_by_testid(section, "cart-items-table")), 1)
            captions = [n for n in _iter(section) if n.tag == "caption"]
            self.assertEqual(len(captions), 1, f"{variant}: table needs a caption")
            col_headers = [
                n for n in _iter(section)
                if n.tag == "th" and n.attrs.get("scope") == "col"
            ]
            self.assertEqual(len(col_headers), 3, f"{variant}: scope=col headers")


if __name__ == "__main__":
    unittest.main()
