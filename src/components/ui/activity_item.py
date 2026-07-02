import streamlit as st


def render_activity_item(title: str, desc: str, timestamp: str, live: bool = False) -> None:
    dot_cls = "live" if live else "idle"
    st.markdown(
        f"""
        <div class="activity-item">
            <div class="activity-item-head">
                <span class="activity-dot {dot_cls}"></span>
                <span class="activity-name">{title}</span>
            </div>
            <div class="activity-desc">{desc}</div>
            <div class="activity-time">{timestamp}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
