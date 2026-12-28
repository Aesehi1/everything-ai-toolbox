#!/usr/bin/env python3
"""Apply the 2026-12-28 verification pass to data/catalog.json."""

from __future__ import annotations

import json
import math
import re
import ssl
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CATALOG = DATA / "catalog.json"
VERIFY = DATA / "verification-2026-12-28.json"
REPORT = DATA / "verification-report-2026-12-28.json"
UA = "EverythingAI-verify/1.0"
VERIFIED = "2026-12-28"
STALE_BEFORE = "2026-06-28"
RECENT_X = "2026-11-29"

DOCUMENT_SKILLS = {"docx", "pdf", "pptx", "xlsx"}


def fetch(url: str, timeout: int = 20, limit: int = 2_000_000) -> tuple[int, str, str]:
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=ssl.create_default_context()) as response:
            return response.status, response.geturl(), response.read(limit).decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, url, ""
    except Exception:
        return 0, url, ""


def ungh(repo: str) -> dict | None:
    status, _, body = fetch(f"https://ungh.cc/repos/{repo}")
    if status != 200:
        return None
    try:
        return json.loads(body).get("repo")
    except json.JSONDecodeError:
        return None


def github_repo(url: str) -> str | None:
    match = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", url or "")
    if not match:
        return None
    repo = match.group(2)[:-4] if match.group(2).endswith(".git") else match.group(2)
    return f"{match.group(1)}/{repo}"


