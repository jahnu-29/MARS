import re

import streamlit as st

from src.types.research import ResearchResults

_SECTION_SPECS = [
    ("hallucinations", "Hallucinations Detected:", "red", "#ff6b6b"),
    ("generic", "Generic Writing Detected:", "orange", "#ffb347"),
    ("strengths", "Strengths:", "green", "#3cd28c"),
    ("improve", "Areas to Improve:", "yellow", "#ffd166"),
    ("verdict", "One line verdict:", "purple", "#a78bff"),
]


def _extract_section(feedback: str, header: str, next_headers: list[str]) -> str:
    start = feedback.find(header)
    if start == -1:
        return ""
    content_start = start + len(header)
    end = len(feedback)
    for nxt in next_headers:
        pos = feedback.find(nxt, content_start)
        if pos != -1:
            end = min(end, pos)
    return feedback[content_start:end].strip()


def _parse_sections(feedback: str) -> dict[str, str]:
    headers = [spec[1] for spec in _SECTION_SPECS]
    sections: dict[str, str] = {}

    score_match = re.search(r"Score:\s*(\d{1,2})\s*/\s*10", feedback)
    sections["score"] = score_match.group(0) if score_match else ""

    for i, (key, header, *_rest) in enumerate(_SECTION_SPECS):
        remaining = [h for _, h, *_ in _SECTION_SPECS[i + 1:]]
        sections[key] = _extract_section(feedback, header, remaining)

    return sections


def render_critic_feedback(result: ResearchResults, done: bool) -> None:
    feedback = result.get("feedback", "")
    if not feedback or not done:
        return

    sections = _parse_sections(feedback)

    st.markdown(
        """
        <div class="feedback-panel">
            <div class="panel-label green">✅ Critic Feedback</div>
        """,
        unsafe_allow_html=True,
    )

    if sections.get("score"):
        st.markdown(
            f'<div class="critic-section"><div class="critic-label score">{sections["score"]}</div></div>',
            unsafe_allow_html=True,
        )

    for key, header, _cls, color in _SECTION_SPECS:
        body = sections.get(key, "")
        if not body:
            continue
        st.markdown(
            f"""
            <div class="critic-section">
                <div class="critic-label" style="color:{color};border-bottom:1px solid {color}33;">
                    {header.rstrip(':')}
                </div>
                <div class="critic-body">{body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)
