from graph import research_graph, print_metrics

def run_research_pipeline(topic: str) -> dict:
    print(f"\n{'='*60}")
    print(f"MARS Phase 2 — Starting research on: {topic}")
    print(f"{'='*60}")

    initial_state = {
        "topic":             topic,
        "sub_questions":     [],
        "search_results":    [],
        "all_urls":          [],
        "scraped_content":   [],
        "ranked_sources":    [],
        "research_combined": "",
        "report":            "",
        "feedback":          "",
        "score":             0,
        "confidence":        0,
        "revision_count":    0,
        "citations":         "",
        "final_report":      "",
        "metrics":           {},
    }

    result = research_graph.invoke(initial_state)

    print_metrics(result)

    print("\nFINAL REPORT:\n")
    print(result.get("final_report", result.get("report", "No report generated.")))

    return result


if __name__ == "__main__":
    topic = input("\nEnter a research topic: ")
    run_research_pipeline(topic)