def clean_sentence(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[#*_`>]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -|")
    return text


def skill_description(url: str) -> str | None:
    match = re.search(r"github\.com/([^/]+)/([^/]+)/tree/([^/]+)/(.+)$", url or "")
    if not match:
        return None
    owner, repo, branch, path = match.groups()
    for name in ("SKILL.md", "README.md"):
        status, _, body = fetch(f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{path}/{name}")
        if status != 200:
            continue
        front = re.search(r"^description:\s*[\"']?(.+?)[\"']?\s*$", body, re.M)
        if front:
            return clean_sentence(front.group(1))[:280]
        for line in body.splitlines():
            sentence = clean_sentence(line)
            if len(sentence) > 40 and not sentence.lower().startswith("http"):
                return sentence[:280]
    return None


def readme_sentence(repo: str, branch: str = "main") -> str | None:
    for ref in (branch, "main", "master"):
        status, _, body = fetch(f"https://raw.githubusercontent.com/{repo}/{ref}/README.md")
        if status == 200 and body.strip():
            break
    else:
        return None
    for line in body.splitlines():
        sentence = clean_sentence(line)
        if len(sentence) < 48:
            continue
        if sentence.lower().startswith(("http", "english", "visit ", "mirror of")):
            continue
        if "badge" in sentence.lower():
            continue
        return sentence[:280]
    return None


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:80]


def n8n_url(workflow_id: int, name: str) -> str:
    return f"https://n8n.io/workflows/{workflow_id}-{slugify(name)}/"


def recount(items: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        for category in item.get("categories") or [item["category"]]:
            counts[category] = counts.get(category, 0) + 1
    return counts


def recent_x(item: dict) -> bool:
    latest = (item.get("popularity") or {}).get("latestPostAt") or ""
    if latest >= RECENT_X:
        return True
    for post in item.get("sourcePosts") or []:
        created = (post.get("created_at") or "")[:10]
        if created >= RECENT_X:
            return True
    return False


def last_update(item: dict) -> str:
    pushed = ((item.get("popularity") or {}).get("pushedAt") or "")[:10]
    updated = (item.get("updated") or "")[:10]
    return max(pushed, updated)


def make_item(**kwargs) -> dict:
    categories = kwargs["categories"]
    item = {
        "name": kwargs["name"],
        "category": categories[0],
        "categories": categories,
        "resourceType": kwargs["resourceType"],
        "origin": "curated",
        "summary": kwargs["summary"],
        "whoItsFor": kwargs["who"],
        "howTo": kwargs["howTo"],
        "copyLabel": kwargs.get("copyLabel", "Source URL"),
        "copyText": kwargs.get("copyText") or kwargs["sourceUrl"],
        "sourceUrl": kwargs["sourceUrl"],
        "sourceLabel": kwargs["sourceLabel"],
        "goals": kwargs["goals"],
        "keywords": kwargs["keywords"],
        "useCases": [kwargs["summary"]],
        "popularity": {
            "githubStars": kwargs.get("stars"),
            "githubRepo": kwargs.get("repo"),
            "gatheredAt": VERIFIED,
            "pushedAt": kwargs.get("pushedAt"),
            "xViews": None,
            "xViewsRaw": None,
            "xLikes": None,
            "xPostUrl": None,
            "trendScore": round(math.log1p(kwargs.get("stars") or 0) * 0.22, 3),
            "latestPostAt": None,
            "xGatheredAt": None,
        },
        "licenseNote": kwargs.get("licenseNote", "Check the source license before you reuse the code or copy."),
        "sources": [],
        "added": VERIFIED,
        "updated": (kwargs.get("pushedAt") or VERIFIED)[:10],
        "slug": kwargs["slug"],
        "sourcePosts": [],
        "verified_at": VERIFIED,
        "stale": False,
    }
    return item


def main() -> None:
    catalog = json.loads(CATALOG.read_text())
    verification = json.loads(VERIFY.read_text())
    repos = verification["repos"]
    items = catalog["items"]
    checked = len(items)
    fixes: list[dict] = []
    removed: list[dict] = []

    def note(item: dict, reason: str) -> None:
        fixes.append({"slug": item.get("slug"), "name": item.get("name"), "reason": reason})

    # Refresh GitHub metadata and canonical casing.
    for item in items:
        repo = (item.get("popularity") or {}).get("githubRepo") or github_repo(item.get("sourceUrl", ""))
        row = repos.get((repo or "").lower()) if repo else None
        if row:
            canonical = row.get("repo") or repo
            old_stars = (item.get("popularity") or {}).get("githubStars")
            item["popularity"]["githubRepo"] = canonical
            item["popularity"]["githubStars"] = row.get("stars")
            item["popularity"]["pushedAt"] = row.get("pushedAt")
            if row.get("pushedAt"):
                item["updated"] = row["pushedAt"][:10]
            if old_stars != row.get("stars"):
                note(item, "stars refreshed")
            url = item.get("sourceUrl") or ""
            shown = github_repo(url)
            if shown and canonical and shown.lower() == canonical.lower() and shown != canonical:
                item["sourceUrl"] = url.replace(f"github.com/{shown}", f"github.com/{canonical}", 1)
                if (item.get("copyText") or "").startswith("http") and shown in item["copyText"]:
                    item["copyText"] = item["copyText"].replace(shown, canonical)
                note(item, "canonical GitHub URL")
        item["verified_at"] = VERIFIED
        item["popularity"]["gatheredAt"] = VERIFIED

    by_slug = {item["slug"]: item for item in items}

    replacements = {
        "azure-mcp": {
            "sourceUrl": "https://github.com/microsoft/mcp/tree/main/servers/Azure.Mcp.Server",
            "sourceLabel": "microsoft/mcp",
            "repo": "microsoft/mcp",
            "summary": "Official Azure MCP server. Active development moved from the archived Azure/azure-mcp repository into microsoft/mcp.",
            "reason": "archived repo replaced with canonical microsoft/mcp path",
        },
        "autogen": {
            "name": "Microsoft Agent Framework",
            "sourceUrl": "https://github.com/microsoft/agent-framework",
            "sourceLabel": "microsoft/agent-framework",
            "repo": "microsoft/agent-framework",
            "summary": "Microsoft's successor to AutoGen and Semantic Kernel for building and orchestrating agents and multi-agent workflows.",
            "reason": "archived AutoGen replaced with Microsoft Agent Framework",
        },
        "agent-rules": {
            "name": "Agent Scripts",
            "sourceUrl": "https://github.com/steipete/agent-scripts",
            "sourceLabel": "steipete/agent-scripts",
            "repo": "steipete/agent-scripts",
            "resourceType": "Rules file",
            "category": "vibe-coding",
            "categories": ["vibe-coding", "codex-skills"],
            "summary": "Shared agent instructions, skills, and small helper scripts. This is the current home linked from the archived agent-rules repository.",
            "reason": "archived agent-rules replaced with agent-scripts",
        },
        "spring-ai-typesafe": {
            "name": "Spring AI Decision Extensions",
            "sourceUrl": "https://github.com/spring-ai-community/spring-ai-decision-extensions",
            "sourceLabel": "spring-ai-community/spring-ai-decision-extensions",
            "repo": "spring-ai-community/spring-ai-decision-extensions",
            "summary": "Judge, self-refine, and guardrail advisors for Spring AI, continued from the archived spring-ai-typesafe project.",
            "reason": "archived spring-ai-typesafe replaced with decision extensions",
        },
        "mcp-server-browserbase": {
            "name": "Browserbase MCP",
            "sourceUrl": "https://docs.browserbase.com/integrations/mcp/introduction",
            "sourceLabel": "Browserbase docs",
            "repo": None,
            "summary": "Browserbase's current MCP server for cloud browser sessions. The old self-hosted reference repository is archived and unmaintained.",
            "copyText": '{\n  "mcpServers": {\n    "browserbase": {\n      "type": "http",\n      "url": "https://mcp.browserbase.com/mcp"\n    }\n  }\n}',
            "copyLabel": "Install or config",
            "reason": "archived Browserbase repo replaced with current hosted MCP docs",
        },
        "docker-mcp-gateway": {
            "name": "Docker MCP Toolkit",
            "sourceUrl": "https://docs.docker.com/ai/mcp-catalog-and-toolkit/toolkit/",
            "sourceLabel": "Docker docs",
            "repo": None,
            "summary": "Docker's current MCP Toolkit docs for running catalog servers through Docker Desktop. The docker/mcp-gateway repository was archived on 17 December 2026.",
            "reason": "archived Docker MCP gateway repo replaced with current Docker docs",
        },
        "claude-motion": {
            "sourceUrl": "https://github.com/us3ruseruseruser200/claude-motion",
            "sourceLabel": "us3ruseruseruser200/claude-motion",
            "repo": "us3ruseruseruser200/claude-motion",
            "summary": "Motion-design toolkit for coding agents: frame checks, a sound engine, and web simulations rendered to video.",
            "reason": "moved repository replaced with canonical URL",
        },
        "designhub": {
            "name": "DesignHub",
            "sourceUrl": "https://designhub.dev/",
            "sourceLabel": "designhub.dev",
            "repo": None,
            "summary": "Local-first brand and design toolkit for logos, mockups, social assets, brand books, and design tokens. The GitHub repository no longer resolves; the live app is the remaining public source.",
            "reason": "deleted GitHub repo replaced with the live DesignHub app",
        },
        "openfang": {
            "sourceUrl": "https://www.openfang.sh/docs",
            "sourceLabel": "OpenFang docs",
            "repo": None,
            "summary": "Open-source agent operating system. The GitHub repository was archived on 22 December 2026; the project docs are the remaining official source.",
            "reason": "archived OpenFang repo replaced with official docs",
        },
        "agentgpt": {
            "sourceUrl": "https://agentgpt.reworkd.ai",
            "sourceLabel": "AgentGPT",
            "repo": None,
            "summary": "Browser app for naming a goal and letting an autonomous agent break it into tasks. The GitHub repository was archived on 28 January 2026.",
            "reason": "archived AgentGPT repo replaced with the live app",
        },
    }

    for slug, change in replacements.items():
        item = by_slug.get(slug)
        if not item:
            continue
        for key, value in change.items():
            if key == "reason":
                continue
            if key == "repo":
                item["popularity"]["githubRepo"] = value
                if value:
                    row = ungh(value) or {}
                    item["popularity"]["githubStars"] = row.get("stars")
                    item["popularity"]["pushedAt"] = row.get("pushedAt")
                    if row.get("pushedAt"):
                        item["updated"] = row["pushedAt"][:10]
                else:
                    item["popularity"]["githubStars"] = None
                    item["popularity"]["pushedAt"] = None
            else:
                item[key] = value
        if item.get("copyLabel") in {None, "Source URL", "Repository"} or not str(item.get("copyText", "")).startswith("{") and change.get("copyLabel") != "Install or config":
            if change.get("copyLabel") != "Install or config":
                item["copyLabel"] = "Source URL"
                item["copyText"] = item["sourceUrl"]
        item["useCases"] = [item["summary"]]
        note(item, change["reason"])

    # Drop archived Flowise: no official successor repository.
    kept = []
    for item in items:
        if item["slug"] == "flowise":
            removed.append({"name": item["name"], "reason": "archived with no official successor", "url": item["sourceUrl"]})
            continue
        kept.append(item)
    items = kept

    # Official Anthropic install commands.
    for item in items:
        url = item.get("sourceUrl") or ""
        if "github.com/anthropics/skills/tree/" in url and "/skills/" in url:
            folder = url.rstrip("/").split("/")[-1]
            plugin = "document-skills" if folder in DOCUMENT_SKILLS else "example-skills"
            item["copyLabel"] = "Install or config"
            item["copyText"] = (
                "/plugin marketplace add anthropics/skills\n"
                f"/plugin install {plugin}@anthropic-agent-skills"
            )
            item["howTo"] = [
                "In Claude Code, add the Anthropic skills marketplace with /plugin marketplace add anthropics/skills.",
                f"Install the {plugin} plugin, which includes this skill.",
                "Ask for the outcome in plain language. Claude loads the skill when the task matches.",
            ]
            note(item, "Anthropic install command updated to the official plugin marketplace")

    # Skill and folder summaries that still describe the parent repository.
    tree_items = [item for item in items if "/tree/" in (item.get("sourceUrl") or "")]
    descriptions: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {pool.submit(skill_description, item["sourceUrl"]): item["slug"] for item in tree_items}
        for future in as_completed(futures):
            text = future.result()
            if text:
                descriptions[futures[future]] = text
    generic_parent = re.compile(r"public repository for agent skills|curated list of|reference servers$", re.I)
    for item in items:
        fresh = descriptions.get(item["slug"])
        summary = item.get("summary") or ""
        if fresh and (generic_parent.search(summary) or summary.lower() == ((repos.get(((item.get("popularity") or {}).get("githubRepo") or "").lower()) or {}).get("description") or "").lower() or len(summary) < 36):
            item["summary"] = fresh
            item["useCases"] = [fresh]
            note(item, "description rewritten from the skill or folder source")

    junk_slugs = {
        "retrieval-based-voice-conversion-webui",
        "inspect-ai",
        "inspect_ai",
        "magicui",
        "ffmpeg",
        "rea",
        "piper1-gpl",
    }
    for item in items:
        summary = item.get("summary") or ""
        broken = bool(re.search(r"<img|https?://|\]\(|更新日志", summary)) or item["slug"] in junk_slugs
        if not broken:
            continue
        repo = (item.get("popularity") or {}).get("githubRepo")
        fresh = readme_sentence(repo) if repo else None
        if fresh and fresh != summary:
            item["summary"] = fresh
            item["useCases"] = [fresh]
            note(item, "broken or scraped description rewritten from the README")

    openai_skills = next((item for item in items if item["slug"] in {"openai-skills", "openai/skills"} or (item.get("sourceUrl") or "").rstrip("/").endswith("github.com/openai/skills")), None)
    if openai_skills:
        openai_skills["summary"] = "Deprecated OpenAI skills catalog for Codex. Current skill and plugin examples live in the OpenAI Plugins repository."
        openai_skills["useCases"] = [openai_skills["summary"]]
        openai_skills["howTo"] = [
            "Open the repository and read the deprecation notice.",
            "Use github.com/openai/plugins for current Codex skill and plugin examples.",
            "Install a skill into Codex only from a source you trust.",
        ]
        note(openai_skills, "description updated because openai/skills is deprecated")

    free = next((item for item in items if "free-claude-code" in (item.get("sourceUrl") or "").lower()), None)
    if free:
        free["summary"] = "Routes Claude Code, Codex, and other coding agents to models from supported providers, including local ones. Independent project, not affiliated with Anthropic."
        free["useCases"] = [free["summary"]]
        note(free, "description rewritten from the project README")

    # Composio clone commands point at the list, not the skill. Prefer the skill folder when it resolves.
    for item in items:
        copy = item.get("copyText") or ""
        if copy.startswith("git clone https://github.com/ComposioHQ/awesome-claude-skills"):
            folder = item["slug"]
            candidate = f"https://github.com/ComposioHQ/awesome-claude-skills/tree/master/{folder}"
            status, final, _ = fetch(candidate)
            if status == 200:
                item["copyLabel"] = "Skill folder"
                item["copyText"] = final if final.startswith("http") else candidate
                item["sourceUrl"] = item["copyText"]
                note(item, "clone command replaced with the skill folder URL")

    # New official and primary-source items.
    additions = []

    def add_repo(slug, name, repo, categories, resource_type, summary, who, goals, keywords, copy_label="Repository"):
        if any(((item.get("popularity") or {}).get("githubRepo") or "").lower() == repo.lower() or item["slug"] == slug for item in items + additions):
            return
        row = ungh(repo)
        if not row:
            print("skip missing", repo)
            return
        status, final, body = fetch(f"https://github.com/{row['repo']}")
        if status != 200 or "archived by the owner" in body:
            print("skip unavailable", repo, status)
            return
        additions.append(
            make_item(
                slug=slug,
                name=name,
                categories=categories,
                resourceType=resource_type,
                summary=summary,
                who=who,
                howTo=[
                    f"Open {row['repo']} and read the README.",
                    "Follow the install steps in that README.",
                    "Use it only with accounts and machines you are allowed to access.",
                ],
                copyLabel=copy_label,
                copyText=f"https://github.com/{row['repo']}",
                sourceUrl=f"https://github.com/{row['repo']}",
                sourceLabel=row["repo"],
                goals=goals,
                keywords=keywords,
                stars=row.get("stars"),
                repo=row["repo"],
                pushedAt=row.get("pushedAt"),
            )
        )

    add_repo(
        "gemini-skills",
        "Gemini API skills",
        "google-gemini/gemini-skills",
        ["codex-skills", "claude-skills"],
        "Skill",
        "Official-style Gemini API skills for app development, the Gemini CLI, embeddings and RAG, Live audio, Omni video, and Genie world apps.",
        "Developers building Gemini apps with a coding agent.",
        ["Coding", "Research"],
        ["gemini", "skills", "google"],
    )
    add_repo(
        "cursor-plugins",
        "Cursor plugins",
        "cursor/plugins",
        ["codex-skills", "vibe-coding"],
        "Plugin",
        "Official Cursor plugin specification and plugins for review, docs, SDKs, and common developer tools.",
        "People who want Cursor plugins from the official examples repository.",
        ["Coding"],
        ["cursor", "plugins"],
    )
    add_repo(
        "sofa-plugin",
        "Stack Overflow for Agents",
        "openai/plugins",
        ["codex-skills", "research-data"],
        "Plugin",
        "Codex plugin for searching Stack Overflow for Agents, inspecting Playbooks, and contributing technical knowledge. Added to the OpenAI plugin marketplace on 10 December 2026.",
        "Codex users who want agent-oriented Stack Overflow knowledge.",
        ["Coding", "Research"],
        ["sofa", "stack overflow", "codex plugin"],
    )
    # Point the SOFA item at the plugin folder, which is the specific source.
    if additions and additions[-1]["slug"] == "sofa-plugin":
        additions[-1]["sourceUrl"] = "https://github.com/openai/plugins/tree/main/plugins/sofa"
        additions[-1]["copyText"] = additions[-1]["sourceUrl"]
        additions[-1]["sourceLabel"] = "openai/plugins"

    add_repo(
        "dsh-go",
        "DSH Go",
        "ccch1mneyyy/dsh-Go",
        ["ai-agents", "vibe-coding"],
        "Tool",
        "Community client for DeepSeek Harness and other coding agents on phone and desktop. It can chat locally or connect to a remote machine.",
        "People who want a phone or desktop client for coding agents.",
        ["Coding"],
        ["deepseek harness", "coding agent", "mobile"],
    )
    add_repo(
        "freefall",
        "Freefall",
        "walidboulanouar/freefall",
        ["browser-agents", "ai-agents"],
        "Agent",
        "Voice and screen agent for Mac, with Windows and Linux in preview. It can use hosted models or a model running on your own machine.",
        "People who want to direct a computer by talking to it.",
        ["Automation", "Coding"],
        ["voice agent", "screen agent", "computer use"],
    )
    add_repo(
        "langbot",
        "LangBot",
        "langbot-app/LangBot",
        ["ai-agents", "automation-templates"],
        "Agent",
        "Puts AI agents into chat apps such as Discord, Slack, Telegram, WhatsApp, and WeChat, with workflows, knowledge, and plugins.",
        "Teams that want an agent inside the chat apps they already use.",
        ["Automation", "Support"],
        ["chatbot", "discord", "slack", "telegram"],
    )
    add_repo(
        "basalt",
        "Basalt",
        "jesdga95/basalt",
        ["local-private-ai"],
        "Tool",
        "Local inference engine for recent open models on NVIDIA Blackwell GPUs.",
        "People running local models on Blackwell hardware.",
        ["Coding", "Research"],
        ["local inference", "blackwell", "llm"],
    )
    add_repo(
        "omlx",
        "oMLX",
        "jundot/omlx",
        ["local-private-ai"],
        "Tool",
        "Apple Silicon inference server that keeps a hot in-memory cache and a cold SSD cache, managed from the menu bar.",
        "Mac users who want local models with persistent context cache.",
        ["Coding"],
        ["mlx", "apple silicon", "local llm"],
    )
    add_repo(
        "awesome-design-md",
        "Awesome DESIGN.md",
        "VoltAgent/awesome-design-md",
        ["design", "vibe-coding"],
        "Design resource",
        "Collection of DESIGN.md files that describe brand design systems so a coding agent can generate a matching UI.",
        "People who want an agent to follow a real design system.",
        ["Design", "Coding"],
        ["design.md", "ui", "design system"],
    )
    add_repo(
        "openui",
        "OpenUI",
        "thesysdev/openui",
        ["design", "open-source-ai-tools"],
        "Tool",
        "Generative UI framework with a streaming language, OpenUI Lang, and renderers for web, mobile, and chat apps.",
        "Developers who want a model to return interface components instead of plain text.",
        ["Design", "Coding"],
        ["generative ui", "openui"],
    )
    add_repo(
        "sculta",
        "Sculta",
        "wrong-nebula/sculta",
        ["open-source-ai-tools", "design"],
        "Tool",
        "Compact Rust 3D modeling engine for AI agents, with a CLI, WASM build, and a small MCP server.",
        "People who want an agent to build 3D meshes without a full Blender install.",
        ["Design", "Coding"],
        ["3d", "mcp", "modeling"],
    )
    add_repo(
        "mcpshield",
        "MCPShield",
        "tomasztarlowski/mcpshield",
        ["security-evals", "mcp-servers"],
        "Tool",
        "Checks a public MCP server's published tool descriptions, flags suspicious instructions, and tracks changes over time. Added to the awesome MCP list on 16 December 2026.",
        "People who want to review an MCP server before connecting it.",
        ["Security"],
        ["mcp", "security", "scanner"],
    )

    # Registry entry published 8 December 2026, also added to awesome-mcp-servers.
    if not any(item["slug"] == "us-gov-public-data" for item in items):
        row = ungh("arvindrk/us-gov-public-data") or {}
        additions.append(
            make_item(
                slug="us-gov-public-data",
                name="US Government Public Data MCP",
                categories=["mcp-servers", "research-data"],
                resourceType="MCP server",
                summary="MCP server for 40+ U.S. government data APIs, including economy, spending, Congress, health, and energy. Published to the official MCP registry on 8 December 2026.",
                who="Researchers and analysts who want an agent to query public U.S. government data.",
                howTo=[
                    "Read the getting-started guide on docs.us-public-data.org.",
                    "For a no-install start, connect the hosted server at https://mcp.us-public-data.org/mcp.",
                    "To run it yourself, use npx us-gov-public-data and add the API keys the modules you need require.",
                ],
                copyLabel="Install or config",
                copyText='{\n  "mcpServers": {\n    "us-gov-public-data": {\n      "url": "https://mcp.us-public-data.org/mcp"\n    }\n  }\n}',
                sourceUrl="https://github.com/arvindrk/us-gov-public-data",
                sourceLabel="arvindrk/us-gov-public-data",
                goals=["Research"],
                keywords=["government data", "mcp", "fred", "census"],
                stars=row.get("stars"),
                repo=row.get("repo") or "arvindrk/us-gov-public-data",
                pushedAt=row.get("pushedAt"),
                licenseNote="Hosted server needs no key. Self-hosting some modules requires the agency API keys named in the docs.",
            )
        )

    n8n_ids = [26376, 26375, 26254, 26253, 25981, 25857, 25822, 25391]
    for workflow_id in n8n_ids:
        status, _, body = fetch(f"https://api.n8n.io/api/templates/workflows/{workflow_id}")
        if status != 200:
            print("skip n8n", workflow_id, status)
            continue
        payload = json.loads(body)
        workflow = payload.get("workflow") or payload
        name = workflow.get("name") or ""
        created = (workflow.get("createdAt") or "")[:10]
        if created < "2026-12-07" or workflow.get("price"):
            print("skip n8n date/price", workflow_id, created, workflow.get("price"))
            continue
        url = n8n_url(workflow_id, name)
        page_status, final, _ = fetch(url)
        if page_status not in {200, 301, 302}:
            print("skip n8n url", url, page_status)
            continue
        desc = clean_sentence(re.sub(r"<[^>]+>", " ", workflow.get("description") or ""))
        desc = re.sub(r"^Quick overview\s*", "", desc, flags=re.I)
        summary = desc[:280] if len(desc) > 40 else name
        slug = f"n8n-{workflow_id}"
        if any(item["slug"] == slug or item.get("sourceUrl") == final for item in items + additions):
            continue
        additions.append(
            make_item(
                slug=slug,
                name=name,
                categories=["n8n-workflows", "automation-templates"],
                resourceType="Workflow",
                summary=summary,
                who="People who want a ready n8n workflow they can import and adapt.",
                howTo=[
                    "Open the template on n8n.io and read the setup notes.",
                    "Import it into n8n and add your own credentials.",
                    "Keep human review on any step that sends email or changes records.",
                ],
                copyLabel="Template URL",
                copyText=final if final.startswith("http") else url,
                sourceUrl=final if final.startswith("http") else url,
                sourceLabel="n8n",
                goals=["Automation"],
                keywords=["n8n", "workflow", "automation"],
                stars=None,
                repo=None,
                pushedAt=workflow.get("createdAt"),
                licenseNote="Community template on n8n.io. Check the template page for price and license before you import it.",
            )
        )
        additions[-1]["updated"] = created
        additions[-1]["popularity"]["trendScore"] = 1.2

    items.extend(additions)

    # Stale downrank and rescore star component.
    stale_count = 0
    for item in items:
        popularity = item.setdefault("popularity", {})
        stars = popularity.get("githubStars") or 0
        views = popularity.get("xViews") or 0
        likes = popularity.get("xLikes") or 0
        # Keep the previous blend when X metrics exist; otherwise score from stars.
        if views or likes:
            previous = popularity.get("trendScore") or 0
            # Previous score already includes the old star term. Leave the blend, then apply stale.
            trend = previous
        else:
            trend = math.log1p(stars) * 0.22
        updated = last_update(item)
        stale = bool(updated and updated < STALE_BEFORE and not recent_x(item))
        item["stale"] = stale
        if stale:
            trend = round(trend * 0.35, 3)
            stale_count += 1
        else:
            trend = round(trend, 3)
        popularity["trendScore"] = trend
        item["verified_at"] = VERIFIED

    # Drop exact duplicate source URLs, keeping the higher trend score.
    deduped = []
    seen: dict[str, dict] = {}
    for item in items:
        key = (item.get("sourceUrl") or "").rstrip("/").lower()
        prior = seen.get(key)
        if prior:
            removed.append({"name": item["name"], "reason": "duplicate source URL", "url": item["sourceUrl"]})
            if (item.get("popularity") or {}).get("trendScore", 0) > (prior.get("popularity") or {}).get("trendScore", 0):
                deduped = [item if row is prior else row for row in deduped]
                seen[key] = item
            continue
        seen[key] = item
        deduped.append(item)
    items = deduped

    items.sort(key=lambda item: (-((item.get("popularity") or {}).get("trendScore") or 0), item["name"].lower()))
    catalog["items"] = items
    catalog["counts"] = recount(items)
    catalog["generatedAt"] = VERIFIED
    catalog["verifiedAt"] = VERIFIED
    CATALOG.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n")

    unique_fixes = {}
    for row in fixes:
        unique_fixes.setdefault(row["slug"], []).append(row["reason"])
    report = {
        "verifiedAt": VERIFIED,
        "itemsChecked": checked,
        "itemsFixed": len(unique_fixes),
        "fixReasons": {},
        "removed": removed,
        "added": [{"name": item["name"], "category": item["category"], "url": item["sourceUrl"]} for item in additions],
        "stale": stale_count,
        "finalItems": len(items),
        "counts": catalog["counts"],
    }
    for reasons in unique_fixes.values():
        for reason in reasons:
            report["fixReasons"][reason] = report["fixReasons"].get(reason, 0) + 1
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("itemsChecked", "itemsFixed", "stale", "finalItems")}, indent=2))
    print("removed", len(removed))
    print("added", len(additions))
    print("fix reasons", json.dumps(report["fixReasons"], indent=2))


if __name__ == "__main__":
    main()
