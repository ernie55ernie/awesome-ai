#!/usr/bin/env python3
"""
Auto-update README.md for awesome-ai.

Run from the repository root.

    python scripts/update_readme.py

GitHub authentication is optional. Set GITHUB_TOKEN in your environment, or
copy api_keys.template.json to api_keys.json at the repository root and
replace the GITHUB_TOKEN placeholder in the copy. A nonempty environment
value takes precedence. Git ignores the local api_keys.json file.

The script searches GitHub repositories, filters candidates, groups them
into AI-related categories, and rewrites README.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import sys
import time
import re
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

README_PATH = Path("README.md")
DATA_DIR = Path("data")
DATA_PATH = DATA_DIR / "github_repos.json"
SEED_SOURCES_PATH = Path("data/seed_sources.txt")
CONFIG_PATH = Path("api_keys.json")

def load_config() -> dict[str, str]:
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as exc:
            print(f"Warning: Failed to parse {CONFIG_PATH}: {exc}", file=sys.stderr)
    return {}

CONFIG = load_config()

def get_api_key(service: str) -> str | None:
    token = os.getenv(service)
    if token:
        return token
    return CONFIG.get(service)

GITHUB_API = "https://api.github.com"
GITHUB_REQUEST_TIMEOUT = 10
GITHUB_MAX_ATTEMPTS = 3
GITHUB_MAX_RETRY_DELAY = 120

GITHUB_REPO_RE = re.compile(
    r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"
)

CATEGORIES: dict[str, list[str]] = {
    "Large Language Models (LLMs)": [
        'large language model stars:>500 fork:false archived:false',
        'llm framework stars:>500 fork:false archived:false',
    ],
    "Computer Vision": [
        'computer vision stars:>500 fork:false archived:false',
        'object detection stars:>500 fork:false archived:false',
    ],
    "Audio & Speech Processing": [
        'speech recognition stars:>500 fork:false archived:false',
        'text to speech stars:>500 fork:false archived:false',
    ],
    "Generative Art & Video": [
        'stable diffusion stars:>500 fork:false archived:false',
        'generative video stars:>500 fork:false archived:false',
    ],
    "AI Agents & Frameworks": [
        'autonomous agents stars:>500 fork:false archived:false',
        'ai agent framework stars:>500 fork:false archived:false',
    ],
    "MLOps & Data Engineering": [
        'mlops stars:>500 fork:false archived:false',
        'model deployment stars:>500 fork:false archived:false',
    ],
    "Datasets & Training Data": [
        'machine learning dataset stars:>500 fork:false archived:false',
    ],
    "Reinforcement Learning": [
        'reinforcement learning stars:>500 fork:false archived:false',
    ],
    "Machine Learning Frameworks": [
        'machine learning framework stars:>1000 fork:false archived:false',
        'deep learning library stars:>1000 fork:false archived:false',
    ],
    "Ethics, Safety & Alignment": [
        'ai alignment stars:>100 fork:false archived:false',
        'ai safety stars:>100 fork:false archived:false',
    ],
    "Edge AI & Quantization": [
        'model quantization stars:>100 fork:false archived:false',
        'edge ai stars:>100 fork:false archived:false',
    ]
}

NEGATIVE_KEYWORDS = {
    "get rich",
    "course",
    "tutorial",
    "awesome-",
}

CATEGORY_LIMIT = 10
QUERY_RESULT_LIMIT = 10
MIN_STARS = 100
ACTIVITY_WINDOW_DAYS = 365
UNVERIFIED_LICENSE_IDS = {"", "N/A", "NOASSERTION", "NONE", "OTHER", "UNKNOWN"}

CATALOG_FIELD_TYPES = {
    "full_name": (str,),
    "name": (str,),
    "html_url": (str,),
    "description": (str, type(None)),
    "language": (str, type(None)),
    "stargazers_count": (int,),
    "forks_count": (int,),
    "pushed_at": (str, type(None)),
    "visibility": (str,),
    "private": (bool,),
    "archived": (bool,),
}


class GitHubRequestError(Exception):
    """A GitHub request did not produce a usable response."""


class GitHubRateLimitError(GitHubRequestError):
    """A GitHub rate limit could not be cleared within the retry budget."""


def github_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Awesome-AI-Curator",
    }
    token = get_api_key("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
    return headers


def search_interval(headers: dict[str, str]) -> float:
    # Stay below GitHub's limits of 30 authenticated or 10 anonymous searches per minute.
    return 2.1 if "Authorization" in headers else 6.1


def retry_after_seconds(value: str) -> float | None:
    if value.isdecimal():
        return int(value)
    try:
        retry_at = parsedate_to_datetime(value)
    except (ValueError, OverflowError):
        return None
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=dt.timezone.utc)
    return max(0, retry_at.timestamp() - time.time())


def github_rate_limit_delay(response: requests.Response, attempt: int) -> float | None:
    status = response.status_code
    exhausted = response.headers.get("X-RateLimit-Remaining") == "0"
    retry_after = response.headers.get("Retry-After", "")
    forbidden_due_to_limit = status == 403 and (
        exhausted or retry_after or "rate limit" in response.text.lower()
    )
    if status != 429 and not forbidden_due_to_limit:
        return None

    delay = retry_after_seconds(retry_after)
    reset = response.headers.get("X-RateLimit-Reset", "")
    if exhausted and reset.isdecimal():
        delay = max(delay or 0, int(reset) - time.time())
    if delay is None:
        return 60 * 2 ** (attempt - 1)
    return delay


def parse_github_response(response: requests.Response, *, search: bool) -> dict[str, Any]:
    try:
        payload = response.json()
    except ValueError as exc:
        raise GitHubRequestError("invalid JSON response") from exc
    if not isinstance(payload, dict):
        raise GitHubRequestError("expected a JSON object")
    if search:
        if payload.get("incomplete_results") is not False:
            raise GitHubRequestError("search did not return complete results")
        items = payload.get("items")
        if not isinstance(items, list) or not all(
            isinstance(item, dict) and isinstance(item.get("full_name"), str) and item["full_name"]
            for item in items
        ):
            raise GitHubRequestError("invalid repository search items")
    return payload


def github_get(
    path: str, *, params: dict[str, str | int] | None = None
) -> dict[str, Any]:
    headers = github_headers()
    search = path == "/search/repositories"
    minimum_delay = search_interval(headers) if search else 1

    for attempt in range(1, GITHUB_MAX_ATTEMPTS + 1):
        backoff = minimum_delay * 2 ** (attempt - 1)
        delay: float | None = backoff
        error_type: type[GitHubRequestError] = GitHubRequestError
        try:
            response = requests.get(
                f"{GITHUB_API}{path}",
                headers=headers,
                params=params,
                timeout=GITHUB_REQUEST_TIMEOUT,
            )
            if response.status_code == 200:
                return parse_github_response(response, search=search)
            reason = f"HTTP {response.status_code}"
            rate_limit_delay = github_rate_limit_delay(response, attempt)
            if rate_limit_delay is not None:
                error_type = GitHubRateLimitError
                delay = max(backoff, rate_limit_delay)
            elif 500 <= response.status_code < 600:
                retry_after = retry_after_seconds(response.headers.get("Retry-After", ""))
                delay = max(backoff, retry_after or 0)
            else:
                delay = None
        except (
            requests.Timeout,
            requests.ConnectionError,
            requests.exceptions.ChunkedEncodingError,
        ) as exc:
            reason = type(exc).__name__
        except GitHubRequestError as exc:
            reason = str(exc)

        if delay is None or attempt == GITHUB_MAX_ATTEMPTS:
            break
        if delay > GITHUB_MAX_RETRY_DELAY:
            raise error_type(f"{reason} requires a {delay:.0f}s wait, exceeding the retry limit")
        print(f"GitHub request to {path} failed ({reason}). Retrying in {delay:.1f}s.", file=sys.stderr)
        time.sleep(delay)

    raise error_type(f"{reason} after {attempt} attempt(s)")


def is_public_repo(repo: object) -> bool:
    return (
        isinstance(repo, dict)
        and repo.get("visibility") == "public"
        and repo.get("private") is False
    )


def catalog_record(repo: dict[str, Any]) -> dict[str, Any]:
    """Keep the fields used to filter, render, and validate a public repository."""
    record = {
        field: repo[field]
        for field, allowed_types in CATALOG_FIELD_TYPES.items()
        if field in repo and type(repo[field]) in allowed_types
    }
    license_info = repo.get("license")
    if isinstance(license_info, dict):
        spdx_id = license_info.get("spdx_id")
        if "spdx_id" in license_info and isinstance(spdx_id, (str, type(None))):
            record["license"] = {"spdx_id": spdx_id}
    elif "license" in repo and license_info is None:
        record["license"] = None
    return record


def fetch_github_repo_info(owner: str, name: str) -> dict[str, Any] | None:
    try:
        repo = github_get(f"/repos/{owner}/{name}")
    except GitHubRateLimitError:
        raise
    except GitHubRequestError as exc:
        print(f"Skipping seed {owner}/{name} ({exc}).", file=sys.stderr)
        return None
    return catalog_record(repo) if is_public_repo(repo) else None


def search_github(query: str, limit: int = QUERY_RESULT_LIMIT) -> list[dict[str, Any]]:
    params = {"q": f"{query} is:public", "sort": "stars", "order": "desc", "per_page": limit}
    results = github_get("/search/repositories", params=params)["items"]
    return [catalog_record(repo) for repo in results if is_public_repo(repo)]


def load_local_data() -> dict[str, Any]:
    if DATA_PATH.exists():
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception:
                return {}
        if isinstance(data, dict):
            return {
                name: catalog_record(repo) for name, repo in data.items() if is_public_repo(repo)
            }
    return {}

def save_local_data(data: dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def is_valid_repo(repo_info: dict[str, Any], *, activity_cutoff: dt.datetime) -> bool:
    if not repo_info or repo_info.get("archived") is not False:
        return False
    if repo_info.get("stargazers_count", 0) < MIN_STARS:
        return False
    desc = (repo_info.get("description") or "").lower()
    name = (repo_info.get("name") or "").lower()
    for kw in NEGATIVE_KEYWORDS:
        if kw in desc or kw in name:
            return False

    pushed_at = repo_info.get("pushed_at")
    if not isinstance(pushed_at, str):
        return False
    try:
        last_push = dt.datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
    except ValueError:
        return False
    if last_push.tzinfo is None or last_push < activity_cutoff:
        return False

    license_info = repo_info.get("license")
    license_id = license_info.get("spdx_id") if isinstance(license_info, dict) else None
    return isinstance(license_id, str) and license_id.strip().upper() not in UNVERIFIED_LICENSE_IDS

def generate_markdown(categories_data: dict[str, list[dict[str, Any]]]) -> str:
    """Render each category in its supplied ranking order."""
    tz = dt.timezone.utc
    today = dt.datetime.now(tz).strftime('%Y-%m-%d')
    
    md = [
        "# Awesome AI",
        "",
        "A curated list of advanced Artificial Intelligence research, frameworks, and datasets.",
        "",
        f"> Last Updated: {today} (UTC)",
        "",
        "## Contents",
        ""
    ]
    
    for cat in CATEGORIES.keys():
        # GitHub keeps one hyphen per space, including around removed punctuation.
        anchor = re.sub(r"[^\w-]", "", cat.strip().lower().replace(" ", "-"))
        md.append(f"- [{cat}](#{anchor})")
    
    md.append("")
    
    for cat, repos in categories_data.items():
        md.append(f"## {cat}\n")
        if not repos:
            md.append("_No repositories found in this update._\n")
            continue
            
        for repo in repos:
            name = repo.get("full_name")
            url = repo.get("html_url")
            desc = (repo.get("description") or "No description").strip()
            lang = repo.get("language") or "N/A"
            stars = repo.get("stargazers_count", 0)
            forks = repo.get("forks_count", 0)
            pushed_at = repo.get("pushed_at", "")[:10] if repo.get("pushed_at") else "Unknown"
            
            license_info = repo.get("license")
            lic = license_info.get("spdx_id") if license_info else "N/A"
            
            md.append(f"- [{name}]({url}) — {desc} `{lang}` · ⭐ {stars:,} · forks {forks:,} · updated {pushed_at} · license {lic}")
        md.append("")
        
    md.append("---")
    md.append("*This repository is automatically updated daily via GitHub Actions.*")
    
    return "\n".join(md)

def load_seed_candidates(local_data: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    seeds_by_category: dict[str, list[dict[str, Any]]] = {}
    if not SEED_SOURCES_PATH.exists():
        return seeds_by_category

    fetched: dict[str, dict[str, Any] | None] = {}
    for line in SEED_SOURCES_PATH.read_text(encoding="utf-8").splitlines():
        source, separator, category = line.partition("|")
        if source.lstrip().startswith("#"):
            continue
        match = GITHUB_REPO_RE.search(source)
        if not match:
            continue

        owner, name = match.groups()
        full_name = f"{owner}/{name}"
        category = category.strip()
        if separator and category not in CATEGORIES:
            print(f"Skipping seed {full_name} with unknown category {category!r}.", file=sys.stderr)
            continue
        if not category and full_name in local_data:
            continue

        seed_key = full_name.casefold()
        if seed_key not in fetched:
            print(f"Fetching seed repo: {full_name}")
            try:
                fetched[seed_key] = fetch_github_repo_info(owner, name)
            except GitHubRateLimitError as exc:
                raise GitHubRateLimitError(f"{full_name} ({exc})") from exc
            time.sleep(1)

        repo = fetched[seed_key]
        if repo:
            local_data[full_name] = repo
            if category:
                seeds_by_category.setdefault(category, []).append(repo)

    return seeds_by_category


def main() -> int:
    print("Starting Awesome-AI update...")
    activity_cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=ACTIVITY_WINDOW_DAYS)
    local_data = load_local_data()
    try:
        seeds_by_category = load_seed_candidates(local_data)
    except GitHubRateLimitError as exc:
        print(
            f"GitHub rate limit blocked seed {exc}. Kept the existing README and cache.",
            file=sys.stderr,
        )
        return 1

    # Search categories
    categories_data = {k: [] for k in CATEGORIES.keys()}
    delay_between_searches = search_interval(github_headers())
    search_started = False
    
    for cat, queries in CATEGORIES.items():
        print(f"Processing category: {cat}")
        category_repos: list[dict[str, Any]] = []
        for query in queries:
            if search_started:
                time.sleep(delay_between_searches)
            search_started = True
            try:
                results = search_github(query)
            except GitHubRequestError as exc:
                print(
                    f"GitHub search failed for {query!r} ({exc}). Kept the existing README and cache.",
                    file=sys.stderr,
                )
                return 1
            for repo in results:
                local_data[repo["full_name"]] = repo
            category_repos.extend(results)

        category_repos.extend(seeds_by_category.get(cat, []))
        candidates: dict[str, dict[str, Any]] = {}
        for repo in category_repos:
            full_name = repo.get("full_name")
            if full_name and is_valid_repo(repo, activity_cutoff=activity_cutoff):
                candidates.setdefault(full_name.casefold(), repo)

        categories_data[cat] = sorted(
            candidates.values(),
            key=lambda repo: (-repo["stargazers_count"], repo["full_name"].casefold()),
        )[:CATEGORY_LIMIT]
    
    md_content = generate_markdown(categories_data)
    save_local_data(local_data)
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    print("Updated README.md successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
