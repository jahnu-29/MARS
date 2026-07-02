import streamlit as st

from src.types.research import ResearchResults
from src.utils.metrics_helpers import get_confidence_display
from src.utils.pipeline_helpers import progress_pct


def render_metrics_panel(
    result: ResearchResults,
    completed_stages: list[str],
    running: bool,
    done: bool,
) -> None:
    pct = progress_pct(completed_stages)
    progress_label = "Complete" if done else ("In Progress" if running else "Idle")

    st.markdown(
        f"""
        <div class="stat-box">
            <div class="stat-label">🎯 Research Progress</div>
            <div style="display:flex;justify-content:space-between;align-items:baseline;">
                <span class="stat-value">{pct}%</span>
                <span style="font-size:0.78rem;color:#8d8ba6;">{progress_label}</span>
            </div>
            <div class="progress-track"><div class="progress-fill" style="width:{pct}%;"></div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    confidence_pct, conf_label, breakdown = get_confidence_display(result, completed_stages, done)
    breakdown_html = ""
    if breakdown:
        breakdown_html = f"""
            <div style="margin-top:0.6rem;font-size:0.72rem;color:#8d8ba6;line-height:1.6;">
                <div>Source credibility&nbsp;&nbsp;&nbsp;35% weight → {breakdown.get('source_credibility', 0)} pts</div>
                <div>Topic relevance&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;25% weight → {breakdown.get('topic_relevance', 0)} pts</div>
                <div>Scraping success&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;20% weight → {breakdown.get('scraping_success', 0)} pts</div>
                <div>Critic score&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;20% weight → {breakdown.get('critic_score', 0)} pts</div>
            </div>
        """

    st.markdown(
        f"""
        <div class="stat-box">
            <div class="stat-label">📈 Confidence Score</div>
            <div class="stat-value green">{confidence_pct}%</div>
            <div style="font-size:0.78rem;color:#8d8ba6;margin-top:0.2rem;">{conf_label}</div>
            {breakdown_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    metrics = result.get("metrics", {})
    urls_found = metrics.get("urls_found", 0)
    urls_scraped = metrics.get("urls_scraped", 0)
    urls_failed = metrics.get("urls_failed", 0)
    sources_used = metrics.get("sources_used", 0)
    revisions = result.get("revision_count", 0)

    st.markdown(
        f"""
        <div class="stat-box">
            <div class="stat-label">📊 Statistics</div>
            <div class="stat-row">
                <div class="stat-chip blue">🗄️</div>
                <div><div class="stat-row-label">URLs Found</div><div class="stat-row-value">{urls_found}</div></div>
            </div>
            <div class="stat-row">
                <div class="stat-chip green">✅</div>
                <div><div class="stat-row-label">Scraped OK</div><div class="stat-row-value">{urls_scraped}</div></div>
            </div>
            <div class="stat-row">
                <div class="stat-chip pink">✗</div>
                <div><div class="stat-row-label">Failed</div><div class="stat-row-value">{urls_failed}</div></div>
            </div>
            <div class="stat-row">
                <div class="stat-chip blue">📄</div>
                <div><div class="stat-row-label">Sources Used</div><div class="stat-row-value">{sources_used}</div></div>
            </div>
            <div class="stat-row">
                <div class="stat-chip green">🔄</div>
                <div><div class="stat-row-label">Revisions</div><div class="stat-row-value">{revisions}</div></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
