#!/usr/bin/env python3
"""Verify every catalog item against its live source.

GitHub's unauthenticated API allows 60 requests an hour, which cannot cover
this catalog. Repo existence, canonical name, stars, and last push come from
https://ungh.cc, which reads GitHub. A sample of those repos is rechecked
against https://api.github.com. Archived state is read from the repo page.
"""

from __future__ import annotations

import json
import re
import ssl
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CATALOG = DATA / "catalog.json"
OUT = DATA / "verification-2026-12-28.json"
UA = "EverythingAI-verify/1.0"
VERIFIED_AT = "2026-12-28"


def fetch(url: str, timeout: int = 20, limit: int = 80_000) -> tuple[int, str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
            body = response.read(limit).decode("utf-8", "replace")
            return response.status, response.geturl(), body
    except urllib.error.HTTPError as error:
        body = ""
        try:
            body = error.read(20_000).decode("utf-8", "replace")
        except Exception:
            body = ""
        return error.code, url, body
    except Exception:
        return 0, url, ""


def github_repo(url: str) -> str | None:
    match = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", url or "")
    if not match:
        return None
    owner, repo = match.group(1), match.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    if owner.lower() in {"topics", "features", "settings", "orgs", "search"}:
        return None
    return f"{owner}/{repo}"


def ungh(repo: str) -> dict | None:
    status, _, body = fetch(f"https://ungh.cc/repos/{repo}")
    if status != 200:
        return None
    try:
        return json.loads(body).get("repo")
    except json.JSONDecodeError:
        return None


def github_api(repo: str) -> dict | None:
    status, final, body = fetch(f"https://api.github.com/repos/{repo}")
    if status != 200:
        return {"status": status, "final": final}
    try:
        row = json.loads(body)
    except json.JSONDecodeError:
        return {"status": status}
    return {
        "status": status,
        "fullName": row.get("full_name"),
        "stars": row.get("stargazers_count"),
        "archived": row.get("archived"),
        "pushedAt": row.get("pushed_at"),
        "htmlUrl": row.get("html_url"),
        "description": row.get("description"),
    }


def main() -> None:
    catalog = json.loads(CATALOG.read_text())
    items = catalog["items"]
    repos = sorted(
        {
            ((item.get("popularity") or {}).get("githubRepo") or github_repo(item.get("sourceUrl", "")) or "")
            for item in items
        }
        - {""}
    )
    urls = sorted({item["sourceUrl"] for item in items if item.get("sourceUrl")})
    posts = sorted(
        {
            post.get("url")
            for item in items
            for post in (item.get("sourcePosts") or [])
            if post.get("url")
        }
    )
    print(f"repos {len(repos)} urls {len(urls)} posts {len(posts)}", flush=True)

    repo_rows: dict[str, dict | None] = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(ungh, repo): repo for repo in repos}
        done = 0
        for future in as_completed(futures):
            repo = futures[future]
            repo_rows[repo.lower()] = future.result()
            done += 1
            if done % 100 == 0:
                print(f"repos {done}/{len(repos)}", flush=True)

    url_rows: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(fetch, url): url for url in urls}
        done = 0
        for future in as_completed(futures):
            url = futures[future]
            status, final, body = future.result()
            url_rows[url] = {
                "status": status,
                "final": final,
                "archived": "This repository has been archived" in body or "archived repository" in body.lower(),
                "title": (re.search(r"<title>(.*?)</title>", body, re.I | re.S) or [None, ""])[1][:160],
            }
            done += 1
            if done % 100 == 0:
                print(f"urls {done}/{len(urls)}", flush=True)

    post_rows: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(fetch, url, 15, 4000): url for url in posts}
        done = 0
        for future in as_completed(futures):
            url = futures[future]
            status, final, body = future.result()
            post_rows[url] = {"status": status, "final": final}
            done += 1
            if done % 200 == 0:
                print(f"posts {done}/{len(posts)}", flush=True)

    # Official API sample: first 40 reachable repos, plus any ungh miss.
    sample = []
    misses = [repo for repo in repos if repo_rows.get(repo.lower()) is None]
    for repo in repos:
        if len(sample) >= 40:
            break
        if repo_rows.get(repo.lower()):
            sample.append(repo)
    api_rows = {}
    for repo in sample + misses[:15]:
        api_rows[repo] = github_api(repo)
        print(f"api {repo} {api_rows[repo]}", flush=True)

    payload = {
        "verifiedAt": VERIFIED_AT,
        "checkedAt": datetime.now(timezone.utc).isoformat(),
        "repos": repo_rows,
        "urls": url_rows,
        "posts": post_rows,
        "githubApiSample": api_rows,
    }
    OUT.write_text(json.dumps(payload) + "\n")
    missing = sum(1 for repo in repos if not repo_rows.get(repo.lower()))
    dead_urls = sum(1 for row in url_rows.values() if row["status"] in {0, 404, 410, 451})
    dead_posts = sum(1 for row in post_rows.values() if row["status"] in {0, 404, 410})
    print(json.dumps({"missingRepos": missing, "deadUrls": dead_urls, "deadPosts": dead_posts, "postStatuses": {}}))
    from collections import Counter
    print("url statuses", Counter(row["status"] for row in url_rows.values()))
    print("post statuses", Counter(row["status"] for row in post_rows.values()))


if __name__ == "__main__":
    main()
