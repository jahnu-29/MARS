import time
import re
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_urls_parallel, extract_urls_from_search
from dotenv import load_dotenv
load_dotenv()

# ── Models ────────────────────────────────────────────────────────────────────
lead_llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0, timeout=30, max_retries=2)
sub_llm  = ChatGroq(model="llama-3.1-8b-instant",    temperature=0, timeout=20, max_retries=2)


# ── State ─────────────────────────────────────────────────────────────────────
class ResearchState(TypedDict):
    topic:             str
    sub_questions:     list[str]
    search_results:    list[str]
    all_urls:          list[str]
    scraped_content:   list[dict]
    ranked_sources:    list[dict]
    research_combined: str
    report:            str
    feedback:          str
    score:             int
    confidence:        int
    confidence_breakdown: dict
    revision_count:    int
    citations:         str
    final_report:      str
    metrics:           dict


# ══════════════════════════════════════════════════════════════════════════════
# PROBLEM 3 FIX: Domain-aware planner
# Old: same 3 generic angles (history/breakthroughs/applications) for every topic
# New: planner detects the domain and picks angles that actually fit the topic
# Examples embedded in the prompt so model understands the pattern
# ══════════════════════════════════════════════════════════════════════════════
def planner_node(state: ResearchState) -> dict:
    t0 = time.time()
    print("\n[PLANNER] Building domain-aware research plan...")

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a senior research strategist. You adapt your research approach "
         "based on the domain and nature of the topic. You think like a domain expert, "
         "not a generic search engine user."),
        ("human", """Create exactly 3 short, focused search queries for this research topic.
Your queries must be domain-appropriate — not generic.

Study these examples to understand what domain-appropriate means:

Topic: Tesla (company)
Good queries:
1. Tesla financial performance 2024 2025
2. Tesla autopilot FSD competition
3. Tesla new products Cybertruck energy

Topic: Quantum Computing
Good queries:
1. quantum computing breakthroughs 2025
2. quantum error correction progress
3. quantum computing commercial applications

Topic: Climate Change
Good queries:
1. global temperature records 2024 2025
2. carbon capture technology advances
3. climate policy COP29 outcomes

Topic: COVID-19 vaccines
Good queries:
1. mRNA vaccine long-term effectiveness
2. new COVID variants vaccine response
3. vaccine distribution developing countries

Now create 3 queries for this topic:
Topic: {topic}

Rules:
- 3-6 words per query maximum
- Each query covers a DIFFERENT specific angle
- Match the domain: company topics get financials/products/competition, science topics get discoveries/methods/applications, policy topics get data/policy/impact
- No full sentences, no question marks
- Think about what a domain expert would want to know

Respond ONLY with:
1. ...
2. ...
3. ...""")
    ])

    chain = prompt | lead_llm | StrOutputParser()
    result = chain.invoke({"topic": state["topic"]})

    sub_questions = []
    for line in result.strip().splitlines():
        line = line.strip()
        if line and line[0].isdigit():
            cleaned = re.sub(r"^\d+[\.\)]\s*", "", line).strip()
            if cleaned:
                sub_questions.append(cleaned)

    if not sub_questions:
        sub_questions = [state["topic"]]

    elapsed = round(time.time() - t0, 2)
    print(f"[PLANNER] Domain-aware queries: {sub_questions} ({elapsed}s)")
    return {
        "sub_questions": sub_questions,
        "metrics": {"planner_time": elapsed}
    }


# ── Search node ───────────────────────────────────────────────────────────────
def search_node(state: ResearchState) -> dict:
    t0 = time.time()
    print("\n[SEARCH] Searching for each query...")

    all_results = []
    for i, question in enumerate(state["sub_questions"]):
        print(f"[SEARCH] Query {i+1}: {question}")
        try:
            result = web_search.invoke({"query": question})
            all_results.append(result)
        except Exception as e:
            all_results.append(f"Search failed for '{question}': {str(e)}")

    elapsed = round(time.time() - t0, 2)
    print(f"[SEARCH] Done ({elapsed}s)")
    metrics = {**state.get("metrics", {}), "search_time": elapsed}
    return {"search_results": all_results, "metrics": metrics}


