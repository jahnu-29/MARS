import streamlit as st

from src.components.pipeline.activity_sidebar import render_activity_sidebar
from src.components.pipeline.pipeline_status import render_pipeline_status
from src.components.metrics.metrics_panel import render_metrics_panel
from src.types.research import ResearchResults


def render_research_dashboard(
    result: ResearchResults,
    completed_stages: list[str],
    running: bool,
    done: bool,
) -> None:
    if not (running or done):
        return

    col_activity, col_pipeline, col_stats = st.columns([1.3, 2, 1.1])

    with col_activity:
        render_activity_sidebar(result, completed_stages, running, done)

    with col_pipeline:
        render_pipeline_status(result, completed_stages, running, done)

    with col_stats:
        render_metrics_panel(result, completed_stages, running, done)
