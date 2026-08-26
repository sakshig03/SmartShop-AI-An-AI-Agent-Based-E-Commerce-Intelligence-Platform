"""
Beauty Manager
--------------
Coordinates: Nykaa Agent + Review + Visualization.
No direct DB access. No LLM here.
"""

from typing import Dict, Any, List

from agent.employees.nykaa import nykaa_agent
from agent.employees import review_agent, visualization_agent


def run(state: Dict[str, Any]) -> Dict[str, Any]:
    query    = state.get("user_query", "")
    category = state.get("category")
    brand    = state.get("brand")
    budget   = state.get("budget")
    employees = state.get("employee_agents", [])

    state["execution_log"].append("🏢 Beauty Manager is coordinating agents...")

    result = nykaa_agent.run(
        query=query, category=category, brand=brand, budget=budget
    )
    all_products = result.get("products", [])
    state["search_results"] = all_products
    state["execution_log"].append(
        f"  💄 Nykaa → {result['found_count']} products found"
    )

    outputs = []
    if all_products:
        outputs.append(result["formatted_output"])

        # ── Highlights Summary Header ──────────────────────────────
        best_pick = all_products[0]
        min_p = min(all_products, key=lambda x: x.get('price', 9999999))
        summary_md = f"### 💡 SmartShop Beauty Highlights\n"
        summary_md += f"- 🌟 **Top Recommendation**: **{best_pick.get('name')}** ({best_pick.get('brand', 'N/A')}) — **₹{best_pick.get('price', 0):,.0f}** ({best_pick.get('rating', 0)} ⭐)\n"
        summary_md += f"- 🏷️ **Best Budget Deal**: **{min_p.get('name')}** — **₹{min_p.get('price', 0):,.0f}**\n"
        outputs.insert(0, summary_md)

    if "review_agent" in employees and all_products:
        top_id = all_products[0].get("product_id", "")
        if top_id:
            rev = review_agent.run(str(top_id))
            state["review_summary"] = rev.get("summary", "")
            outputs.append(rev["formatted_output"])

    # ── Always Generate Charts when products found ─────────────
    if all_products:
        viz_price = visualization_agent.run(all_products, chart_type="price")
        if viz_price.get("chart"):
            state["charts"].append(viz_price["chart"])
        if len(all_products) > 1:
            viz_rating = visualization_agent.run(all_products, chart_type="rating")
            if viz_rating.get("chart"):
                state["charts"].append(viz_rating["chart"])
        state["execution_log"].append(f"  📊 {len(state['charts'])} chart(s) generated.")

    if not outputs:
        from rag.rag_chain import answer_rag_question
        state["final_answer"] = answer_rag_question(query)
    else:
        state["final_answer"] = "\n\n---\n\n".join(outputs)

    state["execution_log"].append("✅ Beauty Manager done.")
    return state

