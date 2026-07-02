import streamlit as st

from src.types.research import ResearchResults

_TIMING_ROWS = [
    ("Planning", "planner_time"),
    ("Searching", "search_time"),
    ("Scraping", "scraper_time"),
    ("Ranking", "ranker_time"),
    ("Writing", "writer_time_r0"),
    ("Critiquing", "critic_time"),
    ("Citations", "citation_time"),
]


def render_performance_metrics(result: ResearchResults, done: bool) -> None:
    metrics = result.get("metrics", {})
    if not metrics or not done:
        return

    timing_values = []
    lines = []
    for label, key in _TIMING_ROWS:
        value = metrics.get(key)
        if value is not None:
            timing_values.append(float(value))
            lines.append(f"{label:<14}: {float(value):.2f}s")

    if not lines:
        return

    total = round(sum(timing_values), 2)
    table = "<br>".join(lines)
    table += f"<br>{'─' * 21}<br>Total{' ' * 9}: {total:.2f}s"

    with st.expander("⏱️ Performance Metrics", expanded=False):
        st.markdown(
            f'<div class="result-panel"><div class="panel-label purple">Performance Metrics</div>'
            f'<div class="perf-table">{table}</div></div>',
            unsafe_allow_html=True,
        )
