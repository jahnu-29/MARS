import streamlit as st

from src.components.ui.stage_card import render_connector, render_stage_card
from src.constants.stages import STAGES
from src.types.research import ResearchResults
from src.utils.pipeline_helpers import stage_state


def render_pipeline_status(
    _result: ResearchResults,
    completed_stages: list[str],
    running: bool,
    done: bool,
) -> None:
    st.markdown('<div class="section-heading">Research Pipeline</div>', unsafe_allow_html=True)
    for i, (key, icon, title, desc) in enumerate(STAGES):
        render_stage_card(
            icon,
            title,
            desc,
            stage_state(key, completed_stages, running, done),
        )
        if i < len(STAGES) - 1:
            render_connector()