# ══════════════════════════════════════════════════════════════════════════════
# PROBLEM 8 FIX: Expanded, comprehensive source tier list
# Old: ~25 domain entries, missed Nature/Science/Cell/Lancet/CERN/Oxford etc.
# New: 60+ entries across 4 tiers, explicit low-quality penalties
# ══════════════════════════════════════════════════════════════════════════════
TRUSTED_DOMAINS = {
    # ── TIER 1: Peer-reviewed / academic / government (score: 10) ────────────
    "nature.com": 10,
    "science.org": 10,
    "cell.com": 10,
    "thelancet.com": 10,
    "nejm.org": 10,           # New England Journal of Medicine
    "bmj.com": 10,            # British Medical Journal
    "arxiv.org": 10,
    "pubmed.ncbi": 10,
    "scholar.google": 10,
    "semanticscholar.org": 10,
    "nasa.gov": 10,
    "esa.int": 10,
    "nih.gov": 10,
    "cdc.gov": 10,
    "who.int": 10,
    "un.org": 10,
    "cern.ch": 10,
    "nobelprize.org": 10,
    "mit.edu": 10,
    "stanford.edu": 10,
    "harvard.edu": 10,
    "caltech.edu": 10,
    "oxford.ac.uk": 10,
    "cambridge.org": 10,
    "ethz.ch": 10,            # ETH Zurich
    "imperial.ac.uk": 10,
    "sciencedirect.com": 10,
    "springer.com": 10,
    "wiley.com": 10,
    "acs.org": 10,            # American Chemical Society
    "pnas.org": 10,           # PNAS
    "royalsociety.org": 10,
    ".gov": 9,
    ".edu": 9,
    ".ac.uk": 9,
    ".ac.in": 9,

    # ── TIER 2: Reputable news / science journalism (score: 7) ───────────────
    "reuters.com": 7,
    "apnews.com": 7,
    "bbc.com": 7,
    "theguardian.com": 7,
    "economist.com": 7,
    "ft.com": 7,
    "wsj.com": 7,
    "nytimes.com": 7,
    "washingtonpost.com": 7,
    "bloomberg.com": 7,
    "sciencedaily.com": 7,
    "newscientist.com": 7,
    "scientificamerican.com": 7,
    "theatlantic.com": 7,
    "mit.edu/news": 7,
    "phys.org": 7,
    "space.com": 7,
    "arstechnica.com": 7,

    # ── TIER 3: Tech / business / general (score: 4) ─────────────────────────
    "techcrunch.com": 4,
    "wired.com": 4,
    "forbes.com": 4,
    "businessinsider.com": 4,
    "cnbc.com": 4,
    "theregister.com": 4,
    "zdnet.com": 4,
    "venturebeat.com": 4,
    "wikipedia.org": 5,
    "britannica.com": 5,
    "investopedia.com": 4,
    "bcg.com": 4,
    "mckinsey.com": 4,
    "builtin.com": 3,
    "medium.com": 3,

    # ── TIER 4: Low quality — scored but penalized in heavy ranker ────────────
    "quora.com": 1,
    "reddit.com": 1,
    "youtube.com": 1,
    "linkedin.com": 1,
    "twitter.com": 1,
    "x.com": 1,
    "pinterest.com": 1,
    "tumblr.com": 1,
}

def get_domain_score(url: str) -> int:
    url_lower = url.lower()
    best = 2  # default for completely unknown domains
    for domain, score in TRUSTED_DOMAINS.items():
        if domain in url_lower:
            best = max(best, score)
    return best


