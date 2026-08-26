"""
Test: Supervisor Router
"""
import unittest
from agent.supervisor.router import route


class TestRouter(unittest.TestCase):

    def test_laptop_routes_to_electronics(self):
        result = route("laptop", "search", "Find HP laptop under 60000")
        self.assertEqual(result, "electronics_manager")

    def test_mobile_routes_to_electronics(self):
        result = route("mobile", "search", "Best Samsung smartphone")
        self.assertEqual(result, "electronics_manager")

    def test_fashion_routes_correctly(self):
        result = route("jeans", "search", "Find Levi's jeans")
        self.assertEqual(result, "fashion_manager")

    def test_beauty_routes_correctly(self):
        result = route("skincare", "search", "Best moisturizer on Nykaa")
        self.assertEqual(result, "beauty_manager")

    def test_analytics_routes_correctly(self):
        result = route(None, "chart", "Show price trend chart for MacBook")
        self.assertEqual(result, "analytics_manager")

    def test_knowledge_routes_correctly(self):
        result = route(None, "rag", "What is the difference between OLED and AMOLED?")
        self.assertEqual(result, "knowledge_manager")

    def test_default_is_electronics(self):
        result = route(None, None, "")
        self.assertEqual(result, "electronics_manager")


if __name__ == "__main__":
    unittest.main()
