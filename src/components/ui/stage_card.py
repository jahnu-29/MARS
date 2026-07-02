import streamlit as st


def render_stage_card(icon: str, title: str, desc: str, state: str) -> None:
    label_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done": ("✓ DONE", "status-done"),
    }
    label, cls = label_map[state]
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(
        f"""
        <div class="stage-card {card_cls}">
            <div class="stage-icon">{icon}</div>
            <div class="stage-text">
                <div class="stage-title">{title}</div>
                <div class="stage-desc">{desc}</div>
            </div>
            <div class="stage-status {cls}">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_connector() -> None:
    st.markdown('<div class="stage-connector">↓</div>', unsafe_allow_html=True)
