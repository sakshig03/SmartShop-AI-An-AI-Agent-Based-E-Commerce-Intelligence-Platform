"""
Test: Services Layer
"""
import unittest
from services.search_service import search_products
from services.review_service import summarize_reviews
from services.chart_service import price_comparison_chart, rating_chart


class TestSearchService(unittest.TestCase):

    def test_returns_list(self):
        results = search_products(query_text="laptop", limit=3)
        self.assertIsInstance(results, list)

    def test_platform_filter(self):
        results = search_products(platform="flipkart", limit=5)
        for r in results:
            self.assertEqual(r["platform"], "flipkart")

    def test_brand_filter(self):
        results = search_products(query_text="Samsung", limit=5)
        self.assertIsInstance(results, list)

    def test_budget_filter(self):
        results = search_products(max_price=30000, limit=5)
        for r in results:
            self.assertLessEqual(r["price"], 30000)


class TestReviewService(unittest.TestCase):

    def test_empty_reviews_summary(self):
        result = summarize_reviews([])
        self.assertEqual(result["total"], 0)
        self.assertIn("No reviews", result["summary"])

    def test_positive_sentiment(self):
        reviews = [{"rating": 5}, {"rating": 4}, {"rating": 5}]
        result = summarize_reviews(reviews)
        self.assertEqual(result["total"], 3)
        self.assertGreaterEqual(result["average_rating"], 4.0)
        self.assertEqual(result["sentiment"], "positive")


class TestChartService(unittest.TestCase):

    def test_empty_products_returns_figure(self):
        import plotly.graph_objects as go
        fig = price_comparison_chart([])
        self.assertIsInstance(fig, go.Figure)

    def test_products_chart(self):
        import plotly.graph_objects as go
        products = [
            {"name": "HP Laptop", "price": 50000, "rating": 4.2, "platform": "amazon"},
            {"name": "Dell Laptop", "price": 45000, "rating": 4.0, "platform": "flipkart"},
        ]
        fig = price_comparison_chart(products)
        self.assertIsInstance(fig, go.Figure)
        fig2 = rating_chart(products)
        self.assertIsInstance(fig2, go.Figure)


if __name__ == "__main__":
    unittest.main()
