import streamlit as st

from src.components.critic_feedback import render_critic_feedback
from src.components.performance_metrics import render_performance_metrics
from src.components.research_report import render_research_report
from src.components.scrape_diagnostics import render_scrape_diagnostics
from src.components.source_list import render_source_list
from src.components.source_ranking import render_source_ranking
from src.types.research import ResearchResults


def render_results_section(result: ResearchResults, done: bool) -> None:
    if not result or not done:
        return

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    render_source_list(result)
    render_research_report(result, done)
    render_scrape_diagnostics(result, done)
    render_source_ranking(result, done)
    render_critic_feedback(result, done)
    render_performance_metrics(result, done)
