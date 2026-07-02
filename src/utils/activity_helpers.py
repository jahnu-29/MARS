from src.constants.stages import STAGES
from src.types.research import ResearchResults


def get_stage_detail(stage_key: str, result: ResearchResults) -> str:
    metrics = result.get("metrics", {})

    if stage_key == "planner":
        questions = result.get("sub_questions", [])
        if questions:
            return f"{len(questions)} targeted queries planned"
        return "Research plan ready"

    if stage_key == "search":
        count = len(result.get("search_results", []))
        return f"{count} queries searched"

    if stage_key == "scraper":
        found = metrics.get("urls_found", 0)
        scraped = metrics.get("urls_scraped", 0)
        failed = metrics.get("urls_failed", 0)
        return f"{found} URLs found, {scraped} scraped successfully, {failed} failed"

    if stage_key == "ranker":
        ranked = result.get("ranked_sources", [])
        scores = [f"{s.get('rank_score', 0):.1f}" for s in ranked[:3]]
        score_text = ", ".join(scores) if scores else "N/A"
        return f"Top {len(ranked)} sources selected (scores: {score_text})"

    if stage_key == "writer":
        report = result.get("report", "")
        return f"Report drafted ({len(report)} chars)" if report else "Report drafted"

    if stage_key == "critic":
        score = result.get("score", 0)
        return f"Score: {score}/10"

    if stage_key == "citation":
        sources = len(result.get("ranked_sources", []))
        return f"Inline citations added ({sources} sources)"

    for key, _icon, title, _desc in STAGES:
        if key == stage_key:
            return f"{title} completed"
    return "Completed"
