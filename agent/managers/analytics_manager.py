"""
Analytics Manager
-----------------
Coordinates: Forecast Agent + Visualization Agent.
If no search_results exist yet, searches for the product first.
No LLM here.
"""

from typing import Dict, Any

from agent.employees import forecast_agent, visualization_agent
from services.search_service import search_products


def run(state: Dict[str, Any]) -> Dict[str, Any]:
    state["execution_log"].append("🏢 Analytics Manager is coordinating agents...")

    outputs = []
    products = state.get("search_results", [])

    # ── If no products yet, search first using the user query ──────────────
    if not products:
        query    = state.get("user_query", "")
        category = state.get("category")
        brand    = state.get("brand")
        budget   = state.get("budget")
        platforms = state.get("platforms") or ["amazon", "flipkart"]

        state["execution_log"].append(
            f"  🔍 No prior results — searching for '{brand or category or query}'..."
        )

        for platform in platforms:
            found = search_products(
                query_text=query,
                category=category,
                brand=brand,
                platform=platform,
                max_price=budget,
                limit=5,
            )
            products.extend(found)

        if not products:
            # Broad search without platform filter
            products = search_products(
                query_text=query,
                category=category,
                brand=brand,
                max_price=budget,
                limit=5,
            )

        state["search_results"] = products
        state["execution_log"].append(
            f"  📦 Found {len(products)} products for analysis."
        )

    # ── Forecast on top product ────────────────────────────────────────────
    forecast_needed = state.get("forecast_required", False)
    chart_needed    = state.get("chart_required", False)

    # Always run forecast + chart when analytics manager is called
    if products:
        top = products[0]
        fc = forecast_agent.run(
            product_id=str(top.get("product_id", "P0001")),
            current_price=float(top.get("price", 0)),
            days=30,
        )
        state["forecast"] = fc
        if fc.get("chart"):
            state["charts"].append(fc["chart"])
        outputs.append(fc["formatted_output"])
        state["execution_log"].append(
            f"  📈 Forecast generated for {top.get('name', 'product')[:30]}."
        )

    # ── Price comparison chart ─────────────────────────────────────────────
    if products:
        viz = visualization_agent.run(products, chart_type="price")
        if viz.get("chart"):
            state["charts"].append(viz["chart"])
        state["execution_log"].append("  📊 Price comparison chart generated.")

    # ── Rating chart ───────────────────────────────────────────────────────
    if len(products) > 1:
        viz2 = visualization_agent.run(products, chart_type="rating")
        if viz2.get("chart"):
            state["charts"].append(viz2["chart"])
        state["execution_log"].append("  📊 Ratings chart generated.")

    # ── Platform distribution chart ────────────────────────────────────────
    if len(products) > 1:
        viz3 = visualization_agent.run(products, chart_type="platform")
        if viz3.get("chart"):
            state["charts"].append(viz3["chart"])
        state["execution_log"].append("  📊 Platform distribution chart generated.")

    if outputs:
        state["final_answer"] = "\n\n".join(outputs)
    else:
        state["final_answer"] = (
            f"📊 Analytics complete. Generated {len(state['charts'])} charts "
            f"from {len(products)} products."
        )

    state["execution_log"].append(
        f"✅ Analytics Manager done — {len(state['charts'])} charts ready."
    )
    return state
