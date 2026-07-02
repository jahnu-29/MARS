import time

import streamlit as st

from graph import print_metrics, research_graph
from src.components.ui.loading_animation import loading_animation
from src.constants.stages import STAGE_KEYS, STAGE_SPINNERS


def build_initial_state(topic: str) -> dict:
    return {
        "topic": topic,
        "sub_questions": [],
        "search_results": [],
        "all_urls": [],
        "scraped_content": [],
        "ranked_sources": [],
        "research_combined": "",
        "report": "",
        "feedback": "",
        "score": 0,
        "confidence": 0,
        "revision_count": 0,
        "citations": "",
        "final_report": "",
        "metrics": {},
    }


def run_research_pipeline(topic: str) -> dict:
    result = research_graph.invoke(build_initial_state(topic))
    print_metrics(result)
    return result


def run_next_stage() -> None:
    """Run the graph once, then reveal stages one per rerun for visible progress."""
    if not st.session_state.running or st.session_state.done:
        return

    topic_val = st.session_state.topic_value
    completed = st.session_state.completed_stages

    try:
        if not st.session_state.graph_invoked:
            spinner = STAGE_SPINNERS.get("planner", "🧭  Running MARS Phase 2 pipeline...")
            with loading_animation(spinner):
                result = run_research_pipeline(topic_val)
            st.session_state.research_result = result
            st.session_state.graph_invoked = True

        if len(completed) < len(STAGE_KEYS):
            next_stage = STAGE_KEYS[len(completed)]
            reveal_spinner = STAGE_SPINNERS.get(next_stage, "Processing...")
            with loading_animation(reveal_spinner):
                completed.append(next_stage)
                st.session_state.completed_stages = completed
                st.session_state.timestamps[next_stage] = time.strftime("%I:%M:%S %p")

            if len(completed) >= len(STAGE_KEYS):
                st.session_state.running = False
                st.session_state.done = True
            st.rerun()

    except Exception as exc:
        step = STAGE_KEYS[len(completed)] if len(completed) < len(STAGE_KEYS) else "citation"
        st.error(f"Pipeline failed at step '{step}': {exc}")
        st.session_state.running = False
        st.stop()
