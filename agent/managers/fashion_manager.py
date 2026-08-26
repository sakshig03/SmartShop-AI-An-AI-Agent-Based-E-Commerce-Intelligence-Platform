"""
Fashion Manager
---------------
Coordinates: Ajio Agent + Myntra Agent + Visualization.
No direct DB access. No LLM here.
"""

from typing import Dict, Any, List

from agent.employees.ajio import ajio_agent
from agent.employees.myntra import myntra_agent
from agent.employees import visualization_agent


def run(state: Dict[str, Any]) -> Dict[str, Any]:
    query       = state.get("user_query", "")
    category    = state.get("category")
    subcategory = state.get("subcategory")
    brand       = state.get("brand")
    budget      = state.get("budget")

    platforms   = [p.lower() for p in (state.get("platforms") or ["ajio", "myntra"])]
    employees   = state.get("employee_agents", [])

    search_category = subcategory or category

    state["execution_log"].append("🏢 Fashion Manager is coordinating agents...")

    all_products: List[Dict] = []
    outputs: List[str] = []

    if "ajio" in platforms:
        result = ajio_agent.run(
            query=query, category=search_category, brand=brand, budget=budget
        )
        all_products.extend(result.get("products", []))
        if result.get("products"):
            outputs.append(result["formatted_output"])
        state["execution_log"].append(
            f"  👗 Ajio → {result['found_count']} products found"
        )

    if "myntra" in platforms:
        result = myntra_agent.run(
            query=query, category=search_category, brand=brand, budget=budget
        )
        all_products.extend(result.get("products", []))
        if result.get("products"):
            outputs.append(result["formatted_output"])
        state["execution_log"].append(
            f"  👗 Myntra → {result['found_count']} products found"
        )

    state["search_results"] = all_products

    # ── Highlights Summary Header ──────────────────────────────
    if all_products:
        best_pick = all_products[0]
        min_p = min(all_products, key=lambda x: x.get('price', 9999999))
        summary_md = f"### 💡 SmartShop Fashion Highlights\n"
        summary_md += f"- 🌟 **Top Recommendation**: **{best_pick.get('name')}** ({best_pick.get('brand', 'N/A')}) — **₹{best_pick.get('price', 0):,.0f}** ({best_pick.get('rating', 0)} ⭐)\n"
        summary_md += f"- 🏷️ **Best Budget Deal**: **{min_p.get('name')}** — **₹{min_p.get('price', 0):,.0f}**\n"
        outputs.insert(0, summary_md)

    # ── Always Generate Charts when products found ─────────────
    if all_products:
        viz_price = visualization_agent.run(all_products, chart_type="price")
        if viz_price.get("chart"):
            state["charts"].append(viz_price["chart"])
        if len(all_products) > 1:
            viz_rating = visualization_agent.run(all_products, chart_type="rating")
            if viz_rating.get("chart"):
                state["charts"].append(viz_rating["chart"])
        state["execution_log"].append(
            f"  📊 {len(state['charts'])} chart(s) generated."
        )

    if not outputs:
        from rag.rag_chain import answer_rag_question
        state["final_answer"] = answer_rag_question(query)
    else:
        state["final_answer"] = "\n\n---\n\n".join(outputs)

    state["execution_log"].append("✅ Fashion Manager done.")
    return state

