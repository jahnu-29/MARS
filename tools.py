# ── Standard library ──────────────────────────────────────────────────────────
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# ── Third party ───────────────────────────────────────────────────────────────
import requests
import trafilatura
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.tools import tool
from tavily import TavilyClient

load_dotenv()

# ── Constants ─────────────────────────────────────────────────────────────────
MAX_CONTENT_LENGTH = 5000   # suggestion 4: no more hardcoded [:5000] scattered everywhere
MAX_RETRIES        = 2      # suggestion 3: configurable retry count
INITIAL_BACKOFF    = 2      # suggestion 3: configurable backoff base (seconds)

# ── Single shared session ─────────────────────────────────────────────────────
# suggestion 2: reuse one requests.Session for persistent TCP connections
# and slightly faster repeated requests
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
})

# ── Tavily client ─────────────────────────────────────────────────────────────
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# ── Domains/extensions to skip before even trying ────────────────────────────
SKIP_DOMAINS = [
    "youtube.com", "youtu.be",        # video
    "linkedin.com",                    # login wall
    "twitter.com", "x.com",           # login wall
    "facebook.com", "instagram.com",  # login wall
    "tiktok.com",                      # video
    "pinterest.com",                   # images
]

# suggestion 5: also skip binary/non-text file extensions
SKIP_EXTENSIONS = [".pdf", ".zip", ".mp4", ".docx", ".pptx", ".xls", ".xlsx"]

def should_skip(url: str) -> tuple[bool, str]:
    """Return (True, reason) if URL should be skipped before scraping."""
    url_lower = url.lower()
    for domain in SKIP_DOMAINS:
        if domain in url_lower:
            return True, f"Skipped ({domain} — no scrapeable text content)"
    for ext in SKIP_EXTENSIONS:
        if url_lower.endswith(ext) or f"{ext}?" in url_lower:
            return True, f"Skipped (binary file type: {ext})"
    return False, ""


# ── Core scraper (single URL, with retry) ────────────────────────────────────
def scrape_single(url: str) -> dict:
    """
    Scrape a single URL.
    Returns: {url, content, success, fail_reason, attempts}

    Strategy:
      1. Pre-flight skip check
      2. Try trafilatura (best for article extraction)
      3. Fall back to BeautifulSoup
      4. Retry on transient failures (timeout, connection error, 5xx)
         up to MAX_RETRIES times with exponential backoff
    """
    skip, reason = should_skip(url)
    if skip:
        return {"url": url, "content": "", "success": False,
                "fail_reason": reason, "attempts": 0}

    last_fail_reason = "Unknown error"

    for attempt in range(MAX_RETRIES + 1):
        if attempt > 0:
            backoff = INITIAL_BACKOFF ** attempt   # 2s, 4s
            time.sleep(backoff)
            print(f"    ↺ Retry {attempt}/{MAX_RETRIES} ({backoff}s backoff)...")

        try:
            # ── Attempt A: trafilatura ────────────────────────────────────────
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                text = trafilatura.extract(
                    downloaded,
                    include_comments=False,
                    include_tables=True,
                    no_fallback=False,
                )
                if text and len(text.strip()) > 100:
                    return {
                        "url": url,
                        "content": text[:MAX_CONTENT_LENGTH],
                        "success": True,
                        "fail_reason": None,
                        "attempts": attempt + 1,
                    }
                traf_fail = "JavaScript-rendered (trafilatura got no text)"
            else:
                traf_fail = "trafilatura could not fetch URL"

            # ── Attempt B: requests + BeautifulSoup fallback ──────────────────
            resp = session.get(url, timeout=10)

            # 4xx — don't retry, won't change
            if resp.status_code == 403:
                return {"url": url, "content": "", "success": False,
                        "fail_reason": "403 Forbidden (bot protection / Cloudflare)",
                        "attempts": attempt + 1}
            if resp.status_code == 401:
                return {"url": url, "content": "", "success": False,
                        "fail_reason": "401 Unauthorized (login required)",
                        "attempts": attempt + 1}
            if resp.status_code == 404:
                return {"url": url, "content": "", "success": False,
                        "fail_reason": "404 Not Found",
                        "attempts": attempt + 1}

            # 5xx — retry (server might recover)
            if resp.status_code >= 500:
                last_fail_reason = f"{resp.status_code} Server Error"
                continue

            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            content = soup.get_text(separator=" ", strip=True)[:MAX_CONTENT_LENGTH]

            if len(content.strip()) < 100:
                last_fail_reason = f"Empty content after parsing ({traf_fail})"
                continue  # retry — might be transient

            return {"url": url, "content": content, "success": True,
                    "fail_reason": None, "attempts": attempt + 1}

        except requests.exceptions.Timeout:
            last_fail_reason = "Timeout (>10s)"
            continue
        except requests.exceptions.ConnectionError:
            last_fail_reason = "Connection Error (DNS or network)"
            continue
        except requests.exceptions.SSLError:
            # SSL errors won't resolve on retry
            return {"url": url, "content": "", "success": False,
                    "fail_reason": "SSL Certificate Error",
                    "attempts": attempt + 1}
        except Exception as e:
            last_fail_reason = f"Unexpected error: {str(e)[:100]}"
            continue

    # all retries exhausted
    return {"url": url, "content": "", "success": False,
            "fail_reason": f"{last_fail_reason} (failed after {MAX_RETRIES + 1} attempts)",
            "attempts": MAX_RETRIES + 1}