# ── Scraper node ──────────────────────────────────────────────────────────────
def scraper_node(state: ResearchState) -> dict:
    t0 = time.time()
    print("\n[SCRAPER] Extracting and light-ranking URLs...")

    seen = set()
    unique_urls = []
    for search_result in state["search_results"]:
        for url in extract_urls_from_search(search_result):
            if url not in seen:
                seen.add(url)
                unique_urls.append(url)

    print(f"[SCRAPER] Found {len(unique_urls)} unique URLs")

    # light rank: prioritize high-trust domains before scraping
    light_ranked = sorted(unique_urls, key=get_domain_score, reverse=True)

    # try top 8
    top_8 = light_ranked[:8]
    print(f"[SCRAPER] Scraping top 8 in parallel...")
    print(f"[SCRAPER] Results:")
    scraped = scrape_urls_parallel(top_8, max_workers=5)

    successful = [s for s in scraped if s["success"]]
    failed     = [s for s in scraped if not s["success"]]

    print(f"\n[SCRAPER] Summary: {len(successful)} succeeded / {len(failed)} failed")
    if failed:
        print(f"[SCRAPER] Failed URLs:")
        for f in failed:
            print(f"  - {f['url'][:60]} → {f['fail_reason']}")

    elapsed = round(time.time() - t0, 2)
    print(f"[SCRAPER] Done ({elapsed}s)")

    metrics = {
        **state.get("metrics", {}),
        "scraper_time": elapsed,
        "urls_found": len(unique_urls),
        "urls_scraped": len(successful),
        "urls_failed": len(failed),
    }
    return {
        "all_urls": unique_urls,
        "scraped_content": scraped,
        "metrics": metrics
    }


# ══════════════════════════════════════════════════════════════════════════════
# PROBLEM 4 FIX: Ranking prints a clear, explainable breakdown per source
# Old: printed "15.0", "14.0", "10.06" with no explanation
# New: prints each factor separately so anyone can audit how the score was made
# ══════════════════════════════════════════════════════════════════════════════
def ranker_node(state: ResearchState) -> dict:
    t0 = time.time()
    print("\n[RANKER] Heavy ranking with explainable scores...")

    def heavy_score(item: dict) -> tuple[float, dict]:
        """Returns (total_score, breakdown_dict) so we can print the reasoning."""
        if not item.get("success"):
            return 0.0, {}

        url     = item.get("url", "")
        content = item.get("content", "")

        # Factor 1: Domain authority (0-10, from TRUSTED_DOMAINS)
        f_domain = get_domain_score(url)

        # Factor 2: Content richness — chars / 1000, capped at 5
        f_richness = round(min(len(content) / 1000, 5.0), 2)

        # Factor 3: Recency — year mentions in content (0-3)
        current_year = time.strftime("%Y")
        f_recency = 0
        if current_year in content:
            f_recency = 3
        elif str(int(current_year) - 1) in content:
            f_recency = 2
        elif str(int(current_year) - 2) in content:
            f_recency = 1

        # Factor 4: Low-quality domain penalty
        low_q = ["quora.com", "reddit.com", "youtube.com", "linkedin.com",
                 "twitter.com", "x.com", "pinterest.com"]
        f_penalty = -5 if any(lq in url.lower() for lq in low_q) else 0

        total = round(f_domain + f_richness + f_recency + f_penalty, 2)
        breakdown = {
            "domain": f_domain,
            "richness": f_richness,
            "recency": f_recency,
            "penalty": f_penalty,
            "total": total,
        }
        return total, breakdown

    # score everything
    scored = []
    for item in state["scraped_content"]:
        total, breakdown = heavy_score(item)
        item["rank_score"]     = total
        item["rank_breakdown"] = breakdown
        scored.append(item)

    scored.sort(key=lambda x: x["rank_score"], reverse=True)
    top_3 = [s for s in scored if s.get("success")][:3]

    # PROBLEM 4 FIX: print the full breakdown so scores are auditable
    print(f"\n[RANKER] Top sources (score = domain + richness + recency + penalty):")
    for i, s in enumerate(top_3):
        b = s.get("rank_breakdown", {})
        print(
            f"  {i+1}. Score {s['rank_score']:5.2f} | "
            f"domain={b.get('domain',0)} + "
            f"richness={b.get('richness',0)} + "
            f"recency={b.get('recency',0)} + "
            f"penalty={b.get('penalty',0)}"
        )
        print(f"     URL: {s['url'][:70]}")

    # build research corpus
    parts = []
    for i, source in enumerate(top_3):
        b = source.get("rank_breakdown", {})
        parts.append(
            f"SOURCE {i+1} "
            f"[credibility: {source['rank_score']} = "
            f"domain:{b.get('domain',0)} + richness:{b.get('richness',0)} + "
            f"recency:{b.get('recency',0)}]\n"
            f"URL: {source['url']}\n"
            f"{source['content']}\n"
        )

    search_summary = "\n\n".join(state["search_results"])
    sep = "=" * 60
    research_combined = (
        f"SEARCH RESULTS ({len(state['sub_questions'])} domain-targeted queries):\n"
        f"{search_summary}\n\n{sep}\n"
        f"SCRAPED CONTENT (top 3 by domain authority + content richness + recency):\n"
        f"{sep}\n"
        + "\n\n".join(parts) if parts else "No content scraped."
    )

    elapsed = round(time.time() - t0, 2)
    print(f"\n[RANKER] Done. Research corpus: {len(research_combined)} chars ({elapsed}s)")
    metrics = {**state.get("metrics", {}), "ranker_time": elapsed, "sources_used": len(top_3)}
    return {
        "ranked_sources": top_3,
        "research_combined": research_combined,
        "metrics": metrics
    }


