import streamlit as st

from src.components.layout.footer import render_footer
from src.components.layout.header import render_header
from src.components.layout.hero import render_hero_section
from src.components.layout.research_dashboard import render_research_dashboard
from src.components.layout.results_section import render_results_section
from src.components.research_input import handle_start_request, render_research_input
from src.services.research_pipeline import run_next_stage


def render_home() -> None:
    running = st.session_state.running
    done = st.session_state.done
    result = st.session_state.research_result
    completed_stages = st.session_state.completed_stages

    render_header()
    render_hero_section(running, done, st.session_state.topic_value)

    topic, run_clicked = render_research_input(running, done)
    handle_start_request(topic, run_clicked)

    render_research_dashboard(result, completed_stages, running, done)
    run_next_stage()

    render_results_section(st.session_state.research_result, st.session_state.done)
    render_footer()
