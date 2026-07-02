import streamlit as st


def init_session_state() -> None:
    defaults = {
        "research_result": {},
        "completed_stages": [],
        "graph_invoked": False,
        "running": False,
        "done": False,
        "topic_value": "",
        "timestamps": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_session() -> None:
    st.session_state.research_result = {}
    st.session_state.completed_stages = []
    st.session_state.graph_invoked = False
    st.session_state.running = False
    st.session_state.done = False
    st.session_state.topic_value = ""
    st.session_state.timestamps = {}


def start_research(topic: str) -> None:
    st.session_state.research_result = {}
    st.session_state.completed_stages = []
    st.session_state.graph_invoked = False
    st.session_state.running = True
    st.session_state.done = False
    st.session_state.topic_value = topic
    st.session_state.timestamps = {}
