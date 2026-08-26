"""
End-to-End Graph Test
----------------------
Tests the full LangGraph workflow:
CEO → Supervisor → Manager → Employees
"""

from agent.graph.graph_builder import graph

state = {
    "user_query":         "Find HP gaming laptop under 60000 from Amazon and Flipkart",
    "intent":             "",
    "category":           None,
    "subcategory":        None,
    "brand":              None,
    "budget":             None,
    "platforms":          ["amazon", "flipkart"],
    "chart_required":     False,
    "review_required":    False,
    "forecast_required":  False,
    "fair_price_required": False,
    "rag_required":       False,
    "manager":            None,
    "employee_agents":    [],
    "search_results":     [],
    "review_summary":     None,
    "fair_price":         None,
    "forecast":           None,
    "charts":             [],
    "rag_answer":         None,
    "final_answer":       None,
    "execution_log":      [],
    "chat_history":       [],     # no prior history in standalone test
}

print("\n" + "="*60)
print("  SmartShop AI v3.0 — Full Graph Test")
print("="*60 + "\n")

result = graph.invoke(state)

print("\n📋 Execution Log")
print("-" * 40)
for log in result["execution_log"]:
    print(log)

print("\n🔍 Detected Plan")
print("-" * 40)
print(f"  Intent    : {result.get('intent')}")
print(f"  Category  : {result.get('category')}")
print(f"  Brand     : {result.get('brand')}")
print(f"  Budget    : {result.get('budget')}")
print(f"  Platforms : {result.get('platforms')}")
print(f"  Manager   : {result.get('manager')}")
print(f"  Employees : {result.get('employee_agents')}")

print(f"\n📦 Products Found: {len(result.get('search_results', []))}")
print(f"📊 Charts Ready : {len(result.get('charts', []))}")

print("\n✅ Answer Preview:")
print("-" * 40)
answer = result.get("final_answer", "")
print(answer[:800] if answer else "No answer.")
print("="*60 + "\n")