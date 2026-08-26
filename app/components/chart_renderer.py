"""
SmartShop AI — UI Component: Chart & Visual Renderer (premium redesign)
======================================================================
Detects chart tags like `[PLOTLY_CHART:type:arg]` in agent responses and renders
interactive Plotly visualizations, metric callouts, and clean dark containers.
"""

import streamlit as st
from agent.tools.visualization import (
    generate_price_trend_chart,
    generate_platform_comparison_chart,
    generate_deal_breakdown_chart
)


def _section_divider(label: str = "") -> None:
    """Render a gradient divider with optional label."""
    if label:
        st.markdown(f"""
<div style="display:flex;align-items:center;gap:10px;margin:16px 0 10px;">
    <div style="flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(108,99,255,0.4));"></div>
    <span style="font-size:0.78rem;color:#6C63FF;font-weight:700;text-transform:uppercase;
                 letter-spacing:0.1em;white-space:nowrap;">{label}</span>
    <div style="flex:1;height:1px;background:linear-gradient(90deg,rgba(108,99,255,0.4),transparent);"></div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
<div style="height:1px;background:linear-gradient(90deg,transparent,rgba(108,99,255,0.35),transparent);margin:14px 0;"></div>
""", unsafe_allow_html=True)


def _chart_container(fig) -> None:
    """Render a Plotly chart inside a dark glassmorphism container."""
    if fig is None:
        return
    # Apply dark layout overrides
    fig.update_layout(
        paper_bgcolor="rgba(13,13,26,0.95)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#94a3b8"),
        title_font=dict(family="Inter, sans-serif", color="#e2e8f0", size=14),
        xaxis=dict(gridcolor="rgba(108,99,255,0.12)", linecolor="rgba(108,99,255,0.2)"),
        yaxis=dict(gridcolor="rgba(108,99,255,0.12)", linecolor="rgba(108,99,255,0.2)"),
        legend=dict(bgcolor="rgba(255,255,255,0.04)", bordercolor="rgba(108,99,255,0.25)", borderwidth=1),
        margin=dict(l=40, r=20, t=50, b=40),
    )
    st.markdown("""
<div style="background:rgba(255,255,255,0.02);border:1px solid rgba(108,99,255,0.2);
     border-radius:16px;overflow:hidden;margin-bottom:14px;">""",
        unsafe_allow_html=True)
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


def render_inline_charts(response_text: str):
    """Parse agent response text, render chart tags and format markdown."""
    if not response_text:
        return

    if "[PLOTLY_CHART:" in response_text:
        parts = response_text.split("[PLOTLY_CHART:")
        text_before = parts[0]
        if text_before.strip():
            _render_formatted_markdown(text_before)

        for part in parts[1:]:
            if "]" in part:
                chart_tag, text_after = part.split("]", 1)
                tag_parts  = chart_tag.split(":")
                chart_kind = tag_parts[0] if len(tag_parts) > 0 else "price_trend"
                arg_val    = tag_parts[1] if len(tag_parts) > 1 else "1"

                fig = None
                if chart_kind == "price_trend":
                    pid = int(arg_val) if arg_val.isdigit() else 1
                    fig = generate_price_trend_chart(pid)
                elif chart_kind == "platform_compare":
                    fig = generate_platform_comparison_chart(arg_val)
                elif chart_kind == "deal_breakdown":
                    fig = generate_deal_breakdown_chart()

                if fig:
                    _chart_container(fig)
                else:
                    st.markdown(f"""
<div style="background:rgba(108,99,255,0.08);border:1px solid rgba(108,99,255,0.3);
     border-radius:12px;padding:14px 16px;font-size:0.88rem;color:#a78bfa;margin:10px 0;">
    📊 Visualization generated for category/product: <b>{arg_val}</b>
</div>""", unsafe_allow_html=True)

                if text_after.strip():
                    _render_formatted_markdown(text_after)
    else:
        _render_formatted_markdown(response_text)


def _render_formatted_markdown(text: str):
    """
    Renders comparison outputs and tool responses into dark styled containers.
    """
    is_comparison = (
        "⚖️ **Cross-Platform" in text
        or ("🛒 **" in text and text.count("🛒 **") >= 2)
    )

    if is_comparison:
        lines = text.split("\n")
        sections = []
        current_header = None
        current_body   = []

        for line in lines:
            stripped = line.strip()
            is_header = (
                stripped.startswith("🛒 **")
                or stripped.startswith("⚖️ **")
                or stripped.startswith("🏆 **")
            )
            if is_header:
                if current_header is not None or current_body:
                    sections.append((current_header, "\n".join(current_body)))
                    current_body = []
                current_header = line
            else:
                current_body.append(line)

        if current_header is not None or current_body:
            sections.append((current_header, "\n".join(current_body)))

        for header, body in sections:
            if header and header.strip():
                st.markdown(f"""
<div style="background:rgba(255,255,255,0.025);border:1px solid rgba(108,99,255,0.22);
     border-radius:14px;padding:16px 18px;margin-bottom:10px;">""",
                    unsafe_allow_html=True)
                st.markdown(header)
                if body.strip():
                    st.markdown(body.strip())
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                if body.strip():
                    st.markdown(body.strip())
        return

    st.markdown(text, unsafe_allow_html=True)
