import os
import time
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request

load_dotenv()

app = Flask(__name__)

NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
CACHE_TTL = int(os.getenv("CACHE_TTL", 900))  # seconds; protects the free-tier quota

HEADLINES_URL = "https://newsapi.org/v2/top-headlines"
EVERYTHING_URL = "https://newsapi.org/v2/everything"

DEFAULT_QUERY = "technology"
PAGE_SIZE = 12
MIN_ARTICLES = 6  # below this, top-headlines is considered too thin
CATEGORIES = ["business", "entertainment", "general", "health",
              "science", "sports", "technology"]

_cache = {}


def _call_newsapi(url, params):
    """Make one NewsAPI request and return (articles, totalResults)."""
    resp = requests.get(url, params={**params, "apiKey": NEWS_API_KEY}, timeout=10)
    data = resp.json()

    if resp.status_code != 200 or data.get("status") != "ok":
        raise RuntimeError(data.get("message", "Could not load news right now."))

    articles = [
        a for a in data.get("articles", [])
        if a.get("title") and "[Removed]" not in a["title"]
    ]
    return articles, data.get("totalResults", 0)


def fetch_headlines(params):
    """
    Fetch news with in-memory caching.
    If top-headlines returns too few stories, fall back to /everything
    so the page always has enough content to display.
    """
    if not NEWS_API_KEY:
        raise RuntimeError("NEWS_API_KEY is missing. Add it to your .env file.")

    key = tuple(sorted(params.items()))
    cached = _cache.get(key)
    if cached and time.time() - cached[0] < CACHE_TTL:
        return cached[1]

    articles, total = _call_newsapi(HEADLINES_URL, params)

    # Fallback: top-headlines is often thin for a single keyword.
    if len(articles) < MIN_ARTICLES:
        fallback_params = {
            "pageSize": params.get("pageSize", PAGE_SIZE),
            "page": params.get("page", 1),
            "sortBy": "publishedAt",
            "language": "en",
        }
        if params.get("q"):
            fallback_params["q"] = params["q"]
        elif params.get("category"):
            fallback_params["q"] = params["category"]

        if "q" in fallback_params:
            try:
                extra, extra_total = _call_newsapi(EVERYTHING_URL, fallback_params)
                if len(extra) > len(articles):
                    articles, total = extra, extra_total
            except (requests.RequestException, RuntimeError):
                # Keep the headlines we already have if the fallback fails
                pass

    result = {"articles": articles, "total": total}
    _cache[key] = (time.time(), result)
    return result


@app.template_filter("timeago")
def timeago(value):
    if not value:
        return ""
    try:
        published = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    diff = datetime.now(timezone.utc) - published
    minutes = int(diff.total_seconds() // 60)
    if minutes < 60:
        return f"{max(minutes, 1)}m ago"
    if minutes < 60 * 24:
        return f"{minutes // 60}h ago"
    return f"{diff.days}d ago"


@app.route("/")
def dashboard():
    error, articles = None, []
    try:
        data = fetch_headlines({"q": DEFAULT_QUERY, "pageSize": 12})
        articles = data["articles"]
    except (requests.RequestException, RuntimeError) as exc:
        error = str(exc)
    return render_template("index.html", active="dashboard",
                           articles=articles, error=error)


@app.route("/latest")
def latest():
    q = request.args.get("q", DEFAULT_QUERY).strip() or DEFAULT_QUERY
    page = max(request.args.get("page", 1, type=int), 1)
    return _feed("latest", "Latest News", q=q, page=page, show_search=True)


@app.route("/for-you")
def for_you():
    category = request.args.get("category", "technology")
    if category not in CATEGORIES:
        category = "technology"
    page = max(request.args.get("page", 1, type=int), 1)
    return _feed("for-you", "For You", category=category, page=page,
                 show_categories=True)


def _feed(active, heading, q=None, category=None, page=1,
          show_search=False, show_categories=False):
    params = {"pageSize": PAGE_SIZE, "page": page}
    if q:
        params["q"] = q
    if category:
        params["category"] = category

    error, articles, total = None, [], 0
    try:
        data = fetch_headlines(params)
        articles, total = data["articles"], data["total"]
    except (requests.RequestException, RuntimeError) as exc:
        error = str(exc)

    return render_template(
        "feed.html", active=active, heading=heading,
        articles=articles, total=total, error=error, page=page,
        has_next=page * PAGE_SIZE < total, q=q or "", category=category,
        categories=CATEGORIES, show_search=show_search,
        show_categories=show_categories,
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")