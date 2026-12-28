#!/usr/bin/env python3
"""Merge the Dec 13-27 2026 X pull into data/catalog.json."""

from __future__ import annotations

import json
import math
import re
import ssl
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CATALOG = DATA / "catalog.json"
PULL = DATA / "x-pull-recent-2026-12-27.json"
REPORT = DATA / "recent-pull-merge-2026-12-28.json"
CACHE = DATA / "recent-pull-verify-cache.json"

VERIFIED = "2026-12-28"
X_GATHERED = "2026-12-27"
NEW_SINCE = "2026-12-14"
WEEK_SINCE = "2026-12-21"
STALE_BEFORE = "2026-06-28"
RECENT_X = "2026-11-29"
RECENT_FROM = datetime(2026, 11, 29, tzinfo=timezone.utc)
UA = "Mozilla/5.0 (compatible; EverythingAI-catalog/2.0)"

CATEGORY_SLUGS = {
    "Claude Skills": "claude-skills",
    "ChatGPT prompts": "chatgpt-prompts",
    "Codex skills": "codex-skills",
    "MCP servers": "mcp-servers",
    "AI agents": "ai-agents",
    "n8n workflows": "n8n-workflows",
    "Automation templates": "automation-templates",
    "AI cheat sheets": "ai-cheat-sheets",
    "Open-source AI tools": "open-source-ai-tools",
    "Design": "design",
    "Removing AI slop": "removing-ai-slop",
    "Gaming": "gaming",
    "Vibe coding and app builders": "vibe-coding",
    "Image, video, and voice generation": "image-video-voice",
    "Marketing and growth": "marketing-growth",
    "Research and data": "research-data",
    "Browser and computer-use agents": "browser-agents",
    "Local and private AI": "local-private-ai",
    "Memory, context, and RAG": "memory-rag",
    "Security and evals": "security-evals",
}

TYPE_MAP = {
    "Claude Skill": "Skill",
    "Codex skill": "Skill",
    "Skill": "Skill",
    "Prompt": "Prompt",
    "Prompt pack": "Prompt",
    "MCP server": "MCP server",
    "AI agent": "Agent",
    "n8n workflow": "Workflow",
    "Automation template": "Template",
    "Cheat sheet / list": "Cheat sheet",
    "Cheat sheet": "Cheat sheet",
    "Design resource": "Design resource",
    "Open-source tool": "Tool",
    "Plugin": "Plugin",
    "Benchmark": "Benchmark",
    "Rules file": "Rules file",
}

# Old GitHub names that now resolve to a catalog repo.
REPO_ALIASES = {
    "ryoppippi/ccusage": "ccusage/ccusage",
    "all-hands-ai/openhands": "openhands/openhands",
    "jlowin/fastmcp": "prefecthq/fastmcp",
    "kepano/obsidian-skills": "obsidianmd/obsidian-skills",
    "openmontageinc/openmontage": "calesthio/openmontage",
    "comfyanonymous/comfyui": "comfy-org/comfyui",
    "microsoft/autogen": "microsoft/agent-framework",
    "geekan/metagpt": "foundationagents/metagpt",
    "openai/openai-cookbook": "openai/openai-cookbook",
}

UNSAFE = re.compile(
    r"(pentest|red team agent|\b0-day\b|zero-day|autonomous hacking|offensive security|"
    r"deepfake|face[ -]?swap|leaked[- ]system[- ]prompts|system_prompts_leaks|"
    r"jailbreak prompt|affiliate-skills)",
    re.I,
)
BAIT = re.compile(
    r"(like and (comment|repost)|follow (me|for)|dm me|comment [\"']?\w+[\"']? for|"
    r"steal my|100% free.*follow)",
    re.I,
)
FALLBACK = re.compile(r"^GitHub repository .+, shared in (recent )?X posts", re.I)
STAR_FRAGMENT = re.compile(r"^\+?[\d.,]+[kKmM]?\s*stars", re.I)
TRUNCATED_GH = re.compile(r"github\.com/[^/\s]+/?$", re.I)


