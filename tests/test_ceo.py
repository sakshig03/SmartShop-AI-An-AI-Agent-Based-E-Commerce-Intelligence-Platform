"""
Test: CEO Agent
"""
import unittest
from agent.ceo.output_models import CEOPlan


class TestCEOOutputModel(unittest.TestCase):

    def test_ceo_plan_defaults(self):
        plan = CEOPlan(intent="search")
        self.assertEqual(plan.intent, "search")
        self.assertIsNone(plan.category)
        self.assertIsNone(plan.budget)
        self.assertEqual(plan.platforms, [])
        self.assertFalse(plan.chart_required)
        self.assertFalse(plan.review_required)


class TestCEOPrompt(unittest.TestCase):

    def test_prompt_not_empty(self):
        from agent.ceo.prompt import CEO_SYSTEM_PROMPT
        self.assertTrue(len(CEO_SYSTEM_PROMPT) > 100)
        self.assertIn("CEO", CEO_SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main()
