#!/usr/bin/env python3
"""Refresh GitHub stars, scan awesome lists for new entries, and rebuild.

Usage:
  python3 scripts/refresh_catalog.py

What it does:
  1. Reads GitHub repos already referenced by data/catalog.json, plus the seed cache.
  2. Fetches current star counts from https://ungh.cc/repos/{owner}/{repo}.
  3. Writes data/stars-cache.json.
  4. Downloads public awesome-list READMEs and writes unseen GitHub links to
     data/awesome-candidates.json. New links are candidates only: review each
     source before adding it to scripts/build_catalog.py.
  5. Rebuilds data/catalog.json via scripts/build_catalog.py.

X view counts are not refreshed automatically. The catalog schema is version 2:
each item has categories, resourceType, origin, sourcePosts, and weighted X metrics.
Update X metrics from a new export in data/x-pull-2026-12-27.json and rebuild.
The site does not need an API key for search.
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog.json"
CACHE = ROOT / "data" / "stars-cache.json"
CANDIDATES = ROOT / "data" / "awesome-candidates.json"

AWESOME_LISTS = [
    "https://raw.githubusercontent.com/ComposioHQ/awesome-claude-skills/master/README.md",
    "https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/main/README.md",
    "https://raw.githubusercontent.com/composio-community/awesome-codex-skills/master/README.md",
    "https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md",
    "https://raw.githubusercontent.com/enescingoz/awesome-n8n-templates/main/README.md",
    "https://raw.githubusercontent.com/f/prompts.chat/main/README.md",
    "https://raw.githubusercontent.com/shannhk/avoid-slop/main/README.md",
    "https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md",
]

GITHUB_LINK = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")


def repos_from_catalog() -> set[str]:
    repos: set[str] = set()
    if CACHE.exists():
        repos.update(json.loads(CACHE.read_text()).keys())
    if CATALOG.exists():
        catalog = json.loads(CATALOG.read_text())
        for item in catalog.get("items", []):
            repo = (item.get("popularity") or {}).get("githubRepo")
            if repo:
                repos.add(repo)
    return repos


def fetch_stars(repo: str) -> dict | None:
    url = f"https://ungh.cc/repos/{repo}"
    request = urllib.request.Request(url, headers={"User-Agent": "EverythingAI-refresh/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except Exception as error:
        print(f"skip {repo}: {error}")
        return None
    row = payload.get("repo") or {}
    return {
        "stars": row.get("stars"),
        "description": row.get("description"),
        "pushedAt": row.get("pushedAt"),
    }


def known_repos() -> set[str]:
    known: set[str] = set()
    if not CATALOG.exists():
        return known
    catalog = json.loads(CATALOG.read_text())
    for item in catalog.get("items", []):
        repo = (item.get("popularity") or {}).get("githubRepo")
        if repo:
            known.add(repo.lower())
        source = item.get("sourceUrl") or ""
        match = GITHUB_LINK.search(source)
        if match:
            known.add(f"{match.group(1)}/{match.group(2)}".lower())
    return known


def scan_awesome_lists() -> list[dict]:
    known = known_repos()
    found: dict[str, dict] = {}
    for url in AWESOME_LISTS:
        request = urllib.request.Request(url, headers={"User-Agent": "EverythingAI-refresh/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                text = response.read().decode("utf-8", "replace")
        except Exception as error:
            print(f"skip list {url}: {error}")
            continue
        for owner, repo in GITHUB_LINK.findall(text):
            if repo.endswith(".git"):
                repo = repo[:-4]
            key = f"{owner}/{repo}".lower()
            if key in known or owner.lower() in {"topics", "features", "settings"}:
                continue
            found.setdefault(key, {"repo": f"{owner}/{repo}", "url": f"https://github.com/{owner}/{repo}", "seenIn": []})
            if url not in found[key]["seenIn"]:
                found[key]["seenIn"].append(url)
        print(f"scanned {url}")
    return sorted(found.values(), key=lambda row: row["repo"].lower())


def main() -> None:
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    for repo in sorted(repos_from_catalog()):
        fresh = fetch_stars(repo)
        if fresh and isinstance(fresh.get("stars"), int):
            cache[repo] = fresh
            print(f"{fresh['stars']:>8}  {repo}")
    CACHE.write_text(json.dumps(cache, indent=2) + "\n")
    candidates = scan_awesome_lists()
    CANDIDATES.write_text(json.dumps({"lists": AWESOME_LISTS, "candidates": candidates}, indent=2) + "\n")
    print(f"awesome candidates not yet in the catalog: {len(candidates)}")
    subprocess.check_call(["python3", str(ROOT / "scripts" / "build_catalog.py")])


if __name__ == "__main__":
    main()
