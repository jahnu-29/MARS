from src.types.research import ConfidenceBreakdown, ResearchResults


def get_confidence_label(confidence: int) -> str:
    if confidence >= 80:
        return "Excellent"
    if confidence >= 60:
        return "Good"
    return "Needs Work"


def get_confidence_display(
    result: ResearchResults,
    completed_stages: list[str],
    done: bool,
) -> tuple[int, str, ConfidenceBreakdown]:
    confidence = result.get("confidence", 0)
    breakdown = result.get("confidence_breakdown", {})

    if confidence > 0 or (done and "citation" in completed_stages):
        return confidence, get_confidence_label(confidence), breakdown

    building_pct = int((len(completed_stages) / 7) * 40)
    return building_pct, "Building...", {}