def fetch(url: str, timeout: int = 20, limit: int = 180_000) -> tuple[int, str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl.create_default_context()) as response:
            return response.status, response.geturl(), response.read(limit).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        body = ""
        try:
            body = error.read(limit).decode("utf-8", "replace")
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
    if owner.lower() in {"topics", "features", "settings", "orgs", "about"}:
        return None
    return f"{owner}/{repo}"


def repo_root(url: str) -> bool:
    repo = github_repo(url)
    if not repo:
        return False
    path = urlparse(url).path.strip("/")
    parts = path.split("/")
    return len(parts) == 2


def normalize_url(url: str) -> str:
    parsed = urlparse((url or "").strip())
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/")
    return f"{host}{path}".lower()


def slugify(value: str) -> str:
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value[:80] or "item"


def load_cache() -> dict:
    if CACHE.exists():
        return json.loads(CACHE.read_text())
    return {"urls": {}, "repos": {}, "readmes": {}}


def save_cache(cache: dict) -> None:
    CACHE.write_text(json.dumps(cache))


def check_url(url: str, cache: dict) -> dict:
    if url in cache["urls"]:
        return cache["urls"][url]
    status, final, body = fetch(url)
    if status in {0, 403, 429}:
        status2, final2, body2 = fetch(url)
        if status2:
            status, final, body = status2, final2, body2
    archived = "This repository was archived by the owner" in body or "This repository has been archived" in body
    result = {"status": status, "final": final, "archived": archived, "bytes": len(body)}
    cache["urls"][url] = result
    return result


def check_repo(repo: str, cache: dict) -> dict | None:
    key = repo.lower()
    if key in cache["repos"]:
        return cache["repos"][key]
    status, _, body = fetch(f"https://ungh.cc/repos/{repo}")
    data = None
    if status == 200:
        try:
            data = json.loads(body).get("repo")
        except json.JSONDecodeError:
            data = None
    cache["repos"][key] = data
    return data


def readme_text(repo: str, branch: str, cache: dict) -> str:
    key = repo.lower()
    if key in cache["readmes"]:
        return cache["readmes"][key]
    text = ""
    for name in ("README.md", "readme.md", "README.MD"):
        status, _, body = fetch(f"https://raw.githubusercontent.com/{repo}/{branch}/{name}", limit=40_000)
        if status == 200 and body.strip():
            text = body
            break
    cache["readmes"][key] = text
    return text


