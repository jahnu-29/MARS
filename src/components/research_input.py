import streamlit as st

from src.hooks.use_session import reset_session, start_research


def render_research_input(running: bool, done: bool) -> tuple[str, bool]:
    """Return (topic, run_clicked)."""
    if not running and not done:
        st.markdown('<div class="input-card-label">RESEARCH TOPIC</div>', unsafe_allow_html=True)
        topic = st.text_input(
            "Research Topic",
            placeholder="Example: The impact of Artificial Intelligence on Healthcare",
            key="topic_input",
            label_visibility="collapsed",
        )
        run_clicked = st.button("⚡  Start Research", use_container_width=True)
        return topic, run_clicked

    col_new, _ = st.columns([1, 5])
    with col_new:
        if st.button("← New Research"):
            reset_session()
            st.rerun()
    return st.session_state.topic_value, False


def handle_start_request(topic: str, run_clicked: bool) -> None:
    if not run_clicked:
        return
    if not topic.strip():
        st.warning("Please enter a research topic first.")
        return
    start_research(topic.strip())
    st.rerun()