# ══════════════════════════════════════════════════════════════════════════════
# PROBLEM 5 FIX: Writer prompt explicitly bans generic openers
# Old: "This report aims to provide..." / "The advancement of X has been..."
# New: first sentence must contain a specific fact, year, or statistic
# Also: writer must use "According to [Source Name] (year)..." attribution
# ══════════════════════════════════════════════════════════════════════════════
def writer_node(state: ResearchState) -> dict:
    t0 = time.time()
    revision = state.get("revision_count", 0)
    print(f"\n[WRITER] Drafting report (revision {revision})...")

    feedback_section = ""
    if revision > 0 and state.get("feedback"):
        feedback_section = (
            f"\nPrevious Critic Feedback — address ALL of these in this revision:\n"
            f"{state['feedback']}\n"
        )

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are an expert research writer and journalist. "
         "You write like a senior correspondent for Nature or The Economist — "
         "specific, factual, densely informative. "
         "You never write vague, generic, or filler sentences. "
         "Every sentence either states a specific fact, cites a source, or draws a concrete conclusion."),
        ("human", """Write a detailed, long-form research report on the topic below.

Topic: {topic}
{feedback_section}
Research Gathered:
{research}

STRUCTURE:
- Introduction (150+ words)
- Key Findings (minimum 3 points, each 200-300 words)
- Conclusion (150+ words)
- Sources (all URLs as: Source Name - URL)

CRITICAL WRITING RULES — violating these will cause rejection:

1. OPENING SENTENCE RULE: Your very first sentence must contain a specific fact,
   statistic, date, or named entity from the research.
   BANNED openers (never write these):
   - "This report aims to provide..."
   - "The advancement of X has been..."
   - "In recent years, X has become..."
   - "X is a rapidly evolving field..."
   - "This paper examines..."
   GOOD opener example: "In May 2026, Stanford researchers demonstrated a
   room-temperature quantum device using twisted light, potentially eliminating
   the need for expensive cooling systems that currently cost $10,000 per unit."

2. ATTRIBUTION RULE: Every major claim must be attributed using this exact format:
   "According to [Source Name] ([year]), ..."
   Not just [1] or [2] — use the actual source name in the sentence.

3. NO INVENTION RULE: Only include facts present in the research provided.
   If a specific number is not in the research, do not include it.
   If uncertain, write "the research does not specify the exact figure."

4. SPECIFICITY RULE: Replace every vague phrase with a specific one:
   VAGUE: "significant advancements have been made"
   SPECIFIC: "three separate research groups achieved fault-tolerant qubit
   error rates below 1% in 2025, according to ScienceDaily"

5. DENSITY RULE: Every paragraph must contain at least 2 specific facts.
   No paragraph may consist only of general statements.""")
    ])

    chain = prompt | lead_llm | StrOutputParser()
    report = chain.invoke({
        "topic": state["topic"],
        "research": state["research_combined"],
        "feedback_section": feedback_section,
    })

    elapsed = round(time.time() - t0, 2)
    print(f"[WRITER] Report drafted ({len(report)} chars, {elapsed}s)")
    metrics = {**state.get("metrics", {}), f"writer_time_r{revision}": elapsed}
    return {
        "report": report,
        "revision_count": revision + 1,
        "metrics": metrics
    }


