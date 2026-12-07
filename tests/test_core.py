"""Unit tests for Taiwan Tax ID validator (2023 MOF rule) and quotation calculator."""

from __future__ import annotations

import unittest

from src.core import QuoteItem, calculate_quote, is_valid_tw_tax_id


class CoreTests(unittest.TestCase):
    def test_valid_taiwan_tax_ids(self) -> None:
        # 04595257 (legacy mod-10 valid), 10458575 (7th digit == 7 special case)
        self.assertTrue(is_valid_tw_tax_id("04595257"))
        self.assertTrue(is_valid_tw_tax_id("10458575"))

    def test_invalid_taiwan_tax_ids(self) -> None:
        self.assertFalse(is_valid_tw_tax_id("1234567"))
        self.assertFalse(is_valid_tw_tax_id("abcdefgh"))
        self.assertFalse(is_valid_tw_tax_id("04595258"))

    def test_calculate_quote_with_and_without_vat(self) -> None:
        items = [
            QuoteItem("響應式官網開發", 1, 20000),
            QuoteItem("表單串接", 2, 2500),
        ]
        res_tax = calculate_quote(items, include_vat=True)
        self.assertEqual(res_tax["subtotal"], 25000)
        self.assertEqual(res_tax["vat_amount"], 1250)
        self.assertEqual(res_tax["grand_total"], 26250)

        res_no_tax = calculate_quote(items, include_vat=False)
        self.assertEqual(res_no_tax["vat_amount"], 0)
        self.assertEqual(res_no_tax["grand_total"], 25000)


if __name__ == "__main__":
    unittest.main()
