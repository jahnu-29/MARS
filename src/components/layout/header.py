import streamlit as st


def render_header() -> None:
    st.markdown(
        """
        <div class="topnav">
            <div class="topnav-brand"><span class="badge">🧠</span> MARS</div>
            <div class="topnav-right">
                <span>History</span><span>Saved Reports</span><span>Settings</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
