import streamlit as st

from src.components.ui.activity_item import render_activity_item
from src.constants.stages import STAGES
from src.types.research import ResearchResults
from src.utils.activity_helpers import get_stage_detail
from src.utils.pipeline_helpers import stage_state


def render_activity_sidebar(
    result: ResearchResults,
    completed_stages: list[str],
    running: bool,
    done: bool,
) -> None:
    st.markdown(
        '<div class="activity-feed-title">📈 Live Activity</div>',
        unsafe_allow_html=True,
    )
    timestamps = st.session_state.timestamps

    for key, _icon, title, desc in reversed(STAGES):
        if key in completed_stages:
            detail = get_stage_detail(key, result)
            short_name = title.replace(" Agent", "").replace("Source ", "")
            render_activity_item(
                f"✓ {short_name}",
                detail,
                timestamps.get(key, ""),
                live=False,
            )
        elif running and stage_state(key, completed_stages, running, done) == "running":
            render_activity_item(title, desc + "...", timestamps.get(key, "now"), live=True)

    if not completed_stages and running:
        render_activity_item(STAGES[0][2], STAGES[0][3] + "...", "now", live=True)
