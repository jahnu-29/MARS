import streamlit as st

from src.types.research import ResearchResults


def render_scrape_diagnostics(result: ResearchResults, done: bool) -> None:
    scraped = result.get("scraped_content", [])
    if not scraped or not done:
        return

    with st.expander("🔍 Scrape Diagnostics", expanded=False):
        rows = []
        for item in scraped:
            url = item.get("url", "")
            if item.get("success"):
                chars = len(item.get("content", ""))
                rows.append(
                    f'<div class="diag-row diag-success">✓ {url} ({chars} chars)</div>'
                )
            else:
                reason = item.get("fail_reason", "Unknown error")
                rows.append(
                    f'<div class="diag-row diag-fail">✗ {url} — Reason: {reason}</div>'
                )

        st.markdown(
            f'<div class="result-panel"><div class="panel-label purple">Scrape Diagnostics</div>'
            f'{"".join(rows)}</div>',
            unsafe_allow_html=True,
        )
