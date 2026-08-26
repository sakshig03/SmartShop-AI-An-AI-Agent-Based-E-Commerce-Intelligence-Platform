"""
SmartShop AI — Unit Tests for 9 AI Tools
=========================================
Tests each individual employee tool for correctness.
"""

import os
import sys
import unittest

# Add project root to sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from agent.tools.product_search import product_search_tool, search_products
from agent.tools.fair_price import predict_fair_price_for_product
from agent.tools.good_deal import evaluate_deal_for_product
from agent.tools.price_forecast import forecast_price_for_product
from agent.tools.cross_platform import compare_cross_platform

class TestSmartShopTools(unittest.TestCase):

    def test_product_search(self):
        res = search_products(query_text="laptop", limit=3)
        self.assertIsInstance(res, list)
        self.assertGreater(len(res), 0)

    def test_fair_price(self):
        res = predict_fair_price_for_product(1)
        self.assertIn("actual_price", res)
        self.assertIn("predicted_fair_price", res)

    def test_good_deal(self):
        res = evaluate_deal_for_product(1)
        self.assertIn("deal_label", res)

    def test_price_forecast(self):
        res = forecast_price_for_product(1, days=7)
        self.assertIn("recommendation", res)
        self.assertEqual(len(res["forecast_prices"]), 7)

    def test_cross_platform(self):
        res = compare_cross_platform("shoes")
        self.assertIn("platforms", res)

if __name__ == "__main__":
    unittest.main()