# ══════════════════════════════════════════════════════════════════════════════
# PROBLEM 6 FIX: Harsher critic that checks factual grounding
# Old: always gave 7/10 regardless of quality
# New: explicitly told to never give above 6 unless every paragraph has
#      multiple cited facts, and to flag generic writing as a hard failure
# ══════════════════════════════════════════════════════════════════════════════
def critic_node(state: ResearchState) -> dict:
    t0 = time.time()
    print(f"\n[CRITIC] Peer-reviewing for factual grounding (strict mode)...")

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are an extremely rigorous peer reviewer for a top scientific journal. "
         "You are known for being the strictest reviewer on the editorial board. "
         "You reject papers that are vague, generic, or unsupported. "
         "You believe that a mediocre report that looks good is worse than "
         "a harsh but honest review."),
        ("human", """Peer-review this research report with maximum rigor.

Report:
{report}

Research Sources Available:
{research_snippet}

SCORING RULES — follow these strictly:
- Score 9-10: Every single paragraph has 2+ specific cited facts. Zero generic statements. All claims traceable to sources.
- Score 7-8: Most paragraphs have specific facts. 1-2 generic statements. Minor unsupported claims.
- Score 5-6: Several paragraphs are vague or generic. Some claims not in the research. Attribution is inconsistent.
- Score 3-4: Report is mostly generic. Many claims unsupported. Could have been written without the research.
- Score 1-2: Report is essentially hallucinated. Research was ignored.

NEVER give above 6 unless EVERY paragraph contains multiple specific, cited facts.
NEVER give above 8 unless there are ZERO generic filler sentences.

Check specifically for:
1. HALLUCINATION: Any fact, statistic, or name NOT found in the research provided above → flag it
2. GENERIC WRITING: Sentences like "significant advancements have been made" with no specifics → flag it
3. MISSING ATTRIBUTION: Claims without "According to [Source]..." → flag them
4. VAGUE OPENERS: "This report aims to..." or "In recent years..." → automatic -1 point
5. CONTRADICTIONS: Does the report contradict itself or its sources?

Respond in this EXACT format:
Score: X/10
Hallucinations Detected:
- ... (specific claim that is NOT in the research, or write "None detected")
Generic Writing Detected:
- ... (vague sentences found, or write "None detected")
Strengths:
- ...
Areas to Improve:
- ...
One line verdict:
...""")
    ])

    research_snippet = state["research_combined"][:4000]

    chain = prompt | sub_llm | StrOutputParser()
    feedback = chain.invoke({
        "report": state["report"],
        "research_snippet": research_snippet
    })

    match = re.search(r"Score:\s*(\d{1,2})\s*/\s*10", feedback)
    score = int(match.group(1)) if match else 0

    elapsed = round(time.time() - t0, 2)
    print(f"[CRITIC] Score: {score}/10 ({elapsed}s)")
    metrics = {**state.get("metrics", {}), "critic_time": elapsed}
    return {"feedback": feedback, "score": score, "metrics": metrics}


