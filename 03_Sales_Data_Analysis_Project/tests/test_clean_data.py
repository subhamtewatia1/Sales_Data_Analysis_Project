"""Unit tests for the cleaning step. Run:  python -m unittest discover tests"""

import unittest

import numpy as np
import pandas as pd

from src.clean_data import (clean_sales_data, parse_amount, parse_customer_id,
                            parse_date, parse_quantity)
from src.config import UNKNOWN
from src.load_data import load_raw_data


class TestParsers(unittest.TestCase):
    def test_quantity(self):
        self.assertEqual(parse_quantity("2"), 2)
        self.assertEqual(parse_quantity("3 units"), 3)
        self.assertEqual(parse_quantity("two"), 2)
        self.assertTrue(np.isnan(parse_quantity(None)))
        self.assertTrue(np.isnan(parse_quantity("many")))

    def test_amount(self):
        self.assertEqual(parse_amount("Rs. 900"), 900.0)
        self.assertEqual(parse_amount("1,200"), 1200.0)
        self.assertEqual(parse_amount("-500"), -500.0)
        self.assertTrue(np.isnan(parse_amount("twelve hundred")))

    def test_date(self):
        self.assertEqual(parse_date("2026-03-02"), pd.Timestamp("2026-03-02"))
        self.assertEqual(parse_date("15/04/2026"), pd.Timestamp("2026-04-15"))
        self.assertEqual(parse_date("March 5, 2026"), pd.Timestamp("2026-03-05"))
        self.assertTrue(pd.isna(parse_date("not a date")))

    def test_customer_id(self):
        self.assertEqual(parse_customer_id("cust_7"), "7")
        self.assertEqual(parse_customer_id("C-12"), "12")
        self.assertEqual(parse_customer_id(" 15"), "15")
        self.assertEqual(parse_customer_id(None), UNKNOWN)


class TestCleanRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clean, cls.log = clean_sales_data(load_raw_data())

    def test_no_duplicate_orders(self):
        self.assertTrue(self.clean["order_id"].is_unique)

    def test_no_missing_values(self):
        self.assertEqual(int(self.clean.isna().sum().sum()), 0)

    def test_amount_equals_quantity_times_price(self):
        diff = (self.clean["quantity"] * self.clean["price"] - self.clean["amount"]).abs()
        self.assertTrue((diff < 0.01).all())

    def test_amounts_positive(self):
        self.assertTrue((self.clean["amount"] > 0).all())

    def test_one_price_per_product(self):
        self.assertTrue((self.clean.groupby("product")["price"].nunique() == 1).all())

    def test_standard_spellings(self):
        self.assertEqual(sorted(self.clean["product"].unique()),
                         ["Headset Pro", "Keyboard", "Laptop Pro", "Monitor", "Mouse"])
        self.assertTrue(set(self.clean["region"]) <= {"East", "West", "North", "South", UNKNOWN})

    def test_no_future_dates(self):
        self.assertTrue((self.clean["date"] <= pd.Timestamp.today()).all())

    def test_every_change_is_logged(self):
        self.assertGreater(len(self.log), 0)
        self.assertEqual(list(self.log.columns),
                         ["order_id", "column", "old_value", "new_value", "reason"])


if __name__ == "__main__":
    unittest.main()
