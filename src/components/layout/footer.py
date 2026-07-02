import streamlit as st


def render_footer() -> None:
    st.markdown(
        """
        <div class="notice">
            MARS · Multi-Agent Research System · Powered by LangChain + Groq · Built with Streamlit
        </div>
        """,
        unsafe_allow_html=True,
    )