def clean_sentence(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[#>*_`]", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -|")
    return text


def readme_summary(text: str) -> str:
    if not text:
        return ""
    lines = []
    for raw in text.splitlines():
        line = clean_sentence(raw)
        if not line or line.lower().startswith(("http", "license", "installation", "table of")):
            continue
        if len(line) < 28:
            continue
        if line.lower() in {"overview", "features", "getting started"}:
            continue
        lines.append(line)
        if len(lines) >= 2:
            break
    summary = " ".join(lines)
    if len(summary) > 240:
        summary = summary[:237].rsplit(" ", 1)[0] + "…"
    return summary


def description_ok(description: str, source_text: str) -> bool:
    desc = (description or "").strip()
    if len(desc) < 24 or FALLBACK.search(desc) or STAR_FRAGMENT.search(desc):
        return False
    if desc.endswith((" and", " the", " a", " of", " for", " with", " to", " at.")):
        return False
    if "Lding " in desc or "K⭐" in desc or "<br" in desc:
        return False
    if not source_text:
        return len(desc) >= 40
    words = [w for w in re.findall(r"[a-zA-Z]{4,}", desc.lower()) if w not in {"this", "that", "with", "from", "your", "into", "github", "repository"}]
    hay = source_text.lower()
    hits = sum(1 for w in words[:8] if w in hay)
    return hits >= 1 or len(desc) >= 48


def how_to(resource_type: str) -> list[str]:
    if resource_type == "Skill":
        return [
            "Open the source and read the skill or rules file.",
            "Copy it into the skills folder your agent already loads.",
            "Ask for the outcome in plain language and check the result.",
        ]
    if resource_type == "MCP server":
        return [
            "Open the source and follow its current install notes.",
            "Add the server to your MCP client config.",
            "Restart the client and confirm the new tools appear.",
        ]
    if resource_type == "Prompt":
        return [
            "Copy the prompt or open the prompt pack.",
            "Paste it into the chat model you use.",
            "Replace placeholders with your own material.",
        ]
    if resource_type == "Workflow":
        return [
            "Open the workflow or template page.",
            "Import it into n8n or the named automation tool.",
            "Connect your own credentials and test it on sample data.",
        ]
    return [
        "Open the source and follow the current install or usage notes.",
        "Start with a small task you can check yourself.",
    ]


def who_for(resource_type: str, categories: list[str]) -> str:
    if "removing-ai-slop" in categories:
        return "People who want writing, sites, UI, code, images, or posts to sound and look less generic."
    if resource_type == "Skill":
        return "People who want a reusable skill instead of rewriting the same instructions."
    if resource_type == "MCP server":
        return "People connecting an agent to a real tool, file, browser, or data source."
    return "People who want a concrete resource for this job and will open the original source before relying on it."


def categories_for(row: dict) -> list[str]:
    labels = [row.get("category"), *(row.get("also_categories") or [])]
    found = []
    for label in labels:
        slug = CATEGORY_SLUGS.get(label or "")
        if slug and slug not in found:
            found.append(slug)
    return found or ["open-source-ai-tools"]


def post_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def earliest_post(posts: list[dict]) -> str | None:
    dates = [(post.get("created_at") or "")[:10] for post in posts if post.get("created_at")]
    return min(dates) if dates else None


def latest_post(posts: list[dict]) -> str | None:
    dates = [(post.get("created_at") or "")[:10] for post in posts if post.get("created_at")]
    return max(dates) if dates else None


def merge_posts(existing: list[dict], incoming: list[dict]) -> list[dict]:
    by_url = {}
    for post in [*(existing or []), *(incoming or [])]:
        url = post.get("url")
        if not url:
            continue
        prior = by_url.get(url)
        if not prior or (post.get("views") or 0) >= (prior.get("views") or 0):
            by_url[url] = {
                "url": url,
                "author": post.get("author"),
                "created_at": post.get("created_at"),
                "views": post.get("views") or 0,
                "likes": post.get("likes") or 0,
                "reposts": post.get("reposts") or 0,
            }
    return sorted(by_url.values(), key=lambda post: post.get("views") or 0, reverse=True)


def index_catalog(items: list[dict]) -> tuple[dict, dict, dict]:
    by_url = {}
    by_repo = {}
    by_name = {}
    for item in items:
        by_url[normalize_url(item.get("sourceUrl") or "")] = item
        repo = github_repo(item.get("sourceUrl") or "") or ((item.get("popularity") or {}).get("githubRepo") or "")
        if repo and repo_root(item.get("sourceUrl") or ""):
            by_repo[repo.lower()] = item
        by_name.setdefault(item["name"].strip().lower(), item)
    return by_url, by_repo, by_name


def find_match(row: dict, by_url: dict, by_repo: dict, by_name: dict, canonical: str | None) -> dict | None:
    url = row["resource_url"]
    hit = by_url.get(normalize_url(url))
    if hit:
        return hit
    repo = github_repo(url)
    if repo and repo_root(url):
        alias = REPO_ALIASES.get(repo.lower(), repo).lower()
        if canonical:
            alias = canonical.lower()
        hit = by_repo.get(alias) or by_repo.get(repo.lower())
        if hit:
            return hit
    if not repo:
        return by_name.get(row["name"].strip().lower())
    return None


def unsafe_reason(row: dict) -> str | None:
    blob = f"{row.get('name')} {row.get('resource_url')} {row.get('short_description')}"
    if UNSAFE.search(blob):
        if re.search(r"deepfake|face[ -]?swap", blob, re.I):
            return "deepfake or face-swap tool"
        if re.search(r"affiliate", blob, re.I):
            return "affiliate listing"
        return "offensive pentest or exploit tooling"
    if re.search(r"leaked|jailbreak prompt", blob, re.I):
        return "leaked-prompt bait"
    if BAIT.search(blob) and "x.com/" in (row.get("resource_url") or ""):
        return "engagement bait"
    url = row.get("resource_url") or ""
    if "github.com/" in url and (TRUNCATED_GH.search(url) or not github_repo(url)):
        return "truncated GitHub link"
    if (row.get("name") or "").strip().lower() == "flowise":
        return "archived with no official successor"
    return None


def make_item(row: dict, summary: str, stars, repo: str | None, pushed: str | None, slug: str) -> dict:
    categories = categories_for(row)
    resource_type = TYPE_MAP.get(row.get("resource_type") or "", row.get("resource_type") or "Tool")
    url = row["resource_url"]
    posts = merge_posts([], row.get("source_posts") or [])
    first_seen = (row.get("first_seen") or earliest_post(posts) or VERIFIED)[:10]
    return {
        "name": row["name"],
        "category": categories[0],
        "categories": categories,
        "resourceType": resource_type,
        "origin": "trending-on-x",
        "summary": summary,
        "whoItsFor": who_for(resource_type, categories),
        "howTo": how_to(resource_type),
        "copyLabel": "Source URL",
        "copyText": url,
        "sourceUrl": url,
        "sourceLabel": repo or urlparse(url).netloc.removeprefix("www."),
        "goals": ["Coding"] if categories[0] in {"codex-skills", "vibe-coding", "mcp-servers", "ai-agents"} else ["Research"],
        "keywords": [row["name"], categories[0], resource_type],
        "useCases": [summary],
        "popularity": {
            "githubStars": stars,
            "githubRepo": repo,
            "gatheredAt": VERIFIED,
            "pushedAt": pushed,
            "xViews": None,
            "xViewsRaw": None,
            "xLikes": None,
            "xPostUrl": None,
            "trendScore": 0,
            "latestPostAt": latest_post(posts),
            "xGatheredAt": X_GATHERED,
        },
        "licenseNote": "Check the source license before you reuse the code or copy.",
        "sources": [],
        "added": VERIFIED,
        "updated": (pushed or first_seen or VERIFIED)[:10],
        "slug": slug,
        "sourcePosts": posts,
        "verified_at": VERIFIED,
        "stale": False,
        "firstSeen": first_seen,
    }


def score_all(items: list[dict]) -> None:
    post_counts: Counter = Counter()
    for item in items:
        for post in item.get("sourcePosts") or []:
            post_counts[post["url"]] += 1
    for item in items:
        posts = item.get("sourcePosts") or []
        weighted_views = 0.0
        weighted_likes = 0.0
        recent_views = 0.0
        dedicated = None
        for post in posts:
            named = max(1, post_counts.get(post["url"], 1))
            views = float(post.get("views") or 0)
            likes = float(post.get("likes") or 0)
            weighted_views += views / named
            weighted_likes += likes / named
            created = post_date(post.get("created_at"))
            if created and created >= RECENT_FROM:
                recent_views += views / named
            if named == 1 and (dedicated is None or views > (dedicated.get("views") or 0)):
                dedicated = post
        best = dedicated or (max(posts, key=lambda post: post.get("views") or 0) if posts else None)
        stars = (item.get("popularity") or {}).get("githubStars") or 0
        if posts:
            trend = (
                math.log1p(weighted_views) * 2.4
                + math.log1p(weighted_likes) * 0.7
                + math.log1p(recent_views) * 1.1
                + math.log1p(stars) * 0.22
            )
            item["popularity"]["xViews"] = int(round(weighted_views))
            item["popularity"]["xViewsRaw"] = int(sum(post.get("views") or 0 for post in posts))
            item["popularity"]["xLikes"] = int(round(weighted_likes))
            item["popularity"]["xPostUrl"] = (best or {}).get("url")
            item["popularity"]["latestPostAt"] = latest_post(posts)
            item["origin"] = "trending-on-x"
        else:
            trend = math.log1p(stars) * 0.22
        first_seen = item.get("firstSeen") or earliest_post(posts)
        if first_seen:
            item["firstSeen"] = first_seen[:10]
        item["isNew"] = bool(item.get("firstSeen") and item["firstSeen"] >= NEW_SINCE)
        updated = max(
            ((item.get("popularity") or {}).get("pushedAt") or "")[:10],
            (item.get("updated") or "")[:10],
            (item.get("popularity") or {}).get("latestPostAt") or "",
        )
        recent = bool((item.get("popularity") or {}).get("latestPostAt") and item["popularity"]["latestPostAt"] >= RECENT_X)
        stale = bool(updated and updated < STALE_BEFORE and not recent)
        item["stale"] = stale
        if stale:
            trend *= 0.35
        item["popularity"]["trendScore"] = round(trend, 3)
        item["verified_at"] = item.get("verified_at") or VERIFIED


def recount(items: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        for category in item.get("categories") or [item["category"]]:
            counts[category] = counts.get(category, 0) + 1
    return dict(sorted(counts.items()))


def main() -> None:
    catalog = json.loads(CATALOG.read_text())
    pull = json.loads(PULL.read_text())
    cache = load_cache()
    items = catalog["items"]

    # Resolve GitHub repos first so renamed projects match the catalog.
    repos = sorted({github_repo(row["resource_url"]) for row in pull if github_repo(row["resource_url"])})
    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda repo: check_repo(repo, cache), repos))
    save_cache(cache)

    by_url, by_repo, by_name = index_catalog(items)
    merged = []
    candidates = []
    dropped = []

    for row in pull:
        reason = unsafe_reason(row)
        if reason:
            dropped.append({"name": row["name"], "url": row["resource_url"], "reason": reason, "status": row["status"]})
            continue
        repo = github_repo(row["resource_url"])
        meta = check_repo(repo, cache) if repo else None
        canonical = (meta or {}).get("repo") if meta else None
        match = find_match(row, by_url, by_repo, by_name, canonical)
        if match:
            match["sourcePosts"] = merge_posts(match.get("sourcePosts") or [], row.get("source_posts") or [])
            pulled_first = (row.get("first_seen") or "")[:10]
            existing_first = match.get("firstSeen") or earliest_post(match.get("sourcePosts") or [])
            dates = [d for d in (pulled_first, existing_first) if d]
            if dates:
                match["firstSeen"] = min(dates)
            if meta and meta.get("stars") is not None:
                match.setdefault("popularity", {})["githubStars"] = meta["stars"]
                match["popularity"]["pushedAt"] = meta.get("pushedAt")
                match["popularity"]["githubRepo"] = meta.get("repo") or match["popularity"].get("githubRepo")
            match["verified_at"] = VERIFIED
            match["popularity"]["xGatheredAt"] = X_GATHERED
            merged.append({"name": match["name"], "url": match["sourceUrl"], "pull": row["name"], "status": row["status"]})
            continue
        candidates.append((row, meta, canonical))

    # Verify unmatched items before adding them.
    urls = [row["resource_url"] for row, _, _ in candidates]
    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda url: check_url(url, cache), urls))
    save_cache(cache)

    used_slugs = {item["slug"] for item in items}
    added = []
    rewritten = 0
    for row, meta, canonical in candidates:
        url = row["resource_url"]
        checked = cache["urls"].get(url) or check_url(url, cache)
        status = checked.get("status") or 0
        final = checked.get("final") or url
        repo = github_repo(url)
        if repo and not meta:
            # Old name may 404 on ungh while the HTML URL still resolves after a rename.
            final_repo = github_repo(final)
            if final_repo:
                meta = check_repo(final_repo, cache)
                canonical = (meta or {}).get("repo")
        if repo and not meta:
            dropped.append({"name": row["name"], "url": url, "reason": "GitHub repo missing or deleted", "status": row["status"]})
            continue
        if checked.get("archived"):
            dropped.append({"name": row["name"], "url": url, "reason": "archived repository", "status": row["status"]})
            continue
        if status not in {200, 301, 302, 303, 307, 308} and not (status == 403 and "x.com/" in url):
            # x.com often returns 403 to scripted clients even when the post URL is real.
            if not ("x.com/" in url and status in {403, 200}):
                dropped.append({"name": row["name"], "url": url, "reason": f"link did not resolve ({status})", "status": row["status"]})
                continue
        if "n8n.io/workflows/" in url and re.search(r"/workflows/\d+", url):
            page_status, _, body = fetch(url)
            if page_status == 200 and re.search(r"\bBuy\b|\$\d+", body) and "Use for free" not in body:
                dropped.append({"name": row["name"], "url": url, "reason": "paid n8n template", "status": row["status"]})
                continue

        source_text = ""
        if meta:
            source_text = " ".join(
                filter(
                    None,
                    [
                        meta.get("description") or "",
                        readme_text(meta.get("repo") or repo, meta.get("defaultBranch") or "main", cache),
                    ],
                )
            )
        elif status == 200:
            source_text = cache["urls"].get(url, {}).get("body") or ""
        summary = (row.get("short_description") or "").strip()
        if not description_ok(summary, source_text):
            replacement = clean_sentence((meta or {}).get("description") or "") or readme_summary(
                readme_text((meta or {}).get("repo") or repo or "", (meta or {}).get("defaultBranch") or "main", cache) if repo else ""
            )
            if not replacement or len(replacement) < 24:
                dropped.append({"name": row["name"], "url": url, "reason": "description could not be verified from the source", "status": row["status"]})
                continue
            summary = replacement
            rewritten += 1

        # A rename discovered during verification may match an existing item after all.
        match = find_match(row, by_url, by_repo, by_name, canonical)
        if match:
            match["sourcePosts"] = merge_posts(match.get("sourcePosts") or [], row.get("source_posts") or [])
            match["verified_at"] = VERIFIED
            merged.append({"name": match["name"], "url": match["sourceUrl"], "pull": row["name"], "status": row["status"]})
            continue

        base = slugify(row["name"])
        slug = base
        n = 2
        while slug in used_slugs:
            slug = f"{base}-{n}"
            n += 1
        used_slugs.add(slug)
        final_url = url
        if canonical and repo_root(url):
            final_url = f"https://github.com/{canonical}"
        item = make_item(
            {**row, "resource_url": final_url},
            summary,
            (meta or {}).get("stars"),
            canonical or repo,
            (meta or {}).get("pushedAt"),
            slug,
        )
        items.append(item)
        by_url[normalize_url(final_url)] = item
        if canonical and repo_root(final_url):
            by_repo[canonical.lower()] = item
        by_name.setdefault(item["name"].strip().lower(), item)
        added.append({"name": item["name"], "category": item["category"], "url": item["sourceUrl"], "firstSeen": item["firstSeen"]})

    save_cache(cache)

    # Existing items keep a first-seen date from their earliest known post.
    for item in items:
        if not item.get("firstSeen"):
            item["firstSeen"] = earliest_post(item.get("sourcePosts") or [])

    score_all(items)
    items.sort(key=lambda item: (-((item.get("popularity") or {}).get("trendScore") or 0), item["name"].lower()))
    catalog["items"] = items
    catalog["counts"] = recount(items)
    catalog["generatedAt"] = VERIFIED
    catalog["verifiedAt"] = VERIFIED
    catalog["xDataGatheredAt"] = X_GATHERED
    CATALOG.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n")

    newest = sorted(
        [item for item in items if item.get("firstSeen")],
        key=lambda item: (item.get("firstSeen") or "", (item.get("popularity") or {}).get("xViews") or 0),
        reverse=True,
    )[:10]
    reasons = Counter(row["reason"] for row in dropped)
    report = {
        "pullItems": len(pull),
        "merged": len(merged),
        "added": len(added),
        "dropped": len(dropped),
        "descriptionsRewritten": rewritten,
        "dropReasons": dict(reasons),
        "droppedItems": dropped,
        "addedItems": added,
        "finalItems": len(items),
        "counts": catalog["counts"],
        "newBadge": sum(1 for item in items if item.get("isNew")),
        "newThisWeek": sum(1 for item in items if (item.get("firstSeen") or "") >= WEEK_SINCE),
        "topTrending": [
            {"name": item["name"], "slug": item["slug"], "trendScore": item["popularity"]["trendScore"]}
            for item in items[:10]
        ],
        "topNewest": [
            {"name": item["name"], "slug": item["slug"], "firstSeen": item.get("firstSeen"), "xViews": item["popularity"].get("xViews")}
            for item in newest
        ],
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: report[k] for k in ("pullItems", "merged", "added", "dropped", "descriptionsRewritten", "dropReasons", "finalItems", "newBadge", "newThisWeek")}, indent=2))


if __name__ == "__main__":
    main()
