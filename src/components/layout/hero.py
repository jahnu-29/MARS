import streamlit as st


def render_hero_section(running: bool, done: bool, topic: str) -> None:
    if not running and not done:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-logo"><span>🧠 MARS</span></div>
                <h1>Research Anything.<br><span class="grad">Powered by Multiple AI Agents.</span></h1>
                <p class="hero-sub">
                    Enter any topic and let specialized AI agents search, scrape, write,
                    and critique a full research report — end to end.
                </p>
            </div>
            <div class="divider"></div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div style="margin-bottom:1.5rem;">
                <div class="section-heading" style="margin-bottom:0.2rem;">{topic}</div>
                <div style="color:#8d8ba6;font-size:0.85rem;">Multi-agent research in progress</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
