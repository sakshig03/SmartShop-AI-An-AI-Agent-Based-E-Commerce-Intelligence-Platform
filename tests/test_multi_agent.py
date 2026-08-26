"""
SmartShop AI — Unit Tests for Multi-Agent Hierarchy
====================================================
Tests CEO Agent, Senior Managers, Junior Managers, and delegation flow.
"""

import os
import sys
import unittest

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from agent.multi_agent import ceo_agent, run_multi_agent_system

class TestMultiAgentSystem(unittest.TestCase):

    def test_ceo_search_routing(self):
        res = ceo_agent.process_client_request("Find laptops under 60000 on Amazon")
        self.assertIn("CEO Agent Execution Plan", res)
        self.assertIn("Junior Manager: Amazon", res)

    def test_ceo_compare_routing(self):
        res = ceo_agent.process_client_request("Compare sneakers on Amazon and Flipkart")
        self.assertIn("Junior Manager: Cross-Platform Compare", res)

    def test_ceo_ml_routing(self):
        res = ceo_agent.process_client_request("Is Product ID 1 a good deal?")
        self.assertIn("Junior Manager: ML Intelligence", res)

if __name__ == "__main__":
    unittest.main()
