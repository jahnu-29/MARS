STAGES = [
    ("planner", "🧭", "Planner Agent", "Building domain-aware research plan"),
    ("search", "🔍", "Search Agent", "Searching 3 targeted queries"),
    ("scraper", "🌐", "Scraper Agent", "Parallel scraping top 8 URLs"),
    ("ranker", "📊", "Source Ranker", "Ranking by credibility + recency"),
    ("writer", "✍️", "Report Writer", "Drafting long-form report"),
    ("critic", "🔬", "Critic Agent", "Peer-reviewing for factual grounding"),
    ("citation", "📎", "Citation Agent", "Adding inline citations"),
]

STAGE_KEYS = [key for key, *_ in STAGES]

STAGE_SPINNERS = {
    "planner": "🧭  Planner is building research plan...",
    "search": "🔍  Search Agent is working...",
    "scraper": "🌐  Scraper Agent is scraping top URLs...",
    "ranker": "📊  Source Ranker is scoring sources...",
    "writer": "✍️  Writer is drafting the report...",
    "critic": "🔬  Critic is reviewing the report...",
    "citation": "📎  Citation Agent is adding citations...",
}