# ── Parallel scraper ──────────────────────────────────────────────────────────
def scrape_urls_parallel(urls: list[str], max_workers: int = 5) -> list[dict]:
    """
    Scrape multiple URLs in parallel.
    - Deduplicates URLs before scraping
    - Preserves original input order in results
    - suggestion 6: caps workers at min(max_workers, len(urls))
      so we never spin up more threads than there are URLs
    """
    # deduplicate while preserving order
    urls = list(dict.fromkeys(urls))

    # suggestion 6: no point having 5 workers for 2 URLs
    workers = min(max_workers, len(urls))

    # index-keyed so we can restore original order after as_completed
    results_by_index: dict[int, dict] = {}

    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_index = {
            executor.submit(scrape_single, url): i
            for i, url in enumerate(urls)
        }
        for future in as_completed(future_to_index):
            idx    = future_to_index[future]
            result = future.result()
            results_by_index[idx] = result

            if not result["success"]:
                attempts = result.get("attempts", 1)
                print(f"  ✗ FAILED  [{idx+1}] {result['url'][:55]}")
                print(f"    Reason : {result['fail_reason']}")
                if attempts > 1:
                    print(f"    Tried  : {attempts} attempts")
            else:
                attempts   = result.get("attempts", 1)
                retry_note = f" (needed {attempts} attempts)" if attempts > 1 else ""
                print(f"  ✓ OK      [{idx+1}] {result['url'][:55]} "
                      f"({len(result['content'])} chars){retry_note}")

    # restore original input order
    return [results_by_index[i] for i in sorted(results_by_index.keys())]


# ── Single URL tool (for agent use) ──────────────────────────────────────────
@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    result = scrape_single(url)
    if result["success"]:
        return result["content"]
    return f"Could not scrape URL: {result['fail_reason']}"


# ── Web search tool ───────────────────────────────────────────────────────────
@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information. Returns Titles, URLs, and snippets."""
    results = tavily.search(query=query, max_results=5)
    out = []
    for r in results["results"]:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )
    return "\n----\n".join(out)


# ── URL extractor ─────────────────────────────────────────────────────────────
def extract_urls_from_search(search_text: str) -> list[str]:
    """Extract URLs programmatically from formatted search results."""
    urls = []
    for line in search_text.splitlines():
        line = line.strip()
        if line.startswith("URL:"):
            url = line.replace("URL:", "").strip()
            if url.startswith("http"):
                urls.append(url)
    return urls