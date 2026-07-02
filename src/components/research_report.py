import time

import streamlit as st

from src.types.research import ResearchResults


def render_research_report(result: ResearchResults, done: bool) -> None:
    report = result.get("final_report") or result.get("report", "")
    if not report or not done:
        return

    st.markdown(
        """
        <div class="report-panel">
            <div class="panel-label purple">📝 Final Research Report</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(report)
    st.markdown("</div>", unsafe_allow_html=True)

    st.download_button(
        label="⬇  Download Report (.md)",
        data=report,
        file_name=f"research_report_{int(time.time())}.md",
        mime="text/markdown",
    )
