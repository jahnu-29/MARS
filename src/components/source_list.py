import streamlit as st

from src.types.research import ResearchResults


def render_source_list(result: ResearchResults) -> None:
    search_results = result.get("search_results", [])
    if search_results:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            content = "\n\n".join(
                f"Query {i + 1}:\n{entry}" for i, entry in enumerate(search_results)
            )
            st.markdown(
                f'<div class="result-panel"><div class="panel-label purple">Search Agent Output</div>'
                f'<div class="result-content">{content}</div></div>',
                unsafe_allow_html=True,
            )

    scraped = result.get("scraped_content", [])
    successful = [s for s in scraped if s.get("success")]
    if successful:
        with st.expander("🌐 Scraped Content (raw)", expanded=False):
            parts = []
            for item in successful:
                url = item.get("url", "")
                chars = len(item.get("content", ""))
                parts.append(f"URL: {url}\n({chars} chars)\n\n{item.get('content', '')[:1500]}")
            content = "\n\n---\n\n".join(parts)
            st.markdown(
                f'<div class="result-panel"><div class="panel-label purple">Scraper Agent Output</div>'
                f'<div class="result-content">{content}</div></div>',
                unsafe_allow_html=True,
            )
