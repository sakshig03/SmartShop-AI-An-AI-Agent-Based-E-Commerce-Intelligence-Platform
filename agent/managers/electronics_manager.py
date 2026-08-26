"""
Electronics Manager
--------------------
Coordinates: Amazon Agent + Flipkart Agent + Review + Fair Price + Visualization.
Plans which employee agents to call based on state.
No direct DB access. No LLM here.
"""

from typing import Dict, Any, List

from agent.employees.amazon import amazon_agent
from agent.employees.flipkart import flipkart_agent
from agent.employees import review_agent, fair_price_agent, visualization_agent


def run(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Electronics manager execution.
    Returns updated state dict.
    """
    query    = state.get("user_query", "")
    category = state.get("category")
    brand    = state.get("brand")
    budget   = state.get("budget")
    platforms = [p.lower() for p in (state.get("platforms") or ["amazon", "flipkart"])]
    employees = state.get("employee_agents", [])

    # Also check CEO flags
    if state.get("review_required"):
        if "review_agent" not in employees:
            employees.append("review_agent")
    if state.get("fair_price_required"):
        if "fair_price_agent" not in employees:
            employees.append("fair_price_agent")

    state["execution_log"].append("🏢 Electronics Manager is coordinating agents...")

    all_products: List[Dict] = []
    outputs: List[str] = []

    # ── Platform Agents ───────────────────────────────────────
    if "amazon" in platforms:
        result = amazon_agent.run(
            query=query, category=category, brand=brand, budget=budget
        )
        all_products.extend(result.get("products", []))
        if result.get("products"):
            outputs.append(result["formatted_output"])
        state["execution_log"].append(
            f"  🛒 Amazon → {result['found_count']} products found"
        )

    if "flipkart" in platforms:
        result = flipkart_agent.run(
            query=query, category=category, brand=brand, budget=budget
        )
        all_products.extend(result.get("products", []))
        if result.get("products"):
            outputs.append(result["formatted_output"])
        state["execution_log"].append(
            f"  🛒 Flipkart → {result['found_count']} products found"
        )

    state["search_results"] = all_products

    # ── Highlights Summary Header ──────────────────────────────
    if all_products:
        best_pick = all_products[0]
        min_p = min(all_products, key=lambda x: x.get('price', 9999999))
        summary_md = f"### 💡 SmartShop Highlights\n"
        summary_md += f"- 🌟 **Top Recommendation**: **{best_pick.get('name')}** ({best_pick.get('brand', 'N/A')}) — **₹{best_pick.get('price', 0):,.0f}** ({best_pick.get('rating', 0)} ⭐)\n"
        summary_md += f"- 🏷️ **Best Budget Deal**: **{min_p.get('name')}** — **₹{min_p.get('price', 0):,.0f}**\n"
        outputs.insert(0, summary_md)

    # ── Optional: Review Agent ────────────────────────────────
    if "review_agent" in employees and all_products:
        top_id = all_products[0].get("product_id", "")
        if top_id:
            rev = review_agent.run(top_id)
            state["review_summary"] = rev.get("summary", "")
            outputs.append(rev["formatted_output"])
            state["execution_log"].append("  💬 Reviews analysed.")

    # ── Optional: Fair Price Agent ────────────────────────────
    if "fair_price_agent" in employees and all_products:
        top = all_products[0]
        fp = fair_price_agent.run(
            product_id=str(top.get("product_id", "")),
            category=top.get("category", category or ""),
            brand=top.get("brand", brand or ""),
            rating=float(top.get("rating", 4.0)),
            review_count=int(top.get("num_reviews", 100)),
            listed_price=float(top.get("price", 0)),
        )
        state["fair_price"] = fp.get("fair_price")
        outputs.append(fp["formatted_output"])
        state["execution_log"].append("  💰 Fair price evaluated.")

    # ── Visualisation Agent (Always generate charts when products found) ────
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

    state["execution_log"].append("✅ Electronics Manager done.")
    return state

