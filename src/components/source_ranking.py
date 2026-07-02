import streamlit as st

from src.types.research import ResearchResults


def render_source_ranking(result: ResearchResults, done: bool) -> None:
    ranked = result.get("ranked_sources", [])
    if not ranked or not done:
        return

    with st.expander("📊 Source Ranking", expanded=False):
        rows = []
        for i, source in enumerate(ranked[:3], start=1):
            breakdown = source.get("rank_breakdown", {})
            domain = breakdown.get("domain", 0)
            richness = breakdown.get("richness", 0)
            recency = breakdown.get("recency", 0)
            penalty = breakdown.get("penalty", 0)
            score = source.get("rank_score", 0)
            url = source.get("url", "")
            rows.append(
                f'<div class="rank-row">'
                f'<div class="rank-head">#{i}&nbsp;&nbsp;Score: {score:.1f}&nbsp;&nbsp;|&nbsp;&nbsp;'
                f'domain={domain} + richness={richness} + recency={recency} + penalty={penalty}</div>'
                f'<div class="rank-url">{url}</div>'
                f'</div>'
            )

        st.markdown(
            f'<div class="result-panel"><div class="panel-label purple">Source Ranking</div>'
            f'{"".join(rows)}</div>',
            unsafe_allow_html=True,
        )
