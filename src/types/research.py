from typing import Literal, TypedDict

StageState = Literal["waiting", "running", "done"]


class ScrapedContentItem(TypedDict, total=False):
    url: str
    success: bool
    content: str
    fail_reason: str
    attempts: int
    rank_score: float
    rank_breakdown: dict


class RankedSource(TypedDict, total=False):
    url: str
    rank_score: float
    rank_breakdown: dict
    content: str
    success: bool


class ConfidenceBreakdown(TypedDict, total=False):
    source_credibility: float
    topic_relevance: float
    scraping_success: float
    critic_score: float


class ResearchResults(TypedDict, total=False):
    topic: str
    sub_questions: list[str]
    search_results: list[str]
    all_urls: list[str]
    scraped_content: list[ScrapedContentItem]
    ranked_sources: list[RankedSource]
    research_combined: str
    report: str
    feedback: str
    score: int
    confidence: int
    confidence_breakdown: ConfidenceBreakdown
    revision_count: int
    citations: str
    final_report: str
    metrics: dict
