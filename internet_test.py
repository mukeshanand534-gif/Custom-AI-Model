
import ollama
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from ddgs import DDGS
from html.parser import HTMLParser
import trafilatura
import html
import re
import io
from contextlib import redirect_stdout


# =========================================================
# CONFIGURATION
# =========================================================

OLLAMA_MODEL = "qwen2.5:3b"
MAX_ARTICLE_AGE_HOURS = 24


# =========================================================
# DATE HELPERS
# =========================================================

def parse_iso_date(value):
    """Safely parse an ISO date and return UTC datetime."""

    try:
        if not value:
            return None

        date = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)

        return date.astimezone(timezone.utc)

    except (ValueError, TypeError, AttributeError):
        return None


def is_recent(date):
    """Check whether a publication date is within the last 24 hours."""

    if not date:
        return False

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=MAX_ARTICLE_AGE_HOURS)

    return cutoff <= date <= now + timedelta(hours=1)


# =========================================================
# OFFICIAL PRESIDENT OF INDIA SOURCE
# =========================================================

def official_source_lookup(query: str) -> str:

    q = query.lower()

    if "president" not in q or "india" not in q:
        return ""

    url = "https://www.presidentofindia.gov.in/Profile"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            page = response.read().decode(
                "utf-8", errors="replace"
            )

        content = trafilatura.extract(page) or ""

        if content:
            print(
                "[DEBUG - Official President of India source retrieved]"
            )

            return (
                "Source: Official President of India website\n"
                f"URL: {url}\n"
                f"Content:\n{content[:5000]}"
            )

        print("[DEBUG - Official President page had no extractable text]")

    except Exception as e:
        print(f"[DEBUG - Official President source error: {e}]")

    return ""


# =========================================================
# ISRO HTML TABLE PARSER
# =========================================================

class ISROTableParser(HTMLParser):

    def __init__(self):
        super().__init__()

        self.rows = []
        self.current_row = []
        self.current_cell = []
        self.in_cell = False

    def handle_starttag(self, tag, attrs):

        if tag == "tr":
            self.current_row = []

        elif tag in ("td", "th"):
            self.in_cell = True
            self.current_cell = []

    def handle_data(self, data):

        if self.in_cell:
            text = data.strip()

            if text:
                self.current_cell.append(text)

    def handle_endtag(self, tag):

        if tag in ("td", "th") and self.in_cell:

            cell = " ".join(self.current_cell)

            self.current_row.append(cell)
            self.in_cell = False

        elif tag == "tr" and self.current_row:

            self.rows.append(self.current_row)


# =========================================================
# OFFICIAL ISRO SOURCE
# =========================================================