# ══════════════════════════════════════════════════════════════════════════════
# PROBLEM 1 FIX: Real confidence score formula
# Old: domain_factor*50 + richness*30 + critic*20 (heuristic, not meaningful)
# New: follows ChatGPT's recommended formula:
#   0.35 * source credibility
#   0.25 * topic relevance (keyword overlap)
#   0.20 * scraping success rate
#   0.20 * critic score
# ══════════════════════════════════════════════════════════════════════════════
def compute_confidence(state: ResearchState) -> tuple[int, dict]:
    ranked    = state.get("ranked_sources", [])
    metrics   = state.get("metrics", {})
    topic     = state.get("topic", "").lower()
    critic_score = state.get("score", 0)

    # ── Factor 1: Source credibility (35%) ───────────────────────────────────
    if ranked:
        avg_domain = sum(get_domain_score(s.get("url", "")) for s in ranked) / len(ranked)
        credibility = avg_domain / 10.0
    else:
        credibility = 0.0

    # ── Factor 2: Topic relevance — keyword overlap (25%) ────────────────────
    topic_words = set(re.findall(r'\b\w{4,}\b', topic))
    if topic_words and ranked:
        overlap_scores = []
        for source in ranked:
            content_lower = source.get("content", "").lower()
            hits = sum(1 for word in topic_words if word in content_lower)
            overlap_scores.append(hits / len(topic_words))
        relevance = min(sum(overlap_scores) / len(overlap_scores), 1.0)
    else:
        relevance = 0.0

    # ── Factor 3: Scraping success rate (20%) ────────────────────────────────
    urls_found   = metrics.get("urls_found", 0)
    urls_scraped = metrics.get("urls_scraped", 0)
    if urls_found > 0:
        success_rate = min(urls_scraped / max(urls_found, 8), 1.0)
    else:
        success_rate = 0.0

    # ── Factor 4: Critic score (20%) ─────────────────────────────────────────
    critic_factor = critic_score / 10.0

    confidence_raw = (
        0.35 * credibility   +
        0.25 * relevance     +
        0.20 * success_rate  +
        0.20 * critic_factor
    )
    confidence = int(round(confidence_raw * 100))
    breakdown = {
        "source_credibility": round(0.35 * credibility * 100, 1),
        "topic_relevance": round(0.25 * relevance * 100, 1),
        "scraping_success": round(0.20 * success_rate * 100, 1),
        "critic_score": round(0.20 * critic_factor * 100, 1),
    }

    print(f"[CONFIDENCE] Breakdown:")
    print(f"  Source credibility  (35%): {round(credibility*100)}%  → {breakdown['source_credibility']} pts")
    print(f"  Topic relevance     (25%): {round(relevance*100)}%  → {breakdown['topic_relevance']} pts")
    print(f"  Scraping success    (20%): {round(success_rate*100)}%  → {breakdown['scraping_success']} pts")
    print(f"  Critic score        (20%): {round(critic_factor*100)}%  → {breakdown['critic_score']} pts")
    print(f"  TOTAL CONFIDENCE         : {confidence}%")

    return confidence, breakdown


# ── Citation node ─────────────────────────────────────────────────────────────
def citation_node(state: ResearchState) -> dict:
    t0 = time.time()
    print("\n[CITATION] Adding inline citations...")

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a citation specialist. Add proper inline citations to research reports."),
        ("human", """Add inline citations to the report below.

Report:
{report}

Available Sources (pre-numbered, deduplicated):
{urls}

Rules:
- Add [N] immediately after each factual claim
- Each URL has ONE fixed number — never reuse or duplicate numbers
- Replace any existing Sources/References section with a clean "References" section at the end
- Format references as: [N] Source Name - URL
- Do not change report content, only add [N] markers and update references""")
    ])

    seen_urls = set()
    all_urls  = []

    for s in state.get("ranked_sources", []):
        url = s.get("url", "")
        if s.get("success") and url and url not in seen_urls:
            seen_urls.add(url)
            all_urls.append(url)

    for search_result in state.get("search_results", []):
        for url in extract_urls_from_search(search_result):
            if url not in seen_urls:
                seen_urls.add(url)
                all_urls.append(url)

    urls_formatted = "\n".join([f"[{i+1}] {url}" for i, url in enumerate(all_urls)])

    chain = prompt | lead_llm | StrOutputParser()
    cited_report = chain.invoke({
        "report": state["report"],
        "urls": urls_formatted if urls_formatted else "No URLs available."
    })

    confidence, confidence_breakdown = compute_confidence(state)

    elapsed = round(time.time() - t0, 2)
    print(f"[CITATION] Done. {len(all_urls)} unique sources ({elapsed}s)")

    metrics = {**state.get("metrics", {}), "citation_time": elapsed}
    return {
        "citations": cited_report,
        "final_report": cited_report,
        "confidence": confidence,
        "confidence_breakdown": confidence_breakdown,
        "metrics": metrics
    }


# ── Conditional edge ──────────────────────────────────────────────────────────
def should_revise(state: ResearchState) -> str:
    score          = state.get("score", 0)
    revision_count = state.get("revision_count", 0)
    if score < 7 and revision_count < 2:
        print(f"[ROUTER] Score {score}/10 < 7 → revising (attempt {revision_count + 1}/2)")
        return "revise"
    else:
        print(f"[ROUTER] Score {score}/10 → proceeding to citations")
        return "cite"


# ── Metrics printer ───────────────────────────────────────────────────────────
def print_metrics(result: dict):
    m            = result.get("metrics", {})
    urls_found   = m.get("urls_found", 0)
    urls_scraped = m.get("urls_scraped", 0)
    urls_failed  = m.get("urls_failed", 0)
    sources_used = m.get("sources_used", 0)
    confidence   = result.get("confidence", 0)
    score        = result.get("score", 0)
    revisions    = result.get("revision_count", 0)
    total        = round(sum(v for k, v in m.items() if k.endswith("_time")), 2)

    print(f"""
╔══════════════════════════════════════════╗
║          MARS RESEARCH METRICS           ║
╠══════════════════════════════════════════╣
║  Sources Found        : {urls_found:<16} ║
║  Sources Scraped ✓    : {urls_scraped:<16} ║
║  Sources Failed ✗     : {urls_failed:<16} ║
║  Sources Used         : {sources_used:<16} ║
║  Critic Score         : {str(score)+'/10':<16} ║
║  Confidence Score     : {str(confidence)+'%':<16} ║
║  Revisions            : {revisions:<16} ║
╠══════════════════════════════════════════╣
║  Planning             : {str(m.get('planner_time','?'))+'s':<16} ║
║  Searching            : {str(m.get('search_time','?'))+'s':<16} ║
║  Scraping             : {str(m.get('scraper_time','?'))+'s':<16} ║
║  Ranking              : {str(m.get('ranker_time','?'))+'s':<16} ║
║  Writing              : {str(m.get('writer_time_r0','?'))+'s':<16} ║
║  Critiquing           : {str(m.get('critic_time','?'))+'s':<16} ║
║  Citations            : {str(m.get('citation_time','?'))+'s':<16} ║
║  Total                : {str(total)+'s':<16} ║
╚══════════════════════════════════════════╝""")


# ── Build graph ───────────────────────────────────────────────────────────────
def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner",  planner_node)
    graph.add_node("search",   search_node)
    graph.add_node("scraper",  scraper_node)
    graph.add_node("ranker",   ranker_node)
    graph.add_node("writer",   writer_node)
    graph.add_node("critic",   critic_node)
    graph.add_node("citation", citation_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "search")
    graph.add_edge("search",  "scraper")
    graph.add_edge("scraper", "ranker")
    graph.add_edge("ranker",  "writer")
    graph.add_edge("writer",  "critic")

    graph.add_conditional_edges(
        "critic",
        should_revise,
        {"revise": "writer", "cite": "citation"}
    )

    graph.add_edge("citation", END)
    return graph.compile()


research_graph = build_graph()