def isro_official_lookup(query: str) -> str:
    """Retrieve ISRO's official recorded launch history."""

    q = query.lower()

    if "isro" not in q:
        return ""

    url = "https://www.isro.gov.in/LaunchMissions.html"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=15) as response:
            page = response.read().decode("utf-8", errors="replace")

        parser = ISROTableParser()
        parser.feed(page)

        rows = parser.rows

        if not rows:
            print("[DEBUG - ISRO page returned no table rows]")
            return ""

                # Find the ISRO table header row.
        header_index = None

        for i, row in enumerate(rows):
            header_text = " ".join(row).lower()

            if "launch date" in header_text and "name" in header_text:
                header_index = i
                break

        if header_index is None:
            print("[DEBUG - Could not identify ISRO launch table headers]")
            return ""

        headers = [
            cell.lower().replace("⇅", "").strip()
            for cell in rows[header_index]
        ]

        date_index = headers.index("launch date")
        mission_index = headers.index("name")
        remarks_index = headers.index("remarks")

        date_index = next(
            (i for i, h in enumerate(headers) if "launch date" in h),
            None
        )

        mission_index = next(
            (i for i, h in enumerate(headers) if "name" in h),
            None
        )

        remarks_index = next(
            (i for i, h in enumerate(headers) if "remark" in h),
            None
        )

        if date_index is None or mission_index is None:
            print("[DEBUG - Required ISRO table columns not found]")
            return ""

        # Extract a requested year, if the user specified one.
        year_match = re.search(r"\b(20\d{2})\b", q)
        requested_year = year_match.group(1) if year_match else None

        recorded_launches = []

        for row in rows[header_index + 1:]:

            if len(row) <= max(date_index, mission_index):
                continue

            launch_date = row[date_index].strip()
            mission = row[mission_index].strip()

            if not launch_date or not mission:
                continue

            # Keep only entries with an explicitly recorded year.
            date_year = re.search(r"\b(20\d{2})\b", launch_date)

            if not date_year:
                continue

            if requested_year and date_year.group(1) != requested_year:
                continue

            remarks = ""

            if remarks_index is not None and len(row) > remarks_index:
                remarks = row[remarks_index].strip()

            remark_lower = remarks.lower()

            if any(word in remark_lower for word in [
                "failed",
                "failure",
                "unsuccessful",
                "partially successful"
            ]):
                status = "Recorded launch attempt - outcome/remarks indicate an issue"
            else:
                status = "Launch recorded in ISRO's historical launch table"

            recorded_launches.append(
                f"Mission: {mission}\n"
                f"Launch date: {launch_date}\n"
                f"Status: {status}\n"
                f"Official remarks: {remarks or 'Not specified'}"
            )

        if not recorded_launches:
            print("[DEBUG - No matching recorded ISRO launches found]")
            return (
                f"Official ISRO launch history was checked: {url}\n"
                f"No matching launch records were found"
                f"{' for ' + requested_year if requested_year else ''}."
            )

        print(
            f"[DEBUG - ISRO recorded launch entries found: "
            f"{len(recorded_launches)}]"
        )

        return (
            "SOURCE: Official ISRO Launch Missions page\n"
            f"URL: {url}\n\n"
            "IMPORTANT STATUS RULES:\n"
            "- These entries are historical launch records, not future schedules.\n"
            "- A recorded launch date means a launch attempt is listed.\n"
            "- Use official remarks to describe the outcome; do not assume success.\n"
            "- This page alone does not establish future scheduled or planned missions.\n"
            "- Scheduled and planned missions require separate official evidence.\n\n"
            "RECORDED ISRO LAUNCHES:\n\n"
            + "\n\n---\n\n".join(recorded_launches)
        )

    except Exception as e:
        print(f"[DEBUG - Official ISRO lookup error: {e}]")
        return ""



# =========================================================
# DUCKDUCKGO / BING NEWS SEARCH
# =========================================================

def ddgs_news_search(query: str, max_results: int = 5) -> str:

    try:
        today = datetime.now().strftime("%B %d, %Y")

        search_query = f"{query} {today}"

        results = DDGS().news(
            search_query,
            region="wt-wt",
            timelimit="d",
            max_results=max_results,
            backend="bing"
        )

        if not results:
            print("[DEBUG - DDGS News returned no results]")
            return ""

        articles = []

        for item in results:

            raw_date = item.get("date", "")

            published = parse_iso_date(raw_date)

            if not published or not is_recent(published):

                print(
                    f"[DEBUG - Skipping stale/invalid article: "
                    f"{item.get('title', '')} | Date: {raw_date}]"
                )

                continue

            title = item.get("title", "").strip()
            url = item.get("url", "").strip()

            if not title or not url:
                continue

            articles.append(
                f"Title: {title}\n"
                f"Date: {published.isoformat()}\n"
                f"Source: {item.get('source', 'Unknown')}\n"
                f"URL: {url}\n"
                f"Content: {item.get('body', '')}"
            )

        print(
            f"[DEBUG - DDGS News retrieved "
            f"{len(articles)} recent articles]"
        )

        return "\n\n---\n\n".join(articles)

    except Exception as e:

        print(f"[DEBUG - DDGS News Error: {e}]")

        return ""


# =========================================================
# GOOGLE NEWS RSS FALLBACK
# =========================================================

def google_news_fallback(query: str, max_results: int = 5) -> str:

    """Retrieve recent Google News RSS articles."""

    q = query.lower()

    generic_news_phrases = [
        "latest news today",
        "what is the latest news",
        "latest news",
        "top news today",
        "today's news",
        "todays news"
    ]

    if any(phrase in q for phrase in generic_news_phrases):
        query  = "India breaking news today"

    encoded_query = urllib.parse.quote(query + " when:1d")
    url = (
        "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:

        with urllib.request.urlopen(request, timeout=10) as response:
            xml_data = response.read()

        root = ET.fromstring(xml_data)

        items = root.findall(".//item")[:max_results]

        if not items:
            return ""

        articles = []

        for item in items:

            title = item.findtext("title", "No Title")
            if any(word in title.lower() for word in [
                "live tv",
                "live streaming",
                "print campaign",
                "advertisement",
                "latest news",
"breaking news alerts",
"the latest news on",
"news headlines for school",
"school assembly"
            ]):
                continue
            pub_date = item.findtext("pubDate", "")
            link = item.findtext("link", "")

            try:
                published = parsedate_to_datetime(pub_date)

                if published.tzinfo is None:
                    published = published.replace(
                        tzinfo=timezone.utc
                    )

                published = published.astimezone(timezone.utc)

            except (ValueError, TypeError, AttributeError):

                print(
                    f"[DEBUG - Skipping invalid RSS date: {pub_date}]"
                )

                continue

            if not is_recent(published):
                continue

            description = item.findtext("description", "")

            description = html.unescape(description)

            description = re.sub(
                r"<[^>]+>", " ", description
            )

            description = re.sub(
                r"\s+", " ", description
            ).strip()

            source_element = item.find("source")

            source = (
                source_element.text
                if source_element is not None
                else "Unknown source"
            )

            body = description[:1500] if description else (
                "No article description available."
            )

            print(
                f"[DEBUG - RSS Source: {title} | "
                f"Description: {len(body)} chars]"
            )

            articles.append(
                f"Title: {title}\n"
                f"Published: {published.isoformat()}\n"
                f"Source: {source}\n"
                f"URL: {link}\n"
                f"Content: {body}"
            )

        print(
            f"[DEBUG - Google News RSS retrieved "
            f"{len(articles)} recent articles]"
        )

        return "\n\n---\n\n".join(articles)

    except Exception as e:

        print(f"[DEBUG - Google News RSS Error: {e}]")

        return ""


# =========================================================
# SEARCH ROUTING
# =========================================================

def search_and_read_web(query: str) -> str:

    """Search the internet for current information."""

    print(
        f"\n[DEBUG - Searching web for: '{query}']"
    )

    news_data = ""
    web_context = ""

    official_data = official_source_lookup(query)
    isro_data = isro_official_lookup(query)

    if official_data:
        print("[DEBUG - Official President source found]")

    if isro_data:

        print("[DEBUG - Official ISRO source found]")
        print("[DEBUG - ISRO DATA PREVIEW]")
        print(isro_data[:2500])

    q = query.lower()

    # Identify news-related questions.
    news_keywords = [
        "news",
        "headlines",
        "breaking",
        "top stories",
        "latest stories",
        "news stories",
        "major stories"
    ]

    is_news_query = any(
        word in q for word in news_keywords
    )

    # -----------------------------------------------------
    # NEWS SEARCH
    # -----------------------------------------------------

    if is_news_query:

        print("[DEBUG - Using dedicated news search]")

        news_data = ddgs_news_search(query)

        if news_data:

            print("[DEBUG - Dedicated news search succeeded]")
            print("[DEBUG - NEWS DATA PREVIEW]")
            print(news_data[:3000])

        else:

            print(
                "[DEBUG - Bing News empty. "
                "Trying Google News RSS fallback...]"
            )

            news_data = google_news_fallback(query)

        return "\n---\n".join(
            part for part in [
                official_data,
                isro_data,
                news_data
            ] if part
        )

    # -----------------------------------------------------
    # NORMAL WEB SEARCH
    # -----------------------------------------------------

    results = []

    try:

        results = list(
            DDGS().text(
                query,
                region="in-en",
                max_results=5
            )
        )

    except Exception as e:

        print(f"[DEBUG - DDGS Web Search Error: {e}]")

    if not results:

        print("[DEBUG - DDGS returned no webpage results]")

        return "\n---\n".join(
            part for part in [
                official_data,
                isro_data
            ] if part
        )

    # -----------------------------------------------------
    # EXTRACT WEBPAGE CONTENT
    # -----------------------------------------------------

    compiled_context = []

    for item in results:

        url = item.get("href", "")

        title = item.get(
            "title", "Unknown source"
        )

        snippet = item.get("body", "")

        if not url:
            continue

        try:

            downloaded = trafilatura.fetch_url(url)

            clean_text = (
                trafilatura.extract(downloaded)
                if downloaded else ""
            )

        except Exception as e:

            print(
                f"[DEBUG - Page extraction error: {e}]"
            )

            clean_text = ""

        content = (
            clean_text[:3000]
            if clean_text else snippet
        )

        print(
            f"[DEBUG - Source: {title} | "
            f"Preview: {content[:120]}...]"
        )

        compiled_context.append(
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Content: {content}"
        )

    web_context = "\n---\n".join(compiled_context)

    return "\n---\n".join(
        part for part in [
            official_data,
            isro_data,
            web_context
        ] if part
    )


# =========================================================
# LOCAL AI RESPONSE
# =========================================================

def ask_ai(
    user_prompt: str,
    model_name: str = OLLAMA_MODEL
):

    today = datetime.now().strftime("%B %d, %Y")

    system_prompt = f"""
Today's date is {today}.

You are JARVIS, a helpful and accurate personal AI assistant.

You receive internet search results from Python before generating
your answer. Ollama and Qwen run locally.

GENERAL ACCURACY:
- Answer using facts supported by retrieved search results.
- Do not invent facts, dates, numbers, or events.
- Do not use outdated model knowledge as if it were current.
- Distinguish publication dates from actual event dates.
- If evidence is insufficient, say so clearly.
- When relevant, provide source names and URLs.

NEWS:
- For current-news questions, use the retrieved recent articles.
- Identify up to three relevant stories when requested.
- Summarize each story accurately.
- Include the publisher, publication date, and source URL.
- Do not claim that stories are objectively the top-ranked stories
  unless the sources establish a ranking.
- Do not treat old articles as today's news.
- If fewer than three reliable stories are available, provide
  only the number that can be verified.

ISRO MISSIONS:
- Include only missions operated or led by ISRO.
- Check actual launch dates in the official ISRO launch history.
- Separate completed launches from upcoming missions.
- A planned target date does not prove a completed launch.
- Do not classify historical missions as current-year missions.
- Do not duplicate missions across categories.
- If the evidence is insufficient, say so.

YEAR-BASED CLASSIFICATION:
When a specific year is requested, distinguish:
1. Missions launched or completed during that year.
2. Missions explicitly scheduled or targeted for that year.
3. Historical missions from earlier years.

PRESIDENT OF INDIA:
- Prefer the official President of India website when available.
- Use the retrieved official information for current office-holder
  questions.

RESPONSE STYLE:
- Be concise, clear, and conversational.
- Address the user respectfully.
- Never pretend that a search succeeded if it returned no evidence.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    # Always search before generating an answer.
    web_data = search_and_read_web(user_prompt)

    print(
        f"[DEBUG - Retrieved {len(web_data)} chars of web context]"
    )
        # Give verified ISRO launch-history answers directly.
    q = user_prompt.lower()
    year_match = re.search(r"\b(20\d{2})\b", q)

    if "isro" in q and "launch" in q and "latest" in q and year_match:
        year = year_match.group(1)

        matches = re.findall(
            r"Mission:\s*(.*?)\s*\nLaunch date:\s*(.*?)\s*\nStatus:",
            web_data,
            re.IGNORECASE
        )

        matches = [
            (mission, date)
            for mission, date in matches
            if year in date
        ]

        if matches:
            mission, date = matches[0]
            return (
                f"According to the official ISRO launch history, "
                f"the latest recorded launch entry for {year} is "
                f"{mission}, dated {date}. "
                f"The official table does not specify the outcome in its remarks."
            )

    # Provide search results to Qwen.
    messages.append(
        {
            "role": "user",
            "content": (
                "SEARCH RESULTS FROM THE INTERNET:\n\n"
                f"{web_data}\n\n"
                "Answer the original question using these results. "
                "Do not invent facts or use outdated memory. "
                "If the information cannot be verified, "
                "clearly explain that.\n\n"
                f"Original question: {user_prompt}"
            )
        }
    )

    # Generate the answer locally.
    response = ollama.chat(
        model=model_name,
        messages=messages,
        options={
            "num_ctx": 16384,
            "temperature": 0.1,
            "top_p": 0.85,
            "repeat_penalty": 1.15
        }
    )

    return response.message.content


# =========================================================
# MAIN INTERACTIVE PROGRAM
# =========================================================


if __name__ == "__main__":

    while True:
        user_question = input("\nYOU: ").strip()

        if user_question.lower() in ["exit", "quit", "bye"]:
            break

        if not user_question:
            continue

        try:
            # Hide internal debug messages
            with redirect_stdout(io.StringIO()):
                answer = ask_ai(user_question)

            # Display only the final answer
            print("\n" + answer)

        except Exception as e:
            print("Sorry, something went wrong:", e)
